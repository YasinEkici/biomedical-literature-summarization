"""Plan 005 CPU tests: data contract, splits, training/resume/queue invariants, budget, evaluation.
No downloads, no GPU, tiny randomly initialised T5 models only."""
import copy
import hashlib
import json
from pathlib import Path
import re
import tempfile
import time
import unittest
from unittest.mock import patch

from src.document_representation import digest, write_json
from src import task_a_data as D
from src import task_a_train as T
from src import task_a_budget as B
from src import task_a_eval as E

ROOT = Path(__file__).resolve().parents[1]


class FakeTok:
    """Whitespace tokenizer with T5-like specials (pad 0, eos 1)."""
    pad_token_id, eos_token_id = 0, 1

    def __init__(self, vocab=60):
        self.vocab = vocab

    def _ids(self, text):
        return [2 + int(hashlib.md5(w.encode()).hexdigest(), 16) % (self.vocab - 2) for w in text.split()]

    def encode(self, text, add_special_tokens=True):
        ids = self._ids(text)
        return ids + [1] if add_special_tokens else ids

    def __call__(self, text, add_special_tokens=True, return_offsets_mapping=False):
        out = {'input_ids': self.encode(text, add_special_tokens)}
        if return_offsets_mapping:
            out['offset_mapping'] = [(m.start(), m.end()) for m in re.finditer(r'\S+', text)]
        return out

    def decode(self, ids, skip_special_tokens=True):
        return ' '.join(f'w{i}' for i in ids if not (skip_special_tokens and i in (0, 1)))


def block(kind, sections, text, i):
    return {'kind': kind, 'sections': sections, 'text': text, 'source_path': f'/p[{i}]', 'block_id': f'/p[{i}]'}


def clean_doc():
    b = [block('heading', ['1. Introduction'], '1. Introduction', 0),
         block('paragraph', ['1. Introduction'], 'Parkinson disease is common in older adults worldwide. Tremor is a frequent sign of the disease. '
               'It is characterized by rhythmic shaking of the hands (Smith et al. 2019).', 1),
         block('text', ['2. Methods'], '2.1.', 2),
         block('paragraph', ['2. Methods', '2.1. Animals'], 'We used a rodent model induced by rotenone (ROT) in adult rats. ROT was injected daily for five weeks.', 3),
         block('paragraph', ['3. Results'], 'ROT-induced loss of neurons was reduced by treatment in all animals. The effect was large and significant.', 4),
         block('paragraph', ['4. Discussion'], 'Our data show that the treatment protects dopaminergic neurons in this model of disease.', 5)]
    return {'pmid': '1', 'blocks': b}


