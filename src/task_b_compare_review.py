"""Offline analysis after researcher export. Keep the blind key private."""
import csv
import json
import random
import re
import zipfile
from html import escape
from src.task_b_compare import CONFIG, BUNDLE, messages, packets
from src.task_b_lock import ROOT, write
from src.task_b_delivery import load, refs, STRICT, TAG, sha, encode, read, require
from src.task_b_review import check

TYPES = ["Supported agreement","Supported divergence","Supported methodological distinction",
         "Unsupported comparison","False comparison","Single study","Background or other"]


def sentences(raw):
    # Keep trailing evidence tags with the preceding sentence.
    units = []
    for line in raw.strip().splitlines():
        for s in re.split(r"(?<=[.!?])\s+(?=[A-ZΑ-Ωα-ω])",line.strip()):
            while s:
                m = re.search(r"[.!?](?:\s*\[P\d+:S\d+\])+\s+(?=[A-ZΑ-Ωα-ω])",s)
                if not m:
                    units.append(s)
                    break
                units.append(s[:m.end()].strip())
                s = s[m.end():]
    return units


def analyse(raw, group):
    addresses = refs({c["local"]:c for c in group})
    valid = [t for t in STRICT.findall(raw) if t in addresses]
    loose = [t for t in TAG.findall(raw) if t in addresses]
    return dict(strict=valid,loose=loose,syntax_loss=len(loose)-len(valid),
                invalid=[t for t in TAG.findall(raw) if t not in addresses],
                sources=len({t[:4] for t in valid}),abstain=raw.strip()=="ABSTAIN")


def human_sample(rows):
    # One row per atomic proposition after splitting and duplicate checks.
    unique = {r["id"]:r for r in rows}
    require(len(unique)==len(rows),"Duplicate proposition")
    pool = sorted(unique)
    selected = random.Random(6006).sample(pool,min(20,len(pool)))
    return [unique[k] for k in dict.fromkeys(selected+[
        k for k in pool if unique[k]["agent"].lower()=="contradicted"])]


def blind(rows):
    random.Random(6006).shuffle(rows)
    write("sentence_types_blinded.csv",rows)
    page = ['''<!doctype html><meta charset="utf-8"><title>Evidence review</title>
<style>body{font:17px/1.5 system-ui;margin:auto;max-width:900px}article{border-bottom:1px solid;padding:1em}
button{position:sticky;top:0;padding:12px}textarea{width:100%}</style>
<button onclick="save()">Export JSON before closing</button>''']
    for r in rows:
        page.append('<article id="'+r["id"]+'"><small>'+r["id"]+'</small><p>'+escape(r["text"])+
                    '</p><pre style="white-space:pre-wrap">'+escape(r["evidence"])+
                    '</pre><details><summary>Source context</summary>'+escape(r["context"])+
                    '</details><select><option></option>'+''.join('<option>'+s+'</option>' for s in TYPES)+
                    '</select><textarea placeholder="Atomic propositions, support and corrections"></textarea></article>')
    page.append("""<script>function save(){
let a=document.createElement('a');a.download='compare-human.json';
a.href=URL.createObjectURL(new Blob([JSON.stringify(Array.from(document.querySelectorAll('article'),
e=>({id:e.id,label:e.querySelector('select').value,note:e.querySelector('textarea').value})))]));a.click()}
</script>""")
    (ROOT/"compare_review.html").write_bytes("".join(page).encode())


