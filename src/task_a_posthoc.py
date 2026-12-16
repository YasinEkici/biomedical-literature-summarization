"""Plan 005 post-hoc compression and extractiveness (audit item R18). Locked scores are read, never rewritten.

Definitions (word = whitespace token, as the locked `words` column):
- fulltext_word_count: the cleaned, target-isolated article text (Plan 004 main_clean.jsonl, all blocks:
  body headings, paragraphs, lists, tables, figure captions and back-matter appendices; abstract, keywords
  and other isolated targets are already excluded upstream). Same text as the locked number-support chain.
- fulltext_narrative_word_count: sensitivity denominator, body paragraph/text/list blocks only.
- model_input_word_count: the scientific content the system received. FLAN R-main: the packed source
  lines (section labels and the article-derived abbreviation line included, the 8-word task prompt
  excluded). FLAN R-alt: the decoded 1024-token input minus the task prompt. Qwen: the user message
  (same line format) without the system instruction and chat template. Extractive E0/E1: they select
  from the whole cleaned article, so their input is the full text.
- ratio_to_fulltext / ratio_to_model_input / ratio_to_reference: prediction words over each denominator.
- ft_coverage / ft_density / ft_novel1 / ft_novel2: extractive fragment coverage and density
  (Grusky et al. 2018 greedy definition, identical to src.pilot_analysis.overlap) against the full text.

The locked `ratio_to_source`, `coverage` and `density` columns were computed against `model_input()` in
src/task_a_eval.py: for E0/E1 that is the system's own output (ratio 1.0, coverage 1.0 by construction),
for G2-alt it included the task prompt, for Qwen the system instruction and template. They are kept
unchanged in scores.jsonl and must not be reported as compression or extractiveness for E0/E1.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
import hashlib
import json
from pathlib import Path
import statistics as st

from src.pilot_analysis import tokens

PROMPT = 'Summarize the scientific article as an abstract: '
NARRATIVE = ('paragraph', 'text', 'list_item')
SYSTEMS = ('E0', 'E1', 'G0', 'G1', 'G2', 'G2-alt', 'L0', 'L1')
ROW_METRICS = ('fulltext_word_count', 'fulltext_narrative_word_count', 'model_input_word_count', 'reference_word_count',
               'prediction_word_count', 'ratio_to_fulltext', 'ratio_to_fulltext_narrative', 'ratio_to_model_input',
               'ratio_to_reference', 'input_share_of_fulltext', 'ft_coverage', 'ft_density', 'ft_novel1', 'ft_novel2')


class SuffixAutomaton:
    """Token-level suffix automaton: longest prefix of any sequence that occurs in the source, in O(match)."""

    def __init__(self, seq):
        self.next, self.link, self.len = [{}], [-1], [0]
        last = 0
        for c in seq:
            cur = len(self.len); self.next.append({}); self.link.append(0); self.len.append(self.len[last] + 1)
            p = last
            while p != -1 and c not in self.next[p]:
                self.next[p][c] = cur; p = self.link[p]
            if p != -1:
                q = self.next[p][c]
                if self.len[p] + 1 == self.len[q]: self.link[cur] = q
                else:
                    clone = len(self.len); self.next.append(dict(self.next[q])); self.link.append(self.link[q]); self.len.append(self.len[p] + 1)
                    while p != -1 and self.next[p].get(c) == q:
                        self.next[p][c] = clone; p = self.link[p]
                    self.link[q] = self.link[cur] = clone
            last = cur

    def match(self, y, i):
        s, k = 0, 0
        while i + k < len(y) and y[i + k] in self.next[s]:
            s = self.next[s][y[i + k]]; k += 1
        return k


def fragments(sam, y):
    """Same greedy walk as src.pilot_analysis.overlap: longest source fragment at each remaining position."""
    i = total = squares = 0
    while i < len(y):
        best = sam.match(y, i); total += best; squares += best * best; i += max(1, best)
    return total, squares


def extractiveness(src_tokens, sam, src_bigrams, text):
    y = tokens(text)
    if not y: return {'ft_coverage': None, 'ft_density': None, 'ft_novel1': None, 'ft_novel2': None}
    total, squares = fragments(sam, y)
    known1 = set(src_tokens); g2 = list(zip(y, y[1:]))
    return {'ft_coverage': total / len(y), 'ft_density': squares / len(y),
            'ft_novel1': sum(w not in known1 for w in y) / len(y),
            'ft_novel2': (sum(g not in src_bigrams for g in g2) / len(g2)) if g2 else None}


def words(text):
    return len((text or '').split())


def qwen_user(chat):
    """Article passages of a Qwen chat input (system instruction and template removed)."""
    start = chat.index('<|im_start|>user\n') + len('<|im_start|>user\n')
    return chat[start:chat.index('<|im_end|>', start)]


def scientific_input(b, r, system, fulltext):
    if r['representation'] == 'qwen': return qwen_user(b['qwen'][r['pmid']][system]['text'])
    if r['representation'] is None: return fulltext  # extractive: selection from the whole cleaned article
    rep = b['reps'][(r['pmid'], r['representation'])]
    if rep.get('source_lines'): return '\n'.join(rep['source_lines'])
    text = rep['input_text']
    if not text.startswith(PROMPT): raise ValueError(f"unexpected FLAN input prefix for {r['pmid']}")
    return text[len(PROMPT):]


def compute(data_dir, durable_dir, clean_dir, scores_path):
    from src.task_a_eval import collect
    from src.task_a_train import load_bundle, records
    b = load_bundle(data_dir); keys = collect(b, durable_dir, data_dir)
    clean = {c['pmid']: c for c in records(Path(clean_dir) / 'main_clean.jsonl')}
    locked = {(r['system'], r['seed'], r['pmid']): r for r in records(scores_path)}
    fold_of = {pm: f['fold'] for f in b['splits']['folds'] for pm in f['test']}
    cache = {}
    rows = []
    for (system, seed), rs in sorted(keys.items(), key=lambda kv: (kv[0][0], str(kv[0][1]))):
        for r in rs:
            pm = r['pmid']
            if pm not in cache:
                c = clean[pm]; full = '\n'.join(x['text'] for x in c['blocks'])
                narr = '\n'.join(x['text'] for x in c['blocks'] if x['kind'] in NARRATIVE and x['source_path'].startswith('/article[1]/body'))
                st_ = tokens(full); cache[pm] = (full, narr, st_, SuffixAutomaton(st_), set(zip(st_, st_[1:])))
            full, narr, src_tokens, sam, bigr = cache[pm]
            lk = locked[(system, seed, pm)]
            ref = b['targets'][pm]['text']; inp = scientific_input(b, r, system, full)
            pw, fw, nw, iw, rw = words(r['text']), words(full), words(narr), words(inp), words(ref)
            if pw != lk['words']: raise ValueError(f'prediction words differ from locked score for {(system, seed, pm)}')
            row = {'system': system, 'seed': seed, 'pmid': pm, 'fold': fold_of[pm], 'fulltext_word_count': fw,
                   'fulltext_narrative_word_count': nw, 'model_input_word_count': iw, 'reference_word_count': rw,
                   'prediction_word_count': pw, 'ratio_to_fulltext': pw / fw, 'ratio_to_fulltext_narrative': pw / max(1, nw),
                   'ratio_to_model_input': pw / max(1, iw), 'ratio_to_reference': pw / max(1, rw),
                   'input_share_of_fulltext': iw / fw, **extractiveness(src_tokens, sam, bigr, r['text']),
                   'locked_ratio_to_source': lk['ratio_to_source'], 'locked_coverage_vs_model_input': lk['coverage']}
            if abs(row['ratio_to_reference'] - lk['ratio_to_reference']) > 1e-9: raise ValueError(f'ratio_to_reference mismatch {(system, seed, pm)}')
            rows.append(row)
    if len(rows) != len(locked): raise ValueError(f'{len(rows)} rows vs {len(locked)} locked scores')
    return rows


def seed_mean_by_pmid(rows, metric):
    acc = defaultdict(list)
    for r in rows:
        if r[metric] is not None: acc[(r['system'], r['pmid'])].append(r[metric])
    return {k: sum(v) / len(v) for k, v in acc.items()}


def system_summary(rows, metrics=ROW_METRICS):
    """Seed-mean inside each PMID first (a PMID is one unit), then across the 300 PMIDs; fold SD over 5 fold means."""
    fold = {r['pmid']: r['fold'] for r in rows}
    out = []
    for s in SYSTEMS:
        if not any(r['system'] == s for r in rows): continue
        row = {'system': s, 'n_pmids': len({r['pmid'] for r in rows if r['system'] == s}),
               'n_outputs': sum(r['system'] == s for r in rows)}
        for m in metrics:
            pm = {p: v for (x, p), v in seed_mean_by_pmid(rows, m).items() if x == s}
            vals = list(pm.values())
            fm = [st.mean([v for p, v in pm.items() if fold[p] == k]) for k in sorted(set(fold.values()))]
            row.update({f'{m}_mean': st.mean(vals), f'{m}_median': st.median(vals), f'{m}_sd': st.stdev(vals), f'{m}_fold_sd': st.stdev(fm)})
        out.append(row)
    return out


def fold_summary(rows, metrics=('ratio_to_fulltext', 'ratio_to_model_input', 'ratio_to_reference', 'prediction_word_count', 'ft_coverage', 'ft_density')):
    fold = {r['pmid']: r['fold'] for r in rows}; out = []
    for s in SYSTEMS:
        for k in sorted(set(fold.values())):
            row = {'system': s, 'fold': k}
            for m in metrics:
                pm = {p: v for (x, p), v in seed_mean_by_pmid(rows, m).items() if x == s and fold[p] == k}
                if pm: row[m] = st.mean(pm.values()); row['n'] = len(pm)
            if 'n' in row: out.append(row)
    return out


def seed_summary(rows, metrics=('ratio_to_fulltext', 'ratio_to_model_input', 'ratio_to_reference', 'prediction_word_count', 'ft_coverage', 'ft_density')):
    out = []
    for (s, seed) in sorted({(r['system'], r['seed']) for r in rows if r['system'] in ('G1', 'G2', 'G2-alt')}, key=str):
        sub = [r for r in rows if r['system'] == s and r['seed'] == seed]
        out.append({'system': s, 'seed': seed, 'n': len(sub), **{m: st.mean(r[m] for r in sub if r[m] is not None) for m in metrics}})
    return out


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_csv(path, rows):
    rows = list(rows); Path(path).parent.mkdir(parents=True, exist_ok=True)
    cols = []
    for r in rows:
        for k in r:
            if k not in cols: cols.append(k)
    with Path(path).open('w', encoding='utf8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator='\n'); w.writeheader()
        for r in rows: w.writerow({k: (round(v, 6) if isinstance(v, float) else v) for k, v in r.items()})


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--data-dir', default='data/processed/plan005'); p.add_argument('--durable-dir', default='runs/plan005-main/plan005-share-qwen')
    p.add_argument('--clean-dir', default='data/processed/plan004'); p.add_argument('--scores', default='runs/plan005-main/eval/scores.jsonl')
    p.add_argument('--results', default='results/plan005')
    a = p.parse_args()
    locked_files = [a.scores] + sorted(str(x) for x in Path(a.results).glob('*.csv') if x.name != 'oof_compression.csv')
    before = {f: sha(f) for f in locked_files}
    rows = compute(a.data_dir, a.durable_dir, a.clean_dir, a.scores)
    res = Path(a.results)
    write_csv(res / 'oof_compression.csv', rows)
    write_csv(res / 'report_tables' / 'compression_by_system.csv', system_summary(rows))
    write_csv(res / 'report_tables' / 'compression_by_fold.csv', fold_summary(rows))
    write_csv(res / 'report_tables' / 'compression_by_seed.csv', seed_summary(rows))
    after = {f: sha(f) for f in locked_files}
    changed = [f for f in locked_files if before[f] != after[f]]
    if changed: raise RuntimeError(f'Locked files changed: {changed}')
    print(json.dumps({'rows': len(rows), 'locked_files_unchanged': len(locked_files), 'scores_sha256': before[a.scores]}, indent=1))


if __name__ == '__main__':
    main()
