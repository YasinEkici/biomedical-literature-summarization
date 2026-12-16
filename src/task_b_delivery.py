"""Rebuild the private S5/S6 delivery with python -m src.task_b_delivery."""
import csv
import json
import re
import zipfile
from collections import Counter
from html import escape
from pathlib import Path

from src.task_b_data import CONFIG, MANIFEST, encode, read, require, select, sha
from src.task_b_cards import LOCAL, stats
from src.task_b_synthesis import BUNDLE, HEADINGS, SETTINGS, SHARE, prompt, read_cards

OUT = LOCAL / "b0-delivery"
BASE = Path("results/plan006")
RUN = "5ae2b5fd407ef081facff62fd849d60ac11e8b93"
TAG = re.compile(r"P(?:\d{3}|ddd):S\d+")
STRICT = re.compile(r"\[(P\d{3}:S\d+)\]")
LABEL = dict(F="Fully supported", P="Partially supported", C="Contradicted",
             U="Unsupported", N="Not assessable")


def table(name, rows):
    with (OUT / (name+".csv")).open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def save(name, text):
    (OUT/name).write_bytes(text.encode())


def load():
    cfg = read(SETTINGS)
    cards = read_cards(LOCAL/BUNDLE, cfg)
    manifest = read(MANIFEST)
    select(manifest, read(CONFIG))
    require(set(manifest["corpus_release"]["main_pmids"]) == {c["pmid"] for c in cards}, "mix")
    idx = {c["local"]: c for c in cards}
    require(sha((LOCAL/SHARE).read_bytes()) ==
            "c05d6c698805b85c7c0dccd722f41864b89e5872888b4d75fa434fb88ba75829", "different run")
    with zipfile.ZipFile(LOCAL/SHARE) as z:
        checks = json.loads(z.read("checksums.json"))
        require(not z.testzip() and len(checks)+1 == len(z.namelist()), "archive")
        data = {}
        for path, expected in checks.items():
            raw = z.read(path)
            require(sha(raw) == expected, path)
            if path.endswith(".json"):
                obj = json.loads(raw)
                if path == "notebook.json":
                    require(obj["commit"] == RUN, path)
                    continue
                require(sha(encode(obj["data"])) == obj["sha256"], path)
                data[path[:-5]] = obj["data"]
    st, plan = data["state"], data["tokens-report"]
    batches = [data[k] for k in sorted(data) if k.startswith("batch-")]
    files = [sha(Path(f).read_bytes().replace(b"\r\n", b"\n"))
             for f in ("src/task_b_synthesis.py", "uv.lock")]
    require(st["identity"] == sha(encode([RUN, cfg, *files])) and st["config"] == cfg
            and st["model"] == cfg["model"] and sha(encode(st["assets"])) == cfg["assets_hash"]
            and st["commit"] == RUN, "identity")
    require(sorted(st["completed"]) == [b["name"] for b in batches], "completion")
    require(Counter(p for g in plan["300"] for p in g["ids"]) == Counter(idx.keys()), "coverage")
    for b in batches:
        key = b["name"].removeprefix("reverse-")
        g = plan["300"][int(key[4:6])]
        retry = b["name"].endswith("-1")
        msg = prompt([idx[p] for p in b["ids"]], retry)
        chat = ("<|im_start|>system\nYou are Qwen, created by Alibaba Cloud. You are a helpful assistant."
                "<|im_end|>\n<|im_start|>user\n"+msg+"<|im_end|>\n<|im_start|>assistant\n")
        require(b["identity"] == st["identity"] and sha(msg.encode()) == b["prompt_sha256"]
                and sha(chat.encode()) == b["chat_sha256"]
                and b["ids"] == (g["ids"][::-1] if b["reverse"] else g["ids"])
                and (b["reverse"] or b["input_tokens"] == g["retry_tokens" if retry else "tokens"])
                and b["input_tokens"] <= cfg["input"] and b["eos"] and not b["at_cap"]
                and b["raw"].strip(), b["name"])
    return idx, batches, st, plan


def rate(n, d):
    return f"{n}/{d} ({100*n/d:.2f}%)" if d else "N/A"


def refs(idx):
    return {p+":"+s["sid"].split(":")[-1]: s["text"] for p,c in idx.items() for s in c["sentences"]}


