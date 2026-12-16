"""Offline verification. Only explicitly reviewed, byte-traceable sentences can enter final.md."""
import csv
import json
import re
import zipfile
from collections import Counter
from html import escape
from pathlib import Path

from src.task_b_final import CONFIG, BUNDLE, TAG, encode, sha, read, require, inputs, parse, sources, context, assess, plan_focus, messages, assessment_messages

ROOT = Path("runs/plan006/final")


def inspect_bundle(folder):
    cfg = read(CONFIG)
    data = inputs(folder/BUNDLE,cfg)
    calls, screens = {}, {}
    selection=None
    with zipfile.ZipFile(folder/"plan006-b0-v4-share.zip") as z:
        hashes = json.loads(z.read("checksums.json"))
        require(len(z.namelist())==len(hashes)+1 and z.testzip() is None,"archive")
        for k,h in hashes.items():
            require(sha(z.read(k))==h,"file hash")
            if k=="notebook.json":
                continue
            obj = json.loads(z.read(k))
            b = obj["data"]
            require(sha(encode(b))==obj["sha256"],"snapshot")
            if k=="state.json":
                state=b
            elif k=="selection.json":
                selection=b
            elif k.startswith("batch-A-"):
                screens[b["call"]]=b
            elif k.startswith("batch-"):
                require(k=="batch-"+b["call"]+".json","call identity")
                calls[b["call"]]=b
    require(state["config"]==cfg and sha(encode(state["assets"]))==cfg["assets_hash"],"config")
    require(set(state["completed"])==set(calls)|set(screens),"missing calls")
    def bound(b, msgs):
        require(b["identity"]==state["identity"] and sha(b["chat"].encode())==b["chat_sha"]
                and b["size"]==b["input_tokens"]<=cfg["input"] and
                b["chat"]=="".join("<|im_start|>"+m["role"]+"\n"+m["content"]+"<|im_end|>\n"
                                    for m in msgs)+"<|im_start|>assistant\n","prompt mismatch")
    votes={}
    for g in data["assessment"]:
        b=screens["A-"+g["key"]]
        bound(b,assessment_messages(data,g["ids"]))
        require(b["ids"]==g["ids"] and b["votes"]==assess(b["raw"],data,b["ids"]),"assessment")
        votes.update(b["votes"])
    plan_focus(data,votes)
    require(selection and selection["selection"]==votes and selection["sections"]==data["sections"],"planning")
    data.update(votes=votes,screens=screens)
    for name,b in calls.items():
        require(b["tier"] in ("T0","T1","T2") and (b["tier"]=="T0")== (b["slot"] is None),"tier mismatch")
        require(b["identity"]==state["identity"] and b["chat_sha"]==sha(b["chat"].encode()),"binding")
        section=next(s for s in data["sections"] if s["key"]==name.split("-")[0])
        bound(b,messages(data,section,b["slot"],b["feedback"]))
        require(name==section["key"]+"-"+b["tier"]+("-"+b["slot"] if b["slot"] else ""),"tier")
        require(parse(b,data,section,b["slot"])==b["rows"],"span check")
    return data,calls,state


def table(path, rows):
    with path.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)


def assembly(data,calls,decisions=None):
    records, paragraphs, issues, seen = [],[],[],set()
    for section in data["sections"]:
        lines=[]
        for slot,plan in section["slots"].items():
            chosen=[]
            for tier in ["T0","T1","T2"]:
                name=section["key"]+"-"+tier+("-"+slot if tier!="T0" else "")
                if name not in calls:
                    continue
                b=calls[name]
                row=next(r for r in b["rows"] if r["slot"]==slot)
                raw=b["raw"]
                text=row["text"]
                require(row["raw_sha"]==sha(raw.encode()) and raw[row["start"]:row["end"]]==text,
                        "Not verbatim")
                uid=name+"-"+slot+"-"+row["raw_sha"][:12]
                refs=sources(data,plan)
                ids=[t for t in row["tags"] if t in refs]
                pmids={t:data["cards"][t[:4]]["pmid"] for t in ids}
                evidence="\n".join(t+" "+refs[t] for t in ids) or context(data,section)
                record=dict(id=uid,section=section["key"],kind=plan["kind"],call=name,tier=tier,
                            revision=read(CONFIG)["model"]["revision"],prompt_sha=b["chat_sha"],
                            raw=raw,**row,pmids=pmids,evidence=evidence,inclusion="superseded",
                            agent="",researcher="",note="")
                records.append(record)
                chosen.append(record)
            if not chosen:
                issues.append(section["key"]+"-"+slot+" missing")
                continue
            rec=chosen[-1]
            if chosen[0]["tier"]!="T0":
                issues.append("missing original "+rec["id"])
            decision=(decisions or {}).get(rec["id"],{})
            rec.update(researcher=decision.get("label",""),note=decision.get("note",""))
            if rec["errors"] or rec["researcher"]=="remove":
                rec["inclusion"]="excluded"
                if rec["researcher"]!="remove" or not rec["note"]:
                    issues.append(rec["id"]+" exclusion needs review")
                continue
            if rec["researcher"]!="supported":
                issues.append(rec["id"]+" pending")
            else:
                rec["verification"]="researcher supported"
            rec["inclusion"]="candidate" if rec["researcher"]!="supported" else "accepted"
            plain=TAG.sub("",rec["text"]).strip().lower()
            if plain in seen:
                issues.append(rec["id"]+" repeated")
            seen.add(plain)

            def convert(m):
                tag=m[1]
                return ("[PMID: "+rec["pmids"][tag]+"]" if tag in rec["pmids"]
                        else "[Corpus "+("statistics" if tag=="STAT" else "methods")+"]")

            lines.append(TAG.sub(convert,rec["text"]))
        if not lines:
            issues.append(section["key"]+" empty")
        paragraphs.append("## "+section["title"]+"\n\n"+" ".join(lines))
    return records,"\n\n".join(paragraphs),issues


