"""Plan 005 (Task A) reproducible delivery package (local, git-ignored output; nothing is sent anywhere).

Content: queries and counts with dates, corpus manifest with identifiers, license and attribution, the cleaned
redistributable dataset (CC BY / CC0 records only, e-mail addresses removed), configs and fold manifest, OOF
predictions per system, sample outputs, result tables and figures, the Task A code at the given Git commit,
run instructions, a manifest and SHA-256 sums. Excluded: raw XML/API responses, model weights and checkpoints,
caches, credentials and the NCBI contact address, Plan 006 material.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import zipfile

ALLOWED_LICENSES = ('CC BY 4.0', 'CC BY 3.0', 'CC BY 2.0', 'CC0 1.0')
EMAIL = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')
RESERVED = re.compile(r'@(example\.(com|org|net|invalid)|[A-Za-z0-9.-]+\.(invalid|test|example))$', re.I)  # RFC 2606 test addresses
SECRET_PATTERNS = (re.compile(r'api[_-]?key\s*[=:]\s*["\']?[A-Za-z0-9]{16,}', re.I), re.compile(r'NCBI_EMAIL\s*=\s*\S+@'),
                   re.compile(r'(ghp|gho|github_pat)_[A-Za-z0-9_]{20,}'), re.compile(r'hf_[A-Za-z0-9]{30,}'), re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----'))
CODE_PATHS = ('src/', 'configs/', 'notebooks/', 'tests/', 'scripts/', 'pyproject.toml', 'uv.lock', 'README.md', 'AGENTS.md', '.gitattributes', '.gitignore')
SAMPLE_SYSTEMS = ('E0', 'E1', 'G0', 'G1', 'G2', 'G2-alt', 'L0', 'L1')


def flatten(node):
    if isinstance(node, list): return ' '.join(flatten(n) for n in node)
    if not isinstance(node, dict): return ''
    return ' '.join(x for x in (node.get('text') or '', flatten(node.get('children') or []), node.get('tail') or '') if x).strip()


def redact(text):
    return EMAIL.sub('[e-mail removed]', text or '')


def records(path):
    with Path(path).open(encoding='utf8') as f:
        for line in f:
            if line.strip(): yield json.loads(line)


def write_jsonl(path, rows):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with Path(path).open('w', encoding='utf8') as f:
        for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')


def write_csv(path, rows):
    rows = list(rows); Path(path).parent.mkdir(parents=True, exist_ok=True)
    cols = []
    for r in rows:
        for k in r:
            if k not in cols: cols.append(k)
    with Path(path).open('w', encoding='utf8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator='\n'); w.writeheader(); w.writerows(rows)


def sensitive_hits(root):
    """Paths with an e-mail address or a credential-like string (the package must have none)."""
    hits = []
    for p in sorted(Path(root).rglob('*')):
        if not p.is_file() or p.suffix.lower() in ('.png', '.zip'): continue
        text = p.read_text(encoding='utf8', errors='ignore')
        emails = [e for e in EMAIL.findall(text) if not RESERVED.search(e)]
        if emails or any(s.search(text) for s in SECRET_PATTERNS): hits.append(str(p.relative_to(root)))
    return hits


def corpus(processed, clean_dir, acq, out):
    from src.task_a_report import license_of
    rel = acq['corpus_release']; year = {r['pmid']: r.get('year') for r in acq['records']}
    role = {**{p: 'main' for p in rel['main_pmids']}, **{p: 'pilot' for p in rel['pilot_pmids']}}
    clean = {}
    for name in ('main_clean.jsonl', 'pilot_clean.jsonl'):
        for c in records(Path(clean_dir) / name): clean[c['pmid']] = c
    manifest, data, redactions, skipped = [], [], 0, []
    for name in ('main.jsonl', 'pilot.jsonl'):
        for rec in records(Path(processed) / name):
            m = rec['metadata']; pm = m['pmid']; lic = license_of(rec)
            perm = flatten(rec['structured_jats'].get('article_permissions') or [])
            authors = '; '.join(' '.join(x for x in (a.get('ForeName'), a.get('LastName')) if x) or a.get('CollectiveName', '') for a in m['authors'])
            row = {'pmid': pm, 'pmcid': m['pmcid'], 'doi': m['doi'], 'role': role[pm], 'year': year.get(pm), 'sampling_frame': rec['source'].get('query_frame'),
                   'license': lic, 'journal': m['journal'], 'title': m['title'], 'authors': authors, 'source_url': m['source_url'],
                   'pmc_url': f"https://pmc.ncbi.nlm.nih.gov/articles/{m['pmcid']}/", 'retrieved_at_utc': rec['source'].get('retrieved_at_utc'),
                   'attribution': f"{authors}. {m['title']} {m['journal']}. doi:{m['doi']}. {lic}."}
            manifest.append(row)
            if lic not in ALLOWED_LICENSES: skipped.append(pm); continue
            blocks = []
            for b in clean[pm]['blocks']:
                t = redact(b['text']); redactions += t != b['text']
                blocks.append({'block_id': b['block_id'], 'kind': b['kind'], 'sections': b.get('sections'), 'text': t})
            abstract = ' '.join(f"{(x.get('label') or '').strip()}: {x['text']}".strip(': ') for x in m['abstract']) if isinstance(m['abstract'], list) else m['abstract']
            data.append({'pmid': pm, 'pmcid': m['pmcid'], 'doi': m['doi'], 'role': role[pm], 'license': lic, 'permissions_statement': redact(perm),
                         'attribution': row['attribution'], 'title': m['title'], 'author_abstract_reference': redact(abstract),
                         'clean_body_blocks': blocks, 'note': 'Abstract, keywords and other target fields are excluded from clean_body_blocks (D-016).'})
    write_csv(out / 'corpus' / 'corpus_manifest.csv', manifest)
    write_csv(out / 'corpus' / 'pmid_lists.csv', [{'pmid': p, 'role': r} for r, ps in (('main', rel['main_pmids']), ('pilot', rel['pilot_pmids']), ('reserve_unused', rel['accepted_reserve_pmids'])) for p in ps])
    write_jsonl(out / 'data' / 'task_a_clean_dataset.jsonl', data)
    return {'records': len(manifest), 'redistributed': len(data), 'skipped_non_open_license': skipped, 'blocks_with_email_removed': redactions}


def predictions(data_dir, durable, out):
    from src.task_a_eval import collect
    from src.task_a_train import load_bundle
    b = load_bundle(data_dir); keys = collect(b, durable, data_dir); n = {}
    for (system, seed), rows in sorted(keys.items(), key=lambda kv: (kv[0][0], str(kv[0][1]))):
        name = f"{system}{'' if seed is None else '-' + str(seed)}"
        write_jsonl(out / 'predictions' / f'{name}.jsonl', [{'system': system, 'seed': seed, 'pmid': r['pmid'], 'fold': r['fold'], 'text': r['text'],
                                                            'generated_tokens': r.get('generated_tokens'), 'cap_reached': r.get('cap_reached'),
                                                            'ended_with_eos': r.get('ended_with_eos')} for r in sorted(rows, key=lambda x: x['pmid'])])
        n[name] = len(rows)
    return b, keys, n


def samples(b, keys, out, k=5):
    """First k test PMIDs of fold 1 (fixed order), every system; trained arms show seed 23."""
    pmids = sorted(b['splits']['folds'][0]['test'])[:k]
    pick = {s: next(v for (sy, sd), v in keys.items() if sy == s and sd in (None, 23, 'new1024')) for s in SAMPLE_SYSTEMS}
    lines = ['# Sample outputs (Task A, out-of-fold test)', '', 'Fixed selection: first five fold-1 test PMIDs by PMID order; trained FLAN arms seed 23. '
             'Generated text is unedited. Not medical advice; outputs may contain errors.', '']
    for pm in pmids:
        lines += [f'## PMID {pm}', '', f"**Author abstract (reference):** {redact(b['targets'][pm]['text'])}", '']
        for s in SAMPLE_SYSTEMS:
            r = next(x for x in pick[s] if x['pmid'] == pm)
            lines += [f'**{s}:** {redact(r["text"])}', '']
    (out / 'samples').mkdir(parents=True, exist_ok=True)
    (out / 'samples' / 'sample_outputs.md').write_text('\n'.join(lines), encoding='utf8')
    return pmids


REPRODUCE = """# Task A — how to reproduce (Plan 005)

