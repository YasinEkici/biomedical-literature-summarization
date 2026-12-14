"""Plan 005 evaluation: OOF verification, ROUGE P/R/F (labelled and label-stripped), BERTScore with
explicit truncation accounting, length/stop/extractiveness/repetition, study-family paired cluster
bootstrap and the failure-review export. Test references are opened only after every fold is locked.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import random
import re
import statistics as st

from src.document_representation import load_json, write_json
from src.pilot_analysis import overlap, repeated, tokens
from src.task_a_data import split_sentences, strip_labels
from src.task_a_train import records, load_bundle, macro, rouge


def require_locked(durable, folds=(1, 2, 3, 4, 5)):
    missing = [k for k in folds if not (Path(durable) / 'folds' / f'f{k}' / 'COMPLETE.json').exists()]
    if missing: raise RuntimeError(f'Test scoring refused: folds {missing} are not locked/complete')


def lsum(ref, pred):
    """ROUGE-Lsum with the same deterministic sentence split for both texts (reported separately)."""
    from rouge_score.rouge_scorer import RougeScorer
    s = RougeScorer(['rougeLsum'], use_stemmer=True).score('\n'.join(split_sentences(ref)), '\n'.join(split_sentences(pred)))['rougeLsum']
    return {'rougeLsum_p': s.precision, 'rougeLsum_r': s.recall, 'rougeLsum_f': s.fmeasure}


def text_metrics(pred, ref, ref_unlabeled, labels, source_text, source_words):
    m = {**rouge(ref, pred), **lsum(ref, pred)}
    m.update({k + '_nolabel': v for k, v in rouge(ref_unlabeled, strip_labels(pred, labels)).items()})
    w = len(pred.split()); m.update(words=w, ratio_to_reference=w / max(1, len(ref.split())), ratio_to_source=w / max(1, source_words))
    m.update({k: v for k, v in overlap(source_text, pred).items()}); m['repeated_trigram'] = repeated(tokens(pred))
    return m


def bertscore_counts(texts, tokenizer, limit=510):
    """Content tokens (special tokens excluded) per text with the BERTScore tokenizer."""
    n = [len(tokenizer.encode(t, add_special_tokens=False)) for t in texts]
    return n, [x > limit for x in n]


def bertscore(cands, refs, model_path, layer, batch_size=16):
    from bert_score import score
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(model_path, local_files_only=True)
    nc, oc = bertscore_counts(cands, tok); nr, orr = bertscore_counts(refs, tok)
    P, R, F = score(cands, refs, model_type=model_path, num_layers=layer, idf=False, rescale_with_baseline=False, batch_size=batch_size)
    rows = []
    for i in range(len(cands)):
        rows.append({'bertscore_p': float(P[i]), 'bertscore_r': float(R[i]), 'bertscore_f': float(F[i]),
                     'bs_cand_tokens': nc[i], 'bs_ref_tokens': nr[i], 'bs_truncated': bool(oc[i] or orr[i]),
                     'bs_lost_cand_tokens': max(0, nc[i] - 510), 'bs_lost_ref_tokens': max(0, nr[i] - 510)})
    return rows


def text_sha(text):
    return hashlib.sha256(text.encode('utf8')).hexdigest()


def bertscore_cached(items, refs, cache_path, scorer, chunk=256):
    """items: [((system, seed, pmid), text)]. Rows are cached by key and text hash so a rerun
    (for example after Qwen outputs arrive) only scores new texts. scorer(cands, refs) -> rows."""
    cache_path = Path(cache_path); cache = {}
    for r in records(cache_path):
        cache[(r['system'], r['seed'], r['pmid'], r['text_sha256'])] = r
    todo = [(k, t) for k, t in items if (*k, text_sha(t)) not in cache]
    for s in range(0, len(todo), chunk):
        part = todo[s:s + chunk]
        rows = scorer([t for _, t in part], [refs[k[2]] for k, _ in part])
        with cache_path.open('a', encoding='utf8') as fh:
            for (k, t), row in zip(part, rows):
                rec = {'system': k[0], 'seed': k[1], 'pmid': k[2], 'text_sha256': text_sha(t), **row}
                fh.write(json.dumps(rec) + '\n'); cache[(*k, rec['text_sha256'])] = rec
    return {k: {x: v for x, v in cache[(*k, text_sha(t))].items() if x.startswith(('bertscore_', 'bs_'))} for k, t in items}


def verify_oof(splits, preds_by_key):
    """Each (system, seed) covers every PMID once, only from its own fold's test set."""
    test_of = {p: f['fold'] for f in splits['folds'] for p in f['test']}
    train_of = {f['fold']: set(f['train']) | set(f['validation']) for f in splits['folds']}
    problems = []
    for key, rows in preds_by_key.items():
        pm = [r['pmid'] for r in rows]
        if len(pm) != len(set(pm)): problems.append((key, 'duplicate'))
        if set(pm) != set(test_of): problems.append((key, 'coverage', len(set(pm))))
        for r in rows:
            if r['pmid'] in train_of[r['fold']]: problems.append((key, 'train_leak', r['pmid']))
            if test_of.get(r['pmid']) != r['fold']: problems.append((key, 'wrong_fold', r['pmid']))
    return problems


def seed_mean(scores, metric):
    """scores: {(system, seed, pmid): metrics}. Seed outputs of one PMID are averaged first."""
    acc = defaultdict(list)
    for (system, seed, pmid), m in scores.items(): acc[(system, pmid)].append(m[metric])
    return {k: sum(v) / len(v) for k, v in acc.items()}


