"""Plan 005 evaluation: OOF verification, ROUGE P/R/F (labelled and label-stripped), BERTScore with
explicit truncation accounting, length/stop/extractiveness/repetition, study-family paired cluster
bootstrap and the failure-review export. Test references are opened only after every fold is locked.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path
import random
import statistics as st

from src.document_representation import load_json, write_json
from src.pilot_analysis import overlap, repeated, tokens
from src.task_a_data import split_sentences, strip_labels
from src.task_a_train import records, load_bundle, rouge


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
    return {'system': a, 'baseline': b, 'n_pmids': len(pmids), 'n_clusters': sum(len(g) for g in by_fold.values()),
            'estimate': point, 'ci_low': lo, 'ci_high': hi, 'replicates': reps, 'seed': seed,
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


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--data-dir', required=True); p.add_argument('--durable-dir', required=True)
    p.add_argument('--bertscore-path'); p.add_argument('--output', required=True)
    a = p.parse_args()
    require_locked(a.durable_dir)
    b = load_bundle(a.data_dir); durable = Path(a.durable_dir); labels = b['meta']['labels']
    fold_of = {pm: f['fold'] for f in b['splits']['folds'] for pm in f['test']}
    clusters = {pm: i for i, g in enumerate(b['splits']['groups']) for pm in g}
    scores, outputs, keys = {}, {}, defaultdict(list)
    for alias in sorted((durable / 'predictions').glob('*.alias.json')):
        al = load_json(alias); rows = records(durable / 'predictions' / f"{al['keys'][1]}.jsonl")
        keys[(al['arm'], al['seed'])] += [dict(r, fold=al['fold']) for r in rows]
    for k in range(1, 6):
        g0 = sorted((durable / 'predictions').glob(f'f{k}-G0--test--*.jsonl'))
        for path in g0: keys[('G0', None)] += [dict(r, fold=k) for r in records(path)]
    for r in records(Path(a.data_dir) / 'extractive.jsonl'):
        if r['role'] == 'main': keys[(r['system'], None)].append(dict(r, fold=fold_of[r['pmid']], representation=None))
    problems = verify_oof(b['splits'], keys)
    if problems: raise RuntimeError(f'OOF verification failed: {problems[:10]}')
    for path in sorted((durable / 'predictions').glob('qwen-qwen_main-*.jsonl')):  # may be the prelocked 50 subset
        arm = path.stem.split('-')[2]
        keys[(arm, path.stem.split('-')[-1])] += [dict(r, fold=fold_of[r['pmid']], representation='qwen') for r in records(path)]
    reps = b['reps']
    for (system, seed), rows in keys.items():
        for r in rows:
            t = b['targets'][r['pmid']]
            if r['representation'] == 'qwen': body = b['qwen'][r['pmid']][system]['text']
            elif r['representation'] is None: body = r['text']
            else:
                src = reps[(r['pmid'], r['representation'])]; body = '\n'.join(src.get('source_lines') or [src['input_text']])
            r.setdefault('generated_tokens', None); r.setdefault('cap_reached', None); r.setdefault('ended_with_eos', None)
            m = text_metrics(r['text'], t['text'], t['text_unlabeled'], labels, body, len(body.split()))
            m.update(generated_tokens=r['generated_tokens'], cap_reached=r['cap_reached'], ended_with_eos=r['ended_with_eos'])
            scores[(system, seed, r['pmid'])] = m; outputs[(system, seed, r['pmid'])] = r['text']
    if a.bertscore_path:
        items = sorted(scores); refs = [b['targets'][p]['text'] for (_, _, p) in items]
        bs = bertscore([outputs[k] for k in items], refs, a.bertscore_path, 17)
        for k, row in zip(items, bs): scores[k].update(row)
    out = Path(a.output); out.mkdir(parents=True, exist_ok=True)
    with (out / 'scores.jsonl').open('w', encoding='utf8') as f:
        for (system, seed, pm), m in sorted(scores.items(), key=lambda x: (x[0][0], str(x[0][1]), x[0][2])):
            f.write(json.dumps({'system': system, 'seed': seed, 'pmid': pm, **m}) + '\n')
    summary = {'folds': fold_summary(scores, 'rougeL_f', fold_of), 'bootstrap': []}
    pm = seed_mean(scores, 'rougeL_f')
    for a_sys, b_sys in (('G2', 'G1'), ('G1', 'G0'), ('G2', 'G0'), ('G2', 'G2-alt')):
        if any(s == a_sys for s, _ in pm) and any(s == b_sys for s, _ in pm):
            summary['bootstrap'].append(cluster_bootstrap(pm, a_sys, b_sys, clusters, fold_of))
    write_json(out / 'summary.json', summary)
    with (out / 'failure_candidates.jsonl').open('w', encoding='utf8') as f:
        for r in failure_candidates(scores, outputs, fold_of=fold_of): f.write(json.dumps(r, ensure_ascii=False) + '\n')
    print(json.dumps({'scored': len(scores), 'bootstrap': summary['bootstrap']}, indent=1))


if __name__ == '__main__':
    main()
