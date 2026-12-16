"""Read frozen local artifacts. Only write the separate E variant and handoff tables."""
import ast
import csv
import re
import zipfile
from pathlib import Path
from src.task_b_atomic_review import (DIR, OLD, ROOT, DIGEST, inputs, read, CONFIG, BUNDLE,
                                      plan, inspect_bundle, sha, encode, require, table)
import json

PUBLIC = Path("results/plan006/report_handoff")
F = DIR/"b62776b903750f46"


def main():
    PUBLIC.mkdir(exist_ok=True)
    data,calls,_=inspect_bundle(ROOT)
    d=inputs(DIR/BUNDLE,read(CONFIG))
    jobs=plan(d)
    cards=d["cards"]
    require(data["cards"]==cards and data["votes"]==d["votes"],"Stage A drift")
    original=(F/"D_integrated.md").read_text(encoding="utf8")
    with (F/"D_integrated_provenance.csv").open(encoding="utf-8-sig") as f:
        rows=list(csv.DictReader(f))
    path=DIR/"plan006-b0-v5-share.zip"
    require(sha(path.read_bytes())=="b62776b903750f46bd49df07e90467586ab1becb7415f58b24ade1cd6a00e2ad","share")
    raw={}
    for path in (path,ROOT/"plan006-b0-v4-t2-share.zip"):
        with zipfile.ZipFile(path) as z:
            for k in z.namelist():
                if k.startswith("batch-"):
                    item=json.loads(z.read(k))["data"]
                    raw[item["call"]]=item
    pair=[r for r in rows if r["group"]=="4A"]
    line=lambda r:r["text"]+" "+r["citation"]
    prev=" ".join(map(line,pair))
    require(len(pair)==2 and prev in original and len([r for r in rows if r["group"]=="3B"])==1,"antecedents")
    call="s4A-RELATION-first"
    b=raw[call]
    text=b["raw"].strip()
    start=b["raw"].index(text)
    ids=jobs["s4A-RELATION"]["ids"]
    pmids=[cards[p]["pmid"] for p in ids]
    require(list(map(str,pmids))==["40218191","42377623"],"order")
    extra=dict(pair[0],call=call,kind="RELATION",prompt_sha=b["chat_sha"],
               raw_sha=sha(b["raw"].encode()),start=start,end=start+len(text),text=text,
               technical="dependent opening",ids=ids,anchors=b["anchors"],
               evidence=["P158:S04","P158:S06","P270:S04","P270:S09","P270:S10"],
               pmids=pmids,citation="[PMID: "+", ".join(map(str,pmids))+"]",removed=[],
               note="Post-hoc only. Distinct imaging endpoints, ordered antecedents.")
    final=original.replace(prev,prev+" "+line(extra))
    rows.append(extra)
    rows.sort(key=lambda r:final.index(line(r)))
    cited=set()
    for r in rows:
        x=raw[r["call"]]
        require(x["raw"][int(r["start"]):int(r["end"])]==x["raw"].strip()==r["text"]
                and sha(x["raw"].encode())==r["raw_sha"] and sha(x["chat"].encode())==r["prompt_sha"]
                and final.count(line(r))==1,"origin")
        refs=ast.literal_eval(r["evidence"]) if isinstance(r["evidence"],str) else r["evidence"]
        actual=set()
        for ref in refs:
            if ":" in ref:
                p,sid=ref.split(":")
                sent=next(s for s in cards[p]["sentences"] if s["sid"].endswith(":"+sid))
                require(sent["text"] in x["chat"],"Source")
                actual.add(str(cards[p]["pmid"]))
                cited.add(p)
        require(actual==set(re.findall(r"\d{8}",r["citation"])),"citation")
    def presented(chats):
        return {p for p,c in cards.items() if any(all(s["text"] in chat for s in c["sentences"]) for chat in chats)}
    screens=data["screens"]
    stage=presented([x["chat"] for x in screens.values()])
    t0=presented([x["chat"] for x in calls.values() if x["tier"]=="T0"])
    t2=presented([x["chat"] for x in raw.values() if x["tier"]=="T2"])
    v5=presented([x["chat"] for x in raw.values() if x["tier"]!="T2"])
    focus={p for j in jobs.values() for p in j["ids"]}
    require(v5==focus and stage==set(cards),"presentation")
    sets=dict(processed=set(cards),stage_A=stage,selection=set(),abstention=set(),missing=set(),invalid=set(),
              v4_T0=t0,v4_T2=t2,v5_main={p for j in jobs.values() if not j["reserve"] for p in j["ids"]},
              v5_plan=focus,v5_actual=v5,T2_v5_union=t2|v5,all_generation=t0|t2|v5,
              selected_and_v5=set(),cited=cited,agent_supported=cited)
    for x in screens.values():
        for p in x["ids"]:
            status=d["votes"][p]["status"]
            sets["selection" if status=="candidate" else "abstention" if status=="abstain" else
                 "invalid" if re.search(r"\["+p+r":[^\]]*\]",x["raw"]) else "missing"].add(p)
    sets["selected_and_v5"]=v5 & sets["selection"]
    table(F/"E_sources.csv",[dict(pmid=c["pmid"],**{k:int(p in v) for k,v in sets.items()}) for p,c in cards.items()])
    table(PUBLIC/"coverage.csv",[dict(stage=k,n=len(v),percent=round(len(v)/3,2)) for k,v in sets.items()])
    table(F/"E_provenance.csv",rows)
    (F/"E_posthoc_integrated.md").write_text(final,encoding="utf8")
    table(PUBLIC/"themes.csv",[dict(theme=k[5:],year=k[:4],n=len(v["numerator"]),N=len(v["denominator"]),
           percent=round(100*len(v["numerator"])/len(v["denominator"]),2)) for k,v in sorted(d["stats"].items())])
    from html import escape
    html=["""<!doctype html><meta charset=utf-8><title>E | Post-hoc review</title>
<style>body{max-width:900px;margin:auto;color:#152f49;font:18px/1.5 Georgia}article{border-top:2px solid #00796f;padding:12px}details{font:15px/1.6 Arial}textarea{width:95%}button{position:sticky;top:0;padding:12px;background:#152f49;color:white}</style>
<h1>E · Post-hoc editorial selection sensitivity analysis</h1>
<a href="#s4A-RELATION-first">Go to additional comparison</a> · <a href="statistics.json">Corpus data</a>
<p>Publication years 2023 through 8 November 2026. Year-stratified PMC OA sample. Automatic theme labels.</p>
<button onclick="let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(Object.fromEntries([...document.querySelectorAll('textarea')].map(e=>[e.id,e.value])))]));a.download='researcher_E.json';a.click()">Export researcher decisions</button>"""]
    for r in rows:
        name=r["call"]
        html.append(f'<article id="{name}"><b>{name}</b><p>'+escape(line(r))+'</p>')
        refs=ast.literal_eval(r["evidence"]) if isinstance(r["evidence"],str) else r["evidence"]
        for p in sorted({ref.split(":")[0] for ref in refs if ":" in ref}):
            card=cards[p]
            html.append(f'<details><summary>PMID {card["pmid"]} · {escape(card["title"])}</summary>')
            for sent in card["sentences"]:
                sid=p+":"+sent["sid"].split(":")[-1]
                content=escape(sid+" "+sent["text"])
                html.append("<mark>"+content+"</mark> " if sid in refs else content+" ")
            html.append("</details>")
        html.append('<details><summary>Agent</summary>'+escape(r["note"])+f'</details><textarea id="decision-{name}" placeholder="Researcher decision and notes"></textarea></article>')
    (F/"E_review.html").write_text("".join(html),encoding="utf8")
    print({k:len(v) for k,v in sets.items()},len(rows),sum(len(r["text"].split()) for r in rows))
    print({t:sum(c["primary_theme"]==t for c in cards.values()) for t in set(c["primary_theme"] for c in cards.values())})


if __name__=="__main__":
    main()
