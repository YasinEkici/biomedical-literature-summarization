"""Plan 005 report tables and figures (post-hoc packaging; no new experiment, locked files are only read).

Every number here is read from a locked artifact (results/plan005/*.csv, runs/plan005-main/eval/scores.jsonl,
job/fold records, configs, the Plan 003 acquisition record) or from src.task_a_posthoc. Tables go to
results/plan005/report_tables/, figures (SVG + 300-dpi PNG) to results/plan005/report_tables/figures/.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import statistics as st

SYSTEMS = ('E0', 'E1', 'G0', 'G1', 'G2', 'G2-alt', 'L0', 'L1')
FAMILY = {'E0': 'extractive', 'E1': 'extractive', 'G0': 'FLAN-T5-base', 'G1': 'FLAN-T5-base', 'G2': 'FLAN-T5-base',
          'G2-alt': 'FLAN-T5-base', 'L0': 'Qwen2.5-7B-Instruct', 'L1': 'Qwen2.5-7B-Instruct'}
DESCRIPTION = {
    'E0': ('Lead-3: first three scientific sentences of the clean body', 'full clean text', 'none'),
    'E1': ('In-document lexical TextRank, top-3 sentences in source order', 'full clean text', 'none (no corpus fit)'),
    'G0': ('FLAN-T5-base zero-shot', 'R-main v2 1024 tokens', 'none'),
    'G1': ('FLAN-T5-base full fine-tuning', 'R-main v2 1024 tokens', 'supervised, 216 articles/fold, 3 seeds'),
    'G2': ('FLAN-T5-base LoRA r8/alpha16 on q,v', 'R-main v2 1024 tokens', 'supervised, 216 articles/fold, 3 seeds'),
    'G2-alt': ('FLAN-T5-base LoRA, head truncation input (LR inherited from G2)', 'R-alt lead 1024 tokens', 'supervised, 216 articles/fold, 3 seeds'),
    'L0': ('Qwen2.5-7B-Instruct NF4 zero-shot', 'R-main v2 512 passages', 'none'),
    'L1': ('Qwen2.5-7B-Instruct NF4 zero-shot', 'R-main 512 passages extended to 4096 tokens', 'none'),
}
# Pre-registered primary comparison (Plan 005 aim); the others are secondary (planned) or exploratory (added later / post hoc).
DESIGNATION = {('G2', 'G1'): 'primary (pre-specified)', ('G1', 'G0'): 'secondary (planned ablation)', ('G2', 'G2-alt'): 'secondary (planned ablation)',
               ('G2', 'G0'): 'secondary (planned)', ('G1', 'E1'): 'secondary (planned)', ('G2', 'E1'): 'secondary (planned)',
               ('E1', 'E0'): 'secondary (planned)', ('L1', 'L0'): 'exploratory (D-022 ablation, added after FLAN results)',
               ('L0', 'G0'): 'exploratory (D-022)', ('L0', 'G1'): 'exploratory (D-022, multi-factor)', ('L1', 'G1'): 'exploratory (D-022, multi-factor)',
               ('L0', 'G2'): 'exploratory (D-022, multi-factor)', ('L1', 'G2'): 'exploratory (D-022, multi-factor)', ('L1', 'E1'): 'exploratory (D-022, multi-factor)'}
ABLATIONS = [
    {'experiment': 'G1 vs G0', 'question': 'Effect of supervised fine-tuning (fine-tuning component)', 'type': 'ablation',
     'held_constant': 'model, R-main 1024 input, selected decoding, folds', 'changed': 'zero-shot -> full fine-tuning on 216 articles/fold',
     'caveat': 'length also changes (19 -> 203 words); prefix-matched diagnostic reverses the sign'},
    {'experiment': 'G2 vs G2-alt', 'question': 'Section-aware selection vs equal-budget head truncation', 'type': 'ablation',
     'held_constant': 'LoRA recipe, learning rate, 1024-token budget, decoding, seeds, folds', 'changed': 'input representation R-main v2 -> R-alt lead',
     'caveat': 'G2-alt inherited the LR chosen for G2 (no own HPO), a slight advantage to G2'},
    {'experiment': 'L1 vs L0', 'question': 'Input length / long context (512 passages -> 4096 tokens)', 'type': 'ablation',
     'held_constant': 'Qwen model, quantization, prompt, decoding, 1024-token cap; L0 passages kept inside L1', 'changed': 'context extended in source order',
     'caveat': 'outputs also get longer (+62 words); length-matched diagnostic keeps most of the gain'},
    {'experiment': 'G2 vs G1', 'question': 'Parameter-efficient (LoRA) vs full fine-tuning', 'type': 'controlled comparison (primary)',
     'held_constant': 'data, folds, representation, 3-point LR grid per arm, early stopping rule, decoding, seeds', 'changed': 'adaptation method (884,736 vs 247,577,856 trainable)',
     'caveat': 'winning LRs at grid edges; 15-epoch cap reached by some LoRA HPO runs'},
    {'experiment': 'Decoding length/beam grid', 'question': 'Summary length and beam width', 'type': 'validation-only selection',
     'held_constant': 'HPO winner checkpoints, validation PMIDs', 'changed': '10 decoding candidates (beam 2/4/6, max length 50-640, sampling)',
     'caveat': 'selected on validation only; test seen once with D-beam2-len384'},
    {'experiment': 'Qwen L0/L1 vs FLAN, abstractive vs extractive', 'question': 'System-level comparison', 'type': 'system comparison (not an ablation)',
     'held_constant': 'test PMIDs, references, metrics', 'changed': 'capacity, training, output cap (1024 vs 383), source coverage change together',
     'caveat': 'cannot be attributed to a single factor'},
]
PAIRS = (('G1', 'G0'), ('G2', 'G1'), ('G2', 'G2-alt'), ('L1', 'L0'), ('G1', 'E1'), ('G2', 'E1'), ('E1', 'E0'), ('L0', 'G1'), ('L1', 'G1'), ('L1', 'E1'))
BOOT_SHOW = ('rougeL_f', 'rouge1_f', 'rouge2_f', 'rougeLsum_f', 'bertscore_f', 'bertscore_f_untruncated', 'rougeL_f_prefix_matched')


def read_csv(path):
    with Path(path).open(encoding='utf8') as f: return list(csv.DictReader(f))


def write_csv(path, rows):
    rows = list(rows); Path(path).parent.mkdir(parents=True, exist_ok=True)
    cols = []
    for r in rows:
        for k in r:
            if k not in cols: cols.append(k)
    with Path(path).open('w', encoding='utf8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator='\n'); w.writeheader()
        for r in rows: w.writerow({k: (round(v, 6) if isinstance(v, float) else json.dumps(v) if isinstance(v, (list, dict)) else v) for k, v in r.items()})


def records(path):
    with Path(path).open(encoding='utf8') as f:
        for line in f:
            if line.strip(): yield json.loads(line)


def f(x):
    return None if x in (None, '') else float(x)


# ------------------------------------------------------------------ data and corpus tables
def acquisition_tables(acq):
    cf, cp, acc, rel = acq['core_frame'], acq['candidate_pool_provenance'], acq['acceptance_summary'], acq['corpus_release']
    frames = []
    for r in cp:
        frames.append({'frame': 'original PubMed frame (query + publication-type exclusions)', 'year': r['year'], 'pubmed_count': int(r['count']),
                       'core_oa_index_count': '', 'retrieved_at_utc': r.get('retrieved_at'), 'query': r['query']})
    for y, v in sorted(cf['years'].items()):
        frames.append({'frame': 'core OA frame (query linked to PMC, current OA, exact CC BY/CC0 index)', 'year': y, 'pubmed_count': int(v['pubmed_count']),
                       'core_oa_index_count': int(v['core_index_count']), 'retrieved_at_utc': '', 'query': v['query_translation'][:400]})
    for name in ('original PubMed frame', 'core OA frame'):
        sub = [r for r in frames if r['frame'].startswith(name)]
        frames.append({'frame': sub[0]['frame'], 'year': 'total', 'pubmed_count': sum(r['pubmed_count'] for r in sub),
                       'core_oa_index_count': sum(r['core_oa_index_count'] or 0 for r in sub) or '', 'retrieved_at_utc': '', 'query': ''})
    note = 'The two frames are different sampling universes (D-017); candidates were drawn from both, so the stages below are not a filter chain of either total.'
    stages = [
        {'stage': 'metadata candidates screened (both frames)', 'count': acc['metadata_candidates'], 'note': note},
        {'stage': 'full texts retrieved and parsed', 'count': acc['fulltexts'], 'note': ''},
        {'stage': 'accepted (all gates passed)', 'count': acc['accepted'], 'note': ''},
        {'stage': 'not accepted', 'count': acc['not_accepted'], 'note': 'gate failures overlap; see license/exclusion table'},
        {'stage': 'released: main (model development, 5-fold OOF)', 'count': len(rel['main_pmids']), 'note': 'main by frame: ' + json.dumps(rel['subset_stats']['main']['sampling_frames'])},
        {'stage': 'released: independent pilot', 'count': len(rel['pilot_pmids']), 'note': 'pilot by frame: ' + json.dumps(rel['subset_stats']['pilot']['sampling_frames'])},
        {'stage': 'released: accepted reserve (unused)', 'count': len(rel['accepted_reserve_pmids']), 'note': ''},
    ]
    return frames, stages


def license_of(rec):
    perms = rec.get('structured_jats', {}).get('article_permissions') or {}
    txt = json.dumps(perms).lower()
    if 'publicdomain/zero' in txt: return 'CC0 1.0'
    for v in ('4.0', '3.0', '2.0'):
        if f'licenses/by/{v}' in txt: return f'CC BY {v}'
    return 'other/unresolved'


SCHEMA = [('pmid', 'metadata.pmid'), ('pmcid', 'metadata.pmcid'), ('doi', 'metadata.doi'), ('title', 'metadata.title'),
          ('abstract (reference target)', 'metadata.abstract'), ('authors', 'metadata.authors'), ('journal', 'metadata.journal'),
          ('publication dates', 'metadata.dates'), ('publication types', 'metadata.publication_types'), ('MeSH terms', 'metadata.mesh'),
          ('languages', 'metadata.languages'), ('source URL', 'metadata.source_url'), ('raw XML sha256', 'source.raw_sha256'),
          ('retrieval time (UTC)', 'source.retrieved_at_utc'), ('query frame', 'source.query_frame'),
          ('article license (JATS permissions)', 'structured_jats.article_permissions'), ('body sections', 'structured_jats.body'),
          ('tables', 'structured_jats.tables'), ('figures', 'structured_jats.figures'), ('isolated targets', 'structured_jats.isolated_targets')]


def get(rec, path):
    cur = rec
    for k in path.split('.'):
        if not isinstance(cur, dict) or k not in cur: return None
        cur = cur[k]
    return cur


def corpus_tables(processed, acq):
    rel = acq['corpus_release']; year_of = {r['pmid']: r.get('year') for r in acq['records']}
    schema = {k: 0 for k, _ in SCHEMA}; lic = Counter(); n = 0; roles = []
    for role, name in (('main', 'main.jsonl'), ('pilot', 'pilot.jsonl')):
        for rec in records(Path(processed) / name):
            pm = rec['metadata']['pmid']
            lic[(role, license_of(rec))] += 1
            roles.append({'role': role, 'pmid': pm, 'year': year_of.get(pm)})
            if role == 'main':
                n += 1
                for label, path in SCHEMA:
                    v = get(rec, path)
                    if v not in (None, '', [], {}): schema[label] += 1
    for pm in rel['accepted_reserve_pmids']: roles.append({'role': 'reserve', 'pmid': pm, 'year': year_of.get(pm)})
    schema_rows = [{'field': label, 'record_path': path, 'present_in_main': schema[label], 'main_records': n, 'completeness': schema[label] / n} for label, path in SCHEMA]
    lic_rows = [{'role': r, 'license': l, 'records': c} for (r, l), c in sorted(lic.items())]
    acc = acq['acceptance_summary']
    excl = [{'gate_or_status': k, 'candidates_failed_or_pending': v, 'note': 'overlapping: one candidate can fail several gates'} for k, v in acc['failed_or_pending_gates_overlapping'].items()]
    excl += [{'gate_or_status': f'scientific_status={k}', 'candidates_failed_or_pending': v, 'note': 'all 775 metadata candidates'} for k, v in acc['scientific_status'].items()]
    years = Counter((r['role'], r['year']) for r in roles)
    year_rows = [{'role': role, **{y: years.get((role, y), 0) for y in ('2023', '2024', '2025', '2026')}, 'total': sum(v for (ro, _), v in years.items() if ro == role)}
                 for role in ('main', 'pilot', 'reserve')]
    return schema_rows, lic_rows, excl, year_rows


def representation_table(res, qwen_inputs):
    rows = []
    desc = {'rmain512': 'R-main v2 512: section quotas (results .40, methods .25, discussion .20, intro .15), paragraph leads round robin, glossary; target-blind',
            'rmain1024': 'R-main v2 1024 (superset of 512); used by G0/G1/G2', 'ralt512': 'R-alt 512: equal-budget head truncation of the same clean stream',
            'ralt1024': 'R-alt 1024; used by G2-alt'}
    for r in read_csv(res / 'representation_summary.csv'):
        if r['role'] != 'main': continue
        rows.append({'representation': r['representation'], 'description': desc.get(r['representation'], ''), 'n': r['n'], 'tokens_mean': r['tokens_mean'],
                     'share_results': r['share_results'], 'share_methods': r['share_methods'], 'share_discussion': r['share_discussion'],
                     'share_introduction': r['share_introduction'], 'docs_with_results_tokens': r['docs_with_results_tokens'], 'explicitly_truncated': r['explicitly_truncated']})
    tok = defaultdict(list)
    for q in qwen_inputs:
        if q['role'] == 'main':
            for arm in ('L0', 'L1'): tok[arm].append(q[arm]['tokens'])
    for arm, d in (('L0', 'Qwen L0: exactly the R-main 512 lines in chat format'), ('L1', 'Qwen L1: L0 lines kept, extended in source order to <=4096 tokens')):
        if tok[arm]: rows.append({'representation': f'qwen_{arm}', 'description': d, 'n': len(tok[arm]), 'tokens_mean': st.mean(tok[arm])})
    return rows


def fold_table(res, splits):
    rows = []
    for r in read_csv(res / 'splits_summary.csv'):
        if not r['fold'].isdigit(): continue
        rows.append(r)
    sizes = Counter(len(g) for g in splits['groups'])
    rows.append({'fold': 'all', 'train': '', 'validation': '', 'test': sum(int(r['test']) for r in rows),
                 'note': f"{len(splits['groups'])} study-family groups; group sizes {dict(sorted(sizes.items()))}; groups never split across folds; split seed {splits['split_seed']}, inner seed split seed + fold; balance keys {splits['balance_keys']}; near-duplicate edges {len(splits['near_duplicate_edges'])}; max cross-group title Jaccard {splits['near_duplicate_diagnostic']['max_title_jaccard_pair'][0]:.3f}; split sha256 {splits['split_sha256'][:16]}"})
    return rows


# ------------------------------------------------------------------ training, selection
def hparam_table(cfg):
    t, m, q, ev = cfg['training'], cfg['models'], cfg['qwen'], cfg['evaluation']
    lr = cfg.get('locked_recipe', {})
    rows = [('FLAN-T5-base', f"{m['flan']['repo']}@{m['flan']['revision'][:12]} ({m['flan']['license']})"),
            ('Qwen', f"{m['qwen']['repo']}@{m['qwen']['revision'][:12]} ({m['qwen']['license']}), 4-bit NF4"),
            ('BERTScore model', f"{m['bertscore']['repo']}@{str(m['bertscore'].get('revision', ''))[:12]}, layer 17, no IDF, no rescale"),
            ('ROUGE', f"{ev['rouge']['package']}, stemmer={ev['rouge']['use_stemmer']}"),
            ('training seeds', t['training_seeds']), ('HPO seed', t.get('hpo_seed_scope_A')), ('optimizer', t['optimizer']), ('weight decay', t['weight_decay']),
            ('warmup', t['warmup_fraction']), ('effective batch', t['effective_batch']), ('micro-batch', lr.get('micro_batch')), ('precision', lr.get('precision')),
            ('input budget (FLAN)', '1024 tokens'), ('target cap (FLAN)', '383 generated tokens (decoding D-beam2-len384)'),
            ('max epochs / patience', f"{t.get('max_epochs', 15)} / {t.get('patience', 3)} (token-weighted validation NLL)"),
            ('LR grid full FT', t.get('lr_grid', {}).get('full') if isinstance(t.get('lr_grid'), dict) else '3e-5, 1e-4, 3e-4'),
            ('LR grid LoRA', t.get('lr_grid', {}).get('lora') if isinstance(t.get('lr_grid'), dict) else '1e-4, 3e-4, 1e-3'),
            ('LoRA', 'r=8, alpha=16, dropout per config, target q,v; 884,736 trainable parameters'),
            ('Qwen decoding', f"beams {q['num_beams']}, do_sample {q['do_sample']}, repetition_penalty {q['repetition_penalty']}, max_new_tokens {q['max_new_tokens_selected']}"),
            ('Qwen context', q['context_tokens']), ('bootstrap', json.dumps(ev['bootstrap'])), ('hardware', 'Google Colab NVIDIA L4 (24 GB); CPU for extractive and scoring')]
    return [{'item': k, 'value': v if not isinstance(v, (list, dict)) else json.dumps(v)} for k, v in rows]


def hpo_table(durable):
    rows = []
    for k in range(1, 6):
        sel = json.loads((Path(durable) / 'folds' / f'f{k}' / 'lr_selection.json').read_text(encoding='utf8'))
        for method, cands in sel['candidates'].items():
            best = max(cands, key=lambda c: (c['rougeL_f'], c['rouge1_f'], -c['lr']))
            grid = sorted(c['lr'] for c in cands)
            for c in sorted(cands, key=lambda c: c['lr']):
                rows.append({'fold': k, 'method': method, 'lr': c['lr'], 'val_rougeL_f': c['rougeL_f'], 'val_rouge1_f': c['rouge1_f'],
                             'best_val_nll': c['best_val_nll'], 'best_epoch': c['best_epoch'], 'selected': c is best,
                             'selected_at_grid_edge': (c is best) and c['lr'] in (grid[0], grid[-1])})
    return rows


def early_stopping_table(jobs):
    out = []
    groups = defaultdict(list)
    for j in jobs: groups[(j['arm'], j['role'])].append(j)
    for (arm, role), js in sorted(groups.items()):
        be = [int(j['best_epoch']) for j in js]; er = [int(j['epochs_run']) for j in js]
        out.append({'arm': arm, 'role': role, 'jobs': len(js), 'stop_patience': sum(j['stop_reason'] == 'patience' for j in js),
                    'stop_max_epochs': sum(j['stop_reason'] == 'max_epochs' for j in js), 'best_epoch_median': st.median(be), 'best_epoch_min': min(be),
                    'best_epoch_max': max(be), 'epochs_run_median': st.median(er), 'best_at_last_epoch': sum(b == e for b, e in zip(be, er)),
                    'improved_in_last_epoch': sum(j['improved_in_last_epoch'] == 'True' for j in js)})
    return out


def decoding_table(res):
    acc = defaultdict(list)
    for r in read_csv(res / 'decoding_validation.csv'): acc[r['decoding']].append(r)
    out = []
    for d, rs in sorted(acc.items()):
        out.append({'decoding': d, 'num_beams': rs[0]['num_beams'], 'do_sample': rs[0]['do_sample'], 'temperature': rs[0]['temperature'], 'max_length': rs[0]['max_length'],
                    'rows': len(rs), 'val_rougeL_f_mean': st.mean(f(r['rougeL_f']) for r in rs), 'val_rouge1_f_mean': st.mean(f(r['rouge1_f']) for r in rs),
                    'cap_rate_mean': st.mean(f(r['cap_rate']) for r in rs), 'words_to_reference_mean': st.mean(f(r['words_to_reference']) for r in rs),
                    'repeated_trigram_mean': st.mean(f(r['repeated_trigram']) for r in rs), 'selected_in_folds': sum(r['selected'] == 'True' for r in rs) // 2})
    return out


# ------------------------------------------------------------------ results
def system_ci(boot):
    return {(r['system'], r['metric']): r for r in boot if not r['baseline']}


def main_table(res, boot):
    summ = {r['system']: r for r in read_csv(res / 'oof_system_summary.csv')}; ci = system_ci(boot); out = []
    for s in SYSTEMS:
        r = summ[s]; d = DESCRIPTION[s]
        row = {'system': s, 'family': FAMILY[s], 'description': d[0], 'input': d[1], 'training': d[2], 'n_pmids': r['n_pmids'], 'seeds': r['seeds']}
        for m in ('rouge1_f', 'rouge2_f', 'rougeL_f', 'rougeLsum_f', 'bertscore_f'):
            row[m] = f(r[m]); c = ci.get((s, m))
            row[m + '_ci_low'] = f(c['ci_low']) if c else None; row[m + '_ci_high'] = f(c['ci_high']) if c else None
            row[m + '_fold_sd'] = f(r[m + '_fold_sd'])
        row.update(words=f(r['words']), ratio_to_reference=f(r['ratio_to_reference']),
                   rougeL_f_seed_min=f(r.get('rougeL_f_seed_min')), rougeL_f_seed_max=f(r.get('rougeL_f_seed_max')))
        out.append(row)
    return out


def fold_wide(res):
    rows = read_csv(res / 'oof_fold_means.csv'); out = []
    for s in SYSTEMS:
        sub = [r for r in rows if r['system'] == s]
        for m in ('rouge1_f', 'rouge2_f', 'rougeL_f', 'rougeLsum_f', 'bertscore_f', 'words'):
            vals = [f(r[m]) for r in sorted(sub, key=lambda r: int(r['fold']))]
            out.append({'system': s, 'metric': m, **{f'fold{i + 1}': v for i, v in enumerate(vals)}, 'mean_of_folds': st.mean(vals), 'sd_of_folds': st.stdev(vals)})
    return out


def comparisons(boot):
    out = []
    for r in boot:
        if not r['baseline'] or r['metric'] not in BOOT_SHOW: continue
        key = (r['system'], r['baseline'])
        out.append({'comparison': f'{key[0]} - {key[1]}', 'designation': DESIGNATION.get(key, 'exploratory'), 'metric': r['metric'], 'n_pmids': r['n_pmids'],
                    'clusters': r['n_clusters'], 'difference': f(r['estimate']), 'ci_low': f(r['ci_low']), 'ci_high': f(r['ci_high']),
                    'ci_excludes_zero': f(r['ci_low']) > 0 or f(r['ci_high']) < 0, 'wins': r['wins'], 'ties': r['ties'], 'losses': r['losses']})
    return out


def ablation_table(boot):
    idx = {(r['system'], r['baseline'], r['metric']): r for r in boot if r['baseline']}
    keys = {'G1 vs G0': ('G1', 'G0'), 'G2 vs G2-alt': ('G2', 'G2-alt'), 'L1 vs L0': ('L1', 'L0'), 'G2 vs G1': ('G2', 'G1')}
    out = []
    for a in ABLATIONS:
        row = dict(a); k = keys.get(a['experiment'])
        for m in ('rougeL_f', 'rouge1_f', 'bertscore_f', 'rougeL_f_prefix_matched'):
            r = idx.get((*k, m)) if k else None
            row[f'{m}_diff'] = f(r['estimate']) if r else None
            row[f'{m}_ci'] = f"[{float(r['ci_low']):.3f}, {float(r['ci_high']):.3f}]" if r else ''
        out.append(row)
    return out


def score_rows(scores_path):
    return list(records(scores_path))


def behaviour_tables(scores):
    by = defaultdict(list)
    for r in scores: by[r['system']].append(r)
    trunc, bs, num = [], [], []
    for s in SYSTEMS:
        rs = by[s]; n = len(rs)
        cap = [r['cap_reached'] for r in rs if r['cap_reached'] is not None]
        eos = [r['ended_with_eos'] for r in rs if r['ended_with_eos'] is not None]
        trunc.append({'system': s, 'outputs': n, 'words_mean': st.mean(r['words'] for r in rs), 'words_median': st.median(r['words'] for r in rs),
                      'cap_reached_rate': (sum(cap) / len(cap)) if cap else None, 'ended_with_eos_rate': (sum(eos) / len(eos)) if eos else None,
                      'repeated_trigram_mean': st.mean(r['repeated_trigram'] or 0 for r in rs), 'rougeL_f': st.mean(r['rougeL_f'] for r in rs),
                      'rougeL_f_repeats_collapsed': st.mean(r['rougeL_f_collapsed'] for r in rs), 'words_repeats_collapsed': st.mean(r['words_collapsed'] for r in rs),
                      'outputs_with_citation_markers': sum(r['citation_markers'] > 0 for r in rs), 'outputs_starting_with_label': sum(bool(r['starts_with_label']) for r in rs),
                      'note': 'rates over all outputs (trained arms: 900 = 300 PMIDs x 3 seeds); cap/EOS not defined for extractive arms'})
        bs.append({'system': s, 'outputs': n, 'pairs_truncated_rate': sum(r['bs_truncated'] for r in rs) / n,
                   'candidate_over_510_rate': sum(r['bs_cand_tokens'] > 510 for r in rs) / n, 'reference_over_510_rate': sum(r['bs_lost_ref_tokens'] > 0 for r in rs) / n,
                   'mean_lost_candidate_tokens': st.mean(r['bs_lost_cand_tokens'] for r in rs), 'bertscore_f': st.mean(r['bertscore_f'] for r in rs),
                   'bertscore_f_untruncated_mean': st.mean(r['bertscore_f'] for r in rs if not r['bs_truncated']) if any(not r['bs_truncated'] for r in rs) else None})
        pm = defaultdict(list)
        for r in rs: pm[r['pmid']].append(r)
        def per_article(key):
            return st.mean(st.mean(x[key] for x in v) for v in pm.values())
        def total(key):
            return sum(st.mean(x[key] for x in v) for v in pm.values())
        ext = s in ('E0', 'E1')  # locked chain used the extractive output as 'input'; their real input is the full clean text
        num.append({'system': s, 'pmids': len(pm), 'reference_numbers_total': total('ref_numbers'), 'in_clean_full_text_total': total('ref_in_source'),
                    'in_model_input_total': total('ref_in_source') if ext else total('ref_in_input'), 'transferred_to_output_total': total('ref_in_output'),
                    'reference_numbers_per_article': per_article('ref_numbers'), 'in_clean_full_text_per_article': per_article('ref_in_source'),
                    'in_model_input_per_article': per_article('ref_in_source') if ext else per_article('ref_in_input'),
                    'transferred_to_output_per_article': per_article('ref_in_output'),
                    'input_definition': 'full clean text (locked ref_in_input was self-referential for extractive arms)' if ext else 'actual model input',
                    'outputs_with_number_absent_from_source': sum(r['out_not_in_source'] > 0 for r in rs), 'outputs': n,
                    'note': 'automatic string match pointer (seed-mean per PMID); a match does not prove correct context, unit or direction; flags need manual review'})
    return trunc, bs, num


def cost_tables(jobs, budget):
    acc = defaultdict(list)
    for j in jobs: acc[(j['arm'], j['role'], j['method'])].append(j)
    rows = []
    for (arm, role, method), js in sorted(acc.items()):
        rows.append({'item': f'{arm} {role} training', 'method': method, 'jobs': len(js), 'wall_hours_total': sum(f(j['wall_seconds']) for j in js) / 3600,
                     'minutes_per_job_mean': st.mean(f(j['wall_seconds']) for j in js) / 60,
                     'seconds_per_update_mean': st.mean(f(j['update_seconds']) / max(1, int(j['updates'])) for j in js),
                     'peak_allocated_gb_max': max(f(j['peak_allocated_gb']) for j in js), 'trainable_parameters': js[0]['trainable_parameters'],
                     'source': 'results/plan005/training_jobs.csv (measured)'})
    recorded = [('Qwen L0 generation (300 articles)', 4.38, '52.5 s/article; peak 6.1 GB'), ('Qwen L1 generation (300 articles)', 6.85, '82.2 s/article; peak 8.9 GB'),
                ('FLAN G1 test generation', 0.38, '1.5 s/output'), ('FLAN G2 test generation', 0.47, '1.9 s/output'), ('FLAN G2-alt test generation', 0.47, ''),
                ('validation generation (HPO + decoding)', 2.06, '')]
    for item, h, note in recorded:
        rows.append({'item': item, 'wall_hours_total': h, 'note': note, 'source': 'Plan 005 record from run logs (not re-measured here)'})
    rows.append({'item': 'checkpoint sizes', 'note': 'full FT state 2.97 GB, best full weights 0.99 GB, LoRA state 10.8 MB (Plan 005 S3 profile); full FT best weights deleted after OOF (retain_full_ft_weights_after_oof=false)',
                 'source': 'Plan 005 record'})
    ledger = []
    for s in budget['sessions']:
        ledger.append({'session_mode': s['mode'], 'gpu': s['gpu'], 'cu_per_hour': s['cu_per_hour'], 'charged_hours': s['charged'] / 3600, 'cu': s['charged'] / 3600 * s['cu_per_hour']})
    ledger.append({'session_mode': 'total Plan 005', 'charged_hours': budget['seconds_charged'] / 3600, 'cu': budget['cu_charged']})
    return rows, ledger


def histories(durable):
    out = []
    for p in sorted((Path(durable) / 'jobs').glob('*/COMPLETE.json')):
        d = json.loads(p.read_text(encoding='utf8')); sp = d.get('spec') or {}
        if 'arm' not in sp or 'history' not in d: continue  # non-training job records (e.g. Qwen generation)
        out.append({'job_id': sp['job_id'], 'arm': sp['arm'], 'role': sp['role'], 'fold': sp['fold'], 'seed': sp['seed'], 'lr': sp['lr'],
                    'best_epoch': d['best_epoch'], 'stop_reason': d['stop_reason'], 'epochs': [h['epoch'] for h in d['history']], 'val_nll': [h['val_nll'] for h in d['history']]})
    return out


# ------------------------------------------------------------------ figures
COL = {'extractive': '#00b894', 'FLAN-T5-base': '#257de0', 'Qwen2.5-7B-Instruct': '#f47230'}
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'


def style(plt):
    plt.rcParams.update({'font.size': 9, 'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2, 'ytick.color': INK2,
                         'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': .6,
                         'axes.axisbelow': True, 'font.family': 'DejaVu Sans', 'svg.fonttype': 'none', 'figure.facecolor': 'white'})


def save(fig, out, name):
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / f'{name}.svg', bbox_inches='tight'); fig.savefig(out / f'{name}.png', dpi=300, bbox_inches='tight')


def family_legend(ax, plt, fams=('extractive', 'FLAN-T5-base', 'Qwen2.5-7B-Instruct'), loc='lower right'):
    from matplotlib.lines import Line2D
    ax.legend(handles=[Line2D([], [], marker='o', ls='', color=COL[x], markersize=6, label=x) for x in fams], loc=loc, frameon=False, fontsize=8)


def figures(out, main, comps, trunc, num, hist, costs, scores):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    style(plt); made = []
    order = list(SYSTEMS)[::-1]
    # 1 main performance
    fig, axes = plt.subplots(1, 4, figsize=(11, 3.4), sharey=True)
    for ax, (m, lab) in zip(axes, (('rouge1_f', 'ROUGE-1 F1'), ('rouge2_f', 'ROUGE-2 F1'), ('rougeL_f', 'ROUGE-L F1'), ('bertscore_f', 'BERTScore F1'))):
        for i, s in enumerate(order):
            r = next(x for x in main if x['system'] == s); c = COL[FAMILY[s]]
            ax.plot([r[m + '_ci_low'], r[m + '_ci_high']], [i, i], color=c, lw=2, solid_capstyle='round')
            ax.plot(r[m], i, 'o', color=c, markersize=6, markeredgecolor='white', markeredgewidth=1)
        ax.set_title(lab, fontsize=9, color=INK); ax.set_yticks(range(len(order))); ax.set_yticklabels(order)
    axes[0].set_ylabel('system')
    from matplotlib.lines import Line2D
    fig.legend(handles=[Line2D([], [], marker='o', ls='', color=COL[x], markersize=6, label=x) for x in COL], loc='lower right', ncol=3, frameon=False, fontsize=8, bbox_to_anchor=(1, -0.08))
    fig.suptitle('Out-of-fold test performance, 300 articles (point = mean; bar = 95% cluster-bootstrap CI)', fontsize=10, color=INK, x=0.01, ha='left')
    fig.text(0.01, -0.04, 'Trained FLAN arms: seed-mean per article (3 seeds). CIs are conditional on the trained models.', fontsize=7.5, color=INK2)
    save(fig, out, 'fig1_main_performance'); plt.close(fig); made.append('fig1_main_performance')
    # 2 full FT vs LoRA quality and cost
    fin = {a: [c for c in costs if c.get('item') == f'{a} final training'] for a in ('G1', 'G2')}
    fig, axes = plt.subplots(1, 4, figsize=(12, 2.6), sharey=True)
    fig.subplots_adjust(wspace=0.35)
    q = {s: next(x for x in main if x['system'] == s) for s in ('G1', 'G2')}
    ax = axes[0]
    for i, s in enumerate(('G2', 'G1')):
        r = q[s]; ax.plot([r['rougeL_f_ci_low'], r['rougeL_f_ci_high']], [i, i], color=COL['FLAN-T5-base'], lw=2); ax.plot(r['rougeL_f'], i, 'o', color=COL['FLAN-T5-base'], markeredgecolor='white')
    ax.set_yticks([0, 1]); ax.set_yticklabels(['G2 LoRA', 'G1 full FT']); ax.set_title('ROUGE-L F1, 95% CI', fontsize=9)
    vals = [('trainable parameters (M, log scale)', [884736 / 1e6, 247577856 / 1e6], '{:.2f}'), ('minutes per final job', [fin['G2'][0]['minutes_per_job_mean'], fin['G1'][0]['minutes_per_job_mean']], '{:.1f}'),
            ('peak GPU memory (GB)', [fin['G2'][0]['peak_allocated_gb_max'], fin['G1'][0]['peak_allocated_gb_max']], '{:.1f}')]
    for ax, (lab, v, fmt) in zip(axes[1:], vals):
        ax.barh([0, 1], v, color=COL['FLAN-T5-base'], height=.5); ax.set_title(lab, fontsize=9)
        if 'parameters' in lab: ax.set_xscale('log'); ax.set_xlim(0.1, max(v) * 12)
        else: ax.set_xlim(0, max(v) * 1.35)
        for i, x in enumerate(v): ax.text(x, i, ' ' + fmt.format(x), va='center', fontsize=8, color=INK)
        ax.grid(axis='y', visible=False)
    fig.suptitle('Full fine-tuning vs LoRA on FLAN-T5-base (same data, folds, LR-grid size, decoding; NVIDIA L4)', fontsize=10, x=0.01, ha='left', y=1.06)
    save(fig, out, 'fig2_fullft_vs_lora'); plt.close(fig); made.append('fig2_fullft_vs_lora')
    # 3 number chain
    sysn = [s for s in ('E1', 'G0', 'G1', 'G2', 'G2-alt', 'L0', 'L1')]
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    ref = next(x for x in num if x['system'] == 'G1')
    y = range(len(sysn))
    inp = [next(x for x in num if x['system'] == s)['in_model_input_per_article'] for s in sysn]
    outv = [next(x for x in num if x['system'] == s)['transferred_to_output_per_article'] for s in sysn]
    ax.barh([i + .18 for i in y], inp, height=.34, color='#257de0', label='reference numbers present in the model input')
    ax.barh([i - .18 for i in y], outv, height=.34, color='#f47230', label='reference numbers reproduced in the output')
    ax.axvline(ref['reference_numbers_per_article'], color=INK2, ls='--', lw=1); ax.axvline(ref['in_clean_full_text_per_article'], color=INK2, ls=':', lw=1)
    ax.text(ref['reference_numbers_per_article'], len(sysn) - .4, ' in author abstract', fontsize=7.5, color=INK2)
    ax.text(ref['in_clean_full_text_per_article'], len(sysn) - .75, 'found in clean full text ', fontsize=7.5, color=INK2, ha='right')
    ax.set_yticks(list(y)); ax.set_yticklabels(sysn); ax.set_xlabel('numeric values per article (mean over 300 articles)')
    ax.legend(loc='lower right', frameon=False, fontsize=8); ax.grid(axis='y', visible=False)
    ax.set_title('Source -> input -> output transfer of reference numbers (automatic string match)', fontsize=10, loc='left')
    fig.text(0.01, -0.05, 'E1 input = full clean text. A match is a pointer, not proof of correct context, unit or direction.', fontsize=7.5, color=INK2)
    save(fig, out, 'fig3_number_chain'); plt.close(fig); made.append('fig3_number_chain')
    # 4 length, repetition, truncation
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.4), gridspec_kw={'width_ratios': [1.6, 1, 1]})
    ax = axes[0]; data = [[r['words'] for r in scores if r['system'] == s] for s in order]
    bp = ax.boxplot(data, orientation='horizontal', widths=.5, showfliers=False, patch_artist=True, medianprops={'color': INK})
    for patch, s in zip(bp['boxes'], order): patch.set_facecolor(COL[FAMILY[s]]); patch.set_alpha(.55); patch.set_edgecolor(COL[FAMILY[s]])
    refw = st.median(r['ref_words'] for r in scores if r['system'] == 'E0') if 'ref_words' in scores[0] else None
    ax.set_yticks(range(1, len(order) + 1)); ax.set_yticklabels(order); ax.set_xlabel('output length (words)'); ax.set_title('Output length', fontsize=9)
    if refw: ax.axvline(refw, color=INK2, ls='--', lw=1); ax.text(refw, len(order) + .45, ' reference median', fontsize=7.5, color=INK2)
    tr = {x['system']: x for x in trunc}
    for ax, key, lab in ((axes[1], 'cap_reached_rate', 'share of outputs cut at the token cap'), (axes[2], 'repeated_trigram_mean', 'mean repeated-trigram share')):
        v = [tr[s][key] for s in order]
        ax.barh(range(len(order)), [x or 0 for x in v], color=[COL[FAMILY[s]] for s in order], height=.5)
        for i, x in enumerate(v): ax.text((x or 0), i, ' n/a' if x is None else f' {x:.2f}', va='center', fontsize=7.5, color=INK)
        ax.set_yticks(range(len(order))); ax.set_yticklabels(order); ax.set_title(lab, fontsize=9); ax.grid(axis='y', visible=False); ax.set_xlim(0, 1.05)
    from matplotlib.lines import Line2D
    fig.legend(handles=[Line2D([], [], marker='s', ls='', color=COL[x], markersize=7, label=x) for x in COL], loc='lower right', ncol=3, frameon=False, fontsize=8, bbox_to_anchor=(1, -0.08))
    fig.suptitle('Length, truncation and repetition (all outputs; FLAN cap 383 tokens, Qwen cap 1024)', fontsize=10, x=0.01, ha='left')
    save(fig, out, 'fig4_length_repetition_truncation'); plt.close(fig); made.append('fig4_length_repetition_truncation')
    # 5 learning curves (final jobs)
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.2), sharey=True)
    for ax, arm in zip(axes, ('G1', 'G2', 'G2-alt')):
        hs = [h for h in hist if h['arm'] == arm and h['role'] == 'final']
        for h in hs:
            ax.plot(h['epochs'], h['val_nll'], color=COL['FLAN-T5-base'], lw=1, alpha=.45)
            bi = h['epochs'].index(h['best_epoch']); ax.plot(h['best_epoch'], h['val_nll'][bi], 'o', color=COL['FLAN-T5-base'], markersize=4, markeredgecolor='white', markeredgewidth=.6)
        ms = sum(h['stop_reason'] == 'max_epochs' for h in hs)
        ax.set_title(f'{arm}: {ms} of {len(hs)} runs reached the 15-epoch cap', fontsize=9); ax.set_xlabel('epoch'); ax.set_xticks(range(1, 16, 2))
    axes[0].set_ylabel('validation NLL (token-weighted)')
    fig.suptitle('Validation learning curves of the 45 final runs (5 folds x 3 seeds per arm; dot = restored best epoch; patience 3)', fontsize=10, x=0.01, ha='left', y=1.03)
    save(fig, out, 'fig5_learning_curves'); plt.close(fig); made.append('fig5_learning_curves')
    # 6 ablation / comparison forest plot
    sel = [('G1', 'G0'), ('G2', 'G2-alt'), ('L1', 'L0'), ('G2', 'G1'), ('G1', 'E1'), ('G2', 'E1'), ('L0', 'G1'), ('L1', 'G1')]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
    for ax, m, lab in ((axes[0], 'rougeL_f', 'ROUGE-L F1 difference'), (axes[1], 'bertscore_f', 'BERTScore F1 difference')):
        for i, (a, b) in enumerate(sel[::-1]):
            r = next((x for x in comps if x['comparison'] == f'{a} - {b}' and x['metric'] == m), None)
            if not r: continue
            prim = r['designation'].startswith('primary'); c = '#257de0' if r['designation'].startswith(('primary', 'secondary')) else '#f47230'
            ax.plot([r['ci_low'], r['ci_high']], [i, i], color=c, lw=2); ax.plot(r['difference'], i, 'D' if prim else 'o', color=c, markersize=6, markeredgecolor='white')
        ax.axvline(0, color=INK2, lw=.8); ax.set_title(lab, fontsize=9)
        from matplotlib.ticker import MaxNLocator; ax.xaxis.set_major_locator(MaxNLocator(5))
        ax.set_yticks(range(len(sel))); ax.set_yticklabels([f'{a} - {b}' for a, b in sel[::-1]])
    from matplotlib.lines import Line2D
    axes[1].legend(handles=[Line2D([], [], marker='D', ls='', color='#257de0', label='primary (pre-specified)'), Line2D([], [], marker='o', ls='', color='#257de0', label='secondary (planned)'),
                            Line2D([], [], marker='o', ls='', color='#f47230', label='exploratory (added after FLAN results)')], frameon=False, fontsize=8, loc='upper left', bbox_to_anchor=(0, -0.12), ncol=3)
    fig.suptitle('Paired differences with 95% family-clustered bootstrap CIs (300 articles, 10,000 replicates)', fontsize=10, x=0.01, ha='left')
    fig.text(0.01, -0.13, 'Ablations: G1-G0 (fine-tuning), G2-G2-alt (section-aware selection), L1-L0 (context length). Qwen vs FLAN rows change several factors at once.', fontsize=7.5, color=INK2)
    save(fig, out, 'fig6_ablation_differences'); plt.close(fig); made.append('fig6_ablation_differences')
    return made


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--results', default='results/plan005'); p.add_argument('--durable-dir', default='runs/plan005-main/plan005-share-qwen')
    p.add_argument('--scores', default='runs/plan005-main/eval/scores.jsonl'); p.add_argument('--config', default='configs/plan005_task_a.json')
    p.add_argument('--acquisition', default='results/feasibility/plan003_acquisition.json'); p.add_argument('--processed', default='data/processed/plan003')
    p.add_argument('--data-dir', default='data/processed/plan005'); p.add_argument('--draft', default='runs/plan005-main/eval/review/agent_draft.json')
    a = p.parse_args()
    res = Path(a.results); out = res / 'report_tables'; figs = out / 'figures'
    locked = [a.scores] + [str(x) for x in sorted(res.glob('*.csv')) if x.name != 'oof_compression.csv']
    before = {x: sha(x) for x in locked}
    acq = json.loads(Path(a.acquisition).read_text(encoding='utf8')); cfg = json.loads(Path(a.config).read_text(encoding='utf8'))
    splits = json.loads((Path(a.data_dir) / 'splits.json').read_text(encoding='utf8'))
    boot = read_csv(res / 'oof_paired_bootstrap.csv'); jobs = read_csv(res / 'training_jobs.csv')
    budget = json.loads((Path(a.durable_dir) / 'budget.json').read_text(encoding='utf8'))
    scores = score_rows(a.scores)
    targets = {t['pmid']: len(t['text'].split()) for t in records(Path(a.data_dir) / 'targets.jsonl')}
    for r in scores: r['ref_words'] = targets[r['pmid']]
    frames, stages = acquisition_tables(acq)
    schema, lic, excl, years = corpus_tables(a.processed, acq)
    main_rows = main_table(res, boot); comps = comparisons(boot)
    trunc, bs, num = behaviour_tables(scores); costs, ledger = cost_tables(jobs, budget)
    tables = {
        'T01a_query_frames.csv': frames, 'T01b_acquisition_stages.csv': stages, 'T02_metadata_schema.csv': schema,
        'T03a_license_by_role.csv': lic, 'T03b_exclusion_gates.csv': excl, 'T04_roles_by_year.csv': years,
        'T05_representations.csv': representation_table(res, list(records(Path(a.data_dir) / 'qwen_inputs.jsonl'))),
        'T06_folds_family_isolation.csv': fold_table(res, splits), 'T07_models_hyperparameters.csv': hparam_table(cfg),
        'T08_hpo_selection.csv': hpo_table(a.durable_dir), 'T09_early_stopping.csv': early_stopping_table(jobs),
        'T10_decoding_validation.csv': decoding_table(res), 'T11_main_results.csv': main_rows, 'T12_fold_means.csv': fold_wide(res),
        'T13_comparisons_bootstrap.csv': comps, 'T14_ablations.csv': ablation_table(boot),
        'T15_truncation_repetition.csv': trunc, 'T16_bertscore_truncation.csv': bs, 'T17_number_chain.csv': num,
        'T18a_cost_runtime.csv': costs, 'T18b_compute_ledger.csv': ledger,
    }
    for name, rows in tables.items(): write_csv(out / name, rows)
    hist = histories(a.durable_dir)
    write_csv(out / 'T19_learning_curves_long.csv', [{'job_id': h['job_id'], 'arm': h['arm'], 'role': h['role'], 'fold': h['fold'], 'seed': h['seed'], 'lr': h['lr'],
                                                     'epoch': e, 'val_nll': v, 'best_epoch': h['best_epoch'], 'stop_reason': h['stop_reason']}
                                                    for h in hist for e, v in zip(h['epochs'], h['val_nll'])])
    if Path(a.draft).exists():
        from src.task_a_review import draft_rows
        write_csv(res / 'review' / 'agent_draft_labels.csv', draft_rows(json.loads(Path(a.draft).read_text(encoding='utf8'))))
    made = figures(figs, main_rows, comps, trunc, num, hist, costs, scores)
    changed = [x for x in locked if sha(x) != before[x]]
    if changed: raise RuntimeError(f'Locked files changed: {changed}')
    print(json.dumps({'tables': len(tables) + 1, 'figures': made, 'locked_files_unchanged': len(locked)}, indent=1))


if __name__ == '__main__':
    main()