def review(records):
    page=['''<!doctype html><meta charset=utf-8><title>Qwen · B0-v4</title>
<style>body{max-width:960px;margin:auto;font:17px/1.5 system-ui;color:#17314a}
article{padding:16px;border-bottom:1px solid #aab}pre{white-space:pre-wrap}
button{position:sticky;top:0;background:#17314a;color:white;padding:12px}textarea{width:100%}</style>
<button onclick="save()">Export decisions before closing</button>''']
    for r in records:
        page.append('<article id="'+escape(r["id"])+'"><small>'+escape(r["id"]+" "+r["kind"]+" "+r["inclusion"])+
                    '</small><p>'+escape(r["text"])+'</p><pre>'+escape(str(r["pmids"])+"\n"+r["evidence"])+
                    '</pre><details><summary>Original context and automatic flags</summary><pre>'+
                    escape(str(r["errors"]+r["risks"])+"\n"+r["context"])+'</pre></details>'+
                    '<select><option></option><option>supported</option><option>repair</option><option>remove</option></select>'+
                    '<textarea placeholder="Researcher notes and exclusion reason"></textarea></article>')
    return "".join(page)+'''<script>function save(){
const a=document.createElement("a");a.download="decisions.json";
a.href=URL.createObjectURL(new Blob([JSON.stringify(Object.fromEntries(
Array.from(document.querySelectorAll("article"),e=>[e.id,{label:e.querySelector("select").value,
note:e.querySelector("textarea").value}])))]));a.click()}</script>'''


def scientific_metrics(audit,records,issues):
    with audit.open(encoding="utf-8-sig") as f:
        rows=list(csv.DictReader(f))
    lookup={r["id"]:r for r in records}
    keys={(x["sentence"],x["atom"]) for x in rows}
    require(len(keys)==len(rows) and {k for k,_ in keys}==set(lookup),"audit ID mismatch")
    metrics=[]
    for name,group in [(tier,[x for x in rows if lookup[x["sentence"]]["tier"]==tier])
                       for tier in ("T0","T1","T2")]+[
                       ("accepted",[x for x in rows if lookup[x["sentence"]]["inclusion"]=="accepted"])]:
        for field in ("support","correct_links","numeric","population","context","null",
                      "contradiction","trend","gap","supported_and_cited"):
            values=[x[field] if field!="supported_and_cited" else
                    ("yes" if x["support"]==x["correct_links"]=="yes" else
                     "no" if "no" in (x["support"],x["correct_links"]) else "")
                    for x in group]
            n=values.count("yes")
            den=len(values)-values.count("N/A")
            metrics.append(dict(tier=name,metric=field,n=n,N=den,rate=n/den if den else "N/A",
                                pending=values.count("")))
        if name=="accepted":
            for x in group:
                if not (x["claim"].strip() and x["support"]==x["correct_links"]=="yes"
                        and x["comparison"] in ("agreement","divergent","apparent","potential",
                                               "inconclusive","not comparable","N/A")
                        and all(x[k] in ("yes","N/A") for k in
                                ("numeric","population","context","null","contradiction","trend","gap"))):
                    issues.append(x["sentence"]+" atom review")
    return metrics