def cluster_bootstrap(per_pmid, a, b, clusters, fold_of, reps=10000, seed=20261212, ci=.95):
    """Paired cluster bootstrap within folds: clusters (study family / near-duplicate groups) are
    resampled with replacement inside each fold; all systems and seeds of a cluster move together;
    the PMID-weighted mean (and difference) is recomputed in every replicate."""
    pmids = sorted(p for (s, p) in per_pmid if s == a and (b is None or (b, p) in per_pmid))
    by_fold = defaultdict(lambda: defaultdict(list))
    for p in pmids: by_fold[fold_of[p]][clusters[p]].append(p)
    def stat(sample):
        if b is None: return sum(per_pmid[(a, p)] for p in sample) / len(sample)
        return sum(per_pmid[(a, p)] - per_pmid[(b, p)] for p in sample) / len(sample)
    point = stat(pmids); rng = random.Random(seed); vals = []
    for _ in range(reps):
        sample = []
        for fold, groups in by_fold.items():
            keys = sorted(groups)
            for _ in keys: sample.extend(groups[rng.choice(keys)])
        vals.append(stat(sample))
    vals.sort(); lo = vals[int((1 - ci) / 2 * reps)]; hi = vals[int((1 + ci) / 2 * reps) - 1]
    d = [per_pmid[(a, p)] - (per_pmid[(b, p)] if b is not None else 0) for p in pmids]  # descriptive, no CI
    return {'system': a, 'baseline': b, 'n_pmids': len(pmids), 'n_clusters': sum(len(g) for g in by_fold.values()),
            'estimate': point, 'ci_low': lo, 'ci_high': hi, 'median': st.median(d),
            'wins': sum(x > 0 for x in d) if b is not None else None, 'ties': sum(x == 0 for x in d) if b is not None else None,
            'losses': sum(x < 0 for x in d) if b is not None else None, 'replicates': reps, 'seed': seed,
            'scope': 'conditional on the fixed split and trained models; excludes retraining/split uncertainty'}


def fold_summary(scores, metric, fold_of):
    """Per seed: OOF mean and per-fold means; five-fold mean and sample SD (descriptive)."""
    acc = defaultdict(lambda: defaultdict(list))
    for (system, seed, pmid), m in scores.items(): acc[(system, seed)][fold_of[pmid]].append(m[metric])
    out = []
    for (system, seed), folds in sorted(acc.items(), key=lambda x: (x[0][0], str(x[0][1]))):
        means = [sum(v) / len(v) for _, v in sorted(folds.items())]
        allv = [x for v in folds.values() for x in v]
        out.append({'system': system, 'seed': seed, 'metric': metric, 'oof_mean': sum(allv) / len(allv), 'n': len(allv),
                    'fold_means': means, 'fold_mean': st.mean(means), 'fold_sd': st.stdev(means) if len(means) > 1 else None})
    return out


def failure_candidates(scores, outputs, systems=('G1', 'G2'), seed=23, per_fold=2, fold_of=None):
    """Prespecified order for the >=20 manual failure reviews: seed 23, each fold and system,
    lowest ROUGE-L first. Low ROUGE is a pointer only; a reviewer confirms each failure."""
    out = []
    for system in systems:
        by_fold = defaultdict(list)
        for (s, sd, p), m in scores.items():
            if s == system and sd == seed: by_fold[fold_of[p]].append((m['rougeL_f'], p))
        for fold, items in sorted(by_fold.items()):
            for rank, (rl, p) in enumerate(sorted(items)):
                out.append({'order': rank, 'fold': fold, 'system': system, 'seed': seed, 'pmid': p, 'rougeL_f': rl,
                            'review_priority': rank < per_fold, 'output': outputs.get((system, seed, p), '')})
    return sorted(out, key=lambda r: (not r['review_priority'], r['fold'], r['system'], r['order']))


# ---------------------------------------------------------------- S5/S6 analysis
METRICS = ('rouge1_f', 'rouge2_f', 'rougeL_f', 'rougeL_p', 'rougeL_r', 'rougeLsum_f', 'rougeL_f_nolabel',
           'bertscore_f', 'bertscore_p', 'bertscore_r', 'words', 'ratio_to_reference', 'coverage', 'density',
           'repeated_trigram', 'generated_tokens', 'cap_reached', 'ended_with_eos')
COMPARISONS = (('G1', 'G0'), ('G2', 'G0'), ('G2', 'G1'), ('G2', 'G2-alt'), ('G1', 'E1'), ('G2', 'E1'), ('E1', 'E0'),
               ('L1', 'L0'), ('L0', 'G0'), ('L0', 'G1'), ('L1', 'G1'), ('L0', 'G2'), ('L1', 'G2'), ('L1', 'E1'))  # Qwen rows only when qwen_main outputs exist
BOOT_METRICS = ('rougeL_f', 'rouge1_f', 'rouge2_f', 'rougeLsum_f', 'rougeL_f_nolabel', 'bertscore_f', 'words')
DIAGNOSTICS = ('rougeL_f_collapsed', 'words_collapsed', 'citation_markers', 'starts_with_label', 'out_numbers', 'out_not_in_input',
               'out_not_in_source', 'has_unsupported_number', 'ref_numbers', 'ref_in_source', 'ref_in_input', 'ref_in_output',
               'bs_truncated', 'bs_cand_tokens', 'bs_lost_cand_tokens', 'bs_lost_ref_tokens')
