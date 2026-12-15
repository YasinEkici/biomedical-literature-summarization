"""Plan 006 S3 only. Executed by the researcher in a separate Colab GPU runtime."""
import argparse
import json
import os
import shutil
import time
import uuid
import zipfile
from contextlib import contextmanager
from pathlib import Path

from src.pilot_resources import Budget, acquire_model
from src.task_b_data import CONFIG, BUNDLE, encode, read, require, sha, unpack
from src.task_b_evidence import REF, csv_bytes, prompt, reference_rows, review_row, validate

SHARE = "plan006-ids-v3-share.zip"


def atomic(path, data):
    tmp = path.with_name(path.name+"."+uuid.uuid4().hex+".part")
    tmp.write_bytes(data)
    require(tmp.read_bytes() == data, "incomplete write")
    tmp.replace(path)
    require(path.read_bytes() == data, "snapshot readback")


def snapshot(path, payload):
    atomic(path, encode(dict(data=payload, sha256=sha(encode(payload)))))


def restore(path):
    obj = read(path)
    require(sha(encode(obj["data"])) == obj["sha256"], "damaged snapshot")
    return obj["data"]


@contextmanager
def lease(root, recover=False):
    path = root/"session.lock"
    owner = uuid.uuid4().hex
    if path.exists():
        require(recover and time.time()-path.stat().st_mtime > 3600,
                "Lock exists. Confirm old runtime is stopped. Recover only after 60 min without heartbeat.")
        path.rename(root/("stale-"+owner+".lock"))
    with path.open("x") as fp:
        fp.write(owner)

    def beat():
        require(path.read_text() == owner, "Lost lock")
        path.touch()
    try:
        beat()
        yield beat
    finally:
        if path.exists() and path.read_text() == owner:
            path.unlink()


def identity(cfg, docs, commit):
    code = [Path("uv.lock"), Path("src/pilot_resources.py"), Path("src/task_b_inference.py"),
            Path("src/task_b_data.py"), Path("src/task_b_evidence.py"), REF]
    return sha(encode([cfg, docs, commit, [sha(f.read_bytes()) for f in code],
                       [prompt(d, cfg, fb, retry) for d in docs for fb in (True, False)
                        for retry in (True, False)]]))


class Session:
    """Reserve a bounded wall-time window before starting setup. Interrupted reservations persist."""
    def __init__(self, root, cfg, key, rate, prior, started, heartbeat):
        self.path = root/"state.json"
        self.beat = heartbeat
        self.rate = rate
        self.started = started
        self.cap = cfg["budget_cu"]
        self.key = key
        if self.path.exists():
            self.state = restore(self.path)
            require(self.state["identity"] == key, "Run identity mismatch. Do not combine artifacts.")
        else:
            require(not list(root.glob("batch-*.json")), "Missing run state")
            self.state = dict(identity=key, sessions=[], completed=[], used_cu=0)
        require(0 < rate < 35 and 0 <= prior < self.cap and started <= time.time(), "CU parameters")
        self.base = max(prior, self.state["used_cu"])
        self.window = min(4*3600, (self.cap-self.base)*3600/rate)
        require(self.window - (time.time()-started) > 900, "Insufficient CU or time")
        self.state["sessions"].append(dict(started=started, rate=rate, base=self.base,
                                          reserved_seconds=self.window))
        self.state["used_cu"] = self.base+self.window*rate/3600
        self.save()

    def remaining(self):
        return self.window-(time.time()-self.started)

    def check(self, reserve=600):
        self.beat()
        require(self.remaining() > reserve, "Time/CU guard")

    def save(self):
        self.beat()
        snapshot(self.path, self.state)

    def finish(self):
        elapsed = max(0, time.time()-self.started)
        self.state["sessions"][-1].update(elapsed=elapsed, estimated_cu=elapsed*self.rate/3600)
        self.state["used_cu"] = self.base+elapsed*self.rate/3600
        self.save()


