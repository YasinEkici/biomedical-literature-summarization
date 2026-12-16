"""Offline B0-v4 source lock. Prior generations never enter a section prompt."""
import csv
import json
import zipfile
from collections import Counter
from pathlib import Path

from src.task_b_compare import BUNDLE, CONFIG, RETRY, packets, messages
from src.task_b_compare_review import ROOT, analyse, sentences
from src.task_b_delivery import load, read, sha, encode, require

OUT = ROOT.parent / "final"
TARGET = Path("configs/plan006_task_b_final.json")
BASE = "8ecb3557160348a338d115bffe602a6324098919"


def upstream(idx):
    cfg = read(CONFIG)
    bundle = ROOT / BUNDLE
    share = ROOT / "plan006-compare-share.zip"
    require(sha(bundle.read_bytes()) == cfg["bundle_sha256"], "compare input")
    with zipfile.ZipFile(bundle) as z:
        data = json.loads(z.read("input.json"))
    require(sha(share.read_bytes())=="c6ad105bdd52d7dc4417df207b4f3347dc919954dfdefedfc9daaf9742f757ba",
            "Changed comparison archive")
    with zipfile.ZipFile(share) as z:
        hashes = json.loads(z.read("checksums.json"))
        require(len(z.namelist()) == len(set(z.namelist())) and
                set(z.namelist()) == set(hashes) | {"checksums.json"}, "inventory")
        rows = {}
        for k, h in hashes.items():
            require(sha(z.read(k)) == h, "zip hash")
            if k != "notebook.json":
                obj = json.loads(z.read(k))
                require(sha(encode(obj["data"])) == obj["sha256"], "snapshot")
                rows[k] = obj["data"]
    state = rows["state.json"]
    require(state["config"] == cfg and state["commit"] == BASE and
            sha(encode(state["assets"])) == cfg["assets_hash"], "compare identity")
    exposure, counts = {}, {}
    for arm, run in cfg["runs"].items():
        folder = run + "/"
        manifest = rows[folder+"manifest.json"]
        require(manifest["packets"] == data[arm] and sha(encode(data[arm])) == cfg["manifests"][arm],
                "source manifest")
        seen = set()
        for key, group in packets(data, arm):
            label = "main" if arm == "v2" else key[0]
            count = counts.setdefault(label, Counter())
            ids = [c["local"] for c in group]
            require(all(idx[p]["original_abstract"] == c["original_abstract"] and
                        idx[p]["sentences"] == c["sentences"] for p,c in zip(ids,group)), "source")
            for n in (0,1):
                call = key+"-"+str(n)
                b = rows[folder+"batch-"+call+".json"]
                seen.add(call)
                size = manifest["sizes"][call]
                chat = "".join("<|im_start|>"+m["role"]+"\n"+m["content"]+"<|im_end|>\n"
                               for m in messages(cfg,group,bool(n)))+"<|im_start|>assistant\n"
                require(sha(chat.encode())==size["chat_sha256"],"Unexpected comparison prompt")
                require(b["identity"] == state["identity"] and b["ids"] == ids and b["key"] == call
                        and b["manifest_hash"] == cfg["manifests"][arm] and b["run_id"] == run
                        and b["prompt_hash"] == sha(encode([cfg["system"],cfg["user"],RETRY]))
                        and b["config_hash"] == sha(encode(cfg)) and b["input_tokens"] == size["tokens"]
                        and b["chat_sha256"] == size["chat_sha256"] and size["fits"]
                        and b["status"] != "oom", "binding")
                tags = analyse(b["raw"], group)["strict"]
                count["retry" if n else "initial"] += 1
                if not n:
                    count["at_cap"] += int(b["at_cap"])
                    count["review"] += int(b["status"] == "review")
                    count["joint_sentences"] += sum(analyse(t,group)["sources"] > 1 for t in sentences(b["raw"]))
                if arm == "v2":
                    for p in ids:
                        if not n:
                            require(p not in exposure,"duplicate")
                            exposure[p] = dict(packet=key, source_hash=sha(encode(idx[p]["original_abstract"])))
                        exposure[p][call] = sorted({t for t in tags if t.startswith(p+":")})
                if not b["errors"] or "abstain" in b["errors"]:
                    break
        require(set(rows[folder+"progress.json"]["completed"]) == seen, "progress")
    require(set(exposure) == set(idx) and len(idx) == 300, "assessment coverage")
    return dict(exposure=exposure, counts=counts, ledger=state["used_cu"], share=sha(share.read_bytes()))


