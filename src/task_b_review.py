"""Local-ID audit. All scientific decisions require separate adjudication."""
import html
import json
import re
from collections import Counter
from src.task_b_data import encode, require, sha

CITE = re.compile(r"\[(P\d{3}:S\d{2,})\]")
NUMBER = re.compile(r"(?<![\w.])[-+]?\d+(?:[.,]\d+)*(?:%|\s*(?:mg/kg|mg|µg|weeks?|days?|months?|years?|hours?)\b)?",re.I)
NULL = r"no (?:significant |clear )?(?:difference|effect|association|change)|not significant|non[- ]?significant|did not"
UP = r"\b(higher|increas\w*|elevat\w*|greater|positive\w*)\b"
DOWN = r"\b(lower|decreas\w*|reduc\w*|negative\w*)\b"
HARD = {"missing_citation","bad_id","free_pmid","empty","cut","number_missing","repeat","copy"}


def bindings(group):
    return {c["local"]+":"+s["sid"].split(":")[-1]:(c,s) for c in group for s in c["sentences"]}


def check(text, group, eos=True):
    lookup=bindings(group)
    claims=[]
    seen=set()
    problems=set() if eos else {"cut"}
    for line in text.splitlines():
        if not line.strip():
            continue
        ids=list(dict.fromkeys(CITE.findall(line)))
        prose=CITE.sub("",line).strip()
        flags=set()
        if not ids:
            flags.add("missing_citation")
        if not re.search("[A-Za-z]",prose):
            flags.add("empty")
        if "[" in prose or "]" in prose or re.search(r"\bP\d+:S\d+",prose) or set(ids)-lookup.keys():
            flags.add("bad_id")
        if re.search(r"PMID|\b\d{7,9}\b|pubmed\.",prose,re.I):
            flags.add("free_pmid")
        if prose.lower() in seen:
            flags.add("repeat")
        seen.add(prose.lower())
        refs=[lookup[k] for k in ids if k in lookup]
        evidence=" ".join(s["text"] for c,s in refs)
        nums=NUMBER.findall(prose)
        if nums:
            flags.add("group_unit_denominator_review")
            if set(nums)-set(NUMBER.findall(evidence)):
                flags.add("number_missing")
            for pair in re.findall(r"\b\d+\s*/\s*\d+\b",prose):
                if pair.replace(" ","") not in evidence.replace(" ",""):
                    flags.add("ratio_binding")
        def has(pattern,t):
            return bool(re.search(pattern,t,re.I))
        if has(NULL,prose)!=has(NULL,evidence) or has("significan",prose) and not has("significan",evidence):
            flags.add("significance_review")
        for direction in (UP,DOWN):
            if has(direction,prose) and not has(direction,evidence):
                flags.add("direction_review")
        if has(r"versus|compared|vs\.?|than |whereas|unlike|control|placebo",prose):
            flags.add("comparator_review")
        if has(r"patients?|clinical|humans?|people|therapy",prose) and (
                not any(c["study_system"]=="Human" for c,s in refs)
                or has(r"mice|rats?|in vitro|rodent|flies|cell line",evidence)):
            flags.add("clinical_scope_review")
        if has(r"may|might|could|suggest",evidence) and not has(r"may|might|could|suggest",prose):
            flags.add("certainty_review")
        if len({c["family_id"] for c,s in refs})<len({c["pmid"] for c,s in refs}):
            flags.add("family_overlap")
        words=re.findall(r"\w+",prose.lower())
        grams=[" ".join(words[i:i+12]) for i in range(len(words)-11)]
        if len(set(grams))!=len(grams):
            flags.add("repeat")
        if any(g in " ".join(re.findall(r"\w+",s["text"].lower())) for c,s in refs for g in grams):
            flags.add("copy")
        if len(re.split(r"(?<=[.!?])\s+(?=[A-Z])",prose))>1:
            flags.add("split_claims")
        problems.update(flags & HARD)
        claims.append(dict(text=line,ids=ids,pmids=list(dict.fromkeys(c["pmid"] for c,s in refs)),
                           mapped=CITE.sub(lambda m:"[PMID "+lookup[m[1]][0]["pmid"]+"]" if m[1] in lookup else m[0],line),
                           flags=sorted(flags),review_required=True,numeric=bool(nums),
                           valid_ids=[k for k in ids if k in lookup],
                           source_sids=[s["sid"] for _,s in refs],
                           malformed=len(re.findall(r"\[[^\]]*\]", prose)),
                           free_pmids=len(re.findall(r"PMID\s*:?\s*\d+|\b\d{7,9}\b",prose,re.I))))
    return claims, sorted(problems or (set() if claims else {"empty"}))


def metrics(claims, reviews=None, expected_null=None, expected_conflict=None):
    """One reviewed line per atomic claim. Unknown judgments never count as passes."""
    reviews=reviews or {}
    def fraction(n,d):
        return dict(n=n,N=d,rate=n/d if d else None)
    links=sum(len(c["ids"]) for c in claims)
    out={"citation_completeness":fraction(sum(bool(c["ids"]) and "bad_id" not in c["flags"]
                     and "free_pmid" not in c["flags"] for c in claims),len(claims)),
         "valid_links":fraction(sum(len(c["ids"]) for c in claims if "bad_id" not in c["flags"]),links)}
    n_valid=sum(len(c["valid_ids"]) for c in claims)
    out["valid_links"]=fraction(n_valid,links+sum(c["malformed"] for c in claims))
    out["pmid_validity"]=fraction(n_valid,links+sum(c["free_pmids"]+c["malformed"] for c in claims))
    out["evidence_availability"]=fraction(sum(bool(c["valid_ids"]) for c in claims),len(claims))
    for key in ("supported","numeric_ok","comparison","context","critical_clear"):
        relevant=[c for c in claims if key!="numeric_ok" or c["numeric"]]
        answers=[reviews.get(c["key"],{}).get(key) for c in relevant]
        out[key]=fraction(answers.count("yes"),sum(a in ("yes","no") for a in answers))
        out[key+"_pending"]=sum(a not in ("yes","no") for a in answers)
    links_reviewed=[reviews.get(c["key"],{}).get(k) for c in claims for k in c["ids"]]
    out["citation_correctness"]=fraction(links_reviewed.count("yes"),sum(x in ("yes","no") for x in links_reviewed))
    out["links_pending"]=links-out["citation_correctness"]["N"]
    for label,items in (("null",expected_null),("conflict",expected_conflict)):
        items=set(items or [])
        retained={t.strip() for c in claims if reviews.get(c["key"],{}).get("supported")=="yes"
                  for t in reviews[c["key"]].get(label,"").split(",")}
        out[label]=fraction(len(items & retained),len(items))
    return out


