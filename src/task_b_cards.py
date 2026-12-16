"""B0 full author abstracts. CPU only. Run from the Task B worktree."""
import io
import json
import math
import re
import sys
import zipfile
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from src.task_b_data import CONFIG, LOCAL, MANIFEST, encode, make_document, read, require, select, sha
from src.task_b_evidence import csv_bytes
from src.task_b_inference import atomic

BUNDLE = "plan006-b0-input.zip"
SETTINGS = Path("configs/plan006_task_b_synthesis.json")
SECTIONS = {
    "genetics": 1, "symptoms": 2, "progression": 2, "treatment": 3,
    "rehabilitation": 3, "diagnosis": 4, "computational": 4, "epidemiology": 5,
}
HEADINGS = {
    1: "Molecular and genetic mechanisms and preclinical neuroprotection",
    2: "Clinical phenotypes and progression",
    3: "Treatment, neuromodulation and rehabilitation",
    4: "Diagnosis, biomarkers and computational methods",
    5: "Epidemiology, risk factors and evidence gaps",
}
SYSTEMS = {
    "Human": r"patients?|participants?|individuals|subjects|volunteers|cohort|people with|adults?|women|men|human subjects|human brain",
    "Animal": r"mice|mouse|rats?|rodents?|murine|drosophila|flies|zebrafish|primates?|macaques?|c\. elegans",
    "Cell": r"cell lines?|sh-sy5y|in vitro|ipsc\w*|organoids?|cultured|neuroblastoma|primary neurons?|cell cultures?|hpsc\w*|pluripotent stem cells?",
    "Computational": r"in silico|bioinformatic\w*|molecular docking|machine learning|deep learning|neural network\w*|computational model\w*|molecular dynamics|random forest",
}
SIGNALS = {
    "null": r"no (?:significant |clear )?(?:differences?|association|effect|correlation|evidence|change)|not significant\w*|non[- ]?significant\w*|did not|(?:was|were) not associated|similar between",
    "uncertainty": r"may|might|could|uncertain\w*|inconclusive|potential\w*|limitations?|further (?:research|studies|investigation)",
}
EXTRA = {
    "genetics":"neuroprotect|autophag|aggregation|pathway|microglia|lrRK2|pink1|gba1|apoptos|pluripotent|hpsc|cell differentiation|inflammation|mptp|rotenone|toxic",
    "symptoms":"olfact|hallucinat|dysphag|fatigue|pain|dementia|gait|constipat|freezing|dysfunction|psychosis",
    "progression":"trajectory|long-term|survival|mortality|predictor|disease course|conversion|decline",
    "treatment":"agonist|infusion|medication|pharmac|surgical|graft|deep brain|dbs|efficacy|dose|therapy",
    "rehabilitation":"training|balance|physiother|walking|treadmill|falls|dance|physical activity|caregiver|intervention",
    "diagnosis":"discriminat|differential|detection|diagnostic|plasma|serum|classification|cerebrospinal",
    "computational":"deep learning|machine learning|functional connectivity|radiomic|neural network|artificial intelligence|tomography|spectroscopy|wearable|fmri|voxel|segmentation",
    "epidemiology":"risk factor|prospective|mendelian randomization|exposure|population-based|hazard|nhanes|odds ratio|prevalence|comorbid",
}
TYPES = ["randomized", "randomised", "case-control", "cross-sectional", "longitudinal",
         "retrospective", "prospective", "cohort", "mendelian randomization", "clinical trial"]


