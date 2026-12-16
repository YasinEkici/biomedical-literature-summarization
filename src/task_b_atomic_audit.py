"""Agent adjudication keyed to frozen calls. No model prose in Git."""
import csv
import json
import zipfile
from collections import Counter

from src.task_b_atomic_review import (DIR, OLD, BUNDLE, CONFIG, inputs, read, require,
                                      table, sha, encode, export)

LABELS = """PSS 262:3,5,7 Nrf2 target gene activation is narrower than direct activation; oxidative injury and neuron loss supported
PSPS 298:7,8,12,13 Senescence marker and mitoROS experiments conflated with mouse observations
- - Abstain
SP 082:6,7,9 Activation supported; presence does not establish cell counts by region
P 100:5,8 Glial specificity and site of measurement not established by injection site
SPU 082:9+100:8 Glial specificity incomplete and different administration routes undocumented
SSSPP 082:8,9+100:8,9 Partial restoration overstated and ambiguous attribution of reporting
SSS 055:7,8 Ten year percentages and age and sex pattern
SP 168:5,7 Age rate supported; male adjusted hazard is not a crude mortality rate
PSS 055:7,8,10+168:2,5,7 Age and sex patterns supported but second cohort lacks non-PD contrast
USS 055:7,8+168:2,5,7 Missing second control group
S 050:9,11 Daily good ON contrast including interval and p
SSS 214:1,8 Both within-arm gains and between-arm similarity supported but p placement ambiguous
PS 050:9,11+214:8 Good ON versus ON distinction lost
SP 050:11+214:7 Comparable reductions do not establish equality
S 149:9,10,11,13,15 Mobility scale result in rehabilitation context
SU 165:7,9,10 Greater improvement was attention and motivation
SS 149:10,11,13,15+165:5,7,9,12 Supported motor convergence without superiority; dependent opening
SS 149:10,11,13,15+165:5,7,9,12 Repeated dependent opening
SS 158:4,6,8,9 Right FA and early alterations
SS 270:3,4,9,10 Relative sensitivity within study
SSS 158:6,8+270:9,10 Thalamic measures correctly distinguished but depends on first and second
PS 158:6+270:3,9,10 Early stage not established for second study
S 226:6,10,11 Adjusted per-unit estimate
S 233:2,4,8 Logistic estimate
- - Abstain
SP 081:7,10,11 Joint high risk does not establish subgroup-specific quartile effect
S 126:3,10 Top versus bottom quintile
SP 081:7,10+126:10 Shared association but genetic modification not established
U 081:10+126:10 No interaction evidence for assertion
- - Abstain
- - Abstain
- - Abstain
S 044:3,10,12 PPMI progression milestone test
SS 276:4,5,10,12 Motor and quality of life endpoints
- - Abstain
SSS 257:6,7,11,15 Lagged results match but outcome absent and unlagged sensitivity matters
SS 254:12 Source wording with unresolved demonstrative
- - Abstain
SP 300:1,2,3 Tool necessity stronger than stated motivation
S 259:12,13,14,15 Prospective verification need only; adjusted association uncertain
SS 166:2,3,9,11 Selection and predictor limitation
SUS 208:6,7,11 Under-detection does not imply subgroup enrichment
- - Abstain
SSSC 219:7,8 Subjective and objective six-month trajectories confused
SSS 073:4,6 Three urinary EV endpoints
PPPP 297:6,18 Age standardization omitted for four rates
S STAT Peak correct but sample scope weak and redundant
SS STAT Annual shares using incomplete 2026 window
- - Abstain
- - Abstain
SS 246:1,4,5 Derived relative rise rounds to 53.1 percent
SU 264:5,8,9 Survival explanation unsupported for PD
CPS 011:8,9,11 Wrong treated genotype
PSPS 295:4,5,6 Single donor generalized and aggregation site unclear
PS 002:5,6,7 Challenges not explicit increase
SS 042:14,15 Mean score and employment association
SS 181:4,6,7,8 Baseline dementia versus six month decline
SP 217:6,9,12 Statistical significance not explicit
SP 092:7,8,9 Test accuracy not explicitly spontaneous-only
S 284:11 Unresolved pronoun"""
KEEP = {7,11,15,19,20,23,24,27,33,34,40,41,45,48,51,56,57}
OLD_KEEP = {
    "s0-A":"LIMIT", "s0-B":"STAT", "s1-E":"136:3,4", "s2-F":"254:9,11,12",
    "s2-Z":"021:4,11,13,14", "s3-F":"219:3,7,8,9,10", "s4-D":"142:7",
    "s4-F":"300:13,14,15", "s6-A":"166:9,11,12",
}


def ids(code):
    if code in ("STAT","LIMIT"):
        return [code]
    if code=="-":
        return []
    refs=[]
    for part in code.split("+"):
        paper,s=part.split(":")
        refs.extend(f"P{paper}:S{int(i):02}" for i in s.split(","))
    return refs


