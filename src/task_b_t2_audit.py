"""Post-run inspection of original B0-v4. Assess full calls, including lines outside the parser."""
from collections import Counter

from src.task_b_final_review import ROOT, inspect_bundle, assembly, table, sha
from src.task_b_t2 import BASE, jobs, require

NOTES = {
"s0-T0":"Sampling fragments, no introduction or numerical trend.",
"s5-T0":"A similar exposure response is not established by two estimates. B substitutes P297 for P264. C and F lack exact tags. P259:S13 rather than S15 for adjustment.",
"s0-T1-B":"Sample metadata copied outside label. Not an independent statistic.",
"s1-T1-A":"Broad mechanism plausible. P011:S05 is methods and P295:S05 editing. Relevant aggregation results require S06 in each.",
"s1-T1-B":"P262:S03 and P298:S04 are methods, not comparative findings.",
"s2-T1-A":"Interview and survey sample sizes traceable to P002:S04 and P042:S05. No outcome comparison or valid tags.",
"s2-T1-B":"P055:S08 and P168:S05 support separate mortality descriptions. Juxtaposition lacks setting.",
"s2-T1-E":"P208:S05 and S07 use different thresholds. Both proportions traceable. Does not address S10, duplicated slot.",
"s3-T1-A":"Within P214 ON comparison only. P050 missing. No claim of equivalence justified.",
"s3-T1-B":"P149:S13 reports significance. P165:S09 reports improvement without blanket significance. Incorrect respectively mapping.",
"s3-T1-C":"NBM baseline and six-month distinction plausible. P217:S09 does not single out verbal fluency. Combined tags malformed.",
"s3-T1-F":"Subjective versus objective follow-up differences traceable to P219:S07-08. Missing surgery context, copied results.",
"s4-T1-A":"P270:S08 comparison of segmentation methods does not establish the asserted PD-MCI-specific contrast. S09 uses a different comparison.",
"s4-T1-B":"Invented B tags. Different accuracy cannot be attributed causally to preprocessing. P144:S11,S14.",
"s4-T1-C":"Both odds estimates traceable to P226:S10 and P233:S08. Echo and trailing label, unmatched adjustment sets.",
"s4-T1-E":"P073:S06-07 traceable, including null outcomes. Copied and decontextualized.",
"s4-T1-Z":"P143:S07-08 internal accuracy traceable, no external validity established. Multiple sentences and echoed label.",
"s5-T1-A":"P081:S07 matches. P126:S09 is particulate matter. NO2 odds belong to S10. Mixed abstention.",
"s5-T1-B":"P246:S04 and P264:S05 report different geographic scopes and metrics. Listing without integration.",
"s5-T1-D":"Instruction echo, no observed year shares.",
"s5-T1-E":"Sampling metadata only. Echoed LIMIT, no interpretation.",
"s6-T1-B":"Generic limitation. Missing explicit link for validation need, echoed LIMIT.",
}


def audit():
    d,c,st=inspect_bundle(ROOT)
    require(st["commit"]==BASE and st["model"]==st["config"]["model"],"wrong run")
    out=ROOT/sha((ROOT/"plan006-b0-v4-share.zip").read_bytes())[:16]
    out.mkdir(exist_ok=True)
    rows,_,_=assembly(d,c)
    records=[]
    for name,b in sorted(c.items()):
        notes=NOTES.get(name,"Explicit abstention" if "ABSTAIN" in b["raw"] else
                        "Plan echo or tag only. No usable supported prose.")
        records.append(dict(call=name,mechanical_passes=sum(not r["errors"] for r in rows if r["call"]==name),
            raw=b["raw"],agent=notes,disposition="hold",researcher="",note=""))
    table(out/"agent_call_review.csv",records)
    table(out/"repair_scope.csv",[dict(slot=k,issue=v["issue"],kind=v["kind"],evidence=v["anchors"],
         pmids=sorted({d["cards"][p[:4]]["pmid"] for p in v["anchors"]}),researcher="")
         for k,v in jobs(d)])
    costs=[]
    for tier in ("A","T0","T1"):
        group=[b for b in {**c,**d["screens"]}.values() if b["tier"]==tier]
        costs.append(dict(tier=tier,calls=len(group),seconds=sum(b["seconds"] for b in group),
            input_tokens=sum(b["input_tokens"] for b in group),output_tokens=sum(b["generated_tokens"] for b in group),
            eos=sum(b["eos"] for b in group),at_cap=sum(b["at_cap"] for b in group),
            peak_allocated=max(b["allocated"] for b in group),peak_reserved=max(b["reserved"] for b in group)))
    table(out/"tier_cost.csv",costs)
    print(costs,Counter(v["status"] for v in d["votes"].values()))


def t2_review(path):
    """Display proposed addresses separately. No automatic acceptance of planner links."""
    import json
    import zipfile
    from src.task_b_final_review import review,encode,context
    from src.task_b_t2 import LOCK,RUN
    d,_,_=inspect_bundle(ROOT)
    out=ROOT/sha(path.read_bytes())[:16]
    out.mkdir(exist_ok=True)
    with zipfile.ZipFile(path) as z:
        sums=json.loads(z.read("checksums.json"))
        require(len(z.namelist())==len(sums)+1 and not z.testzip(),"inventory")
        payload={}
        for k,digest in sums.items():
            require(sha(z.read(k))==digest,"hash")
            if k!="notebook.json":
                obj=json.loads(z.read(k))
                require(sha(encode(obj["data"]))==obj["sha256"],"snapshot")
                payload[k]=obj["data"]
    state=payload["state.json"]
    identity=sha(encode([state["commit"],LOCK,state["config"],list(jobs(d))]))
    require(state["run"]==RUN and state["parent"]==LOCK and state["identity"]==identity and
            sha(encode(state["assets"]))==state["config"]["assets_hash"],"identity")
    records=[]
    for code,j in jobs(d):
        b=payload["batch-"+code+".json"]
        msg="".join("<|im_start|>"+m["role"]+"\n"+m["content"]+"<|im_end|>\n"
                    for m in j["messages"])+"<|im_start|>assistant\n"
        require(b["identity"]==identity and code==b["call"] and b["anchors"]==j["anchors"] and
                b["chat"]==msg and b["chat_sha"]==sha(msg.encode()),"prompt or source")
        raw=b["raw"]
        s=d["sections"][int(code[1])]
        hints=s["slots"][code[-1]]["hints"]
        records.append(dict(id=code,kind=j["kind"],inclusion="pending",text=raw,
            call=code,revision=state["config"]["model"]["revision"],start=0,end=len(raw),
            raw_sha=sha(raw.encode()),prompt_sha=b["chat_sha"],tier="T2",
            pmids={p:d["cards"][p]["pmid"] for p in hints},
            evidence="Planner candidates only\n"+("\n".join(k+" "+v for k,v in j["anchors"].items()) or context(d,s)),
            context="\n".join(p+" "+x["sid"]+" "+x["text"] for p in hints for x in d["cards"][p]["sentences"]),
            errors=[] if b["eos"] and raw.strip() else ["empty or cut"],
            risks=["Check every clause and revalidate proposed citations"],agent="",researcher=""))
    table(out/"t2_review.csv",records)
    (out/"t2_review.html").write_text(review(records),encoding="utf8")
    print(out,len(records),"pending")


if __name__=="__main__":
    audit()
    path=ROOT/"plan006-b0-v4-t2-share.zip"
    if path.exists():
        t2_review(path)
