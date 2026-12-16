"""CPU tests for the Plan 005 post-hoc layer: compression denominators, extractiveness, the failure-review
fingerprint/agent-researcher separation/summary, the HTML screen payload and the delivery-package scan."""
import csv
import json
from pathlib import Path
import random
import tempfile
import unittest

from src import task_a_posthoc as P
from src import task_a_review as R
from src import task_a_package as K
from src.pilot_analysis import overlap, tokens

ROOT = Path(__file__).resolve().parents[1]
AT = chr(64)  # built at run time so this file holds no address-like string


class Extractiveness(unittest.TestCase):
    def test_suffix_automaton_matches_reference_overlap(self):
        rng = random.Random(7); vocab = 'the of PD dopamine neurons model a in was 12 mice cells increase decrease'.split()
        for _ in range(60):
            src = ' '.join(rng.choice(vocab) for _ in range(rng.randint(5, 120)))
            out = ' '.join(rng.choice(vocab + ['novel', 'zzz']) for _ in range(rng.randint(1, 60)))
            st_ = tokens(src); ref = overlap(src, out)
            got = P.extractiveness(st_, P.SuffixAutomaton(st_), set(zip(st_, st_[1:])), out)
            for k in ('coverage', 'density', 'novel1', 'novel2'):
                self.assertAlmostEqual(ref[k] or 0, got['ft_' + k] or 0, places=12)

    def test_empty_output(self):
        st_ = tokens('a b c')
        self.assertIsNone(P.extractiveness(st_, P.SuffixAutomaton(st_), set(), '')['ft_coverage'])


class Denominators(unittest.TestCase):
    def setUp(self):
        self.b = {'qwen': {'1': {'L1': {'text': '<|im_start|>system\nWrite.<|im_end|>\n<|im_start|>user\nIntro:\nalpha beta<|im_end|>\n<|im_start|>assistant\n'}}},
                  'reps': {('1', 'rmain1024'): {'source_lines': ['Intro:', 'gamma delta'], 'input_text': P.PROMPT + 'Intro:\ngamma delta'},
                           ('1', 'ralt1024'): {'input_text': P.PROMPT + 'one two three'}}}

    def test_qwen_input_excludes_system_and_template(self):
        self.assertEqual(P.scientific_input(self.b, {'pmid': '1', 'representation': 'qwen'}, 'L1', 'FULL'), 'Intro:\nalpha beta')

    def test_flan_inputs_exclude_prompt(self):
        self.assertEqual(P.scientific_input(self.b, {'pmid': '1', 'representation': 'rmain1024'}, 'G1', 'FULL'), 'Intro:\ngamma delta')
        self.assertEqual(P.scientific_input(self.b, {'pmid': '1', 'representation': 'ralt1024'}, 'G2-alt', 'FULL'), 'one two three')

    def test_extractive_input_is_full_text(self):
        self.assertEqual(P.scientific_input(self.b, {'pmid': '1', 'representation': None}, 'E1', 'FULL TEXT'), 'FULL TEXT')

    def test_system_summary_averages_seeds_inside_pmid_first(self):
        rows = []
        for pm, fold in (('a', 1), ('b', 2)):
            for seed, v in ((23, 0.1), (42, 0.3)):
                rows.append({'system': 'G1', 'seed': seed, 'pmid': pm, 'fold': fold, **{m: v for m in P.ROW_METRICS}})
        rows.append({'system': 'G1', 'seed': 7, 'pmid': 'a', 'fold': 1, **{m: 0.2 for m in P.ROW_METRICS}})
        s = P.system_summary(rows, metrics=('ratio_to_fulltext',))[0]
        self.assertEqual(s['n_pmids'], 2); self.assertEqual(s['n_outputs'], 5)
        self.assertAlmostEqual(s['ratio_to_fulltext_mean'], 0.2)  # (0.2 + 0.2) / 2, not the 5-output mean 0.2 by coincidence only
        rows[-1]['ratio_to_fulltext'] = 0.8
        self.assertAlmostEqual(P.system_summary(rows, metrics=('ratio_to_fulltext',))[0]['ratio_to_fulltext_mean'], (0.4 + 0.2) / 2)


def dossier(sid='flan-01', text='The drug improved gait (p = 0.04). It worked.'):
    return {'sample_id': sid, 'system': 'G1', 'seed': '23', 'pmid': '1', 'priority': 'primary', 'generated': text}