_NUM = re.compile(r'(?<![\w.])\d+(?:[.,]\d+)*')
_CITE = re.compile(r'\[\[[^\]]*\]\]')  # source citation markers copied into the output
_LABEL_START = re.compile(r'\s*(background|introduction|objectives?|aims?|purpose|methods?)\s*:', re.I)


@lru_cache(maxsize=8192)
def numbers(text):
    """Numeric mentions normalized for support checks (thousand commas removed). Single digits are
    skipped: they are mostly list markers and give no evidence either way."""
    out = set()
    for m in _NUM.findall(text or ''):
        n = m.replace(',', '') if re.fullmatch(r'\d{1,3}(,\d{3})+', m) else m.replace(',', '.')
        if len(n) > 1: out.add(n)
    return frozenset(out)


def number_chain(output, model_text, source, reference):
    """Automatic pointer for manual review, not a factuality score: generated numbers absent from the
    model input / full source, and reference numbers lost at representation or generation."""
    o, i, s, r = numbers(output), numbers(model_text), numbers(source), numbers(reference)
    rs = r & s
    return {'out_numbers': len(o), 'out_not_in_input': len(o - i), 'out_not_in_source': len(o - s),
            'ref_numbers': len(r), 'ref_in_source': len(rs), 'ref_in_input': len(rs & i), 'ref_in_output': len(rs & i & o),
            'unsupported_examples': sorted(o - s)[:5]}


def collapse_repeats(text):
    """Post-hoc diagnostic only: keep the first occurrence of each normalized sentence."""
    seen, keep = set(), []
    for s in split_sentences(text):
        k = ' '.join(tokens(s))
        if k and k not in seen: seen.add(k); keep.append(s)
    return ' '.join(keep)


def per_pmid(scores, metric):
    """{(system, pmid): seed-mean}, skipping missing values (for example BERTScore not yet computed)."""
    acc = defaultdict(list)
    for (system, seed, pmid), m in scores.items():
        v = m.get(metric)
        if v is not None: acc[(system, pmid)].append(float(v))
    return {k: sum(v) / len(v) for k, v in acc.items()}


def system_table(scores, fold_of, metrics=METRICS):
    """PMID-weighted mean of seed means, per-seed OOF range and descriptive fold SD of seed means."""
    systems = sorted({s for s, _, _ in scores})
    out = []
    for system in systems:
        seeds = sorted({sd for s, sd, _ in scores if s == system}, key=str)
        row = {'system': system, 'n_pmids': len({p for s, _, p in scores if s == system}), 'seeds': len(seeds)}
        for metric in metrics:
            pm = {p: v for (s, p), v in per_pmid({k: v for k, v in scores.items() if k[0] == system}, metric).items()}
            if not pm: continue
            row[metric] = sum(pm.values()) / len(pm)
            by_fold = defaultdict(list)
            for p, v in pm.items(): by_fold[fold_of[p]].append(v)
            fm = [sum(v) / len(v) for _, v in sorted(by_fold.items())]
            row[metric + '_fold_sd'] = st.stdev(fm) if len(fm) > 1 else None
            if len(seeds) > 1:
                sm = []
                for sd in seeds:
                    v = [float(m[metric]) for (s, d, p), m in scores.items() if s == system and d == sd and m.get(metric) is not None]
                    if v: sm.append(sum(v) / len(v))
                row[metric + '_seed_min'], row[metric + '_seed_max'] = min(sm), max(sm)
        out.append(row)
    return out


def fold_table(scores, fold_of, metrics=('rouge1_f', 'rouge2_f', 'rougeL_f', 'rougeLsum_f', 'bertscore_f', 'words')):
    """Per system and test fold: mean of per-PMID seed means (the guideline's per-fold report)."""
    out = []
    for system in sorted({s for s, _, _ in scores}):
        pms = {metric: per_pmid({k: v for k, v in scores.items() if k[0] == system}, metric) for metric in metrics}
        for fold in sorted(set(fold_of.values())):
            row = {'system': system, 'fold': fold}
            for metric, pm in pms.items():
                v = [x for (s, p), x in pm.items() if fold_of[p] == fold]
                if v: row['n'] = len(v); row[metric] = sum(v) / len(v)
            out.append(row)
    return out


def spearman(x, y):
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]: j += 1
            for k in range(i, j + 1): r[order[k]] = (i + j) / 2
            i = j + 1
        return r
    rx, ry = ranks(x), ranks(y); mx, my = st.mean(rx), st.mean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry)); den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** .5
    return num / den if den else None


def length_link(scores, a, b, metric='rougeL_f'):
    """Is a gain explained by longer output? Per-PMID Spearman of the metric difference with the word difference."""
    m, w = per_pmid(scores, metric), per_pmid(scores, 'words')
    pm = sorted(p for (s, p) in m if s == a and (b, p) in m)
    dm = [m[(a, p)] - m[(b, p)] for p in pm]; dw = [w[(a, p)] - w[(b, p)] for p in pm]
    return {'system': a, 'baseline': b, 'metric': metric, 'n_pmids': len(pm), 'mean_delta': st.mean(dm),
            'mean_delta_words': st.mean(dw), 'spearman_delta_vs_delta_words': spearman(dm, dw)}