def units(i, batch, labels, idx):
    """One bound proposition per entry. Digit suffix marks contributing sentence(s)."""
    for k, part in enumerate(labels.split(";"), 1):
        n, grade, note = part.split(" ", 2)
        p = f"P{int(n):03}"
        tags = sorted(set(t for t in TAG.findall(batch["raw"]) if t.startswith(p)))
        require(n == "0" or (p in batch["ids"] and p in batch["raw"]), p)
        relevant = [p+f":S{int(j):02}" for j in re.findall(r"\d+", grade)]
        require(set(relevant) <= set(tags), grade)
        yield dict(id=f"{i:02}.{k}", focus=note.rstrip("+-~"), source=p if int(n) else "",
                   agent=LABEL[grade[0]], cited=" ".join(tags), contributing=" ".join(relevant),
                   strict=bool(set(tags) & set(STRICT.findall(batch["raw"]))),
                   numeric="ok" if "+" in note[-2:] else "wrong" if note.endswith("-") else "",
                   null=note.endswith("~"), researcher="", review_note="")


def describe(stage, rows, idx, tags, exact, links, compare, null=(0,0)):
    sources = {t[:4] for t in tags if t in refs(idx)}
    count = Counter(r["agent"] for r in rows)
    n = len(rows)
    return dict(stage=stage, evidence_available=rate(sum(bool(r["source"]) for r in rows),n),
                source=rate(len(sources),300), themes=rate(len({idx[p]["primary_theme"] for p in sources}),8),
                strict_format=rate(exact,len(tags)), pmid_resolvable=rate(sum(t in refs(idx) for t in tags),len(tags)),
                completeness=rate(sum(r["strict"] for r in rows),n),
                citation_contribution=rate(len(links),len(tags)),
                context=rate(sum(bool(r["contributing"]) and r["agent"]==LABEL["F"] for r in rows),n),
                numerical=rate(sum(r["numeric"]=="ok" for r in rows),sum(bool(r["numeric"]) for r in rows)),
                selected_null=rate(*null), contradiction="N/A", comparative_packets=compare,
                **{v:rate(count[v],n) for v in LABEL.values()})


def longest(b,idx):
    """Contiguous normalized match within one sentence, ignoring source tags."""
    words = re.findall(r"\w+",TAG.sub(" ",b["raw"]).casefold())
    best = 0
    for p in b["ids"]:
        for sent in idx[p]["sentences"]:
            source = re.findall(r"\w+",sent["text"].casefold())
            if len(source) <= best:
                continue
            for j,t in enumerate(source):
                if len(source)-j <= best:
                    break
                for i,w in enumerate(words):
                    if w == t:
                        k = 1
                        while i+k<len(words) and j+k<len(source) and words[i+k]==source[j+k]:
                            k += 1
                        best = max(best,k)
    return best


