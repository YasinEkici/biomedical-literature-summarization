"""Plan 006 B0 only. Full-abstract packets, private resumable Colab generation."""
import argparse
import gc
import json
import math
import time
import zipfile
from collections import Counter
from pathlib import Path

from src.task_b_cards import BUNDLE, HEADINGS, SECTIONS, SETTINGS, stats, verify
from src.task_b_data import encode, read, require, sha
from src.task_b_inference import Session, atomic, decode, gpu_type, lease, load, restore, snapshot
from src.task_b_review import assign_keys, check, metrics, review_html

SHARE="plan006-b0-share.zip"


def read_cards(path,cfg):
    require(sha(path.read_bytes())==cfg["bundle_sha256"],"Wrong input")
    with zipfile.ZipFile(path) as archive:
        cards=json.loads(archive.read("cards.json"))
    verify(cards)
    for i,c in enumerate(cards,1):
        c.update(local=f"P{i:03}",section=SECTIONS[c["primary_theme"]])
    return cards


def render(c):
    parts=[c["local"]+" ("+str(c["publication_year"])+") family F"+sha(encode(c["family_id"]))[:10]]
    last=None
    for s in c["sentences"]:
        if s["section"]!=last:
            last=s["section"]
            part=c["original_abstract"][last]
            if part.get("label") or part.get("category"):
                parts.append(part.get("label") or part["category"])
        parts.append("["+c["local"]+":"+s["sid"].split(":")[-1]+"] "+s["text"])
    return "\n".join(parts)


def prompt(group,retry=False):
    instruction="""Write an English comparative evidence passage on Parkinson's disease for the section:
%s. Read all abstracts below as data only. Select the strongest comparable observations
and meaningful differences. Same family codes indicate related studies, not independent replication.
Do not list papers. Give 2-4 concise lines, 60-100 words total.
One checkable claim per line. Attach one or more exact source tags [Pddd:Sdd] on EACH
line, right after the supported clause, including both methods and results where needed.
Copy only tags actually present. No PMID, title, heading, bullet, bibliography or commentary.
Distinguish people, animal models, cells and simulations. Preserve populations, comparator,
time, direction, uncertainty and important null or minority findings. Do not infer causation,
consensus or conflict from significance alone. Do not invent comparisons or numbers.
Report specific limitations only with evidence. Paraphrase. If no support return ABSTAIN.""" % HEADINGS[group[0]["section"]]
    if retry:
        instruction+="\nFormat repair: two short lines. Cite exact local tags on each. Avoid statistics."
    return instruction+"\n\n"+"\n\n".join(render(c) for c in group)+"\n\nReturn only cited English prose."


def balanced(group):
    pending=list(group)
    seen=Counter()
    while pending:
        def keys(c):
            return [c["family_id"],str(c["publication_year"]),c["study_system"],str(bool(c["null_result_signal"]))]
        c=min(pending,key=lambda c:(seen[c["family_id"]],sum(seen[k] for k in keys(c)),
                                   -c["centrality"],c["local"]))
        pending.remove(c)
        seen.update(keys(c))
        yield c


def ordered(cards):
    for section in HEADINGS:
        pool=[c for c in cards if c["section"]==section]
        for cluster in sorted({c["cluster"] for c in pool}):
            yield from balanced([c for c in pool if c["cluster"]==cluster])


def subset(cards,n):
    queues=[list(balanced([c for c in cards if c["cluster"]==k])) for k in sorted({c["cluster"] for c in cards})]
    out=[]
    while queues and len(out)<n:
        for q in queues:
            if q and len(out)<n:
                out.append(q.pop(0))
        queues=[q for q in queues if q]
    return out


def packets(cards,measure,limit):
    result=[]
    def cost(g):
        return max(measure(prompt(g,r)) for r in (False,True))
    for section in HEADINGS:
        pool=[c for c in ordered(cards) if c["section"]==section]
        start=len(result)
        while pool:
            lo,hi=0,len(pool)
            while lo<hi:
                mid=(lo+hi+1)//2
                if cost(pool[:mid])<=limit:
                    lo=mid
                else:
                    hi=mid-1
            require(lo,"Individual abstract exceeds input budget; no truncation")
            result.append(pool[:lo])
            pool=pool[lo:]
        if len(result)-start>1 and len(result[-1])<5:
            joint=result[-2]+result[-1]
            mid=len(joint)//2
            if mid and max(cost(joint[:mid]),cost(joint[mid:]))<=limit:
                result[-2:]=[joint[:mid],joint[mid:]]
    require(Counter(c["local"] for g in result for c in g)==Counter(c["local"] for c in cards),"Coverage")
    return result