def decode(tok, outputs, width, cap, eos, pmids):
    require(len(outputs) == len(pmids) == len(set(pmids)), "batch cardinality")
    rows = []
    for p, seq in zip(pmids, outputs):
        tail = seq[width:]
        stop = next((n for n,x in enumerate(tail) if x in eos), None)
        require(0 < len(tail) <= cap, "generation length")
        count = len(tail) if stop is None else stop+1
        rows.append(dict(pmid=p, generated_tokens=count, eos=stop is not None, at_cap=count == cap,
                         raw=tok.decode(tail[:stop], skip_special_tokens=True)))
    return rows


def sentence_grammar(tok, docs, width, eos):
    """Greedy HF prefix constraint. Only syntax and local IDs, no reference access."""
    from functools import lru_cache

    @lru_cache(None)
    def tokens(fragment):
        ids = tok.encode(fragment, add_special_tokens=False)
        require(ids and tok.decode(ids, clean_up_tokenization_spaces=False) == fragment,
                "Non-reversible JSON tokenization")
        return tuple(ids)

    @lru_cache(None)
    def choices(index, group, last):
        # Each transition ends just after an ID, or closes the JSON document.
        prefix = '{"findings":' if not group else ''
        options = [(tokens(prefix + ('[]}' if not group else '"]}]}')), None)]
        for i, sentence in enumerate(docs[index]["sentences"]):
            sid = sentence["sid"].split(":")[-1]
            if group and i > last:
                options.append((tokens('","' + sid), (group, i)))
            if group < 3:
                start = prefix + ('[{' if not group else '"]},{')
                options.append((tokens(start + '"evidence_sentence_ids":["' + sid), (group+1, i)))
        return options

    def allowed(index, sequence):
        tail = tuple(sequence[width:].tolist())
        group, last = 0, -1
        while True:
            options = choices(index, group, last)
            for ids, target in options:
                if tail[:len(ids)] == ids:
                    if target is None:
                        return eos  # Includes rows already padded while other rows finish.
                    group, last = target
                    tail = tail[len(ids):]
                    break
            else:
                valid = {ids[len(tail)] for ids, _ in options if ids[:len(tail)] == tail}
                require(valid, "Unexpected JSON prefix")
                return sorted(valid)
    return allowed


def infer(model, tok, docs, cfg, cap, fallback, retry):
    import torch
    messages = [tok.apply_chat_template([{"role":"user", "content":prompt(d,cfg,fallback,retry)}],
                tokenize=False, add_generation_prompt=True) for d in docs]
    inputs = tok(messages, padding=True, truncation=False, add_special_tokens=False, return_tensors="pt")
    width = inputs.input_ids.shape[1]
    require(tok.padding_side == "left" and width <= cfg["input_limit"] and
            width+cap <= model.config.max_position_embeddings, "input budget, no truncation")
    inputs = inputs.to("cuda")
    eos = model.generation_config.eos_token_id
    eos = [eos] if isinstance(eos, int) else eos
    require(eos and tok.pad_token_id is not None, "EOS or pad missing")
    constraint = sentence_grammar(tok, docs, width, eos) if fallback else None
    torch.cuda.reset_peak_memory_stats()
    torch.cuda.synchronize()
    start = time.monotonic()
    with torch.inference_mode():
        outputs = model.generate(**inputs, max_new_tokens=cap, num_beams=1, do_sample=False,
                                 prefix_allowed_tokens_fn=constraint,
                                 repetition_penalty=1.05, pad_token_id=tok.pad_token_id,
                                 forced_eos_token_id=None, num_return_sequences=1)
    torch.cuda.synchronize()
    seconds = time.monotonic()-start
    require(torch.equal(outputs[:, :width], inputs.input_ids), "generation prefix/order mismatch")
    rows = decode(tok, outputs.tolist(), width, cap, eos, [d["pmid"] for d in docs])
    for row,d,msg,length in zip(rows,docs,messages,inputs.attention_mask.sum(1).tolist()):
        result = validate(row["raw"], d, cfg, fallback)
        if not row["eos"]:
            result.update(valid=False, findings=[], error="missing EOS")
        if fallback:
            selected = {sid for f in result["findings"] for sid in f["evidence_sentence_ids"]}
            for field, keep in (("abstract_tokens", None), ("selected_tokens", selected)):
                text = " ".join(s["text"] for s in d["sentences"] if keep is None or s["sid"] in keep)
                row[field] = len(tok.encode(text, add_special_tokens=False))
        row.update(input_tokens=length, prompt_sha256=sha(msg.encode()), **result)
    return dict(rows=rows, seconds=seconds, cap=cap, fallback=fallback, retry=retry,
                tokens_per_s=sum(x["generated_tokens"] for x in rows)/seconds,
                peak_allocated=torch.cuda.max_memory_allocated(),
                peak_reserved=torch.cuda.max_memory_reserved())