def audit():
    OUT.mkdir(exist_ok=True)
    idx, bs, st, plan = load()
    labels = (BASE/"task_b_grades.txt").read_text(encoding="utf8").splitlines()
    claims = [list(units(i,b,s,idx)) for i,(b,s) in enumerate(zip(bs,labels,strict=True))]
    ref = refs(idx)
    rows = []
    for i,b in enumerate(bs):
        raw = b["raw"]
        tags = TAG.findall(raw)
        require(all(t=="Pddd:S13" or (t in ref and t[:4] in b["ids"]) for t in tags),"binding")
        types = Counter(x["agent"] for x in claims[i])
        options = {28:"method juxtaposition",29:"method juxtaposition",13:"single study",
                   19:"different endpoints",20:"different endpoints"}
        rows.append(dict(index=i, packet=b["name"], papers=len(b["ids"]), input=b["input_tokens"],
                         output=b["generated_tokens"], words=len(re.findall(r"\b\w+(?:[.-]\w+)*",re.sub(r"P\d{3}", "", TAG.sub("",raw)))),
                         seconds=b["seconds"], tps=b["generated_tokens"]/b["seconds"],
                         allocated=b["allocated"], reserved=b["reserved"], status=b["status"],
                         warnings=" ".join(sorted({f for x in b["claims"] for f in x["flags"]})),
                         strict=len(STRICT.findall(raw)), references=len(tags), broken=sum(t not in ref for t in tags),
                         unique=len({t[:4] for t in tags if t in ref}), atoms=len(claims[i]),
                         synthesis=options.get(i,"multi-study listing"), numerical=rate(
                         sum(x["numeric"]=="ok" for x in claims[i]),sum(bool(x["numeric"]) for x in claims[i])),
                         **{c:types[v] for c,v in LABEL.items()}))
    for i,row in enumerate(rows):
        row["agent_source_scope"] = " | ".join(
            p+" "+REVIEW.get(int(p[1:]),idx[p]["study_system"])
            for p in bs[i]["ids"] if p in bs[i]["raw"])
        row["strict_invalid"] = row["references"]-row["strict"]
        row["eos"] = bs[i]["eos"]
        row["identical_retry"] = bool(i and bs[i]["raw"]==bs[i-1]["raw"])
        row["max_copy_words"] = longest(bs[i],idx)
    table("b0_inference_summary",rows)
    table("b0_claim_audit",[dict(**r,pmid=idx.get(r["source"],{}).get("pmid",""),
          raw=b["raw"],evidence=" | ".join(ref[t] for t in r["cited"].split()))
          for rr,b in zip(claims,bs) for r in rr])
    first = [i for i,b in enumerate(bs) if not b["reverse"] and b["name"].endswith("-0")]
    last = list({b["name"][:6]:i for i,b in enumerate(bs) if not b["reverse"]}.values())
    require(len(first)==len(last)==20,"packet count")
    save("b0_synthesis_raw.md","\n\n".join("## "+b["name"]+"\n\n"+b["raw"] for b in bs))
    def mapped(m):
        return "[PMID: "+idx[m[1][:4]]["pmid"]+"]"
    save("b0_synthesis_assembled.md","\n\n".join("## "+title+"\n\n"+"\n\n".join(
         STRICT.sub(mapped,bs[i]["raw"]) for i in last if bs[i]["section"]==section)
         for section,title in HEADINGS.items()))
    measures = []
    # Four audit probes: PRKN, treatment/milestones, socks and obstacle walking.
    for stage, selection, probes in [("first",first,(4,4)),("retry",sorted(set(last)-set(first)),(3,4)),
            ("V0 main",list(range(36)),(4,4)),("V1 last",last,(3,4)),("reverse",[36],(0,0))]:
        group = [r for i in selection for r in claims[i]]
        raw = "\n".join(bs[i]["raw"] for i in selection)
        links = [t for i in selection for t in TAG.findall(bs[i]["raw"])
                 if any(t in r["contributing"].split() for r in claims[i])]
        measures.append(describe(stage,group,idx,TAG.findall(raw),len(STRICT.findall(raw)),links,
                                 rate(0,len(selection)),probes))
        rr = [rows[i] for i in selection]
        print(stage,Counter(r["agent"] for r in group),len(set(r["source"] for r in group if r["source"])),
              len(set(r["source"] for r in group if r["agent"]==LABEL["F"])),
              {k:round(sum(r[k] for r in rr),3) for k in ["input","output","seconds","papers"]})
    table("b0_citation_metrics", measures)
    print(max(b["allocated"] for b in bs), max(b["reserved"] for b in bs))
    return idx,bs,claims,last,measures,st,plan

# Corrections apply to the evidence used, never to the original classification.
REVIEW = {
    298:"cell + mouse",210:"bioinformatics",138:"rat neuroprotection",23:"primate + mouse",
    260:"cell + rat graft",35:"protein + cell",286:"protein biophysics",116:"human + computational progression",
    11:"patient-derived cells",97:"mouse",147:"in vitro + yeast",132:"human cognitive phenotype",
    178:"human prognosis",122:"rat",294:"mouse mechanism",32:"human dementia prognosis",
    160:"human gait",278:"human digital prognosis",156:"human gait cues",267:"recording tool",
    100:"mouse",29:"human imaging + computational",92:"human speech + computational",
    123:"human prognosis",297:"population estimates"
}


def evidence(code):
    for group in code.split():
        paper,*sentences = map(int,group.split("."))
        for s in sentences:
            yield f"P{paper:03}:S{s:02}"