def prefix_matched(outputs, refs, a, b):
    """Length-controlled diagnostic (as Plan 004 prefix_delta): for each PMID and paired output, cut the
    longer text to the shorter word count and rescore ROUGE-L F1. Seeds pair by id when both arms share
    seed ids; a single-output arm (G0, extractive, Qwen) pairs with every seed of the other arm.
    Returns {(system, pmid): mean over pairs}."""
    by = defaultdict(dict)
    for (s, sd, p), t in outputs.items():
        if s in (a, b): by[(s, p)][sd] = t
    acc = defaultdict(list)
    for (s, p), seeds in by.items():
        if s != a or (b, p) not in by: continue
        other = by[(b, p)]
        if set(seeds) & set(other): pairs = [(seeds[sd], other[sd]) for sd in seeds if sd in other]
        elif len(seeds) == 1 or len(other) == 1: pairs = [(ta, tb) for ta in seeds.values() for tb in other.values()]
        else: pairs = []
        for ta, tb in pairs:
            n = min(len(ta.split()), len(tb.split()))
            acc[(a, p)].append(rouge(refs[p], ' '.join(ta.split()[:n]))['rougeL_f'])
            acc[(b, p)].append(rouge(refs[p], ' '.join(tb.split()[:n]))['rougeL_f'])
    return {k: sum(v) / len(v) for k, v in acc.items()}


def job_rows(durable):
    rows = []
    for d in sorted((Path(durable) / 'jobs').iterdir()):
        c = d / 'COMPLETE.json'
        if not c.exists() or d.name.startswith('profile'): continue
        j = load_json(c); sp = j['spec']; hist = j['history']
        rows.append({'job_id': j['job_id'], 'fold': sp['fold'], 'arm': sp['arm'], 'role': sp['role'], 'method': sp['method'],
                     'representation': sp['representation'], 'lr': sp['lr'], 'seed': sp['seed'], 'epochs_run': len(hist),
                     'best_epoch': j['best_epoch'], 'stop_reason': j['stop_reason'], 'best_val_nll': j['best_val_nll'],
                     'first_val_nll': hist[0]['val_nll'], 'last_val_nll': hist[-1]['val_nll'], 'updates': j['updates'],
                     'improved_in_last_epoch': hist[-1]['improved'], 'resumes': j['resumes'], 'wall_seconds': j['wall_seconds'],
                     'update_seconds': j['timing'].get('update_seconds'), 'val_seconds': j['timing'].get('val_seconds'),
                     'best_save_seconds': j['timing'].get('best_save_seconds'), 'peak_allocated_gb': j['peak_allocated_bytes'] / 1e9,
                     'trainable_parameters': j['trainable_parameters'], 'best_weights_sha256': j['best_weights']['sha256']})
    return rows


def prediction_stats(rows, refs):
    toks = [r['generated_tokens'] for r in rows]; m = macro(rows, refs)
    rep = [repeated(tokens(r['text'])) for r in rows]; rep = [x for x in rep if x is not None]
    return {'n': len(rows), 'rougeL_f': m['rougeL_f'], 'rouge1_f': m['rouge1_f'], 'rouge2_f': m['rouge2_f'],
            'rougeL_p': m['rougeL_p'], 'rougeL_r': m['rougeL_r'], 'mean_generated_tokens': st.mean(toks),
            'cap_rate': sum(r['cap_reached'] for r in rows) / len(rows), 'eos_rate': sum(r['ended_with_eos'] for r in rows) / len(rows),
            'repeated_trigram': st.mean(rep) if rep else None, 'empty_rate': sum(not r['text'].strip() for r in rows) / len(rows),
            'words_to_reference': st.mean(len(r['text'].split()) / max(1, len(refs[r['pmid']].split())) for r in rows),
            'seconds_per_doc': st.mean(r['seconds'] for r in rows)}


def decoding_rows(durable, refs):
    """Validation-only decoding evidence per fold, HPO winner and candidate (never test)."""
    durable = Path(durable); out = []
    for f in sorted((durable / 'folds').glob('f*')):
        dec = load_json(f / 'decoding.json'); sel = load_json(f / 'lr_selection.json')
        for method, s in sel['selected'].items():
            for c in dec['candidates']:
                name = c['decoding']['name']; path = durable / 'predictions' / f"{s['job_id']}--val--{name}.jsonl"
                rows = records(path)
                d = c['decoding']
                out.append({'fold': dec['fold'], 'method': method, 'job_id': s['job_id'], 'decoding': name, 'num_beams': d['num_beams'],
                            'do_sample': d['do_sample'], 'temperature': d.get('temperature'), 'max_length': d.get('max_length'),
                            'selected': name == dec['selected']['name'], 'sampling_seeds_distinct': len({r['sampling_seed'] for r in rows}) if d['do_sample'] else 0,
                            **prediction_stats(rows, refs)})
            hpo = records(durable / 'predictions' / f"{s['job_id']}--val--hpo-greedy-512.jsonl")
            out.append({'fold': dec['fold'], 'method': method, 'job_id': s['job_id'], 'decoding': 'hpo-greedy-512', 'num_beams': 1,
                        'do_sample': False, 'temperature': None, 'max_length': None, 'selected': False, 'sampling_seeds_distinct': 0,
                        **prediction_stats(hpo, refs)})
    return out