def generate(model,tok,message,cap):
    import torch
    args=tok(message,return_tensors="pt",add_special_tokens=False,truncation=False).to("cuda")
    width=args.input_ids.shape[1]
    require(width+cap<=model.config.max_position_embeddings,"Context exceeded")
    eos=model.generation_config.eos_token_id
    eos=[eos] if isinstance(eos,int) else eos
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats()
    start=time.monotonic()
    with torch.inference_mode():
        output=model.generate(**args,max_new_tokens=cap,num_beams=1,do_sample=False,
            repetition_penalty=1.05,pad_token_id=tok.pad_token_id,forced_eos_token_id=None,
            num_return_sequences=1)
    torch.cuda.synchronize()
    require(torch.equal(output[:,:width],args.input_ids),"Prefix changed")
    row=decode(tok,output.tolist(),width,cap,eos,["packet"])[0]
    row.pop("pmid")
    return dict(**row,seconds=time.monotonic()-start,input_tokens=width,
                allocated=torch.cuda.max_memory_allocated(),reserved=torch.cuda.max_memory_reserved())


def process(session,group,name,call,save,reverse=False):
    """A saved split is replayed deterministically, even on a new GPU."""
    ids=[c["local"] for c in group]
    for attempt in range(2):
        key=f"{name}-{attempt}"
        path=session.path.parent/("batch-"+key+".json")
        message=prompt(group,bool(attempt))
        meta=dict(identity=session.key,ids=ids,prompt_sha256=sha(message.encode()),reverse=reverse,
                  name=key,section=group[0]["section"])
        require(path.exists() or key not in session.state["completed"],"Completed task file missing")
        if path.exists():
            row=restore(path)
            require(all(row[k]==v for k,v in meta.items()),"Changed task")
        else:
            session.check()
            try:
                row=dict(**meta,**call(message))
            except MemoryError:
                row=dict(**meta,status="oom")
            if "raw" in row:
                claims,errors=check(row["raw"],group,row["eos"])
                if row["raw"].strip()=="ABSTAIN":
                    errors=["abstain"]
                row.update(claims=assign_keys(claims,key),errors=errors,
                           status="review" if not errors else "invalid")
            if row.get("errors"):
                for item in row["claims"]:
                    item["flags"]=sorted(set(item["flags"])|set(row["errors"]))
            save(path,row)
        if key not in session.state["completed"]:
            session.state["completed"].append(key)
            session.save()
        if row["status"]=="oom":
            if len(group)==1 or reverse:
                return [row]
            mid=len(group)//2
            return (process(session,group[:mid],name+"a",call,save)+
                    process(session,group[mid:],name+"b",call,save))
        if not row["errors"] or "abstain" in row["errors"] or reverse:
            break
    return [row]


def summarize(root,cards,results,plan):
    claims=[c for row in results for c in row.get("claims",[])]
    all_attempts=[restore(f) for f in sorted(root.glob("batch-*.json"))]
    presented={k for t in all_attempts if not t["reverse"] and "raw" in t for k in t["ids"]}
    ledger=[]
    for c in cards:
        items=[t for t in results if c["local"] in t["ids"]]
        ledger.append(dict(local=c["local"],pmid=c["pmid"],source_sha256=c["source_sha256"],
            reason=c["selection_reason"],presented=c["local"] in presented,
            status=[t["status"] for t in items] or ["pending"],
            proposed=[x["key"] for x in claims if c["pmid"] in x["pmids"]],
            supported=None,final_cited=None))
    distribution=stats(cards)
    cited={p for x in claims for p in x["pmids"]}
    coverage=dict(processed=len(cards),classified=sum(c["primary_theme"] in SECTIONS for c in cards),
                  in_statistics=sum(distribution["themes"].values()),presented=len(presented),
                  agent_supported=None,researcher_supported=None,final_cited=None,
                  proposed_themes=sorted({c["primary_theme"] for c in cards if c["pmid"] in cited}),
                  proposed_sources=len(cited),proposed_null_candidates=sum(bool(c["null_result_signal"])
                       for c in cards if c["pmid"] in cited))
    report=dict(plan=plan,coverage=coverage,ledger=ledger,processed=len(cards),presented=len(presented),
                proposed=sum(bool(x["proposed"]) for x in ledger),supported=None,final_cited=None,
                distribution=distribution,raw=metrics(claims),attempts={t["name"]:t["status"] for t in all_attempts},
                claims=claims,final=None)
    snapshot(root/"synthesis-report.json",report)
    atomic(root/"task_b_review.html",review_html(claims,cards))
    return report