def completed(session, name, docs):
    path = session.path.parent/("batch-"+name+".json")
    if path.exists():
        result = restore(path)
        require(result["identity"] == session.key and result["name"] == name and
                result["pmids"] == [x["pmid"] for x in docs], "batch identity")
        if "rows" in result:
            require(result["pmids"] == [x["pmid"] for x in result["rows"]], "row order")
        return result
    require(name not in session.state["completed"], "Missing completed artifact")
    return None


def execute(session, docs, cfg, generator, ids_only=False):
    """Batch 1 is the scientific denominator. Batch probes never replace its outputs."""
    trials = []
    selected = []

    def batch(name, group, fallback=False, retry=False, optional=False):
        session.check()
        record = completed(session, name, group)
        if record is None:
            cap = cfg["limits"][int(retry)]
            try:
                record = generator(group, cap, fallback, retry)
            except MemoryError:
                if not optional:
                    raise
                record = {"skip":"GPU OOM"}
            record.update(device=session.state.get("device", "unknown"), vram=session.state["vram"],
                          identity=session.key, name=name, pmids=[d["pmid"] for d in group])
            snapshot(session.path.parent/("batch-"+name+".json"), record)
        if name not in session.state["completed"]:
            session.state["completed"].append(name)
            session.save()
        trials.append(record)
        return record

    first = []
    for doc in docs:
        name = ("ids-" if ids_only else "one-")+doc["pmid"]
        row = batch(name,[doc],ids_only)["rows"][0]
        first.append(row)
        mode = "ids" if ids_only else "structured"
        if not row["valid"]:
            row = batch(name+"-retry",[doc],ids_only,True)["rows"][0]
        if not row["valid"] and not ids_only:
            row = batch("ids-"+doc["pmid"],[doc],True)["rows"][0]
            mode = "ids"
        selected.append(dict(row, mode=mode))
    # A larger probe needs measured headroom on the same device.
    def safe(t):
        return ("skip" not in t and t["device"] == session.state.get("device", "unknown")
                and t["peak_reserved"] <= .85 * min(t["vram"], session.state["vram"]))

    if all(map(safe, trials)):
        for size in cfg["batches"][1:]:
            probes = []
            for i in range(0,8,size):
                trial = batch(f"probe-{size}-{i}",docs[i:i+size],fallback=ids_only,optional=True)
                probes.append(trial)
                if not safe(trial):
                    break
            if not all(map(safe, probes)):
                break
    return first, selected, trials