def qwen_pilot_rows(durable, b, sources, plan004_predictions=None):
    """Pilot-only (10 independent PMIDs, never main references): stop behaviour, time, memory, ROUGE and
    number support per arm and cap; Plan 004's 150-token outputs are added as a historical row
    (different L0 passages, so not an exact match)."""
    refs = {p: t['text'] for p, t in b['targets'].items()}; rows = []
    def add(arm, cap, origin, items, inputs):
        if not items: return
        ms = [rouge(refs[r['pmid']], r['text']) for r in items]
        ch = [number_chain(r['text'], inputs(r) if inputs else '', sources.get(r['pmid'], ''), refs[r['pmid']]) for r in items]
        rep = [x for x in (repeated(tokens(r['text'])) for r in items) if x is not None]
        rows.append({'origin': origin, 'arm': arm, 'cap_new_tokens': cap, 'n': len(items),
                     'eos': sum(bool(r['ended_with_eos']) for r in items), 'cap_reached_no_eos': sum(bool(r['cap_reached']) for r in items),
                     'mean_generated_tokens': st.mean(r['generated_tokens'] for r in items), 'max_generated_tokens': max(r['generated_tokens'] for r in items),
                     'mean_input_tokens': st.mean(r['input_tokens'] for r in items), 'mean_seconds': st.mean(r['seconds'] for r in items),
                     'max_seconds': max(r['seconds'] for r in items), 'peak_allocated_gb': max(r['peak_allocated_bytes'] for r in items) / 1e9,
                     **{k: st.mean(m[k] for m in ms) for k in ('rougeL_f', 'rougeL_p', 'rougeL_r', 'rouge1_f', 'rouge2_f')},
                     'words_to_reference': st.mean(len(r['text'].split()) / max(1, len(refs[r['pmid']].split())) for r in items),
                     'repeated_trigram': st.mean(rep) if rep else None,
                     'out_numbers': sum(c['out_numbers'] for c in ch), 'out_not_in_input': sum(c['out_not_in_input'] for c in ch),
                     'out_not_in_source': sum(c['out_not_in_source'] for c in ch),
                     'ref_in_source': sum(c['ref_in_source'] for c in ch), 'ref_in_input': sum(c['ref_in_input'] for c in ch),
                     'ref_in_output': sum(c['ref_in_output'] for c in ch)})
        if inputs is None: rows[-1].update(out_not_in_input=None, ref_in_input=None, ref_in_output=None)  # inputs not stored
    for path in sorted((Path(durable) / 'predictions').glob('qwen-qwen_pilot-*.jsonl')):
        _, _, arm, cap = path.stem.split('-')
        add(arm, int(cap[3:]), 'plan005', records(path), lambda r, arm=arm: b['qwen'][r['pmid']][arm]['text'])
    if plan004_predictions and Path(plan004_predictions).exists():
        old = [r for r in records(plan004_predictions) if r['model'] == 'qwen' and not r['warmup'] and r['status'] == 'generated']
        for arm in ('L0', 'L1'):
            items = [dict(r, input_tokens=r['input_tokens'], generated_tokens=r['output_tokens']) for r in old if r['task_id'].endswith(':' + arm)]
            add(arm, 150, 'plan004_historical', items, None)
    return rows


def failure_sample(pool, seed=20261213, per_system=None, strata=('number', 'repetition', 'low_rouge', 'other'), exclude=()):
    """Reproducible stratified failure-review order. pool rows: system, pmid, study_class, stratum, rougeL_f.
    Each system takes its quota round-robin over strata; inside a stratum, study classes rotate so one
    class cannot fill the list; a PMID is used once (exclude: PMIDs already in another sample).
    The rest of the pool follows as the reserve order."""
    per_system = per_system or {'G2': 6, 'G1': 6, 'G2-alt': 6, 'G0': 4}
    rng = random.Random(seed); used, picked = set(exclude), []
    groups = defaultdict(lambda: defaultdict(list))
    for r in sorted(pool, key=lambda x: (x['system'], x['pmid'])):
        groups[(r['system'], r['stratum'])][r['study_class']].append(r)
    for g in groups.values():
        for lst in g.values(): rng.shuffle(lst)
    def take(system, stratum):
        g = groups[(system, stratum)]
        for cls in sorted(g, key=lambda c: (sum(1 for x in picked if x['study_class'] == c), c)):
            while g[cls] and g[cls][0]['pmid'] in used: g[cls].pop(0)
            if g[cls]:
                r = g[cls].pop(0); used.add(r['pmid']); return r
        return None
    for system, quota in per_system.items():
        n = 0; misses = 0
        while n < quota and misses < len(strata):
            for stratum in strata:
                if n >= quota: break
                r = take(system, stratum)
                if r: picked.append(dict(r, review_order=len(picked) + 1, priority='primary')); n += 1; misses = 0
                else: misses += 1
    reserve = [r for g in groups.values() for lst in g.values() for r in lst if r['pmid'] not in used]
    rng.shuffle(reserve)
    return picked + [dict(r, review_order=len(picked) + i + 1, priority='reserve') for i, r in enumerate(reserve)]


