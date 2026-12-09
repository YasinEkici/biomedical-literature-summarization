import io
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch
from src.ncbi_policy import SharedPolicy, PolicyStop
from src.plan003_smoke import SmokeClient, PMID, PMCID, MAX_BYTES, inspect

PUBMED = b'''<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>39074992</PMID><Article><ArticleTitle>Study</ArticleTitle><Journal><Title>J</Title><JournalIssue><PubDate><Year>2024</Year></PubDate></JournalIssue></Journal><AuthorList><Author><LastName>A</LastName></Author></AuthorList><Abstract><AbstractText>Abstract</AbstractText></Abstract><PublicationTypeList><PublicationType>Journal Article</PublicationType></PublicationTypeList></Article></MedlineCitation><PubmedData><ArticleIdList><ArticleId IdType="pmc">PMC11292896</ArticleId><ArticleId IdType="doi">10.test/one</ArticleId></ArticleIdList></PubmedData></PubmedArticle></PubmedArticleSet>'''
OAI = b'''<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/"><GetRecord><record><header><setSpec>pmc-open</setSpec></header><metadata><article xmlns=""><front><article-meta><article-id pub-id-type="pmid">39074992</article-id><article-id pub-id-type="pmc">11292896</article-id><article-id pub-id-type="doi">10.test/one</article-id><permissions><license xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="https://creativecommons.org/licenses/by/4.0/">CC BY</license></permissions></article-meta></front><body><sec/></body></article></metadata></record></GetRecord></OAI-PMH>'''


class SmokeTests(unittest.TestCase):
    def make(self, d):
        return SmokeClient(Path(d)/'smoke', 'private@example.invalid', policy=SharedPolicy(Path(d)/'shared'))

    def test_identity_metadata_license_and_cache(self):
        with tempfile.TemporaryDirectory() as d:
            c = self.make(d)
            with patch.object(c.opener, 'open', side_effect=[io.BytesIO(PUBMED), io.BytesIO(OAI)]) as op:
                a, hit1 = c.fetch('pubmed'); b, hit2 = c.fetch('oai')
                self.assertEqual((hit1, hit2), (False, False))
                self.assertEqual(c.fetch('oai'), (b, True))
                self.assertEqual(op.call_count, 2)
            info = inspect(a, b)
            self.assertTrue(all(info['metadata_fields'].values()))
            self.assertTrue(info['jats_body_present'])
            self.assertEqual(info['pmcid'], PMCID)
            self.assertEqual(inspect(a, b.replace(b'pub-id-type="pmc"', b'pub-id-type="pmcid"'))['pmcid'], PMCID)
            self.assertNotIn('private@example.invalid', (Path(d)/'smoke/budget/state.json').read_text())

    def test_article_and_endpoint_are_hard_limited(self):
        with tempfile.TemporaryDirectory() as d:
            c = self.make(d)
            for args in [('pubmed', '1', PMCID), ('oai', PMID, 'PMC1'), ('search', PMID, PMCID)]:
                with self.assertRaises(ValueError): c.fetch(*args)

    def test_request_budget_and_cache_hash(self):
        with tempfile.TemporaryDirectory() as d:
            c = self.make(d)
            with c.budget.state() as state: state['requests'] = 6
            with patch.object(c.opener, 'open') as op, self.assertRaises(PolicyStop): c.fetch('oai')
            op.assert_not_called()
            (Path(d)/'smoke/oai.xml').write_bytes(b'changed')
            with self.assertRaises(PolicyStop): c.fetch('oai')

    def test_retry_is_one_and_counts_every_attempt(self):
        with tempfile.TemporaryDirectory() as d:
            c = self.make(d)
            error = urllib.error.HTTPError('redacted', 503, 'busy', {}, None)
            with patch.object(c.opener, 'open', side_effect=[error, io.BytesIO(OAI)]) as op, patch('time.sleep'):
                c.fetch('oai')
                self.assertEqual(op.call_count, 2)
            state = json.loads((Path(d)/'smoke/budget/state.json').read_text())
            self.assertEqual(state['requests'], 2)
            self.assertEqual(state['bytes'], len(OAI))
            self.assertIn('oai_retrieved_at_utc', state)

    def test_denial_persists_stop_and_no_cache(self):
        with tempfile.TemporaryDirectory() as d:
            c = self.make(d)
            error = urllib.error.HTTPError('redacted', 403, 'denied', {}, None)
            with patch.object(c.opener, 'open', side_effect=error) as op:
                with self.assertRaises(PolicyStop): c.fetch('oai')
                with self.assertRaises(PolicyStop): c.fetch('pubmed')
                self.assertEqual(op.call_count, 1)
            self.assertFalse((Path(d)/'smoke/oai.xml').exists())

    def test_byte_budget_and_error_not_cached(self):
        with tempfile.TemporaryDirectory() as d:
            c = self.make(d)
            with c.budget.state() as state: state['bytes'] = MAX_BYTES - 3
            with patch.object(c.opener, 'open', return_value=io.BytesIO(b'abcdef')):
                with self.assertRaises(PolicyStop): c.fetch('oai')
            self.assertEqual(json.loads((Path(d)/'smoke/budget/state.json').read_text())['bytes'], MAX_BYTES)
            self.assertFalse((Path(d)/'smoke/oai.xml').exists())

    def test_html_challenge_stops_shared_policy(self):
        with tempfile.TemporaryDirectory() as d:
            c = self.make(d)
            with patch.object(c.opener, 'open', return_value=io.BytesIO(b'<html>challenge</html>')):
                with self.assertRaises(PolicyStop): c.fetch('oai')
            with self.assertRaises(PolicyStop): SharedPolicy(Path(d)/'shared').acquire()

    def test_incorrect_identifiers_and_license_fail_closed(self):
        with self.assertRaises(ValueError): inspect(PUBMED, OAI.replace(b'11292896', b'11292897'))
        with self.assertRaises(ValueError): inspect(PUBMED, OAI.replace(b'licenses/by/4.0', b'licenses/by-nc/4.0'))
        with self.assertRaises(ValueError): inspect(PUBMED, OAI.replace(b'pmc-open', b'other'))
        with self.assertRaises(ValueError): inspect(PUBMED, b'<OAI-PMH><error/></OAI-PMH>')


if __name__ == '__main__': unittest.main()