Environment: Python 3.11+, uv (`pyproject.toml` + single `uv.lock`). GPU work ran on Google Colab NVIDIA L4.

1. `uv sync --group pilot`
2. Corpus (already collected; re-collection needs an NCBI contact address in the `NCBI_EMAIL` environment variable and
   optionally `NCBI_API_KEY`; never commit them). Queries, counts and dates: `queries/`. Identifiers and licenses: `corpus/`.
3. Cleaned dataset used for modelling: `data/task_a_clean_dataset.jsonl` (CC BY / CC0 records, attribution included).
4. Model inputs, splits and the Colab bundle: `uv run --group pilot python -m src.task_a_data ...` (see `code/docs` in the
   repository plan `docs/exec-plans/active/005-task-a-training-evaluation.md`, sections S0–S2).
5. Training, HPO, decoding and Qwen inference: notebook `code/notebooks/` with `MODE=queue` / `qwen_main` on Colab (GPU).
6. Evaluation from stored predictions (CPU):
   `uv run --group pilot python -m src.task_a_eval --data-dir data/processed/plan005 --durable-dir runs/plan005-main/plan005-share-qwen --output runs/plan005-main/eval --results results/plan005 --clean-dir data/processed/plan004`
7. Post-hoc compression and report tables/figures (CPU):
   `uv run --group pilot python -m src.task_a_posthoc` and `uv run --group pilot python -m src.task_a_report`
