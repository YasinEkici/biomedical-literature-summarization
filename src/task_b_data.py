"""Plan 006: offline source preparation. Only the ten pilot abstracts enter the GPU bundle."""
import hashlib
import io
import json
import math
import re
import zipfile
from collections import Counter
from pathlib import Path

CONFIG = Path("configs/plan006_task_b.json")
MANIFEST = Path("results/feasibility/plan003_acquisition.json")
SAMPLE = Path("results/plan006/task_b_b1_sample.json")
LOCAL = Path("runs/plan006")
BUNDLE = "plan006-pilot-input.zip"


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def select(manifest, cfg):
    r = manifest["corpus_release"]
    groups = [r[k] for k in ("main_pmids", "pilot_pmids", "accepted_reserve_pmids")]
    require([len(g) for g in groups] == [300, 10, 7] and len(set(sum(groups, []))) == 317,
            "Release overlap or count")
    rows = {x["pmid"]: x for x in manifest["records"] if x["pmid"] in sum(groups, [])}
    require(len(rows) == 317 and not r["direct_exposure_overlap"], "Missing or exposed record")
    for role, group in zip(("main", "pilot", "accepted_reserve"), groups):
        for p in group:
            x = rows[p]
            require(x["corpus_role"] == role and x["study_family"] and x["corpus_acceptance"]["accepted"],
                    f"Role/family/acceptance {p}")
    for edge in manifest["family_evidence"]["strong_edges"]:
        a, b = edge["a"], edge["b"]
        if a in rows and b in rows:
            require(rows[a]["study_family"] == rows[b]["study_family"], "Inconsistent family")
    main, pilot, _ = groups
    require(not {rows[p]["study_family"] for p in main} & {rows[p]["study_family"] for p in pilot},
            "Pilot family overlap")
    used, sample = set(), []
    for year in range(2023, 2027):
        pool = sorted((rows[p] for p in main if int(rows[p]["year"]) == year),
                      key=lambda x: (x["acceptance_audit"]["body_words"], x["pmid"]))
        # One keyed draw per within-year body-length decile. No OOF input.
        n = cfg["b1"]["per_year"]
        for i in range(n):
            block = pool[i*len(pool)//n:(i+1)*len(pool)//n]
            chosen = min((x for x in block if x["study_family"] not in used),
                         key=lambda x: sha(encode([cfg["seed"], year, i, x["pmid"]])))
            used.add(chosen["study_family"])
            sample.append(dict(year=year, decile=i+1, pmid=chosen["pmid"], family=chosen["study_family"]))
    require(len(used) == len(sample) == 40, "B1 count")
    return rows, dict(seed=cfg["seed"], **cfg["b1"], sample=sample,
                      pmids_sha256=sha(encode([x["pmid"] for x in sample])))


def segment(text, key):
    """Character offsets refer to the unchanged section, including Unicode whitespace."""
    start = 0
    for m in re.finditer(r"""[.!?]+["'’”)]*(?=\s+|[A-Z][a-z]+:)|\Z""", text):
        if m.start() < len(text) and re.search(
                r"(?i)\b(?:e\.g|i\.e|i\.p|vs|dr|fig|al|no|et al|u\.s)\.[)]?$", text[:m.end()]):
            continue
        chunk = text[start:m.end()]
        if chunk.strip():
            pos = start + len(chunk) - len(chunk.lstrip())
            yield dict(section=key, start=pos, end=pos+len(chunk.strip()), text=chunk.strip())
        start = m.end()


def make_document(record, row, namespace):
    md = record["metadata"]
    require(md["pmid"] == row["pmid"] and record["subset_role"] == row["corpus_role"],
            "Document identity")
    paper = namespace + ":" + md["pmid"]
    sentences = []
    for i, part in enumerate(md["abstract"]):
        text = part["text"]
        parts = list(segment(text, i))
        require("".join(text.split()) == "".join("".join(x["text"].split()) for x in parts),
                "Sentence loss")
        for span in parts:
            require(text[span["start"]:span["end"]] == span["text"], "Bad offsets")
            sentences.append(dict(sid=f"{paper}:S{len(sentences)+1:02}", label=part.get("label"), **span))
    require(sentences, "Empty abstract")
    return dict(paper_id=paper, pmid=md["pmid"], year=int(row["year"]), family=row["study_family"],
                source_sha256=sha(encode(md["abstract"])), sentences=sentences)


def thematic(docs, themes):
    # Fit separately for pilot and main. Prefix dictionary and IDF-weighted lexical audit.
    counts = [Counter(w for w in re.findall("[a-z]+", " ".join(s["text"] for s in d["sentences"]).lower()))
              for d in docs]
    df = Counter(w for c in counts for w in c)
    for doc, words in zip(docs, counts):
        scores = {}
        for label, prefixes in themes.items():
            hits = [w for w in words if any(w.startswith(p) if len(p) > 4 else w == p for p in prefixes)]
            if hits:
                scores[label] = round(sum((1+math.log(words[w])) *
                                      (1+math.log((1+len(docs))/(1+df[w]))) for w in hits), 4)
        doc["lexical_scores"] = scores
        doc["theme_candidates"] = sorted(scores, key=lambda k: (-scores[k], k))[:3] or ["unknown"]


def prepare(root, cfg):
    manifest = read(MANIFEST)
    release = manifest["corpus_release"]
    rows, sample = select(manifest, cfg)
    out = {}
    for role, prefix in [("main", "B0"), ("pilot", "DEV")]:
        info = release["artifacts"][role]
        path = root / info["path"].replace("\\", "/")
        docs = []
        with path.open("rb") as fp:
            digest = hashlib.sha256()
            for line in fp:
                digest.update(line)
                record = json.loads(line)
                docs.append(make_document(record, rows[record["metadata"]["pmid"]], prefix))
        require(digest.hexdigest() == info["sha256"], "Frozen source changed")
        require(sorted(d["pmid"] for d in docs) == sorted(release[role+"_pmids"]), "Source IDs")
        thematic(docs, cfg["themes"])
        out[role] = docs
    return out, sample


def pack(docs):
    payload = encode(docs)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        item = zipfile.ZipInfo("task_b_pilot.json")
        item.create_system = 3
        z.writestr(item, payload)
    return buf.getvalue()


def unpack(data, cfg):
    require(sha(data) == cfg["bundle_sha256"], "Wrong input SHA")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        require(z.namelist() == ["task_b_pilot.json"], "Unexpected file")
        docs = json.loads(z.read("task_b_pilot.json"))
    require(len(docs) == 10 and len({d["pmid"] for d in docs}) == 10 and
            all(d["paper_id"] == "DEV:"+d["pmid"] for d in docs), "Pilot only")
    return docs


def build(root):
    cfg = read(CONFIG)
    docs, sample = prepare(root, cfg)
    data = pack(docs["pilot"])
    unpack(data, cfg)
    require(read(SAMPLE) == sample, "Frozen B1 changed")
    LOCAL.mkdir(exist_ok=True, parents=True)
    for name, content in [(BUNDLE, data), ("task_b_main.jsonl", b"".join(encode(x)+b"\n" for x in docs["main"]))]:
        dest = LOCAL/name
        if dest.exists():
            require(dest.read_bytes() == content, "Existing artifact differs")
        else:
            dest.write_bytes(content)
    return docs


if __name__ == "__main__":
    import sys
    build(Path(sys.argv[1]))