def review(rows, idx):
    html = ["""<!doctype html><meta charset=utf-8><title>Task B · evidence review</title>
<style>body{max-width:920px;margin:auto;font:17px/1.55 system-ui;color:#172d40}
header{position:sticky;top:0;background:#e8f5f2;padding:12px}article{border-bottom:2px solid #599;padding:20px}
button,select,textarea{font:inherit}textarea{width:95%}summary{cursor:pointer}mark{background:#fff0ab}
small{color:#486}details{margin:10px}button{float:right}</style>
<header><button onclick="downloadReview()">JSON indir</button>Plan 006 · V2 önce, ham denemeler aşağıda.
Kararlar tarayıcıda kalıcı değildir. Kapatmadan indirin.</header>"""]
    for r in rows:
        html.append(f'<article id="{r["id"]}"><b>{r["id"]}</b> '+escape(r["focus"] if r["id"].startswith("E") else r["raw"]))
        html.append("<details><summary>Qwen · ham bağlam</summary>"+escape(r["raw"])+"</details>")
        for p in r["source"].split():
            c = idx[p]
            html.append("<b>PMID "+c["pmid"]+"</b> "+escape(c["title"]))
            body = []
            for s in c["sentences"]:
                key = p+":"+s["sid"].split(":")[-1]
                text = escape(key+" "+s["text"])
                if key in r["cited"].split():
                    text = "<mark>"+text+"</mark>"
                    html.append("<p>"+text+"</p>")
                body.append(text)
            html.append("<details><summary>Tam abstract ve komşu bağlam</summary>"+
                        "<br>".join(body)+"</details>")
        html.append("<details><summary>Agent ve otomatik uyarılar</summary>"+escape(
            r["agent"]+" | "+r["focus"]+" | "+r["flags"])+"</details><select><option value=''>Karar bekliyor</option>"+
            "".join("<option>"+v+"</option>" for v in LABEL.values())+
            "</select><textarea placeholder='Düzeltme / not'></textarea></article>")
    save("task_b_review.html","".join(html)+"""<script>
function downloadReview(){
const a=document.createElement('a');
const records=Array.from(document.querySelectorAll('article'),e=>({id:e.id,
 researcher:e.querySelector('select').value,note:e.querySelector('textarea').value}));
a.href=URL.createObjectURL(new Blob([JSON.stringify(records,null,2)],{type:'application/json'}));
a.download='task_b_researcher.json';a.click();}
</script>""")