def export(root, docs, first, selected, trials, ids_only):
    prefix = "ids" if ids_only else "structured"
    lookup = {d["pmid"]:d for d in docs}
    rows = []
    for item in selected:
        doc = lookup[item["pmid"]]
        for f in item["findings"]:
            rows.append(review_row(doc, f["evidence_sentence_ids"], f["evidence_id"],
                                   f["finding"], f["numerical_check"], mode=item["mode"],
                                   flags="|".join(f["flags"]), group=f.get("population_or_model"),
                                   direction=f.get("effect_direction"), numbers=json.dumps(f.get("numerical_evidence")),
                                   agent_label="", source_attempt=item["prompt_sha256"]))
    if rows:
        atomic(root/(prefix+"-findings.csv"), csv_bytes(rows))
    atomic(root/(prefix+"-references.csv"), csv_bytes(list(reference_rows(docs))))
    profile = {}
    devices = sorted({t["device"] for t in trials})
    audit = []
    for t in trials:
        for row in t.get("rows", []):
            audit.append(dict(device=t["device"], task=t["name"], pmid=row["pmid"], first_json=row["json_valid"],
                              transport_repair=row.get("transport_repair", ""), mechanical_pass=row["valid"], error=row["error"], eos=row["eos"],
                              cap=t["cap"], at_cap=row["at_cap"], tokens=row["generated_tokens"],
                              comparison_only=t["name"].startswith("probe-")))
        if "skip" in t or t["retry"] or t["fallback"] != ids_only:
            continue
        size = len(t["rows"])
        key = size if len(devices) == 1 else f"{t['device']}-{size}"
        v = profile.setdefault(key, dict(device=t["device"], n=0, seconds=0, tokens=0, valid=0, eos=0, same_as_single=0, peak=0))
        for row in t["rows"]:
            v["n"] += 1
            v["valid"] += row["valid"]
            v["tokens"] += row["generated_tokens"]
            v["eos"] += row["eos"]
            v["same_as_single"] += row["raw"] == next(r["raw"] for r in first if r["pmid"] == row["pmid"])
        v["seconds"] += t["seconds"]
        v["peak"] = max(v["peak"],t["peak_reserved"])
    atomic(root/(prefix+"-attempts.csv"), csv_bytes(audit))
    for v in profile.values():
        v.update(token_s=v["tokens"]/v["seconds"], projected_300_seconds_before_retry=300*v["seconds"]/v["n"])
    report = dict(first_json=sum(x["json_valid"] for x in first), first_valid=sum(x["valid"] for x in first),
                  valid_after_repair_without_fallback=sum(x["valid"] and x["mode"] == prefix for x in selected),
                  failed_pmids=[x["pmid"] for x in selected if not x["valid"]],
                  profile=profile, selected=selected, first_eight_pmids=[r["pmid"] for r in first[:8]],
                  devices=devices, first_eight_seconds=None if len(devices)>1 else sum(t["seconds"] for t in trials if not t["retry"]
                                          and t["fallback"] == ids_only and len(t["rows"]) == 1
                                          and t["pmids"][0] in {r["pmid"] for r in first[:8]}),
                  scientific_status="pending review", s4=False)
    snapshot(root/(prefix+"-report.json"),report)
    return report


def share(root, work):
    work.mkdir(parents=True,exist_ok=True)
    path = work/SHARE
    files = {}
    for folder, patterns in [(root,["batch-*.json","state.json","*-report.json","*.csv"]),
                              (work,["error.json","bootstrap-error.json"])]:
        for pattern in patterns:
            try:
                for item in folder.glob(pattern):
                    files[item.name] = item.read_bytes()
            except OSError:
                files["drive-incomplete.txt"] = b"Drive unavailable, incomplete export"
    with zipfile.ZipFile(path,"w",zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            z.writestr(name,data)
        z.writestr("checksums.json",encode({k:sha(v) for k,v in files.items()}))
    return path


def load(session, root, cfg):
    import torch
    from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
    session.check(900)
    limits = dict(new_asset_bytes=24*1024**3, workspace_bytes=40*1024**3,
                  generation_calls=0, gpu_seconds=0)
    budget = Budget(root.parent/"task_b_cache",limits)
    path = acquire_model(cfg["model"],budget,weights=True,offline=cfg.get("offline",False))
    inventory = read(path/"inventory.json")
    require(any(x["name"].endswith(".safetensors") for x in inventory), "Expected safetensors")
    hashes = read(path/"archive.json")["files"]
    for x in inventory:
        if x["name"].endswith(".safetensors"):
            require(x["expected_sha256"] and x["expected_sha256"] == hashes[x["name"]]["sha256"],
                    "Unverified weight")
    session.check()
    tok = AutoTokenizer.from_pretrained(path, local_files_only=True, padding_side="left")
    if tok.pad_token_id is None:
        tok.pad_token = tok.eos_token
    quant = BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type="nf4",
                               bnb_4bit_compute_dtype=torch.float16,bnb_4bit_use_double_quant=True)
    model = AutoModelForCausalLM.from_pretrained(path,local_files_only=True,device_map={"":0},
            quantization_config=quant, dtype=torch.float16, use_safetensors=True).eval()
    require(model.is_loaded_in_4bit, "NF4 unavailable")
    actual = {k:v["sha256"] for k,v in hashes.items()}
    require(session.state.get("assets", actual) == actual, "Model/tokenizer files changed")
    session.state.update(model=cfg["model"], assets=actual,
                         generation=model.generation_config.to_dict(), torch=str(torch.__version__))
    session.save()
    return model,tok