class DataContractTests(unittest.TestCase):
    def setUp(self):
        self.tok = FakeTok()

    def test_splitter_keeps_citations_and_abbreviations(self):
        s = D.split_sentences('Shown before (Smith et al. 2019). Next one follows here. See Fig. 2 for data. Values (p < 0.05. Not split) end.')
        self.assertEqual(s[0], 'Shown before (Smith et al. 2019).')
        self.assertIn('See Fig. 2 for data.', s)
        self.assertTrue(any('(p < 0.05. Not split)' in x for x in s))

    def test_crumbs_dropped_headings_cleaned_definitions(self):
        items = D.candidates(clean_doc(), self.tok)
        self.assertFalse(any(p['text'] == '2.1.' for p in items))
        self.assertEqual({p['heading'] for p in items}, {'Introduction', 'Animals', 'Results', 'Discussion'})
        self.assertEqual(D.definitions(clean_doc())['ROT'], 'rotenone')
        self.assertEqual(D.used_abbreviations(['ROT-induced loss in HCs']), {'ROT': 1, 'HC': 1})

    def test_rmain_v2_budget_anaphora_glossary_superset_and_determinism(self):
        doc = clean_doc(); items = D.candidates(doc, self.tok); defs = D.definitions(doc)
        r = D.rmain_v2(items, self.tok, 60, defs=defs, glossary_reserve=6)
        self.assertLessEqual(r['token_count'], 60)
        text = r['input_text']
        if 'It is characterized' in text:  # anaphoric sentence never appears without its antecedent
            self.assertIn('Tremor is a frequent sign', text)
        self.assertIn('ROT = rotenone', text) if 'ROT' in ' '.join(r['source_lines'][1:]) and '(ROT)' not in text else None
        locked = {i for i, p in enumerate(items) if p['id'] in set(r['passage_ids'])}
        big = D.rmain_v2(items, self.tok, 120, locked=locked, locked_glossary=r['glossary'], defs=defs)
        self.assertTrue(set(r['passage_ids']) <= set(big['passage_ids']))
        self.assertEqual(r, D.rmain_v2(items, self.tok, 60, defs=defs, glossary_reserve=6))

    def test_ralt_exact_budget_and_explicit_truncation(self):
        items = D.candidates(clean_doc(), self.tok)
        a = D.ralt_lead(items, self.tok, 30)
        self.assertEqual(a['token_count'], 30); self.assertEqual(a['input_ids'][-1], 1); self.assertTrue(a['partial_last_passage'])

    def test_target_one_eos_and_label_policy(self):
        t = D.target_text([{'label': 'BACKGROUND', 'text': 'A  b.'}, {'label': None, 'text': 'C.'}])
        self.assertEqual(t, 'BACKGROUND: A b. C.')
        self.assertEqual(D.target_ids(t, self.tok).count(1), 1)
        self.assertEqual(D.strip_labels('Background: x. RESULTS: y.', ['BACKGROUND', 'RESULTS']), 'x. y.')

    def test_group_folds_disjoint_once_and_deterministic(self):
        meta = {}
        for i in range(300):
            fam = 'fam-big' if i < 7 else ('fam-pair' if i < 9 else f'study-{i}')
            meta[str(1000 + i)] = {'family': fam, 'title': f'title number {i} unique words {i * 7}', 'abstract': f'abstract {i} ' * 3,
                                   'year': str(2023 + i % 4), 'length_bin': i % 3, 'strata': [f'y{i % 4}', f'l{i % 3}', f'c{i % 2}']}
        cfg = {'folds': 5, 'split_seed': 2026, 'inner_validation_size': 24, 'near_duplicate': {'title_threshold': .8, 'abstract_threshold': .5}}
        s1 = D.make_splits(meta, cfg); s2 = D.make_splits(copy.deepcopy(meta), cfg)
        self.assertEqual(s1['split_sha256'], s2['split_sha256'])
        self.assertEqual(sorted(p for f in s1['folds'] for p in f['test']), sorted(meta))
        for f in s1['folds']:
            self.assertEqual(len(f['validation']), 24); self.assertTrue(55 <= len(f['test']) <= 65)
            fam = lambda ids: {meta[p]['family'] for p in ids}
            self.assertFalse(fam(f['train']) & fam(f['validation']) or fam(f['train']) & fam(f['test']) or fam(f['validation']) & fam(f['test']))
            self.assertEqual(len(f['qwen_subset']), 10); self.assertTrue(set(f['qwen_subset']) <= set(f['test']))

    def test_near_duplicate_titles_are_grouped(self):
        meta = {'1': {'family': 'a', 'title': 'Gut microbiome in Parkinson disease cohort', 'abstract': 'x y z w v u'},
                '2': {'family': 'b', 'title': 'Gut microbiome in Parkinson disease cohort', 'abstract': 'q r s t'},
                '3': {'family': 'c', 'title': 'Other', 'abstract': 'k'}}
        edges, _ = D.near_duplicate_edges(meta)
        self.assertEqual([e[:2] for e in edges], [('1', '2')])
        self.assertIn(['1', '2'], D.groups_from(meta, edges))


def tiny_t5():
    from transformers import T5Config, T5ForConditionalGeneration
    cfg = T5Config(vocab_size=60, d_model=16, d_ff=32, num_layers=1, num_decoder_layers=1, num_heads=2, d_kv=8,
                   decoder_start_token_id=0, eos_token_id=1, pad_token_id=0, dropout_rate=0.0)
    return T5ForConditionalGeneration(cfg)


def train_cfg(**kw):
    tc = {'effective_batch': 4, 'max_epochs': 3, 'patience': 3, 'min_delta': 0.0, 'weight_decay': 0.01, 'no_decay': ['bias', 'layer_norm'],
          'warmup_fraction': .1, 'grad_clip_norm': 1.0, 'snapshot': {'every_epoch_max_bytes': 0, 'interval_minutes': 0},
          'lora': {'r': 2, 'alpha': 4, 'dropout': 0.0, 'bias': 'none', 'target_modules': ['q', 'v']}, 'hard_target_cap': 1024}
    tc.update(kw); return {'training': tc}


def toy_examples(n=10, seed=0):
    import random
    r = random.Random(seed)
    return [{'pmid': str(100 + i), 'input_ids': [r.randrange(2, 60) for _ in range(r.randrange(4, 9))] + [1],
             'labels': [r.randrange(2, 60) for _ in range(r.randrange(2, 7))] + [1]} for i in range(n)]


class TrainingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.root = Path(self.tmp.name)
        self.env = T.Env('fp32', allow_cpu=True)

    def store(self, name):
        return T.Store(self.root / name / 'durable', self.root / name / 'local')

    def test_code_hash_ignores_checkout_line_endings(self):
        crlf, lf, other = self.root / 'crlf.py', self.root / 'lf.py', self.root / 'other.py'
        crlf.write_bytes(b'a = 1\r\nb = 2\r\n'); lf.write_bytes(b'a = 1\nb = 2\n'); other.write_bytes(b'a = 1\nb = 3\n')
        for prepared in (crlf, lf):
            self.assertTrue(T.same_code(lf, digest(prepared)) and T.same_code(crlf, digest(prepared)))
            self.assertFalse(T.same_code(other, digest(prepared)))

    def test_windows_keep_last_incomplete_group(self):
        w = T.windows(10, 3, 4, 2)
        self.assertEqual([sum(len(m) for m in x) for x in w], [4, 4, 2])
        self.assertEqual(sorted(j for x in w for m in x for j in m), list(range(10)))

    def test_accumulated_loss_equals_full_batch_token_mean(self):
        torch = self.env.torch; ex = toy_examples(3)
        m1 = tiny_t5(); torch.manual_seed(0); m2 = copy.deepcopy(m1)
        n_tok = sum(len(e['labels']) for e in ex)
        for e in ex:
            (T.token_nll_sum(torch, m1, T.collate(torch, [e], 0, 'cpu'), self.env.autocast) / n_tok).backward()
        T.token_nll_sum(torch, m2, T.collate(torch, ex, 0, 'cpu'), self.env.autocast).div(n_tok).backward()
        for (n, a), (_, b) in zip(m1.named_parameters(), m2.named_parameters()):
            self.assertTrue(torch.allclose(a.grad, b.grad, atol=1e-6), n)
        # the padded positions are masked: batch labels use -100
        self.assertIn(-100, T.collate(torch, ex, 0, 'cpu')['labels'].tolist()[0] + T.collate(torch, ex, 0, 'cpu')['labels'].tolist()[1])

    def _spec(self, method='full', job='j'):
        return {'job_id': job, 'fold': 1, 'method': method, 'lr': 1e-2, 'seed': 23, 'micro_batch': 2, 'spec_sha256': 'x' + method + job}

    def _params(self, store, job, method):
        from safetensors.torch import load_file
        d, _ = store.latest(job, 'best'); return load_file(str(d / 'model.safetensors'))

    def test_interrupted_resume_equals_uninterrupted(self):
        torch = self.env.torch; tr, va = toy_examples(10), toy_examples(4, 1)
        for method in ('full', 'lora'):
            s1, s2 = self.store('a' + method), self.store('b' + method)
            r1 = T.train(self.env, s1, self._spec(method), tr, va, train_cfg(), lambda s: None, model_factory=tiny_t5, log=lambda *a: None)
            calls = {'n': 0}
            def stop(_):
                calls['n'] += 1
                if calls['n'] == 4: raise T.SessionStop('simulated disconnect')
            with self.assertRaises(T.SessionStop):
                T.train(self.env, s2, self._spec(method), tr, va, train_cfg(), stop, model_factory=tiny_t5, log=lambda *a: None)
            self.assertIsNone(s2.complete('j'))
            r2 = T.train(self.env, s2, self._spec(method), tr, va, train_cfg(), lambda s: None, model_factory=tiny_t5, log=lambda *a: None)
            self.assertEqual(r2['resumes'], 1); self.assertEqual(r1['updates'], r2['updates'])
            self.assertEqual([h['val_nll'] for h in r1['history']], [h['val_nll'] for h in r2['history']])
            p1, p2 = self._params(s1, 'j', method), self._params(s2, 'j', method)
            self.assertTrue(all(torch.equal(p1[k], p2[k]) for k in p1))
            self.assertEqual(s2.latest('j', 'state')[0], None)  # optimizer state not kept after completion

    def test_completed_job_is_not_rerun(self):
        st = self.store('c'); tr, va = toy_examples(6), toy_examples(3, 1)
        T.train(self.env, st, self._spec(), tr, va, train_cfg(max_epochs=1), lambda s: None, model_factory=tiny_t5, log=lambda *a: None)
        with patch('src.task_a_train.build_model', side_effect=AssertionError('must not rebuild')):
            self.assertEqual(T.train(self.env, st, self._spec(), tr, va, train_cfg(max_epochs=1), lambda s: None, model_factory=tiny_t5)['job_id'], 'j')

    def test_half_written_or_corrupt_snapshot_is_ignored(self):
        st = self.store('d')
        st.save('j', 'state', {'a.bin': lambda p: p.write_bytes(b'good')}, {'v': 1})
        newer = st.job('j') / 'state-000002'; newer.mkdir()
        (newer / 'a.bin').write_bytes(b'half')  # no MANIFEST: interrupted write
        d, m = st.latest('j', 'state'); self.assertEqual(d.name, 'state-000001')
        bad = st.job('j') / 'state-000003'; bad.mkdir(); (bad / 'a.bin').write_bytes(b'evil')
        write_json(bad / 'MANIFEST.json', {'files': {'a.bin': {'sha256': '0' * 64, 'bytes': 4}}, 'meta': {}})
        self.assertEqual(st.latest('j', 'state')[0].name, 'state-000001')

    def test_disk_full_stops_queue_and_keeps_previous_snapshot(self):
        st = self.store('e'); st.save('j', 'state', {'a.bin': lambda p: p.write_bytes(b'ok')}, {})
        with patch('src.task_a_train.shutil.disk_usage', return_value=type('U', (), {'free': 10})()):
            with self.assertRaises(T.QueueStop):
                st.save('j', 'state', {'a.bin': lambda p: p.write_bytes(b'new')}, {})
        self.assertEqual(st.latest('j', 'state')[0].name, 'state-000001')

    def test_snapshot_with_wrong_spec_is_refused(self):
        st = self.store('f'); tr, va = toy_examples(8), toy_examples(3, 1)
        with self.assertRaises(T.SessionStop):
            T.train(self.env, st, self._spec(), tr, va, train_cfg(), lambda s: (_ for _ in ()).throw(T.SessionStop('x')), model_factory=tiny_t5, log=lambda *a: None)
        other = dict(self._spec(), spec_sha256='different')
        with self.assertRaises(T.QueueStop):
            T.train(self.env, st, other, tr, va, train_cfg(), lambda s: None, model_factory=tiny_t5, log=lambda *a: None)

    def test_ledger_charges_interruption_and_enforces_caps(self):
        s = {'cu_per_hour': 2.0, 'cu_used_before': 10.0, 'cu_cap': 11.0, 'max_session_hours': 1.0}
        with patch('src.task_a_train.time.time', return_value=1000.0):
            T.Ledger(self.root / 'b.json', s)
        with patch('src.task_a_train.time.time', return_value=10000.0):
            l2 = T.Ledger(self.root / 'b.json', s)  # previous session never closed
        self.assertEqual(l2.state['sessions'][0]['status'], 'interrupted')
        self.assertAlmostEqual(l2.state['seconds_charged'], 900.0)  # capped unobserved gap
        with patch('src.task_a_train.time.time', return_value=10000.0 + 3600 * 0.3):
            with self.assertRaises(T.SessionStop): l2.check()  # 10 + (900+1080)/3600*2 CU > 11
        with patch('src.task_a_train.time.time', return_value=10000.0 + 3700):
            l3 = T.Ledger(self.root / 'c.json', dict(s, cu_cap=1e9))
            l3.session['started'] -= 3700
            with self.assertRaises(T.SessionStop): l3.check()

    def test_double_start_refused_by_runner_lock(self):
        from src.representation_pilot import acquire_lock
        lock = self.root / 'runner.lock'; acquire_lock(lock)
        with patch('src.representation_pilot.pid_alive', return_value=True):
            with self.assertRaises(RuntimeError): acquire_lock(lock)


