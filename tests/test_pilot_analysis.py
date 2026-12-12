import unittest
from unittest.mock import patch

from src.pilot_analysis import HEADING, kind, overlap, repeated, retention, stats


class PilotAnalysisTests(unittest.TestCase):
    def test_exclusions(self):
        row = dict(status='generated', task_id='123:R1', warmup=False, intermediate=False)
        self.assertEqual(kind(row), 'final')
        for changes, group in [({'task_id':'flan:lora:smoke:debug'}, 'debug'),
                               ({'intermediate':True},'intermediate'), ({'warmup':True},'warmup'),
                               ({'status':'partial_stop'}, 'failed')]:
            self.assertEqual(kind({**row, **changes}), group)

    def test_greedy_and_repetition(self):
        score = overlap('a b x a b c', 'a b c d a')
        self.assertEqual(score['coverage'], .8)
        self.assertEqual(score['density'], 2)
        self.assertEqual(score['novel2'], .5)
        self.assertEqual(repeated(['X']*4), .5)
        self.assertIsNone(overlap('a', 'b')['novel2'])
        self.assertEqual(stats([None])[0], 0)

    def test_format_sensitivity(self):
        self.assertEqual(HEADING.sub('', '**Abstract**\n\nStudy'), 'Study')
        self.assertEqual(HEADING.sub('', 'Study Abstract'), 'Study Abstract')

    def test_manual_denominators(self):
        row = dict(pmid='1',method_block='0',method_unit='x',result_block='1',result_unit='y',R0='-',R1='mR')
        with patch('src.pilot_analysis.table',return_value=[row]):
            left,right = retention([dict(pmid='1',arm=m) for m in ('R0','R1')])
            self.assertIsNone(left['transfer'])
            self.assertEqual(right['transfer'],.5)
            self.assertEqual(right['retention'],1)
            self.assertEqual(right['end_to_end'],.5)
            with self.assertRaises(AssertionError):
                retention([dict(pmid='1',arm='R1')])