def collect(b, durable, data_dir):
    """Main OOF outputs per (system, seed): FLAN finals via aliases, G0, extractive E0/E1, and Qwen
    main outputs if present (Qwen may cover a prelocked subset, so it is not part of the OOF check)."""
    durable = Path(durable); fold_of = {pm: f['fold'] for f in b['splits']['folds'] for pm in f['test']}
    keys = defaultdict(list)
    for alias in sorted((durable / 'predictions').glob('*.alias.json')):
        al = load_json(alias); rows = records(durable / 'predictions' / f"{al['keys'][1]}.jsonl")
        keys[(al['arm'], al['seed'])] += [dict(r, fold=al['fold']) for r in rows]
    for k in range(1, 6):
        for path in sorted((durable / 'predictions').glob(f'f{k}-G0--test--*.jsonl')):
            keys[('G0', None)] += [dict(r, fold=k) for r in records(path)]
    for r in records(Path(data_dir) / 'extractive.jsonl'):
        if r['role'] == 'main': keys[(r['system'], None)].append(dict(r, fold=fold_of[r['pmid']], representation=None))
    problems = verify_oof(b['splits'], keys)
    if problems: raise RuntimeError(f'OOF verification failed: {problems[:10]}')
    qwen = defaultdict(list)
    for path in sorted((durable / 'predictions').glob('qwen-qwen_main-*.jsonl')):
        if not path.with_suffix('.COMPLETE.json').exists(): continue  # unfinished arms are never scored
        arm = path.stem.split('-')[2]
        qwen[(arm, path.stem.split('-')[-1])] += [dict(r, fold=fold_of[r['pmid']], representation='qwen') for r in records(path)]
    if any(len(v) == len(fold_of) for v in qwen.values()):  # locked all_300 scope: same OOF contract as FLAN
        problems = verify_oof(b['splits'], qwen)
        if problems: raise RuntimeError(f'Qwen OOF verification failed: {problems[:10]}')
    keys.update(qwen)
    return keys


def model_input(b, r, system):
    """The text the system actually saw (extractive arms: their own selected sentences)."""
    if r['representation'] == 'qwen': return b['qwen'][r['pmid']][system]['text']
    if r['representation'] is None: return r['text']
    src = b['reps'][(r['pmid'], r['representation'])]
    return '\n'.join(src.get('source_lines') or [src['input_text']])


