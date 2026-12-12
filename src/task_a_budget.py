"""Plan 005 capacity calculator: measured S3 profile -> hours and CU per scope (A/B/C), realized
epochs (5/10/15), input length and Qwen coverage. Planning arithmetic only, not a result.

Use: python -m src.task_a_budget --profile profile.json --cu-per-hour 1.9 --cu-available 190 --hours-available 50
"""
from __future__ import annotations

import argparse
from datetime import datetime
import json
import math

from src.document_representation import load_json

# Train-job counts per scope (unique trainings, HPO + finals - reused seed-23 HPO winners).
JOBS = {'A': {'full': 30, 'lora': 45, 'hpo': 30, 'finals': 45},
        'B': {'full': 25, 'lora': 40, 'hpo': 30, 'finals': 45},
        'C': {'full': 20, 'lora': 20, 'hpo': 20, 'finals': 30}}
TRAIN, VAL, TEST, FOLDS, UPDATES = 216, 24, 60, 5, 27


def _gen(profile, L, name):
    rows = [g for g in profile.get('generation', []) if g['input_tokens'] == L and g['decoding'] == name]
    if not rows:
        rows = [g for g in profile.get('generation', []) if g['decoding'] == name]
    if not rows: raise KeyError(f'profile lacks generation timing {name}')
    return rows[0]['seconds_per_doc_worst']


def _real(profile, L, method):
    r = [x for x in profile.get('real', []) if x['input_tokens'] == L and x['method'] == method]
    if not r: raise KeyError(f'profile lacks real update timing {method}/{L}')
    return r[0]


def scenario(profile, scope, L, epochs, qwen_docs=0, gen_fraction=1.0, load_seconds=25.0, margin=.25):
    """Hours for one scope. Generation uses worst-case (EOS suppressed) timings x gen_fraction."""
    j = JOBS[scope]; parts = {}
    train_h = 0.0
    for method in ('full', 'lora'):
        r = _real(profile, L, method)
        epoch = UPDATES * r['update_seconds_mean'] + VAL * r['val_nll_seconds_per_doc']
        snap = profile['checkpoint'].get(method, {}).get('snapshot_seconds') or 0
        snaps = math.ceil(epochs * epoch / 900)  # state snapshots only on the 15-minute interval
        best = profile['checkpoint'].get(method, {}).get('best_save_seconds', 15 if method == 'full' else 1)
        train_h += j[method] * (load_seconds + epochs * epoch + snaps * snap + best) / 3600
    parts['training'] = train_h
    g = lambda n: _gen(profile, L, n) * gen_fraction
    parts['hpo_generation'] = j['hpo'] * VAL * g('greedy-new512') / 3600
    per_fold = 2 * VAL * (3 * g('beam4-len150') + 2 * g('beam6-len150') + 3 * g('sample-len150') + 2 * g('beam6-len640')) + 8 * 3 * 2 * g('sample-len150')
    parts['decoding_selection'] = FOLDS * per_fold / 3600
    parts['final_generation'] = j['finals'] * (VAL + TEST) * g('beam6-len640') / 3600
    parts['g0_generation'] = FOLDS * (VAL + TEST) * g('beam6-len640') / 3600
    q = profile.get('qwen_seconds_per_doc')
    if qwen_docs and not q: raise KeyError('Qwen pilot timing not measured')
    parts['qwen'] = qwen_docs * 2 * q / 3600 if qwen_docs else 0.0
    parts['evaluation'] = 0.5
    base = sum(parts.values())
    return {'scope': scope, 'input_tokens': L, 'epochs': epochs, 'qwen_docs': qwen_docs, 'gen_fraction': gen_fraction,
            'parts_hours': {k: round(v, 2) for k, v in parts.items()}, 'hours': base, 'hours_with_margin': base * (1 + margin)}


def table(profile, cu_per_hour, hours_available, cu_available, lengths=(512, 1024), qwen_options=(300, 50, 0)):
    rows = []
    for L in lengths:
        for scope in ('A', 'B', 'C'):
            for epochs in (5, 10, 15):
                for qd in qwen_options:
                    try: s = scenario(profile, scope, L, epochs, qd)
                    except KeyError as e: rows.append({'scope': scope, 'input_tokens': L, 'epochs': epochs, 'qwen_docs': qd, 'error': str(e)}); continue
                    s['cu_with_margin'] = s['hours_with_margin'] * cu_per_hour
                    s['fits'] = s['hours_with_margin'] <= hours_available and s['cu_with_margin'] <= cu_available
                    rows.append(s)
    return rows


def recommend(rows):
    """Widest A->B->C at 10 realized epochs with 25% margin; then 1024 before 512; Qwen 300 -> 50 -> 0."""
    for scope in ('A', 'B', 'C'):  # mandatory training coverage first, then 1024 input, then Qwen coverage
        for L in (1024, 512):
            for qd in (300, 50, 0):
                hit = [r for r in rows if r.get('fits') and r['scope'] == scope and r['epochs'] == 10 and r['input_tokens'] == L and r['qwen_docs'] == qd]
                if hit: return hit[0]
    return None


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--profile', required=True); p.add_argument('--cu-per-hour', type=float, required=True)
    p.add_argument('--cu-available', type=float, required=True); p.add_argument('--hours-available', type=float)
    p.add_argument('--deadline', default='2026-12-15T12:00:00+03:00'); p.add_argument('--reserve-hours', type=float, default=4.0)
    a = p.parse_args(); prof = load_json(a.profile)
    hours = a.hours_available
    if hours is None:
        hours = (datetime.fromisoformat(a.deadline) - datetime.now().astimezone()).total_seconds() / 3600 - a.reserve_hours
    rows = table(prof, a.cu_per_hour, hours, a.cu_available)
    print(json.dumps({'hours_available': hours, 'cu_available': a.cu_available, 'recommendation': recommend(rows),
                      'rows': rows}, indent=1))


if __name__ == '__main__':
    main()