def assign_keys(claims, packet):
    for i,c in enumerate(claims):
        c["key"]=packet+"-"+str(i+1)+"-"+sha(encode(c["text"]))[:12]
    return claims


def review_html(claims,cards):
    esc=html.escape
    lookup=bindings(cards)
    parts=['''<!doctype html><meta charset="utf-8"><title>B0 evidence review</title>
<style>body{max-width:1060px;margin:auto;font:16px/1.55 system-ui;color:#163441;background:#f3f6f8}
article{padding:20px;background:white;margin:18px 0;border-left:5px solid teal}summary,button{cursor:pointer}
button{padding:10px;background:#17455e;color:white}header{position:sticky;top:0;background:#f3f6f8;padding:10px}
label{display:inline-block;margin:6px}textarea{width:95%}em{color:#8c4210}</style>
<header><b>B0 · Source review</b> — Review each line and each link (yes = supported). Save decisions before closing.
<button onclick="save()">Export researcher JSON</button></header>''']
    def control(key):
        return f'<label>{esc(key)} <select name="{esc(key)}"><option></option><option>yes</option><option>no</option><option>unclear</option></select></label>'
    for c in claims:
        parts.append('<article id="'+esc(c["key"])+'"><small>'+esc(c["key"])+'</small><h3>'+esc(c["text"])+'</h3><p>'+esc(c["mapped"])+'</p><em>'+esc(", ".join(c["flags"]) or "review required")+'</em>')
        for k in c["ids"]:
            if k not in lookup:
                continue
            d,s=lookup[k]
            parts.append('<p>'+control(k)+' PMID '+esc(d["pmid"])+' · '+esc(s["sid"])+' · '+esc(s["text"])+'</p>')
            parts.append('<details><summary>'+esc(d["title"])+'</summary>'+''.join(
                '<p>'+esc(t["sid"]+' '+(t["label"] or '')+' '+t["text"])+'</p>' for t in d["sentences"])+'</details>')
        parts.extend(control(k) for k in ["supported","context","critical_clear","comparison"]+(["numeric_ok"] if c["numeric"] else []))
        parts.append('<br>Null / conflict case IDs <input name="null"><input name="conflict"><textarea name="note" placeholder="Review notes / proposed correction"></textarea></article>')
    parts.append('''<script>function save(){let obj={};document.querySelectorAll('article').forEach(a=>{
obj[a.id]=Object.fromEntries([...a.querySelectorAll('[name]')].map(x=>[x.name,x.value]))});
let link=document.createElement('a');link.href=URL.createObjectURL(new Blob([JSON.stringify(obj)]));
link.download="task_b_researcher.json";link.click()}</script>''')
    return "".join(parts).encode()


def adjudicate(lines, cards, headings, reviews=None, null_cases=None, conflicts=None):
    """Score a separate edited local-ID draft. Rewording invalidates old decisions.

    lines are (section number, claim) pairs. Keep every scientific claim on its
    own line. Only corpus trend/selection notes are rendered separately.
    """
    claims=[]
    sections={}
    for i,(section,line) in enumerate(lines):
        require(section in headings and len(line.strip().splitlines())==1,"One claim per line")
        parsed,_=check(line,cards)
        require(len(parsed)==1,"Expected a claim")
        claims.extend(assign_keys(parsed,f"edit-{section}-{i}"))
        sections.setdefault(section,[]).append(parsed[0]["mapped"])
    scores=metrics(claims,reviews,null_cases,conflicts)
    text="\n\n".join(headings[k]+"\n"+" ".join(items) for k,items in sorted(sections.items()))
    pmids={p for c in claims for p in c["pmids"]}
    count=lambda t:len(re.findall(r"\b[\w’-]+\b",t))
    sizes=[count(text),count(re.sub(r"\[PMID \d+\]","",text))]
    ready=(len(sections)>=3 and all(500<=n<=1000 for n in sizes)
           and all(c["ids"] and not HARD.intersection(c["flags"]) for c in claims)
           and all(scores[k+"_pending"]==0 and scores[k]["rate"] in (1,None)
                   for k in ("supported","numeric_ok","context","critical_clear"))
           and not scores["links_pending"] and scores["citation_correctness"]["rate"]==1
           and scores["comparison"]["rate"] and not scores["comparison_pending"])
    cited=[c for c in cards if c["pmid"] in pmids]
    scores["theme_coverage"]=len({c["primary_theme"] for c in cited})
    scores["source_coverage"]=len(pmids)/len(cards) if cards else None
    return dict(text=text,claims=claims,scores=scores,unique_pmids=sorted(pmids),
                words_with_without_citations=sizes,mechanical_and_review_checks=bool(ready),
                researcher_release_required=True)