def export(folder=ROOT):
    data,calls,state=inspect_bundle(folder)
    out=folder/sha((folder/"plan006-b0-v4-share.zip").read_bytes())[:16]
    out.mkdir(exist_ok=True)
    decisions=read(out/"decisions.json") if (out/"decisions.json").exists() else {}
    records,text,issues=assembly(data,calls,decisions)
    require(records,"No generations")
    chosen=[r for r in records if r["inclusion"] in ("candidate","accepted")]
    words=sum(len(TAG.sub("",r["text"]).split()) for r in chosen)
    if not 500<=words<=1000:
        issues.append("word count")
    if not {"STAT","LIMIT","GAP","COMPARE"} <= {r["kind"] for r in chosen}:
        issues.append("missing dimension")
    for r in records:
        s=next(s for s in data["sections"] if s["key"]==r["section"])
        r["context"]="\n".join(str(data["cards"][p]["original_abstract"])
                              for p in s["slots"][r["slot"]]["hints"]) or context(data,s)
    table(out/"provenance.csv",records)
    table(out/"scientific_flags.csv",[dict(id=r["id"],errors=r["errors"],risks=r["risks"]) for r in records])
    table(out/"comparison.csv",data["screen"])
    table(out/"cost.csv",[dict(call=k,seconds=b["seconds"],input_tokens=b["input_tokens"],
        output_tokens=b["generated_tokens"],allocated=b["allocated"],reserved=b["reserved"],
        prompt=b["chat_sha"]) for k,b in {**data["screens"],**calls}.items()])
    (out/"selection.json").write_bytes(encode(dict(sections=data["sections"],votes=data["votes"])))
    audit=out/"claim_audit.csv"
    if not audit.exists():
        table(audit,[dict(sentence=r["id"],atom=1,claim=r["text"],links=r["pmids"],agent="",
            researcher="",support="",correct_links="",comparison="",numeric="",population="",
            context="",null="",contradiction="",trend="",gap="",note="") for r in records])
    metrics=[]
    for tier in ("T0","T1","T2","candidate"):
        group=chosen if tier=="candidate" else [r for r in records if r["tier"]==tier]
        for metric,n in [("mechanical_pass",sum(not r["errors"] for r in group)),
                         ("tag_present",sum(bool(r["tags"]) for r in group)),
                         ("verbatim_nonempty",sum(bool(r["text"]) for r in group))]:
            metrics.append(dict(tier=tier,metric=metric,n=n,N=len(group),
                                rate=n/len(group) if group else "N/A"))
    table(out/"citation_metrics.csv",metrics)
    table(out/"scientific_metrics.csv",scientific_metrics(audit,records,issues))
    (out/"review.html").write_text(review(records),encoding="utf-8")
    (out/"candidate.md").write_text(text,encoding="utf-8")
    (out/"statistics.json").write_bytes(encode(data["stats"]))
    coverage=[]
    for p,c in data["coverage"].items():
        coverage.append(dict(local=p,pmid=c["pmid"],stage_A=c["packet"],fixed=c["planned"],
            theme=c["theme"],family=c["family"],stage_A_input=True,
            reason=("fixed evidence" if c["planned"] else "balanced addition" if
                    data["votes"][p].get("selected") else "outside eligible or highest ranked slots"),
            status=data["votes"][p]["status"],sid=data["votes"][p]["sid"],
            slot=data["votes"][p].get("selected",""),
            section_input=any(k.endswith("-T0") and "["+p+":S" in b["chat"] for k,b in calls.items()),
            candidate_cited=any(c["pmid"] in r["pmids"].values() for r in chosen)))
    table(out/"coverage.csv",coverage)
    for s in data["sections"]:
        if s["key"]+"-T0" not in calls:
            issues.append("incomplete section")
    if not any(r["section"]=="s5" and r["kind"]=="STAT" for r in chosen):
        issues.append("missing trend")
    summary=dict(issues=issues,words=words,used_cu=state["used_cu"],commit=state["commit"],
                 status=Counter(r["inclusion"] for r in records),tiers=Counter(r["tier"] for r in records),
                 section_input=sum(c["section_input"] for c in coverage),
                 candidate_cited=sum(c["candidate_cited"] for c in coverage))
    summary.update(candidate_sha=sha(text.encode()),audit_sha=sha(audit.read_bytes()),
                   assessment=Counter(v["status"] for v in data["votes"].values()),
                   final_ready=False)
    (out/"checks.json").write_bytes(encode(summary))
    # Global recheck is required even after all individual decisions.
    signoff=out/"signoff.json"
    if not issues and signoff.exists() and read(signoff)==dict(
            candidate_sha=sha(text.encode()),audit_sha=sha(audit.read_bytes()),coherence=True,dimensions=True,critical_errors=0,
            unsupported=0,false_comparisons=0):
        final=out/"final.md"
        require(not final.exists() or final.read_bytes()==text.encode(),"Preserve previously signed final")
        final.write_bytes(text.encode())
        summary["final_ready"]=True
        (out/"checks.json").write_bytes(encode(summary))
    print(out,words,"words",len(issues),"issues",sha(text.encode()))


if __name__=="__main__":
    export()