def frozen_rows():
    return [{'sample_id': 'flan-01', 'system': 'G1', 'seed': '23', 'pmid': '1', 'priority': 'primary'},
            {'sample_id': 'flan-02', 'system': 'G2', 'seed': '23', 'pmid': '2', 'priority': 'reserve'}]


def finding(**kw):
    f = {'id': 'F1', 'generated_span': '(p = 0.04)', 'categories': ['numeric_error'], 'source': 'generation', 'severity': 'critical', 'confidence': 'high'}
    f.update(kw); return f


class ReviewSeparation(unittest.TestCase):
    def test_frozen_samples_and_fingerprint(self):
        rows = R.load_samples(ROOT / 'results' / 'plan005')
        self.assertEqual(sum(r['priority'] == 'primary' for r in rows), 34)
        self.assertEqual(len(rows), 72)
        self.assertEqual(len({r['sample_id'] for r in rows}), 72)
        self.assertEqual(R.fingerprint(rows), 'ffa32d048f99833e5cf5ebb8e7d70ea9c9275aeca0f9060dde489a298c1e15f6')

    def test_fingerprint_changes_with_identity(self):
        rows = frozen_rows(); fp = R.fingerprint(rows)
        rows[0] = dict(rows[0], pmid='9')
        self.assertNotEqual(fp, R.fingerprint(rows))

    def test_draft_validation(self):
        ok = {'items': {'flan-01': {'findings': [finding()], 'number_flags': [{'value': '0.04', 'class': 'fabricated'}]}}}
        self.assertEqual(R.validate_draft(ok, [dossier()]), [])
        bad = {'items': {'flan-01': {'researcher_failed': 'yes', 'findings': [finding(generated_span='not there', categories=['x'], source='?')]},
                         'zzz-99': {}}}
        problems = ' '.join(R.validate_draft(bad, [dossier()]))
        for word in ('researcher field', 'span not in output', 'unknown category', 'unknown source', 'not in frozen sample'):
            self.assertIn(word, problems)

    def test_label_rows_have_no_quoted_text(self):
        d = {'items': {'flan-01': {'agent_failed_suggestion': True, 'findings': [finding(evidence='secret source sentence')], 'number_flags': []}}}
        row = R.draft_rows(d)[0]
        self.assertEqual(row['label_source'], 'agent_draft_not_researcher_verified')
        self.assertNotIn('secret source sentence', json.dumps(row)); self.assertNotIn('(p = 0.04)', json.dumps(row))

    def export(self, items, rows=None):
        rows = rows or frozen_rows()
        return {'fingerprint': R.fingerprint(rows), 'criteria_sha256': R.criteria_sha(), 'items': {k: {'researcher': v} for k, v in items.items()}}

    def test_summary_counts_a_summary_once_and_uses_researcher_fields_only(self):
        draft = {'items': {'flan-01': {'agent_failed_suggestion': True, 'findings': [finding(), finding(id='F2', categories=['repetition'], severity='major')]},
                           'flan-02': {'agent_failed_suggestion': True, 'findings': [finding()]}}}
        dec = self.export({'flan-01': {'reviewed': True, 'failed': 'yes', 'scores': {'faithfulness': 1}, 'findings': {'F1': {'verdict': 'accept'}, 'F2': {'verdict': 'correct', 'severity': 'minor'}},
                                       'own': [{'categories': ['key_result_omitted'], 'severity': 'major', 'source': 'representation'}]},
                           'flan-02': {'reviewed': True, 'failed': 'no', 'findings': {'F1': {'verdict': 'reject'}}, 'own': []}})
        s, t = R.summarize(dec, draft, frozen_rows())
        self.assertEqual(s['failed_distinct_summaries'], 1)  # three confirmed errors, one failed summary
        self.assertFalse(s['requirement_20_met'])
        self.assertEqual(s['agent_finding_verdicts'], {'accept': 1, 'correct': 1, 'reject': 1, 'researcher_added': 1})
        self.assertEqual(s['failed_decision_agreement'], {'n': 2, 'agree': 1})
        self.assertEqual(len(t['review_errors.csv']), 3)  # the rejected agent finding is not an error
        self.assertEqual({e['severity'] for e in t['review_errors.csv'] if e['origin'] == 'agent_corrected'}, {'minor'})
        self.assertTrue(all(r['label_source'].startswith('researcher_verified') for r in t['review_items.csv']))

    def test_agent_suggestion_alone_never_counts(self):
        draft = {'items': {'flan-01': {'agent_failed_suggestion': True, 'findings': [finding()]}}}
        s, _ = R.summarize(self.export({'flan-01': {'reviewed': False, 'failed': ''}}), draft, frozen_rows())
        self.assertEqual((s['reviewed'], s['failed_distinct_summaries']), (0, 0))

    def test_summary_refuses_foreign_sample_or_criteria(self):
        dec = self.export({}); dec['fingerprint'] = '0'
        with self.assertRaises(ValueError): R.summarize(dec, {'items': {}}, frozen_rows())
        dec = self.export({}); dec['criteria_sha256'] = '0'
        with self.assertRaises(ValueError): R.summarize(dec, {'items': {}}, frozen_rows())

    def test_app_payload(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'app.html'
            item = {**dossier(text='x </script> y'), 'fold': 1, 'study_class': 'c', 'stratum': 's', 'rougeL_f': .1, 'words': 3, 'ratio_to_reference': .1,
                    'repeated_trigram': 0, 'cap_reached': False, 'out_not_in_input': 0, 'out_not_in_source': 0, 'ref_in_source': 0, 'ref_in_input': 0,
                    'ref_in_output': 0, 'ref_numbers': 0, 'reference': 'r', 'sample': 'flan', 'input_scope': 's', 'generated_sentences': [],
                    'evidence_sentences': {}, 'output_numbers': [], 'reference_numbers': [], 'model_input': 'm', 'fulltext_blocks': []}
            R.write_app(p, [item], {'items': {}}, 'fp123')
            html = p.read_text(encoding='utf8')
            self.assertNotIn('__DATA__', html); self.assertEqual(html.count('</script>'), 2)  # embedded text cannot close the data block
            data = json.loads(html.split('id="data">', 1)[1].split('</script>', 1)[0])
            self.assertEqual(data['fingerprint'], 'fp123'); self.assertEqual(data['criteria_sha256'], R.criteria_sha())
            for fn in ('function importObj', 'fingerprint!==D.fingerprint', 'localStorage.setItem'):
                self.assertIn(fn, html)


class PackageScan(unittest.TestCase):
    def test_scan_flags_real_addresses_and_secrets_only(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / 'ok.txt').write_text('contact unused@example.invalid', encoding='utf8')
            (root / 'mail.txt').write_text('write to someone' + AT + 'lab.example.ac.tr', encoding='utf8')
            (root / 'key.py').write_text('api' + '_key = "' + 'AB' * 10 + '"', encoding='utf8')
            self.assertEqual(sorted(K.sensitive_hits(root)), ['key.py', 'mail.txt'])

    def test_redact(self):
        self.assertEqual(K.redact('Correspondence: a.b' + AT + 'lab.example.ac.tr.'), 'Correspondence: [e-mail removed].')

    def test_flatten_permissions(self):
        node = [{'text': 'Copyright', 'children': [{'text': 'CC BY 4.0', 'children': [], 'tail': ''}], 'tail': 'end'}]
        self.assertEqual(K.flatten(node), 'Copyright CC BY 4.0 end')


class LockedArtifacts(unittest.TestCase):
    """Runs only where the local (git-ignored) evaluation artifacts exist."""
    def test_scores_complete_and_compression_denominators(self):
        scores = ROOT / 'runs' / 'plan005-main' / 'eval' / 'scores.jsonl'
        comp = ROOT / 'results' / 'plan005' / 'oof_compression.csv'
        if not (scores.exists() and comp.exists()): self.skipTest('local evaluation artifacts not present')
        with scores.open(encoding='utf8') as f: rows = [json.loads(l) for l in f if l.strip()]
        self.assertEqual(len(rows), 4200)
        self.assertEqual(len({(r['system'], r['seed'], r['pmid']) for r in rows}), 4200)
        with comp.open(encoding='utf8') as f: c = list(csv.DictReader(f))
        self.assertEqual(len(c), 4200)
        for r in c:
            self.assertAlmostEqual(float(r['ratio_to_fulltext']), int(r['prediction_word_count']) / int(r['fulltext_word_count']), places=5)
            if r['system'] in ('E0', 'E1'):
                self.assertEqual(r['model_input_word_count'], r['fulltext_word_count'])
                self.assertAlmostEqual(float(r['locked_ratio_to_source']), 1.0)  # documents the self-referential locked column
            else:  # inputs add article-derived section-label/abbreviation lines; L1 can hold a whole short article
                self.assertLessEqual(int(r['model_input_word_count']), 1.01 * int(r['fulltext_word_count']))


if __name__ == '__main__':
    unittest.main()