def make_bundle(root, tok, n=30):
    """Tiny prepared bundle: 30 main + 4 pilot docs, 5 folds, hash-verified like the real one."""
    data = root / 'data'; data.mkdir(parents=True)
    ex = toy_examples(n + 4, 5); reps, targets, meta = [], [], {}
    pm = [e['pmid'] for e in ex]
    for i, e in enumerate(ex):
        role = 'main' if i < n else 'pilot'
        for name in ('rmain512', 'rmain1024', 'ralt512', 'ralt1024'):
            reps.append({'pmid': e['pmid'], 'name': name, 'input_ids': e['input_ids'], 'input_text': 'x', 'source_lines': ['x y z']})
        targets.append({'pmid': e['pmid'], 'text': ' '.join(f'w{t}' for t in e['labels'][:-1]), 'label_ids': e['labels'], 'text_unlabeled': 'x'})
        meta[e['pmid']] = {'role': role}
    main = pm[:n]; folds = []
    for k in range(5):
        test = main[k * 6:(k + 1) * 6]; rest = [p for p in main if p not in test]
        folds.append({'fold': k + 1, 'train': rest[3:], 'validation': rest[:3], 'test': test, 'qwen_subset': test[:2], 'train_target_cap': 10})
    files = {'representations.jsonl': reps, 'targets.jsonl': targets, 'qwen_inputs.jsonl': [], 'extractive.jsonl': []}
    for f, rows in files.items():
        (data / f).write_text(''.join(json.dumps(r) + '\n' for r in rows), encoding='utf8')
    write_json(data / 'splits.json', {'folds': folds, 'groups': [[p] for p in main], 'split_sha256': 'toy'})
    write_json(data / 'meta.json', {'labels': [], 'records': meta})
    write_json(data / 'preparation.json', {'split_sha256': 'toy', 'artifact_sha256': {f: digest(data / f) for f in list(files) + ['splits.json', 'meta.json']}})
    return data


class QueueTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.root = Path(self.tmp.name)
        self.tok = FakeTok(); self.data = make_bundle(self.root, self.tok)
        cfg = json.loads((ROOT / 'configs/plan005_task_a.json').read_text(encoding='utf8'))
        cfg['training'].update(max_epochs=2, patience=2, effective_batch=4, full_ft_expected_trainable=None,
                               lr_grid={'full': [1e-3, 1e-2], 'lora': [1e-3, 1e-2]},
                               lora=dict(cfg['training']['lora'], r=2, alpha=4, expected_trainable=None),
                               hpo_selection=dict(cfg['training']['hpo_selection'], decoding={'name': 'hpo-greedy-8', 'num_beams': 1, 'do_sample': False, 'max_new_tokens': 8}))
        cfg['decoding']['blocks']['A']['max_length'] = [4, 6, 8]; cfg['decoding']['blocks']['D']['max_length'] = [10, 12]
        cfg['decoding']['temperature_diagnostic']['validation_docs'] = 2
        cfg['scopes']['B'] = dict(cfg['scopes']['B'], hpo_seed=23)
        # tiny random models cannot pass the real gate; its trip behaviour is tested separately
        cfg['sanity'] = {'require_nll_below_untrained': False, 'max_empty_rate': 1.0, 'min_mean_tokens': 0, 'min_distinct_rate': 0, 'min_rougeL_f': 0}
        self.cfg = cfg

    def runner(self, cfg, alive_window=0):
        s = {'mode': 'queue', 'cu_per_hour': 2, 'cu_used_before': 0, 'cu_cap': 1e9, 'max_session_hours': 1e9, 'tokenizer': self.tok,
             'model_factory': tiny_t5, 'reserve_seconds': 0, 'alive_window_seconds': alive_window}
        return T.Runner(cfg, self.data, self.root / 'durable', self.root / 'local', s, log=lambda *a: None)

    def test_queue_refuses_without_locked_recipe(self):
        r = self.runner(dict(self.cfg, locked_recipe=None))
        with self.assertRaisesRegex(T.QueueStop, 'locked recipe'): r.fold(T.Env('fp32', allow_cpu=True), 1)

    def test_fold_pipeline_end_to_end_and_second_start_repeats_nothing(self):
        cfg = dict(self.cfg, locked_recipe={'scope': 'B', 'input_tokens': 512, 'precision': 'fp32', 'micro_batch': 2})
        env = T.Env('fp32', allow_cpu=True); r = self.runner(cfg)
        r.fold(env, 1)
        d = self.root / 'durable'
        sel = json.loads((d / 'folds/f1/lr_selection.json').read_text()); dec = json.loads((d / 'folds/f1/decoding.json').read_text())
        self.assertEqual(set(sel['selected']), {'full', 'lora'}); self.assertEqual(dec['distinct_configs'], 10)
        aliases = sorted(p.name for p in (d / 'predictions').glob('f1-*.alias.json'))
        self.assertEqual(len(aliases), 9)  # 3 arms x 3 seeds
        g2_23 = json.loads((d / 'predictions/f1-G2-final-s23.alias.json').read_text())
        self.assertIn('-hpo-', g2_23['job'])  # B: seed-23 HPO winner reused as the seed-23 final
        alt = json.loads((d / 'predictions/f1-G2-alt-final-s23.alias.json').read_text())
        self.assertIn('-final-', alt['job'])
        test_rows = T.records(d / 'predictions' / f"{g2_23['keys'][1]}.jsonl")
        self.assertEqual(sorted(x['pmid'] for x in test_rows), sorted(json.loads((self.data / 'splits.json').read_text())['folds'][0]['test']))
        # full-FT final weights are not retained after OOF; LoRA adapters are
        full_final = json.loads((d / 'predictions/f1-G1-final-s42.alias.json').read_text())['job']
        self.assertIsNone(r.store.latest(full_final, 'best')[0])
        self.assertIsNotNone(r.store.latest(json.loads((d / 'predictions/f1-G2-final-s42.alias.json').read_text())['job'], 'best')[0])
        with patch('src.task_a_train.train', side_effect=AssertionError('retrain')), patch('src.task_a_train.generate', side_effect=AssertionError('regenerate')):
            self.runner(cfg).fold(env, 1)

    def test_sanity_gate_stops_fold_before_decoding_and_finals(self):
        cfg = dict(self.cfg, sanity={'min_rougeL_f': 2.0}, locked_recipe={'scope': 'B', 'input_tokens': 512, 'precision': 'fp32', 'micro_batch': 2})
        r = self.runner(cfg); env = T.Env('fp32', allow_cpu=True)
        with self.assertRaisesRegex(T.QueueStop, 'sanity gate'): r.fold(env, 1)
        d = self.root / 'durable/folds/f1'
        self.assertTrue((d / 'sanity.json').exists()); self.assertFalse((d / 'decoding.json').exists())
        with patch('src.task_a_train.build_model', side_effect=AssertionError('rebuild')):  # restart: stops again, no model rebuilt or retrained
            with self.assertRaisesRegex(T.QueueStop, 'sanity gate'): self.runner(cfg).fold(env, 1)

    def test_second_live_session_on_same_run_is_refused(self):
        self.runner(self.cfg)  # leaves an open session with a fresh heartbeat
        with self.assertRaisesRegex(T.QueueStop, 'Another session'): self.runner(self.cfg, alive_window=600)
        ledger = self.root / 'durable/budget.json'; st = json.loads(ledger.read_text())
        st['sessions'][-1]['last_seen'] -= 3600; ledger.write_text(json.dumps(st))
        self.runner(self.cfg, alive_window=600)  # stale (disconnected) session: allowed and charged as interrupted

    def test_predictions_resume_after_truncated_line(self):
        cfg = dict(self.cfg, locked_recipe={'scope': 'B', 'input_tokens': 512, 'precision': 'fp32', 'micro_batch': 2})
        r = self.runner(cfg); env = T.Env('fp32', allow_cpu=True); model = tiny_t5()
        dec = {'name': 'g', 'num_beams': 1, 'do_sample': False, 'max_new_tokens': 4}
        pmids = json.loads((self.data / 'splits.json').read_text())['folds'][0]['test']
        path = self.root / 'durable/predictions/k.jsonl'; path.parent.mkdir(parents=True)
        path.write_text(json.dumps({'pmid': pmids[0], 'text': 'a', 'generated_tokens': 1}) + '\n{"pmid": "trunc', encoding='utf8')
        seen = []
        real = T.generate
        def spy(env_, m, tok, items, *a, **k): seen.extend(i['pmid'] for i in items); return real(env_, m, tok, items, *a, **k)
        with patch('src.task_a_train.generate', side_effect=spy):
            rows = r.predict(env, 'k', model, pmids, 'rmain512', dec)
        self.assertNotIn(pmids[0], seen); self.assertEqual(len(rows), len(pmids))
        self.assertTrue(path.with_suffix('.COMPLETE.json').exists())

    def test_profiler_runs_end_to_end_on_tiny_model(self):
        r = self.runner(self.cfg)
        settings = dict(r.settings, allow_cpu=True, vocab_size=60, input_lengths=[512], profile_target_tokens=6, precisions=['fp32'])
        prof = T.profile(r, settings)
        self.assertTrue(all(c['status'] == 'ok' for c in prof['cases']))
        self.assertEqual({x['method'] for x in prof['real']}, {'full', 'lora'})
        self.assertEqual(len(prof['generation']), 6)
        self.assertTrue(all(g['tokens'][0] == (512 if 'new512' in g['decoding'] else int(g['decoding'].split('len')[1]) - 1) for g in prof['generation']))
        for m in ('full', 'lora'): self.assertTrue(prof['checkpoint'][m]['resume_verified'])
        self.assertTrue((self.root / 'durable/profile/profile.json').exists())
        rows = B.table(dict(prof, qwen_seconds_per_doc=None), 2.0, 100, 100, lengths=(512,))
        self.assertTrue(all('hours' in x for x in rows if x.get('qwen_docs', 0) == 0))
        self.assertEqual(len([x for x in rows if 'Qwen' in x.get('error', '')]), 18)  # unmeasured Qwen never counted as free

    def test_generation_records_stop_reason_and_sampling_seed(self):
        env = T.Env('fp32', allow_cpu=True); fixed = self.cfg['decoding']['fixed']; model = tiny_t5()
        items = [{'pmid': '7', 'input_ids': [5, 6, 7, 1]}]
        r1 = T.generate(env, model, self.tok, items, {'name': 's', 'num_beams': 1, 'do_sample': True, 'temperature': 1.0, 'max_length': 6}, fixed, sampling_seed=31415)
        r2 = T.generate(env, model, self.tok, items, {'name': 's', 'num_beams': 1, 'do_sample': True, 'temperature': 1.0, 'max_length': 6}, fixed, sampling_seed=31415)
        self.assertEqual(r1[0]['text'], r2[0]['text']); self.assertEqual(r1[0]['sampling_seed'], 31422)
        w = T.generate(env, model, self.tok, items, {'name': 'w', 'num_beams': 2, 'do_sample': False, 'max_length': 6, 'min_new_tokens': 5}, fixed)
        self.assertEqual(w[0]['cap_new_tokens'], 5); self.assertTrue(w[0]['cap_reached'])