def export():
    cfg = read(CONFIG)
    require(sha((ROOT/BUNDLE).read_bytes())==cfg["bundle_sha256"],"input")
    with zipfile.ZipFile(ROOT/BUNDLE) as z:
        data=json.loads(z.read("input.json"))
    idx,old,_,_=load()
    with zipfile.ZipFile(ROOT/"plan006-compare-share.zip") as z:
        checks=json.loads(z.read("checksums.json"))
        results={}
        for k,h in checks.items():
            require(sha(z.read(k))==h,"export hash")
            if k!="notebook.json":
                obj=json.loads(z.read(k))
                require(obj["sha256"]==sha(encode(obj["data"])),"snapshot")
                results[k]=obj["data"]
    state=results["state.json"]
    require(state["config"]==cfg and sha(encode(state["assets"]))==cfg["assets_hash"],"wrong experiment")
    cost=[]
    by={}
    masked=[]
    mkey=[]
    require(any("/batch-" in k for k in results),"No new generations")
    for arm in ("v1","v2","v3"):
        audit=[]
        for packet,group in packets(data,"v2" if arm=="v1" else arm):
            for attempt in (0,1):
                key=packet+"-"+str(attempt)
                if arm=="v1":
                    b=next((x for x in old if x["name"]==key),None)
                else:
                    b=results.get(cfg["runs"][arm]+"/batch-"+key+".json")
                    if b:
                        require(b["identity"]==state["identity"] and b["run_id"]==cfg["runs"][arm]
                                and b["manifest_hash"]==cfg["manifests"][arm]
                                and b["ids"]==[c["local"] for c in group],"binding")
                if not b:
                    if not attempt:
                        by[arm,packet]="missing"
                    continue
                raw=b.get("raw","")
                info=analyse(raw,group)
                if not attempt:
                    by[arm,packet]=b["status"]+" "+str(info["sources"])
                words=len(TAG.sub("",raw).split())
                cost.append(dict(arm=arm,key=key,status=b["status"],seconds=b["seconds"],
                    input=b.get("input_tokens"),output=b.get("generated_tokens"),
                    allocated=b.get("allocated"),reserved=b.get("reserved"),
                    tps=b.get("generated_tokens",0)/b["seconds"] if b["seconds"] else None,
                    words=words,per100=100*info["sources"]/words if words else None,
                    errors=b["errors"],**info))
                if not raw or info["abstain"]:
                    continue
                for n,text in enumerate(sentences(raw)):
                    code=sha(encode([6006,arm,key,n,text]))[:20]
                    links=analyse(text,group)
                    tags=links["loose"]
                    flags=sorted({f for row in check(text,group,True)[0] for f in row["flags"]})
                    risk=bool(re.search(r"\d|higher|lower|increase|decrease|significan|improv|declin|reduc|negative|positive|risk|more|less",TAG.sub("",text),re.I))
                    compare=links["sources"]>1 or bool(re.search(
                        r"both|while|unlike|contrast|whereas|similarly|differ|studies|compared",text,re.I))
                    cohort=arm=="v3" or packet in data["sample"]
                    mkey.append(dict(id=code,arm=arm,key=key,sentence=n,cohort=cohort,risk=risk,
                                     comparison_screen=compare,flags=flags))
                    masked.append(dict(id=code,text=text,evidence="\n".join(t+" "+refs(idx)[t] for t in tags),
                        context="\n".join(c["pmid"]+" "+" ".join(s["text"] for s in c["sentences"])
                            for c in group if c["local"] in text),researcher="",notes=""))
                    audit.append(dict(id=code,packet=packet,attempt=attempt,cohort=cohort,risk=risk,
                        comparison_screen=compare,text=text,atomic_claim="",agent="",paper_support="",
                        cited_support="",citation_correct="",population="",direction="",significance="",
                        numerical="",null_preserved="",researcher="",**links))
        if audit:
            write("claim_audit_"+arm+".csv",audit)
    require(cost and masked,"No review data")
    write("cost.csv",cost)
    if state.get("sessions"):
        keys=sorted(set().union(*(s.keys() for s in state["sessions"])))
        write("session_cost.csv",[{k:s.get(k) for k in keys} for s in state["sessions"]])
    write("private_key.csv",mkey)
    blind(masked)
    (ROOT/"review.sha256").write_text(sha((ROOT/"sentence_types_blinded.csv").read_bytes()),
                                      encoding="ascii")
    write("b0v2_paired.csv",[dict(pair=p["key"],v1=by["v1",p["key"]],v2=by["v2",p["key"]],
                                v1_p1="",v2_p1="",v1_p2="",v2_p2="") for p in data["v2"]])
    with (ROOT/"shared.csv").open(encoding="utf-8-sig") as f:
        pairs=list(csv.DictReader(f))
    write("b0v3_arms.csv",[dict(pair=p["pair"],C=by["v3","C%02d"%int(p["pair"])],
          R=by["v3","R%02d"%int(p["pair"])],C_comparison="",R_false="") for p in pairs])
    write("b0v3_shared_pairs.csv",[dict(**p,large_used="",small_used="") for p in pairs if p["shared"]])


if __name__=="__main__":
    export()