def card(doc, md, themes, provenance):
    spans = doc["sentences"]
    text = " ".join(s["text"] for s in spans)
    title = md["title"]
    scores = {}
    for name, terms in themes.items():
        terms = [t for t in terms if t not in ("association","cohort","support","activity","learning","network","risk","treat")]
        pattern = r"\b(?:" + "|".join(terms+EXTRA[name].split("|")) + r")\w*"
        def count(t):
            return sum(min(3, n) for n in Counter(re.findall(pattern, t.lower(), re.I)).values())
        scores[name] = count(text) + 4*count(title)
    ranked = sorted(scores, key=lambda k: (-scores[k], k))
    first = ranked[0]
    high = scores[first]
    secondary = [t for t in ranked[1:] if scores[t] >= max(4, .55*high)][:2]
    confidence = "low" if high < 4 or scores[ranked[1]] >= .85*high else "provisional"
    def hits(patterns):
        return {k:[s["sid"] for s in spans if re.search(r"\b(?:"+p+r")\b",s["text"],re.I)]
                for k,p in patterns.items()}
    systems = {k:v for k,v in hits(SYSTEMS).items() if v}
    signals = hits(SIGNALS)
    system = "Mixed" if len(systems)>1 else next(iter(systems),"Unknown")
    study = next((a for a in TYPES if a in (title+" "+text).lower()),"Unknown")
    flags = []
    if confidence == "low":
        flags.append("theme")
    if system in ("Mixed","Unknown"):
        flags.append("system")
    if not high:
        flags.append("no_theme_match")
        first = "unknown"
    return dict(paper_id=doc["paper_id"], pmid=doc["pmid"], publication_year=doc["year"],
                family_id=doc["family"], title=title, primary_theme=first, secondary_themes=secondary,
                theme_scores=scores, study_system=system, system_hits=systems, study_type=study,
                null_result_signal=signals["null"], uncertainty_signal=signals["uncertainty"],
                original_abstract=md["abstract"], sentences=spans, provenance=provenance,
                source_sha256=doc["source_sha256"], classification_confidence=confidence,
                review_flags=flags, selection_reason="all frozen main abstracts, full text of abstract")


def unit(vector):
    norm = math.sqrt(sum(v*v for v in vector.values())) or 1
    return {w:v/norm for w,v in vector.items()}


def sim(a,b):
    return sum(v*b.get(w,0) for w,v in a.items())


def cluster(cards):
    # Deterministic spherical k-means, farthest-first initialization.
    groups = defaultdict(list)
    counts, df = {}, Counter()
    for c in cards:
        words = re.findall("[a-z][a-z0-9-]{2,}", ((c["title"]+" ")*2+" ".join(s["text"] for s in c["sentences"])).lower())
        cnt = Counter(w.lower() for w in words)
        counts[c["pmid"]] = cnt
        df.update(cnt.keys())
        groups[c["primary_theme"]].append(c)
    vectors = {p:unit({w:(1+math.log(n))*math.log((len(cards)+1)/df[w])
                   for w,n in cnt.items() if 2<=df[w]<=.32*len(cards)})
               for p,cnt in counts.items()}
    labels, pairs = {}, []
    for theme, group in sorted(groups.items()):
        group.sort(key=lambda c:sha(encode([6006,c["pmid"]])))
        xs = [vectors[c["pmid"]] for c in group]
        centers = [xs[0]]
        for _ in range(1,math.ceil(len(xs)/16)):
            centers.append(min(xs,key=lambda x:max(sim(x,v) for v in centers)))
        last = None
        for _ in range(25):
            ids = [max(range(len(centers)),key=lambda i:sim(x,centers[i])) for x in xs]
            if ids==last:
                break
            last = ids
            sums = [Counter() for _ in centers]
            for i,x in zip(ids,xs):
                sums[i].update(x)
            centers = [unit(v) for v in sums]
        for c,i,x in zip(group,ids,xs):
            name = f"{theme}-{i+1}"
            c.update(cluster=name, centrality=round(sim(x,centers[i]),5))
            labels[name] = [w for w,_ in Counter(centers[i]).most_common(6)]
        for a,b in combinations(group,2):
            if a["study_system"]!=b["study_system"] or a["family_id"]==b["family_id"]:
                continue
            va,vb = vectors[a["pmid"]],vectors[b["pmid"]]
            score = sim(va,vb)
            if score>=.13:
                pairs.append(dict(theme=theme,first=a["pmid"],second=b["pmid"],cosine=round(score,4),
                    terms=sorted(va.keys() & vb.keys(),key=lambda w:(-va[w]*vb[w],w))[:8],
                    null_asymmetry=bool(a["null_result_signal"])!=bool(b["null_result_signal"]),
                    population="",exposure="",comparator="",outcome="",time="",direction="",
                    uncertainty="",decision="review_required"))
    return labels, sorted(pairs,key=lambda x:-x["cosine"])


def bundle(cards):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer,"w") as archive:
        archive.writestr(zipfile.ZipInfo("cards.json"),encode(cards),compress_type=zipfile.ZIP_DEFLATED)
    return buffer.getvalue()