def deliver():
    idx,bs,claims,last,measures,st,plan = audit()
    ref = refs(idx)
    draft,edits,queue,final = [],[],[],[]
    # The manual agent ratings apply only to this exact revision.
    revision = (BASE/"task_b_edit_map.txt").read_bytes().replace(b"\r\n", b"\n")
    require(sha(revision) == "3691366b0a8c70da985c1e1bd377642c9dbc5fc5c7d9ded1f3aff08677410d27", "Re-adjudicate changed text")
    for line in revision.decode().splitlines():
        if "|" not in line:
            draft.append(line)
            continue
        ids,action,code,text = line.split("|")
        origin = [int(x) for x in ids.split(",")]
        tags = list(evidence(code))
        papers = list(dict.fromkeys(t[:4] for t in tags))
        pmids = [idx[p]["pmid"] for p in papers]
        extra = [p for p in papers if not any(p in bs[i]["raw"] for i in origin)]
        key = f"E{len(edits)+1:02}"
        draft.append(text+" [PMID: "+", ".join(pmids)+"]")
        edits.append(dict(id=key,raw_index=ids,action=action,agent_added_sources=" ".join(extra),
                          pmids=" ".join(pmids),sources=code,edited=text,
                          evidence=" | ".join(ref[t] for t in tags)))
        final.extend(tags)
        flags = sorted({f for i in origin for c in bs[i]["claims"] for f in c["flags"]})
        queue.append(dict(id=key,source=" ".join(papers),focus=text,cited=" ".join(tags),
                          raw="\n".join(bs[i]["raw"] for i in origin),agent=LABEL["F"],
                          flags="source attempt flags "+", ".join(flags),
                          numeric="ok" if len(edits) in {5,9,10,11,13,14,16,17} else "",
                          strict=True,contributing=" ".join(tags)))
    save("b0_synthesis_verified_draft.md","\n\n".join(draft)+"\n")
    table("b0_edit_log",edits)
    table("b0_disposition",[dict(id=r["id"],source=r["source"],support=r["agent"],
          related_blocks=" ".join(e["id"] for e in edits if str(i) in e["raw_index"].split(",")
                 and r["source"] and any(t.startswith(r["source"]) for t in evidence(e["sources"]))),
          disposition=("order control" if i==36 else "remove or correct" if r["agent"]!=LABEL["F"]
                       else "eligible, check block for retention"))
          for i,rr in enumerate(claims) for r in rr])
    # Agent-reviewed evidence blocks, not independent model claims.
    measures.append(describe("V2 blocks",queue,idx,final,len(final),final,"N/A",(2,4)))
    measures[-1]["comparative_blocks"] = rate(sum(e["action"]=="compare" for e in edits),len(edits))
    measures[0]["comparative_blocks"] = "N/A"
    table("b0_citation_metrics",measures)
    final_sources = {t[:4] for t in final}
    coverage = []
    for p,c in idx.items():
        hits = [i for i in range(36) if p in bs[i]["raw"]]
        main = [i for i in range(36) if p in bs[i]["ids"]]
        full = [r["id"] for i in hits for r in claims[i] if r["source"]==p and r["agent"]==LABEL["F"]]
        coverage.append(dict(local=p,pmid=c["pmid"],family=c["family_id"],year=c["publication_year"],
             primary=c["primary_theme"],system=c["study_system"],flags=c["review_flags"],
             review=REVIEW.get(int(p[1:]),""),main=main[0],last_pass=bs[main[-1]]["status"]=="review",
             mentioned=bool(hits),sid=any(t.startswith(p) for i in hits for t in TAG.findall(bs[i]["raw"])),
             strict=any(t.startswith(p) for i in hits for t in STRICT.findall(bs[i]["raw"])),
             supported=bool(full),units=" ".join(full),final=p in final_sources,
             reason=c["selection_reason"],null_signal=bool(c["null_result_signal"])))
    table("b0_source_coverage",coverage)
    for col in ("mentioned","sid","strict","supported","final"):
        hit = [r for r in coverage if r[col]]
        print(col,len(hit),len(set(r["family"] for r in hit)),Counter(r["primary"] for r in hit),
              sum(r["null_signal"] for r in hit))
    for i,rr in enumerate(claims):
        for r in rr:
            queue.append(dict(**r,raw=bs[i]["raw"],flags=str(sorted({f for x in bs[i]["claims"] for f in x["flags"]}))))
    review(queue,idx)
    table("b0_pilots",[dict(pilot=i+1,json=j,schema=h,units_retained=u,
          support=s,cu=c) for i,(j,h,u,s,c) in enumerate([
          ("7/10","1/10","3/26","3/4",1.235),("1/10","1/10","9/26","4/7",0.459),
          ("10/10","10/10","17/26","13/29",0.965)])])
    table("b0_pairs",[dict(pmids=p,assessment=a,note=n) for p,a,n in [
          ("38233432 39283636","Agreement","NO2 incidence versus case-control risk, quartiles vs quintiles"),
          ("40766033 42990980","Not comparable","Global early onset vs all ages China. DALY direction differs."),
          ("41578528 41657423","Agreement","Higher systemic inflammation response index associated with PD odds"),
          ("41346381 37578800","Not comparable","Different drugs, daily ON vs good ON, eight vs thirteen weeks"),
          ("40084043 38002546","Not comparable","Obstacle asymmetry vs training follow-up balance"),
          ("40309840 39810317","Inconclusive evidence","Active comparator vs assisted dance, no common causal contrast")]])
    table("b0_stage_cost",[dict(stage=name,calls=len(group),
        seconds=sum(b["seconds"] for b in group),
        input=sum(b["input_tokens"] for b in group),
        output=sum(b["generated_tokens"] for b in group),
        cu_at_session_rate=sum(b["seconds"] for b in group)*st["sessions"][0]["rate"]/3600)
        for name,group in [("first",[b for b in bs[:-1] if b["name"].endswith("-0")]),
                           ("repair",[b for b in bs if b["name"].endswith("-1")]),
                           ("reverse",[bs[-1]])]])
    table("b0_errors",[dict(attempt=i,id=r["id"],issue=r["focus"],agent=r["agent"])
          for i,rr in enumerate(claims) for r in rr if r["agent"]!=LABEL["F"]])
    table("b0_theme_year",[dict(year=y,**row) for y,row in stats(list(idx.values()))["years"].items()])
    save("b0_runtime.json",json.dumps(dict(sessions=st["sessions"],gpu=st["gpu"],
         cumulative=st["used_cu"],abstract_tokens=plan["abstract_tokens"],model=st["model"],
         commit=RUN),indent=2))


if __name__ == "__main__":
    deliver()
