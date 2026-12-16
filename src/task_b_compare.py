"""Locked B0-v2/v3 runner. No changes to the historical generation path."""
import argparse
import gc
import json
import time
import zipfile
from pathlib import Path

from src.task_b_data import encode, read, require, sha
from src.task_b_inference import Session, gpu_type, lease, load, restore, snapshot
from src.task_b_synthesis import HEADINGS, check, generate, prompt, render

CONFIG = Path("configs/plan006_task_b_compare.json")
BUNDLE = "plan006-compare-input.zip"
RETRY = "\nFormat repair: two short lines. Cite exact local tags on each. Avoid statistics."


def sources(group):
    return "\n\n".join(render(c) for c in group)


def messages(cfg, group, retry=False):
    user = cfg["user"].format(section=HEADINGS[group[0]["section"]])
    user += (RETRY if retry else "") + "\n\n" + sources(group)
    return [{"role":"system","content":cfg["system"]},
            {"role":"user","content":user+"\n\nReturn only cited English prose."}]


def packets(data, arm):
    idx = {c["local"]:c for c in data["cards"]}
    for item in data[arm]:
        group = [idx[p] for p in item["ids"]]
        require(sha(sources(group).encode()) == item["source_sha256"], "Changed source")
        if arm == "v2":
            require(sha(prompt(group).encode()) == item["original_prompt"], "B0-v1 mismatch")
        yield item["key"],group


def preflight(tok, cfg, data, arm, capacity):
    rows = {}
    for name, group in packets(data,arm):
        for retry in (False,True):
            chat = tok.apply_chat_template(messages(cfg,group,retry), tokenize=False,
                                           add_generation_prompt=True)
            size = len(tok.encode(chat,add_special_tokens=False))
            rows[name+"-"+str(int(retry))] = dict(tokens=size,chat_sha256=sha(chat.encode()),
                fits=size<=cfg["input"] and size+cfg["output"]<=capacity)
    return rows


def attempt(path, meta, call):
    if path.exists():
        saved = restore(path)
        require(all(saved[k]==v for k,v in meta.items()),"Resume mismatch")
        return saved
    result = dict(**meta,**call())
    snapshot(path,result)
    return result


def queue(folder, session, cfg, data, arm, model, tok, sizes, meta):
    import torch
    state = folder/"progress.json"
    completed = restore(state)["completed"] if state.exists() else []
    for name, group in packets(data,arm):
        for retry in (False,True):
            key = name+"-"+str(int(retry))
            path = folder/("batch-"+key+".json")
            require(path.exists() or key not in completed,"Lost completed result")
            row = dict(**meta,key=key,ids=[c["local"] for c in group],**sizes[key])

            def call():
                session.check()
                chat = tok.apply_chat_template(messages(cfg,group,retry), tokenize=False,
                                               add_generation_prompt=True)
                require(sha(chat.encode())==row["chat_sha256"],"Chat template changed")
                start = time.monotonic()
                try:
                    out = generate(model,tok,chat,cfg["output"])
                except torch.cuda.OutOfMemoryError:
                    return dict(status="oom",seconds=time.monotonic()-start,errors=["oom"])
                require(out["input_tokens"]==row["tokens"],"Token mismatch")
                claims, errors = check(out["raw"],group,out["eos"])
                if out["raw"].strip()=="ABSTAIN":
                    errors=["abstain"]
                return dict(**out,claims=claims,errors=errors,status="invalid" if errors else "review")

            result = attempt(path,row,call)
            if key not in completed:
                completed.append(key)
                snapshot(state,dict(**meta,completed=completed))
            print(arm,key,result["status"],result["seconds"],flush=True)
            if result["status"]=="oom":
                gc.collect()
                torch.cuda.empty_cache()
                break
            if not result["errors"] or "abstain" in result["errors"]:
                break


def run(args):
    import torch
    cfg = read(CONFIG)
    root = args.root
    require(root.name==cfg["run_id"] and root.parent.name=="plan006" and
            cfg["prior"]<=args.prior<35 and cfg["budget_cu"]==35,"Path or budget")
    require(torch.cuda.is_available() and torch.cuda.device_count()==1,"One L4 required")
    gpu = torch.cuda.get_device_properties(0)
    require(gpu_type(gpu.name,gpu.total_memory)=="L4","Wrong GPU")
    path = root.parent/BUNDLE
    require(sha(path.read_bytes())==cfg["bundle_sha256"],"Bundle mismatch")
    with zipfile.ZipFile(path) as archive:
        data = json.loads(archive.read("input.json"))
    identity = sha(encode([args.commit,cfg,sha(Path(__file__).read_bytes()),sha(Path("uv.lock").read_bytes())]))
    require((root/"state.json").exists() or not list(root.glob("*/batch-*.json")),
            "Missing parent ledger, refusing to reset CU")
    with lease(root,args.recover) as beat:
        session = Session(root,cfg,identity,args.rate,args.prior,args.started,beat)
        try:
            session.state.update(commit=args.commit,config=cfg,gpu=gpu.name)
            start = time.monotonic()
            model,tok = load(session,root,cfg)
            session.state["sessions"][-1]["load_s"]=time.monotonic()-start
            require(sha(encode(session.state["assets"]))==cfg["assets_hash"],"Assets changed")
            todo = {}
            for arm in (["v2","v3"] if args.mode=="both" else [args.mode]):
                folder = root/cfg["runs"][arm]
                folder.mkdir(exist_ok=True)
                meta = dict(identity=identity,run_id=folder.name,config_hash=sha(encode(cfg)),
                            prompt_hash=sha(encode([cfg["system"],cfg["user"],RETRY])),
                            manifest_hash=sha(encode(data[arm])))
                sizes = preflight(tok,cfg,data,arm,model.config.max_position_embeddings)
                snapshot(folder/"manifest.json",dict(**meta,sizes=sizes,packets=data[arm]))
                print(arm,"max input",max(r["tokens"] for r in sizes.values()))
                if all(r["fits"] for r in sizes.values()):
                    todo[arm] = folder,sizes,meta
                else:
                    print("BLOCKED token overflow",arm,flush=True)
            for arm,(folder,sizes,meta) in todo.items():
                queue(folder,session,cfg,data,arm,model,tok,sizes,meta)
            require(len(todo)==(2 if args.mode=="both" else 1),"Blocked arm: inspect manifest and export")
        finally:
            session.finish()
            print("Cumulative CU",session.state["used_cu"])


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for key,kind in (("root",Path),("started",float),("rate",float),("prior",float),("commit",str)):
        parser.add_argument("--"+key,type=kind,required=True)
    parser.add_argument("--mode",choices=("both","v2","v3"),required=True)
    parser.add_argument("--recover",action="store_true")
    run(parser.parse_args())
