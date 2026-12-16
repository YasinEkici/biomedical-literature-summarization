"""Private CPU export. Rebuild raw and mechanical views before reading decisions."""
import csv
import json
import zipfile
from itertools import groupby
from pathlib import Path

from src.task_b_atomic import (BUNDLE, CONFIG, RULE, RUN, encode, inputs, messages,
                               plan, problems, queue, read, require, sha)
from src.task_b_assemble import ROOT, DIGEST, inspect_bundle
from src.task_b_final_review import table

DIR = Path("runs/plan006/atomic")
OLD = ROOT/DIGEST[:16]/"whole_sentences"


def prepare():
    d,_,_=inspect_bundle(ROOT)
    require(sha((ROOT/"plan006-b0-v4-t2-share.zip").read_bytes())==DIGEST,"T2 hash")
    DIR.mkdir(exist_ok=True)
    with zipfile.ZipFile(DIR/BUNDLE,"w") as f:
        f.writestr(zipfile.ZipInfo("input.json"),
                   encode({k:d[k] for k in ("cards","stats","sections","votes")}),
                   compress_type=zipfile.ZIP_DEFLATED)
    jobs=plan(inputs(DIR/BUNDLE,read(CONFIG)))
    table(DIR/"schedule.csv",[dict(code=k,**{a:b for a,b in j.items() if a!="user"},
          prompt=sha(encode(messages(j)))) for k,j in jobs.items()])
    (DIR/"v4_hashes.json").write_bytes(encode({p.name:sha(p.read_bytes()) for p in OLD.iterdir() if p.is_file()}))


def render(rows,data):
    chunks=[]
    for group,items in groupby(sorted(rows,key=lambda r:r["group"]),key=lambda r:r["group"]):
        title="## "+data["sections"][int(group[0])]["title"]
        if title not in chunks:
            chunks.append(title)
        chunks.append(" ".join(r["text"]+" "+r["citation"] for r in items))
    return "\n\n".join(chunks)+"\n"


def record(b,j,cfg,commit):
    raw=b["raw"]
    text=raw.strip()
    start=len(raw)-len(raw.lstrip())
    return dict(call=b["call"],experiment="B0-v5",tier=b["tier"],group=j["group"],
                kind=j["kind"],reserve=j["reserve"],commit=commit,model=cfg["model"]["revision"],
                prompt_sha=b["chat_sha"],raw_sha=sha(raw.encode()),start=start,end=start+len(text),
                text=text,technical=problems(b) or ("abstain" if text=="ABSTAIN" else "pass"),
                ids=j["ids"],anchors=j["anchors"])


def verify(r,decision,data):
    require(r["technical"]=="pass" and decision["support"]=="full"
            and decision["correct"] and decision["complete"] and decision["independent"]
            and decision["note"].strip(),"Review incomplete")
    refs=decision["refs"]
    ids=r["ids"]
    require(refs and len(refs)==len(set(refs)),"Evidence required")
    if ids:
        allowed={p+":"+s["sid"].split(":")[-1]:p for p in ids for s in data["cards"][p]["sentences"]}
        linked={allowed[x] for x in refs}
        require(r["kind"]!="RELATION" or len(linked)==2 and decision["genuine"],"Pair")
        pmids=sorted(str(data["cards"][p]["pmid"]) for p in linked)
        citation="[PMID: "+", ".join(pmids)+"]"
    else:
        require(refs==(["STAT"] if r["kind"] in ("CHANGE","TREND","FRAME") else ["LIMIT"]),"Context")
        pmids=[]
        citation="[Corpus "+refs[0]+"]"
    return dict(r,evidence=refs,pmids=pmids,citation=citation,
                removed=sorted(set(ids)-{x.split(":")[0] for x in refs}),note=decision["note"])