def build():
    idx = load()[0]
    prior = upstream(idx)
    print(prior["counts"], prior["ledger"])
    screen = list(csv.DictReader((ROOT/"screen.csv").open(encoding="utf-8-sig")))
    specs = [
        ("Introduction",45,"LIMIT STAT"),
        ("Molecular Mechanisms and Preclinical Evidence",135,"C15 C07 C09 C12 N136.4"),
        ("Clinical Phenotypes and Disease Progression",120,"C04 C13 C16 N44.10 F208.10 G254.12"),
        ("Treatment, Neuromodulation and Rehabilitation",150,"C03 C05 C06 C11 N276.10 F219.7"),
        ("Diagnosis, Biomarkers and Computational Methods",125,"C10 C14 C01 N142.7 F73.6.7 G284.11+300.13.15"),
        ("Epidemiology, Research Trends and Evidence Gaps",145,"C02 C08 N257.11 STAT LIMIT G259.15"),
        ("Conclusion",40,"G166.12 LIMIT")]
    sections, focus = [], []
    for i,(title,words,spec) in enumerate(specs):
        slots = {}
        for j,x in enumerate(spec.split()):
            kind, question, hints = x, "", {}
            if x.startswith("C"):
                rec = next(r for r in screen if r["key"] == x)
                kind, question, items = "COMPARE",rec["question"],rec["agent_evidence"].split()
            elif x in ("LIMIT","STAT"):
                items = []
            else:
                kind = dict(N="NULL",F="FINDING",G="GAP")[x[0]]
                items = x[1:].split("+")
            for item in items:
                num,*ns = map(int,item.split("."))
                p = f"P{num:03}"
                hints[p] = [idx[p]["sentences"][n-1]["sid"].split(":")[-1] for n in ns]
                focus.append(p)
            slots[chr(65+j)] = dict(kind=kind, question=question, hints=hints)
        sections.append(dict(key=f"s{i}",title=title,words=words,slots=slots))
    print(len(focus),len(set(idx[p]["family_id"] for p in focus)),Counter(idx[p]["primary_theme"] for p in focus))
    require(len(set(focus)) == len(focus) == len({idx[p]["family_id"] for p in focus}),"family")
    stats = {}
    for year in [2023,2024,2025,2026]:
        cohort = [c for c in idx.values() if int(c["publication_year"]) == year]
        den = sorted(c["pmid"] for c in cohort)
        for theme in sorted({c["primary_theme"] for c in idx.values()}):
            num = sorted(c["pmid"] for c in cohort if c["primary_theme"] == theme)
            stats[f"{year}-{theme}"] = dict(numerator=num,denominator=den,
                value=f"{len(num)}/{len(den)} ({100*len(num)/len(den):.2f}%)")
    cards = idx
    with zipfile.ZipFile(ROOT/BUNDLE) as z:
        assessment = json.loads(z.read("input.json"))["v2"]
    require(Counter(p for b in assessment for p in b["ids"]) == Counter(idx.keys()),"partition")
    require([len(stats[str(y)+"-genetics"]["denominator"]) for y in range(2023,2027)]==[75,71,75,79],"years")
    coverage = {p:dict(pmid=c["pmid"],theme=c["primary_theme"],family=c["family_id"],
                reason="screened pair or anchored result/limitation" if p in focus else "outside focal slots",
                planned=p in focus, **prior["exposure"][p]) for p,c in idx.items()}
    data = dict(cards=cards,assessment=assessment,screen=[r for r in screen if r["key"].startswith("C")], sections=sections, stats=stats, coverage=coverage,
                compare={k:v for k,v in prior.items() if k!="exposure"})
    OUT.mkdir(exist_ok=True)
    dest = OUT/"plan006-b0-v4-input.zip"
    with zipfile.ZipFile(dest,"w") as z:
        z.writestr(zipfile.ZipInfo("input.json"),encode(data),compress_type=zipfile.ZIP_DEFLATED)
    cfg = {k:v for k,v in read(CONFIG).items() if k in ("seed","model","assets_hash","offline","output","budget_cu")}
    cfg.update(run_id="plan006-b0-v4-final",input=10240,prior=round(prior["ledger"]+.0005,3),
               bundle_sha256=sha(dest.read_bytes()),automatic_retries=1,
               decoding=dict(do_sample=False,num_beams=1,repetition_penalty=1.05,quantization="NF4"),
               targets=dict(initial_supported_cited=.90,comparison_sections=3,null_if_five=4,
                   valid_links=1,provenance=1,critical=0,unsupported=0,false_comparison=0,
                   words=[500,1000],preferred=[700,850]),
               metrics="genuine_comparison false_comparison claim_support citation_completeness citation_correctness numerical_consistency context_preservation population_preservation null_preservation contradiction_preservation trend_validity gap_validity thematic_coverage source_coverage repetition provenance intervention".split())
    TARGET.write_bytes((json.dumps(cfg,indent=2)+"\n").encode())
    print(dest,dest.stat().st_size,cfg["bundle_sha256"])


if __name__ == "__main__":
    build()