class BudgetEvalTests(unittest.TestCase):
    def profile(self, scale=1.0):
        gen = [{'input_tokens': L, 'decoding': d, 'seconds_per_doc_worst': s * scale}
               for L in (512, 1024) for d, s in (('greedy-new512', 2), ('beam4-len150', 1), ('beam6-len150', 1.2), ('beam4-len640', 3), ('beam6-len640', 4), ('sample-len150', .5))]
        real = [{'input_tokens': L, 'method': m, 'update_seconds_mean': (2 if m == 'full' else 1.5) * (L / 512) * scale, 'val_nll_seconds_per_doc': .1}
                for L in (512, 1024) for m in ('full', 'lora')]
        return {'generation': gen, 'real': real, 'checkpoint': {'full': {'snapshot_seconds': 40}, 'lora': {'snapshot_seconds': 2}}, 'qwen_seconds_per_doc': 60}

    def test_scenario_arithmetic_and_monotone_scopes(self):
        a = B.scenario(self.profile(), 'A', 512, 10); c = B.scenario(self.profile(), 'C', 512, 10)
        self.assertGreater(a['hours'], c['hours']); self.assertAlmostEqual(a['hours_with_margin'], a['hours'] * 1.25)
        full_epoch = 27 * 2 + 24 * .1
        self.assertGreater(a['parts_hours']['training'], 30 * 10 * full_epoch / 3600)

    def test_recommend_widest_fitting(self):
        rows = B.table(self.profile(), 1.9, 40, 190)
        rec = B.recommend(rows); self.assertIsNotNone(rec); self.assertEqual(rec['epochs'], 10)
        self.assertIsNone(B.recommend(B.table(self.profile(100), 1.9, 40, 190)))

    def test_cluster_bootstrap_paired_and_deterministic(self):
        per = {}; clusters = {}; fold_of = {}
        for i in range(40):
            p = str(i); per[('A', p)] = .3 + (i % 5) * .01; per[('B', p)] = per[('A', p)] - .02
            clusters[p] = i // 2; fold_of[p] = i % 5 + 1 if i % 2 == 0 else (i - 1) % 5 + 1
        r1 = E.cluster_bootstrap(per, 'A', 'B', clusters, fold_of, reps=500); r2 = E.cluster_bootstrap(per, 'A', 'B', clusters, fold_of, reps=500)
        self.assertEqual(r1, r2); self.assertAlmostEqual(r1['estimate'], .02); self.assertAlmostEqual(r1['ci_low'], .02); self.assertEqual(r1['n_clusters'], 20)

    def test_oof_verification_and_lock_gate(self):
        splits = {'folds': [{'fold': 1, 'train': ['3'], 'validation': ['4'], 'test': ['1', '2']}, {'fold': 2, 'train': ['1', '2'], 'validation': [], 'test': ['3', '4']}]}
        good = {('G1', 23): [{'pmid': p, 'fold': 1 if p in '12' else 2} for p in '1234']}
        self.assertEqual(E.verify_oof(splits, good), [])
        bad = {('G1', 23): [{'pmid': '1', 'fold': 1}, {'pmid': '1', 'fold': 1}, {'pmid': '3', 'fold': 1}]}
        kinds = {x[1] for x in E.verify_oof(splits, bad)}
        self.assertTrue({'duplicate', 'coverage', 'train_leak'} <= kinds)
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(RuntimeError): E.require_locked(d)

    def test_bertscore_truncation_counts(self):
        n, over = E.bertscore_counts(['a ' * 600, 'b c'], FakeTok())
        self.assertEqual(over, [True, False]); self.assertEqual(n[1], 2)