def score_all(b, keys):
    labels = b['meta']['labels']; scores, outputs = {}, {}
    for (system, seed), rows in keys.items():
        for r in rows:
            t = b['targets'][r['pmid']]; body = model_input(b, r, system)
            m = text_metrics(r['text'], t['text'], t['text_unlabeled'], labels, body, len(body.split()))
            m.update(generated_tokens=r.get('generated_tokens'), cap_reached=r.get('cap_reached'), ended_with_eos=r.get('ended_with_eos'))
            scores[(system, seed, r['pmid'])] = m; outputs[(system, seed, r['pmid'])] = r['text']
    return scores, outputs


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--data-dir', required=True); p.add_argument('--durable-dir', required=True)
    p.add_argument('--bertscore-path'); p.add_argument('--output', required=True)
    p.add_argument('--results', help='git-tracked aggregate tables (no text)')
    p.add_argument('--clean-dir', help='Plan 004 clean source dir for number-support checks and the review packet')
    p.add_argument('--plan004-predictions', help='Plan 004 pilot predictions.jsonl (historical Qwen 150-token row)')
    a = p.parse_args()
    require_locked(a.durable_dir)
    b = load_bundle(a.data_dir); durable = Path(a.durable_dir)
    fold_of = {pm: f['fold'] for f in b['splits']['folds'] for pm in f['test']}
    clusters = {pm: i for i, g in enumerate(b['splits']['groups']) for pm in g}
    keys = collect(b, durable, a.data_dir)
    scores, outputs = score_all(b, keys)
    out = Path(a.output); out.mkdir(parents=True, exist_ok=True)
    if a.bertscore_path:
        refs = {p: t['text'] for p, t in b['targets'].items()}
        bs = bertscore_cached([(k, outputs[k]) for k in sorted(scores, key=str)], refs, out / 'bertscore.jsonl',
                              lambda c, r: bertscore(c, r, a.bertscore_path, 17))
        for k, row in bs.items(): scores[k].update(row)
    elif (out / 'bertscore.jsonl').exists():  # reuse whatever is cached; missing rows stay unscored
        cache = {(r['system'], r['seed'], r['pmid'], r['text_sha256']): r for r in records(out / 'bertscore.jsonl')}
        for k in scores:
            hit = cache.get((*k, text_sha(outputs[k])))
            if hit: scores[k].update({x: v for x, v in hit.items() if x.startswith(('bertscore_', 'bs_'))})
    sources =full_sources(a.clean_dir) if a.clean_dir else {}
    inputs = {}
    for (system, seed), rows in keys.items():
        for r in rows: inputs[(system, seed, r['pmid'])] = model_input(b, r, system)
    for k, m in scores.items():
        t = b['targets'][k[2]]['text']; text = outputs[k]
        c = collapse_repeats(text)  # post-hoc diagnostic, never a reported system
        if 'bertscore_f' in m:  # sensitivity: pairs are compared only where neither side was cut at 510 tokens
            m['bertscore_f_untruncated'] = None if m['bs_truncated'] else m['bertscore_f']
        m.update(rougeL_f_collapsed=rouge(t, c)['rougeL_f'], words_collapsed=len(c.split()),
                 citation_markers=len(_CITE.findall(text)), starts_with_label=bool(_LABEL_START.match(text)))
        if sources:
            m.update({x: v for x, v in number_chain(text, inputs[k], sources[k[2]], t).items() if x != 'unsupported_examples'})
            m['has_unsupported_number'] = m['out_not_in_source'] > 0
    with (out / 'scores.jsonl').open('w', encoding='utf8') as f:
        for (system, seed, pm), m in sorted(scores.items(), key=lambda x: (x[0][0], str(x[0][1]), x[0][2])):
            f.write(json.dumps({'system': system, 'seed': seed, 'pmid': pm, **m}) + '\n')
    summary = {'folds': fold_summary(scores, 'rougeL_f', fold_of), 'bootstrap': [], 'length_link': []}
    flan = [s for s in ('G0', 'G1', 'G2', 'G2-alt') if any(k[0] == s for k in scores)]
    for metric in BOOT_METRICS + ('rougeL_f_collapsed', 'bertscore_f_untruncated'):
        pm = per_pmid(scores, metric)
        for a_sys, b_sys in COMPARISONS:
            if any(s == a_sys for s, _ in pm) and any(s == b_sys for s, _ in pm):
                summary['bootstrap'].append(dict(cluster_bootstrap(pm, a_sys, b_sys, clusters, fold_of), metric=metric))
        for s in flan + ['E0', 'E1', 'L0', 'L1']:
            if any(x == s for x, _ in pm): summary['bootstrap'].append(dict(cluster_bootstrap(pm, s, None, clusters, fold_of), metric=metric))
    refs = {p: t['text'] for p, t in b['targets'].items()}
    for a_sys, b_sys in COMPARISONS:
        if not (any(k[0] == a_sys for k in scores) and any(k[0] == b_sys for k in scores)): continue
        summary['length_link'].append(length_link(scores, a_sys, b_sys))
        summary['bootstrap'].append(dict(cluster_bootstrap(prefix_matched(outputs, refs, a_sys, b_sys), a_sys, b_sys, clusters, fold_of),
                                         metric='rougeL_f_prefix_matched'))
    write_json(out / 'summary.json', summary)
    if a.results:
        res = Path(a.results); res.mkdir(parents=True, exist_ok=True)
        write_csv(res / 'oof_system_summary.csv', system_table(scores, fold_of, METRICS + DIAGNOSTICS))
        write_csv(res / 'oof_fold_means.csv', fold_table(scores, fold_of))
        write_csv(res / 'oof_paired_bootstrap.csv', [{k: v for k, v in x.items() if k != 'scope'} for x in summary['bootstrap']])
        write_csv(res / 'oof_length_link.csv', summary['length_link'])
        write_csv(res / 'training_jobs.csv', job_rows(durable))
        write_csv(res / 'decoding_validation.csv', decoding_rows(durable, {p: t['text'] for p, t in b['targets'].items()}))
        write_csv(res / 'g2_seed23_oof_manifest.csv', oof_manifest(keys, 'G2', 23))
        if sources:
            write_csv(res / 'qwen_pilot.csv', qwen_pilot_rows(durable, b, sources, a.plan004_predictions))
            pool = review_pool(b, scores, keys)
            sample = failure_sample(pool)[:48]
            write_csv(res / 'failure_review.csv', [review_row(r) for r in sample])
            write_review_packet(out / 'failure_review.html', sample, b, outputs, inputs, sources)
            if any(k[0] in ('L0', 'L1') for k in scores):  # supplementary sample; the primary one above is unchanged
                primary = {r['pmid'] for r in sample if r['priority'] == 'primary'}
                extra = [r for r in review_pool(b, scores, keys, systems=('L1', 'L0', 'G1'), rule=supplement_stratum)
                         if r['system'] != 'G1' or r['stratum'] == 'high_rouge']
                supp = failure_sample(extra, seed=20261214, per_system={'L1': 5, 'L0': 5, 'G1': 2},
                                      strata=('number', 'repetition', 'high_rouge', 'low_rouge', 'other'), exclude=primary)[:24]
                write_csv(res / 'failure_review_qwen.csv', [review_row(r) for r in supp])
                write_review_packet(out / 'failure_review_qwen.html', supp, b, outputs, inputs, sources)
    print(json.dumps({'scored': len(scores), 'rougeL_f': [x for x in summary['bootstrap'] if x['metric'] == 'rougeL_f' and x['baseline']]}, indent=1))