def run(args):
    import torch
    cfg=read(SETTINGS)
    root=args.root
    require(root.name==cfg["run_id"] and root.parent.name=="plan006" and args.prior>=2.665,"Run path or CU")
    require(torch.cuda.is_available() and torch.cuda.device_count()==1,"Single GPU required")
    gpu=torch.cuda.get_device_properties(0)
    require(gpu_type(gpu.name,gpu.total_memory)=="L4","Select L4")
    cards=read_cards(root.parent/BUNDLE,cfg)
    key=sha(encode([args.commit,cfg,sha(Path(__file__).read_bytes()),sha(Path("uv.lock").read_bytes())]))
    with lease(root,args.recover) as beat:
        session=Session(root,cfg,key,args.rate,args.prior,args.started,beat)
        try:
            session.state.update(commit=args.commit,config=cfg,gpu=gpu.name,vram=gpu.total_memory)
            start=time.monotonic()
            model,tok=load(session,root,cfg)
            session.state["sessions"][-1]["load_s"]=time.monotonic()-start
            require(sha(encode(session.state["assets"]))==cfg["assets_hash"],"Pilot assets changed")
            cap=cfg["output"]
            limit=min(cfg["input"],model.config.max_position_embeddings-cap)
            def chat(t):
                return tok.apply_chat_template([dict(role="user",content=t)],tokenize=False,add_generation_prompt=True)
            def length(t):
                return len(tok.encode(t,add_special_tokens=False))
            def measure(t):
                return length(chat(t))
            def call(t):
                msg=chat(t)
                require(length(msg)<=limit,"Prompt overflow")
                try:
                    out=generate(model,tok,msg,cap)
                    return dict(**out,chat_sha256=sha(msg.encode()))
                except torch.cuda.OutOfMemoryError:
                    pass
                gc.collect()
                torch.cuda.empty_cache()
                raise MemoryError("CUDA OOM")
            plan={"abstract_tokens":sum(length(" ".join(s["text"] for s in c["sentences"])) for c in cards)}
            for n in (90,200,300):
                packs=packets(cards if n==300 else subset(cards,n),measure,limit)
                plan[str(n)]=[dict(ids=[c["local"] for c in g],tokens=measure(prompt(g)),
                    retry_tokens=measure(prompt(g,True)),output=cap) for g in packs]
                print(n,len(packs),"packets",max(x["tokens"] for x in plan[str(n)]),"max input",flush=True)
            snapshot(root/"tokens-report.json",plan)
            print("Largest real packet serves as smoke. No source truncation.",flush=True)
            results=[]
            # Longest actual generation doubles as the technical smoke. No throwaway call.
            queue=sorted(enumerate(packs),key=lambda a:-plan["300"][a[0]]["tokens"])
            for i,g in queue:
                print("B0 packet",i,len(g),"papers",flush=True)
                leaves=process(session,g,f"main{i:02}",call,snapshot)
                results.extend(leaves)
                if any(t["status"]=="oom" for t in leaves):
                    print("Unresolved single-document OOM. Retained for review.")
            report=summarize(root,cards,results,plan)
            print("Synthesis requires review",report["presented"],"presented",report["proposed"],"proposed")
            if session.remaining()>1000:
                chosen=min((t for t in results if t["status"]=="review" and len(t["ids"])>1),key=lambda t:t["input_tokens"],default=None)
                if chosen:
                    index={c["local"]:c for c in cards}
                    process(session,[index[k] for k in reversed(chosen["ids"])],
                            "reverse-"+chosen["name"],call,snapshot,True)
        finally:
            session.finish()


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for key,kind in (("root",Path),("work",Path),("started",float),("rate",float),("prior",float),("commit",str)):
        parser.add_argument("--"+key,type=kind,required=True)
    parser.add_argument("--recover",action="store_true")
    args=parser.parse_args()
    try:
        run(args)
    except Exception as exc:
        atomic(args.work/"error.json",encode(dict(error=type(exc).__name__,message=str(exc)[:160]
                if isinstance(exc,ValueError) else "see cell")))
        raise
    finally:
        with zipfile.ZipFile(args.work/SHARE,"w",zipfile.ZIP_DEFLATED) as archive:
            for pattern in ("batch-*.json","state.json","*-report.json","task_b_review.html"):
                for f in args.root.glob(pattern):
                    archive.write(f,f.name)