8. Failure review screen and researcher tables:
   `uv run --group pilot python -m src.task_a_review build --draft <agent_draft.json>` then
   `uv run --group pilot python -m src.task_a_review summarize --decisions <export.json> --draft <agent_draft.json>`
9. Tests: `uv run --group pilot python -m unittest discover -s tests`

Model weights are not included (FLAN-T5-base and Qwen2.5-7B-Instruct are public on Hugging Face at the revisions in
`code/configs/plan005_task_a.json`; fine-tuned full-FT weights were deleted after OOF, LoRA adapters are kept on Drive).
"""


def build(a):
    out = Path(a.out)
    if out.exists(): shutil.rmtree(out)
    out.mkdir(parents=True)
    acq = json.loads(Path(a.acquisition).read_text(encoding='utf8'))
    for name in ('T01a_query_frames.csv', 'T01b_acquisition_stages.csv'):
        shutil.copy(Path(a.results) / 'report_tables' / name, (out / 'queries').mkdir(parents=True, exist_ok=True) or out / 'queries' / name)
    info = {'corpus': corpus(a.processed, a.clean_dir, acq, out)}
    b, keys, info['predictions'] = predictions(a.data_dir, a.durable_dir, out)
    info['sample_pmids'] = samples(b, keys, out)
    (out / 'configs').mkdir()
    shutil.copy(a.config, out / 'configs' / Path(a.config).name)
    sp = b['splits']
    write_csv(out / 'configs' / 'fold_manifest.csv', [{'pmid': p, 'fold': f['fold'], 'part': part} for f in sp['folds'] for part in ('train', 'validation', 'test') for p in f.get(part, [])])
    (out / 'configs' / 'split_info.json').write_text(json.dumps({k: sp[k] for k in ('split_seed', 'split_sha256', 'balance_keys', 'near_duplicate_edges')} | {'groups': sp['groups']}, indent=1), encoding='utf8')
    shutil.copytree(a.results, out / 'results', ignore=shutil.ignore_patterns('__pycache__'))
    commit = subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True, check=True).stdout.strip()
    files = [f for f in subprocess.run(['git', 'ls-files'], capture_output=True, text=True, check=True).stdout.splitlines() if f.startswith(CODE_PATHS)]
    for f in files:
        dst = out / 'code' / f; dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(subprocess.run(['git', 'show', f'{commit}:{f}'], capture_output=True, check=True).stdout)
    (out / 'REPRODUCE.md').write_text(REPRODUCE, encoding='utf8')
    hits = sensitive_hits(out)
    if hits: raise RuntimeError(f'Sensitive content found, package refused: {hits[:10]}')
    sums = {str(p.relative_to(out)).replace('\\', '/'): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.rglob('*')) if p.is_file()}
    manifest = {'package': 'Plan 005 Task A delivery', 'code_commit': commit, 'files': len(sums), 'bytes': sum((out / k).stat().st_size for k in sums),
                'excluded': ['raw XML / API responses', 'model weights and checkpoints', 'caches', 'credentials and NCBI contact address', 'Plan 006 material',
                             'failure-review HTML and agent draft (researcher working files)'], 'sensitive_scan': 'no e-mail address or credential pattern found', **info}
    (out / 'MANIFEST.json').write_text(json.dumps(manifest, indent=1), encoding='utf8')
    (out / 'SHA256SUMS.txt').write_text(''.join(f'{h}  {k}\n' for k, h in sums.items()), encoding='utf8')
    if a.zip:
        z = out.with_suffix('.zip')
        with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
            for p in sorted(out.rglob('*')):
                if p.is_file(): zf.write(p, p.relative_to(out.parent))
        manifest['zip'] = str(z); manifest['zip_sha256'] = hashlib.sha256(z.read_bytes()).hexdigest()
    return manifest


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out', default='runs/plan005-main/delivery/task_a_package'); p.add_argument('--zip', action='store_true')
    p.add_argument('--results', default='results/plan005'); p.add_argument('--config', default='configs/plan005_task_a.json')
    p.add_argument('--acquisition', default='results/feasibility/plan003_acquisition.json'); p.add_argument('--processed', default='data/processed/plan003')
    p.add_argument('--clean-dir', default='data/processed/plan004'); p.add_argument('--data-dir', default='data/processed/plan005')
    p.add_argument('--durable-dir', default='runs/plan005-main/plan005-share-qwen')
    m = build(p.parse_args())
    print(json.dumps({k: v for k, v in m.items() if k not in ('excluded',)}, indent=1, default=str)[:3000])


if __name__ == '__main__':
    main()