def write_csv(path, rows):
    rows = list(rows)
    if not rows: return
    cols = []
    for r in rows:
        for k in r:
            if k not in cols: cols.append(k)
    with Path(path).open('w', encoding='utf8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator='\n'); w.writeheader()
        for r in rows: w.writerow({k: (round(v, 6) if isinstance(v, float) else json.dumps(v) if isinstance(v, (list, dict)) else v) for k, v in r.items()})


def full_sources(clean_dir):
    """Full cleaned body (all blocks, abstract excluded upstream) per PMID, for evidence checks only."""
    out = {}
    for name in ('main_clean.jsonl', 'pilot_clean.jsonl'):
        for c in records(Path(clean_dir) / name): out[c['pmid']] = '\n'.join(x['text'] for x in c['blocks'])
    return out


def oof_manifest(keys, system, seed):
    """Read-only handoff for Plan 006: one row per PMID with the prediction file and the text hash."""
    return [{'pmid': r['pmid'], 'fold': r['fold'], 'system': system, 'seed': seed, 'prediction_key': r['key'],
             'representation': r['representation'], 'decoding': r['decoding'], 'generated_tokens': r['generated_tokens'],
             'ended_with_eos': r['ended_with_eos'], 'cap_reached': r['cap_reached'], 'text_sha256': text_sha(r['text'])}
            for r in sorted(keys[(system, seed)], key=lambda x: x['pmid'])]


def flan_stratum(m, lo, hi):
    """Primary (S5) rule, unchanged."""
    if m.get('out_not_in_source', 0) > 0: return 'number'
    if (m.get('repeated_trigram') or 0) >= .3 or m.get('cap_reached'): return 'repetition'
    return 'low_rouge' if m['rougeL_f'] <= lo else 'other'


def supplement_stratum(m, lo, hi):
    """Supplementary (Qwen) rule: adds a top-quartile stratum so high-ROUGE outputs are also read for
    errors, and keeps low-ROUGE outputs that may still carry correct content."""
    if m.get('out_not_in_source', 0) > 0: return 'number'
    if (m.get('repeated_trigram') or 0) >= .3 or m.get('cap_reached'): return 'repetition'
    if m['rougeL_f'] >= hi: return 'high_rouge'
    return 'low_rouge' if m['rougeL_f'] <= lo else 'other'


def review_pool(b, scores, keys, seed=23, systems=('G0', 'G1', 'G2', 'G2-alt'), rule=flan_stratum):
    """Strata from automatic signals only (reference used just for the ROUGE quartile pointers).
    One output per system: the given seed, or the single output of a seedless arm (G0, Qwen)."""
    pool = []
    for system in systems:
        seeds = {k[1] for k in scores if k[0] == system}
        sd = seed if seed in seeds else (next(iter(seeds)) if len(seeds) == 1 else None)
        rows = {k[2]: m for k, m in scores.items() if k[0] == system and k[1] == sd}
        if not rows: continue
        ranked = sorted(m['rougeL_f'] for m in rows.values())
        lo, hi = ranked[len(rows) // 4], ranked[len(rows) - 1 - len(rows) // 4]
        for p, m in rows.items():
            stratum = rule(m, lo, hi)
            pool.append({'system': system, 'seed': sd, 'pmid': p, 'fold': next(r['fold'] for r in keys[(system, sd)] if r['pmid'] == p),
                         'study_class': b['meta']['records'][p].get('study_class') or 'unknown', 'stratum': stratum,
                         'rougeL_f': m['rougeL_f'], 'words': m['words'], 'ratio_to_reference': m['ratio_to_reference'],
                         'repeated_trigram': m['repeated_trigram'], 'cap_reached': m['cap_reached'],
                         'out_numbers': m.get('out_numbers'), 'out_not_in_input': m.get('out_not_in_input'), 'out_not_in_source': m.get('out_not_in_source'),
                         'ref_numbers': m.get('ref_numbers'), 'ref_in_source': m.get('ref_in_source'), 'ref_in_input': m.get('ref_in_input'),
                         'ref_in_output': m.get('ref_in_output')})
    return pool


REVIEW_LABELS = ('key_result_omitted', 'numeric_unit_denominator_error', 'population_or_model_confusion', 'significance_or_direction_changed',
                 'unsupported_claim', 'overgeneralization', 'evidence_lost_in_representation', 'evidence_lost_in_generation', 'repetition_or_truncation')


def review_row(r):
    return {**r, **{k: '' for k in REVIEW_LABELS}, 'reviewer': '', 'notes': '',
            'label_source': 'automatic signals only; manual columns are empty until a human reviewer fills them'}


def write_review_packet(path, sample, b, outputs, inputs, sources):
    """Local, git-ignored HTML: full source, actual model input, generated and author abstract kept apart."""
    import html
    parts = ['<!DOCTYPE html><meta charset="utf-8"><title>Plan 005 failure review</title><style>body{font:14px sans-serif;max-width:1100px;margin:auto}'
             'pre{white-space:pre-wrap;background:#f6f6f6;padding:8px}h2{border-top:2px solid #333;padding-top:8px}</style>',
             '<p>Automatic signals are pointers for selection only. Review labels must be filled by a human reviewer in failure_review.csv.</p>']
    for r in sample:
        if r['priority'] != 'primary': continue
        k = (r['system'], r['seed'], r['pmid'])
        parts.append(f"<h2>#{r['review_order']} · {r['system']} seed {r['seed']} · PMID {r['pmid']} · fold {r['fold']} · {html.escape(r['study_class'])} · stratum {r['stratum']}</h2>")
        parts.append(f"<p>ROUGE-L F1 {r['rougeL_f']:.3f} · words {r['words']} · repeated trigram {r['repeated_trigram']} · cap {r['cap_reached']} · "
                     f"generated numbers absent from input/source {r['out_not_in_input']}/{r['out_not_in_source']} · reference numbers in source/input/output "
                     f"{r['ref_in_source']}/{r['ref_in_input']}/{r['ref_in_output']} of {r['ref_numbers']}</p>")
        for title, text in (('Generated abstract', outputs[k]), ('Author abstract (reference)', b['targets'][r['pmid']]['text']),
                            ('Actual model input', inputs[k])):
            parts.append(f'<h3>{title}</h3><pre>{html.escape(text)}</pre>')
        parts.append(f"<details><summary>Full cleaned source ({len(sources[r['pmid']].split())} words)</summary><pre>{html.escape(sources[r['pmid']])}</pre></details>")
    Path(path).write_text('\n'.join(parts), encoding='utf8')


if __name__ == '__main__':
    main()