class AnalysisTests(unittest.TestCase):
    def test_bertscore_cache_scores_only_new_or_changed_texts(self):
        calls = []
        def scorer(c, r):
            calls.append(list(c)); return [{'bertscore_f': len(x) / 100} for x in c]
        refs = {'1': 'ref one', '2': 'ref two'}
        with tempfile.TemporaryDirectory() as d:
            cache = Path(d) / 'bs.jsonl'
            a = E.bertscore_cached([(('G1', 23, '1'), 'abc'), (('G0', None, '2'), 'de')], refs, cache, scorer)
            b = E.bertscore_cached([(('G1', 23, '1'), 'abc'), (('G0', None, '2'), 'changed')], refs, cache, scorer)
        self.assertEqual(calls, [['abc', 'de'], ['changed']])
        self.assertEqual(a[('G1', 23, '1')], b[('G1', 23, '1')]); self.assertAlmostEqual(b[('G0', None, '2')]['bertscore_f'], .07)

    def test_number_chain_separates_representation_and_generation_loss(self):
        self.assertEqual(E.numbers('n = 1,234 patients, p = 0.03, 12.5% and step 3'), {'1234', '0.03', '12.5'})
        c = E.number_chain(output='We saw 0.03 and 99.9 in 40 rats', model_text='p = 0.03 in 40 rats', source='p = 0.03, 40 rats, 17 mice',
                           reference='40 rats, 17 mice, p = 0.03, 88 dogs')
        self.assertEqual((c['out_numbers'], c['out_not_in_input'], c['out_not_in_source']), (3, 1, 1))
        self.assertEqual((c['ref_numbers'], c['ref_in_source'], c['ref_in_input'], c['ref_in_output']), (4, 3, 2, 2))

    def test_collapse_and_prefix_matched_are_diagnostics_on_saved_text(self):
        self.assertEqual(E.collapse_repeats('A rat ran. A rat ran. Then it slept.'), 'A rat ran. Then it slept.')
        refs = {'1': 'the rat ran fast'}
        outs = {('G1', 23, '1'): 'the rat ran fast and then the rat ran again and again', ('G1', 42, '1'): 'the rat ran fast',
                ('E1', None, '1'): 'a rat ran fast'}
        pm = E.prefix_matched(outs, refs, 'G1', 'E1')
        self.assertAlmostEqual(pm[('G1', '1')], 1.0)  # both seeds cut to 4 words
        self.assertAlmostEqual(pm[('E1', '1')], E.rouge(refs['1'], 'a rat ran fast')['rougeL_f'])
        self.assertAlmostEqual(E.spearman([1, 2, 3], [3, 2, 1]), -1.0)

    def test_failure_sample_is_reproducible_stratified_and_pmid_unique(self):
        pool = [{'system': s, 'pmid': f'{s}{i % 30}' if s != 'G2' else str(i % 30), 'study_class': ('clinical', 'animal', 'review')[i % 3],
                 'stratum': ('number', 'repetition', 'low_rouge', 'other')[i % 4], 'rougeL_f': i / 100}
                for s in ('G0', 'G1', 'G2', 'G2-alt') for i in range(30)]
        a = E.failure_sample(pool); b = E.failure_sample(list(reversed(pool)))
        self.assertEqual([(r['system'], r['pmid']) for r in a], [(r['system'], r['pmid']) for r in b])
        primary = [r for r in a if r['priority'] == 'primary']
        self.assertEqual(len(primary), 22); self.assertEqual(len({r['pmid'] for r in primary}), 22)
        self.assertEqual({s: sum(r['system'] == s for r in primary) for s in ('G2', 'G1', 'G2-alt', 'G0')}, {'G2': 6, 'G1': 6, 'G2-alt': 6, 'G0': 4})
        self.assertEqual({r['stratum'] for r in primary if r['system'] == 'G2'}, {'number', 'repetition', 'low_rouge', 'other'})
        self.assertEqual(len({r['study_class'] for r in primary if r['system'] == 'G1'}), 3)
        self.assertTrue(all(E.review_row(r)['unsupported_claim'] == '' for r in a))
        c = E.failure_sample(pool, exclude={r['pmid'] for r in primary}, per_system={'G1': 3})
        self.assertFalse({r['pmid'] for r in c} & {r['pmid'] for r in primary})

    def test_single_output_arm_pairs_with_every_seed_and_paired_counts(self):
        refs = {'1': 'the rat ran fast'}
        outs = {('L0', 'new1024', '1'): 'the rat ran fast today', ('G1', 23, '1'): 'the rat', ('G1', 42, '1'): 'a rat ran'}
        pm = E.prefix_matched(outs, refs, 'L0', 'G1')  # Qwen has one output, FLAN three seeds: pair with each seed
        self.assertAlmostEqual(pm[('L0', '1')], (E.rouge(refs['1'], 'the rat')['rougeL_f'] + E.rouge(refs['1'], 'the rat ran')['rougeL_f']) / 2)
        per = {('A', '1'): .5, ('B', '1'): .4, ('A', '2'): .3, ('B', '2'): .3, ('A', '3'): .1, ('B', '3'): .2}
        r = E.cluster_bootstrap(per, 'A', 'B', {'1': 0, '2': 1, '3': 2}, {'1': 1, '2': 1, '3': 1}, reps=50)
        self.assertEqual((r['wins'], r['ties'], r['losses']), (1, 1, 1)); self.assertAlmostEqual(r['median'], 0.0)
        self.assertEqual(E.supplement_stratum({'rougeL_f': .4}, .1, .3), 'high_rouge')
        self.assertEqual(E.flan_stratum({'rougeL_f': .4}, .1, .3), 'other')