def export(path):
    cfg=read(CONFIG)
    d=inputs(DIR/BUNDLE,cfg)
    folder=DIR/sha(path.read_bytes())[:16]
    folder.mkdir(exist_ok=True)
    raw,rows,last=[],[],{}
    with zipfile.ZipFile(path) as z:
        hashes=json.loads(z.read("checksums.json"))
        require(len(z.namelist())==len(hashes)+1 and all(sha(z.read(k))==v for k,v in hashes.items()),"ZIP")
        def snapshot(key):
            obj=json.loads(z.read(key))
            require(key in hashes and sha(encode(obj["data"]))==obj["sha256"],"Snapshot")
            return obj["data"]
        state=snapshot("state.json")
        identity=sha(encode([state["commit"],cfg,RULE,plan(d)]))
        require(state["identity"]==identity and state["run"]==RUN and state["config"]==cfg
                and sha(encode(state["assets"]))==cfg["assets_hash"],"State")
        def receive(code,j,tier,error):
            b=snapshot("batch-"+code+".json")
            chat="".join("<|im_start|>"+m["role"]+"\n"+m["content"]+"<|im_end|>\n"
                         for m in messages(j,error))+"<|im_start|>assistant\n"
            require(b["call"]==code and b["tier"]==tier and b["identity"]==identity and
                    b["chat"]==chat and b["chat_sha"]==sha(chat.encode()),"Prompt")
            raw.append(b)
            rows.append(record(b,j,cfg,state["commit"]))
            last[code.rsplit("-",1)[0]]=rows[-1]
            return b
        queue(d,receive)
        require(sorted(state["completed"])==sorted(r["call"] for r in rows),"Coverage")
    (folder/"A_raw.json").write_bytes(encode(raw))
    table(folder/"audit.csv",rows)
    mechanical=[]
    for r in last.values():
        if r["technical"]=="pass" and not r["reserve"]:
            mechanical.append(dict(r,citation="[candidate "+",".join(r["anchors"] or ["corpus"])+"]"))
    (folder/"B_mechanical.md").write_text(render(mechanical,d),encoding="utf8")
    decisions=folder/"decisions.json"
    if not decisions.exists():
        return folder
    old=read(DIR/"v4_hashes.json")
    require(all(sha((OLD/k).read_bytes())==v for k,v in old.items()),"v4 drift")
    with zipfile.ZipFile(ROOT/"plan006-b0-v4-t2-share.zip") as z:
        require(sha((ROOT/"plan006-b0-v4-t2-share.zip").read_bytes())==DIGEST,"T2")
        with (OLD/"sentence_audit.csv").open(encoding="utf-8-sig") as f:
            for x in csv.DictReader(f):
                k=x["id"]
                b=json.loads(z.read("batch-"+k+".json"))["data"]
                j=dict(group=k[1:].replace("-",""),kind="RELATION" if d["sections"][int(k[1])]["slots"][k[-1]]["kind"]=="COMPARE" else ("FRAME" if k=="s0-B" else "TREND" if k=="s5-D" else "OTHER"),
                       reserve=False,ids=list(d["sections"][int(k[1])]["slots"][k[-1]]["hints"]),
                       anchors=list(b["anchors"]))
                r=record(b,j,cfg,x["commit"])
                require(r["text"]==x["text"] and r["raw_sha"]==x["raw_sha"],"T2 span")
                rows.append(dict(r,experiment="B0-v4",technical="pass" if b["eos"] else "truncated"))
    audit=read(decisions)
    require(set(audit)=={r["call"] for r in rows},"Every call requires a disposition")
    selected=[]
    for r in rows:
        a=audit[r["call"]]
        require(a["note"].strip() and isinstance(a["include"],bool),"Reason")
        if a["include"]:
            selected.append(verify(r,a,d))
    require(len({r["text"].casefold() for r in selected})==len(selected),"Duplicate")
    require(len({r["call"].rsplit("-",1)[0] for r in selected if r["experiment"]=="B0-v5"})
            ==sum(r["experiment"]=="B0-v5" for r in selected),"Multiple attempts")
    for name,subset in [("C_verified",[r for r in selected if r["experiment"]=="B0-v5"]),
                        ("D_integrated",selected)]:
        (folder/(name+".md")).write_text(render(subset,d),encoding="utf8")
        if subset:
            table(folder/(name+"_provenance.csv"),subset)
    return folder


if __name__=="__main__":
    import sys
    if len(sys.argv)==1:
        prepare()
    else:
        print(export(Path(sys.argv[1])))