def gpu_type(name, capacity):
    devices = set(name.split()) & {"T4", "L4"}
    require(len(devices) == 1, "Use a dedicated T4 or L4 runtime")
    device = devices.pop()
    require(capacity >= {"T4": 14, "L4": 20}[device] * 1024**3, "Insufficient GPU memory")
    return device


def run(args):
    import torch
    cfg = read(CONFIG)
    require(args.ids_only and 1.70 <= args.prior < cfg["budget_cu"], "S3 v3 IDs only, include previous CU")
    require(args.root.name == cfg["run_id"] and args.root.parent.name == "plan006", "Run path")
    require(torch.cuda.is_available() and torch.cuda.device_count() == 1, "One CUDA device required")
    gpu = torch.cuda.get_device_properties(0)
    device = gpu_type(gpu.name, gpu.total_memory)
    root = args.root
    root.mkdir(parents=True, exist_ok=True)
    docs = unpack((root.parent/BUNDLE).read_bytes(),cfg)
    key = identity(cfg,docs,args.commit)
    with lease(root,args.recover) as beat:
        session = Session(root,cfg,key,args.rate,args.prior,args.started,beat)
        try:
            session.state["sessions"][-1].update(gpu=gpu.name, vram=gpu.total_memory)
            session.state.update(vram=gpu.total_memory,gpu=gpu.name,device=device,commit=args.commit,
                                 schema=cfg["schema"],bundle=cfg["bundle_sha256"])
            cached = []
            def generator(group,cap,fb,retry):
                if not cached:
                    begin = time.monotonic()
                    cached.extend(load(session,root,cfg))
                    session.state["sessions"][-1]["load_s"] = time.monotonic()-begin
                session.check()
                print("Pilot",len(group),cap,[d["paper_id"] for d in group],flush=True)
                try:
                    torch.cuda.empty_cache()
                    return infer(*cached,group,cfg,cap,fb,retry)
                except torch.cuda.OutOfMemoryError:
                    raise MemoryError("CUDA out of memory") from None
            results = execute(session,docs,cfg,generator,args.ids_only)
            report = export(root,docs,*results,args.ids_only)
            print("S3 only. Review required.",report["profile"], report["failed_pmids"])
        finally:
            session.finish()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for key, kind in (("root",Path),("work",Path),("started",float),("rate",float),("prior",float),("commit",str)):
        parser.add_argument("--"+key,type=kind,required=True)
    parser.add_argument("--recover",action="store_true")
    parser.add_argument("--ids-only",action="store_true")
    args = parser.parse_args()
    try:
        run(args)
    except Exception as exc:
        atomic(args.work/"error.json",encode(dict(error=type(exc).__name__,time=time.time(),
                                               message=str(exc)[:240] if isinstance(exc,ValueError) else "see cell")))
        raise
    finally:
        print("Local export",share(args.root,args.work))
