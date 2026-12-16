"""Offline S3 diagnostic only. The selection stage has no access to the reference."""
import json
import re
import zipfile
from collections import Counter
from src.task_b_data import BUNDLE, LOCAL, CONFIG, require, read, sha, unpack
from src.task_b_evidence import REF, resolve

# S3 post-hoc context ablation. No reference, theme or PMID-specific selection.
_SECTION = re.compile(r"^\s*(methods?|materials and methods|design|participants?|"
                      r"results?|findings|outcomes?|conclusions?|discussion|background|"
                      r"objectives?)\s*:", re.I)
_POPULATION = re.compile(r"\b(?:cohort|population|participants?|patients?|subjects?|"
                         r"adults?|controls?|mice|mouse|rats?|rodents?|flies|drosophila|"
                         r"animal[s]?|cell lines?|in vitro|in vivo)\b", re.I)


def context_variants(doc, findings):
    """Return ordered source IDs. A/B include selections, C/D are independent."""
    selected = {s["sid"] for f in findings for s in resolve(doc, f["evidence_sentence_ids"])}
    all_ids = [s["sid"] for s in doc["sentences"]]
    require(len(set(all_ids)) == len(all_ids) and all_ids, "invalid source IDs")
    section = ""
    previous = None
    context, results = set(), set()
    for s in doc["sentences"]:
        if s["section"] != previous:
            section = (s.get("label") or "").strip().lower().rstrip(":")
            previous = s["section"]
        marker = _SECTION.match(s["text"])
        if marker:
            section = marker[1].lower()
        if section.startswith(("method", "materials", "design", "participant")) or _POPULATION.search(s["text"]):
            context.add(s["sid"])
        if section.startswith(("result", "finding", "outcome")):
            results.add(s["sid"])
    # Missing explicit result boundary: preserve original abstract for review.
    core = context | results if results else set(all_ids)
    return {name: [sid for sid in all_ids if sid in ids] for name, ids in
            (("V3", selected), ("A", selected | context), ("B", selected | core),
             ("C", core), ("D", set(all_ids)))}

def audit():
    data=(LOCAL/"plan006-ids-v3-share.zip").read_bytes()
    require(sha(data)=="6e8c2ffdbf90cb653eec4eb8e6653b7afa15a718f022da55dc3aaf2313963093","V3 changed")
    import io
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        selected=json.loads(z.read("ids-report.json"))["data"]["selected"]
    docs=unpack((LOCAL/BUNDLE).read_bytes(),read(CONFIG))
    variants=[context_variants(d,x["findings"]) for d,x in zip(docs,selected,strict=True)]
    # Agent context bindings for scoring only. No selector is fit to these units.
    units=read(REF)["units"]
    need={6:[5],7:[1],10:[7],11:[7],13:[10],16:[6],17:[6],18:[5],20:[4],21:[4]}
    scores={k:Counter() for k in variants[0]}
    for d,v in zip(docs,variants):
        for k,ids in v.items():
            a=scores[k]
            a["sentences"]+=len(ids)
            a["lexical"]+=sum(len(re.findall(r"\w+|[^\w\s]",s["text"])) for s in resolve(d,ids))
            for i,u in enumerate(units,1):
                if u["pmid"]==d["pmid"] and set(u["sids"])<=set(ids):
                    a["result"]+=1
                    a["context"]+=all(f"{d['paper_id']}:S{n:02}" in ids for n in need.get(i,[]))
    return scores


if __name__=="__main__":
    print(audit())