class ArtifactTests(unittest.TestCase):
    def test_config_and_notebook(self):
        import ast
        cfg = json.loads((ROOT / 'configs/plan005_task_a.json').read_text(encoding='utf8'))
        self.assertEqual(cfg['training']['training_seeds'], [23, 42, 7]); self.assertEqual(cfg['splits']['split_seed'], 2026)
        self.assertEqual(cfg['qwen']['repetition_penalty'], 1.05); self.assertEqual(cfg['decoding']['blocks']['A']['max_length'], [50, 100, 150])
        self.assertEqual(cfg['decoding']['blocks']['B']['num_beams'], [2, 4, 6]); self.assertEqual(cfg['decoding']['blocks']['C']['temperature'], [0.3, 0.7, 1.0])
        self.assertTrue(cfg['decoding']['blocks']['C']['do_sample']); self.assertEqual(cfg['decoding']['blocks']['C']['num_beams'], 1)
        counts = {k: v['train_jobs'] for k, v in cfg['scopes'].items()}
        self.assertEqual(counts, {'A': 75, 'B': 65, 'C': 40}); self.assertEqual({k: v['full'] + v['lora'] for k, v in B.JOBS.items()}, counts)
        nb_path = ROOT / 'notebooks/005_task_a.ipynb'
        if not nb_path.exists(): self.skipTest('notebook not built yet')
        nb = json.loads(nb_path.read_text(encoding='utf8'))
        values = []; expected = None
        for c in nb['cells']:
            s = ''.join(c['source'])
            if c['cell_type'] == 'code': ast.parse(s); self.assertEqual(c['outputs'], []); self.assertIsNone(c['execution_count'])
            if c['id'] == 'preflight': expected = re.search(r'^BOOTSTRAP_FINGERPRINT = "([^"]+)"', s, re.M)[1]
            s = '' if c['id'] == 'settings' else re.sub(r'(?m)^BOOTSTRAP_FINGERPRINT = "[^"]+"$', 'BOOTSTRAP_FINGERPRINT = "__BOOTSTRAP_FINGERPRINT__"', s)
            values.append({'id': c['id'], 'cell_type': c['cell_type'], 'source': s})
        self.assertEqual(hashlib.sha256(json.dumps(values, ensure_ascii=False, sort_keys=True).encode()).hexdigest(), expected)
        cell = lambda i: ''.join(next(c for c in nb['cells'] if c['id'] == i)['source'])
        self.assertIn('MODE = "queue,qwen_pilot"', cell('settings')); self.assertIn('CU_PER_HOUR', cell('settings'))
        self.assertIn('src.task_a_train', cell('run')); self.assertIn('plan005-share.zip', cell('delivery'))


if __name__ == '__main__':
    unittest.main()