def main():
    path=DIR/"plan006-b0-v5-share.zip"
    require(sha(path.read_bytes())=="b62776b903750f46bd49df07e90467586ab1becb7415f58b24ade1cd6a00e2ad","ZIP")
    out=export(path)
    require(sha((out/"A_raw.json").read_bytes())=="c9c98f6eaf3a4ff3d17e4154109601d0e561b0e472f5350f0b4d623a2f5aeb5c","order")
    data=inputs(DIR/BUNDLE,read(CONFIG))
    def rows(name):
        with name.open(encoding="utf-8-sig") as stream:
            return list(csv.DictReader(stream))
    audit=rows(out/"audit.csv")
    decisions={}
    totals={}
    review=[]
    for i,(r,label) in enumerate(zip(audit,LABELS.splitlines(),strict=True)):
        marks,key,note=label.split(" ",2)
        arm=("reserve" if r["reserve"]=="True" else "main")+"_"+r["tier"]
        c=totals.setdefault(arm,Counter())
        c.update(marks)
        c["calls"]+=1
        c[r["technical"]]+=1
        c["all_supported"]+=int(set(marks)=={"S"})
        c["included"]+=int(i in KEEP)
        review.append(dict(call=r["call"],arm=arm,technical=r["technical"],marks=marks,
                           evidence=ids(key),include=i in KEEP,note=note,researcher=""))
        decisions[r["call"]]=dict(include=i in KEEP,refs=ids(key),note=note,support="full"
            if set(marks)=={"S"} else "see audit",correct=i in KEEP,complete=i in KEEP,
            independent=i in KEEP)
    for r in rows(OLD/"sentence_audit.csv"):
        k=r["id"]
        note={"s2-Z":"Group test and individual response separately confirmed; no equivalence inferred",
              "s4-F":"Remove P284; ABNORMAL validation applies to P300 only",
              "s1-B":"First/second context and mixed experimental systems",
              "s2-D":"Duplicate v5", "s3-E":"Duplicate v5", "s4-E":"Overlap with v5 urinary endpoint"}.get(k,r["agent"])
        decisions[k]=dict(include=k in OLD_KEEP,refs=ids(OLD_KEEP.get(k,"-")),note=note or "Prior rejection",
                          support="full" if k in OLD_KEEP else "prior audit",correct=k in OLD_KEEP,
                          complete=k in OLD_KEEP,independent=k in OLD_KEEP)
    target=out/"decisions.json"
    require(not target.exists() or target.read_bytes()==encode(decisions),"Preserve existing review")
    target.write_bytes(encode(decisions))
    export(path)
    table(out/"agent_audit.csv",review)
    for name in ("C_verified","D_integrated"):
        kept=rows(out/(name+"_provenance.csv"))
        refs={s for r in kept for s in decisions[r["call"]]["refs"] if ":" in s}
        papers={s.split(":")[0] for s in refs}
        totals[name]=dict(sentences=len(kept),words=sum(len(r["text"].split()) for r in kept),
                          pmids=len(papers),themes=sorted({data["cards"][p]["primary_theme"] for p in papers}))
    # Verify the actual rendered text against both raw generation archives.
    original={x["call"]:x for x in read(out/"A_raw.json")}
    with zipfile.ZipFile(OLD.parents[1]/"plan006-b0-v4-t2-share.zip") as z:
        for k in OLD_KEEP:
            original[k]=json.loads(z.read("batch-"+k+".json"))["data"]
    kept.sort(key=lambda r:r["group"])
    draft=(out/"D_integrated.md").read_text(encoding="utf8")
    for r in kept:
        b=original[r["call"]]
        require(b["raw"].strip()==r["text"]==b["raw"][int(r["start"]):int(r["end"])]
                and sha(b["raw"].encode())==r["raw_sha"] and b["chat_sha"]==r["prompt_sha"]
                and draft.count(r["text"]+" "+r["citation"])==1,"Origin")
    import html
    body=[]
    for r in kept:
        evidence=[]
        for ref in decisions[r["call"]]["refs"]:
            if ":" not in ref:
                evidence.append("Corpus methods / statistics.json (2026 through November 8)")
                continue
            p,s=ref.split(":")
            card=data["cards"][p]
            sentence=next(t["text"] for t in card["sentences"] if t["sid"].endswith(":"+s))
            evidence.append(f"{ref} PMID {card['pmid']} {sentence}")
        body.append("<h3>"+r["call"]+"</h3><p>"+html.escape(r["text"])+"</p>"+
                    "<details open><summary>Evidence</summary>"+''.join("<p>"+html.escape(t)+"</p>" for t in evidence)+
                    "</details><details><summary>Agent</summary>"+html.escape(r["note"])+"</details>"+
                    '<textarea id="'+r["call"]+'" placeholder="Researcher decision and note"></textarea>')
    (out/"review.html").write_text("""<meta charset=utf-8><style>body{max-width:850px;margin:auto;font:18px Georgia}details{font:15px Arial;background:#eef6ff}textarea{width:100%}</style>
<button onclick="let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(Object.fromEntries([...document.querySelectorAll('textarea')].map(e=>[e.id,e.value])))]));a.download='researcher.json';a.click()">Export decisions</button>"""+''.join(body),encoding="utf8")
    (out/"statistics.json").write_bytes(encode(data["stats"]))
    (out/"counts.json").write_bytes(encode(totals))
    print(totals)


if __name__=="__main__":
    main()