def verify(cards):
    release = read(MANIFEST)["corpus_release"]
    require([c["pmid"] for c in cards]==sorted(release["main_pmids"]) and len(cards)==300,"Frozen set")
    for c in cards:
        require(c["paper_id"]=="B0:"+c["pmid"] and sha(encode(c["original_abstract"]))==c["source_sha256"],"Source")
        for i,s in enumerate(c["sentences"],1):
            part=c["original_abstract"][s["section"]]
            require(s["sid"]==f"{c['paper_id']}:S{i:02}" and
                    s.get("label")==part.get("label") and part["text"][s["start"]:s["end"]]==s["text"],"Offsets")
        require("".join("".join(s["text"].split()) for s in c["sentences"])==
                "".join("".join(t["text"].split()) for t in c["original_abstract"]),"Missing text")


def stats(cards):
    def matrix(field):
        return {k:dict(Counter(c["primary_theme"] for c in cards if c[field]==k))
                for k in sorted({c[field] for c in cards})}
    years=matrix("publication_year")
    structure=Counter()
    for c in cards:
        labels=" ".join(s["label"] or "" for s in c["sentences"]).strip()
        inline=sum(bool(re.match(r"^\s*(Background|Objective|Aims?|Methods?|Results?|Conclusions?|Design|Setting|Participants|Findings|Introduction|Purpose)\s*[:.]",s["text"],re.I)) for s in c["sentences"])
        mr=re.search("method|design|patients|participants|subjects|setting|material|population|intervention|measure|procedure",labels,re.I) and re.search("result|finding|outcome",labels,re.I)
        structure["MR" if mr else "other" if labels else "inline" if inline>=2 else "unstructured"]+=1
    return dict(structure=structure,years=years,systems=matrix("study_system"),
        percentages={y:{k:round(100*m.get(k,0)/sum(m.values()),2) for k in SECTIONS} for y,m in years.items()},
        overlaps=Counter("/".join(p) for c in cards for p in combinations(sorted([c["primary_theme"]]+c["secondary_themes"]),2)),
        labels=Counter(len(c["secondary_themes"])+1 for c in cards),
        themes=Counter(c["primary_theme"] for c in cards),clusters=Counter(c["cluster"] for c in cards),
        review=Counter(f for c in cards for f in c["review_flags"]),
        flagged=sum(bool(c["review_flags"]) for c in cards),
        null=sum(bool(c["null_result_signal"]) for c in cards),
        uncertainty=sum(bool(c["uncertainty_signal"]) for c in cards),
        families=len({c["family_id"] for c in cards}),
        words=sum(len(s["text"].split()) for c in cards for s in c["sentences"]),
        sentences=sum(len(c["sentences"]) for c in cards))


def build(root):
    manifest=read(MANIFEST)
    cfg=read(CONFIG)
    rows,_=select(manifest,cfg)
    info=manifest["corpus_release"]["artifacts"]["main"]
    cards=[]
    digest=__import__("hashlib").sha256()
    with (root/info["path"].replace("\\","/")).open("rb") as fp:
        for number,line in enumerate(fp,1):
            digest.update(line)
            record=json.loads(line)
            md=record["metadata"]
            d=make_document(record,rows[md["pmid"]],"B0")
            cards.append(card(d,md,cfg["themes"],dict(file_sha256=info["sha256"],line=number,
                         record_sha256=sha(line),path="metadata.abstract")))
    require(digest.hexdigest()==info["sha256"],"Source changed")
    cards.sort(key=lambda x:x["pmid"])
    verify(cards)
    labels,pairs=cluster(cards)
    summary=stats(cards)
    summary.update(terms=labels,pair_candidates=len(pairs))
    LOCAL.mkdir(parents=True,exist_ok=True)
    if pairs:
        atomic(LOCAL/"task_b_pairs.csv",csv_bytes(pairs))
    review=[{k:c[k] for k in ("pmid","title","primary_theme","secondary_themes","study_system","study_type",
            "review_flags","null_result_signal","uncertainty_signal","cluster")} | {"researcher_decision":""}
            for c in cards if c["review_flags"]]
    if review:
        atomic(LOCAL/"task_b_classification_review.csv",csv_bytes(review))
    atomic(LOCAL/"task_b_distribution.json",encode(summary))
    raw=bundle(cards)
    atomic(LOCAL/BUNDLE,raw)
    print(sha(raw),len(raw),summary["themes"],summary["review"])


if __name__=="__main__":
    build(Path(sys.argv[1]))
