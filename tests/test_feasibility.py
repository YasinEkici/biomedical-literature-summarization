import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
import io
import urllib.error
from src.feasibility import Client, parse_pubmed, sample_ids


class MetadataTests(unittest.TestCase):
    def test_sampling_is_repeatable_order_independent_not_first_n(self):
        pool=[str(x) for x in range(1,1001)]
        chosen=sample_ids(pool,250,1729,'asthma',2023)
        self.assertEqual(chosen,sample_ids(pool[::-1],250,1729,'asthma',2023))
        self.assertEqual(len(set(chosen)),250)
        self.assertNotEqual(chosen,pool[:250])
        self.assertNotEqual(chosen,sample_ids(pool,250,1729,'asthma',2024))
    def test_mixed_text_collective_authors_and_dates(self):
        xml = b'''<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>123</PMID><Article>
        <ArticleTitle>A <i>mixed</i> title</ArticleTitle><Journal><Title>J</Title><JournalIssue>
        <PubDate><MedlineDate>2023 Winter</MedlineDate></PubDate></JournalIssue></Journal>
        <AuthorList><Author><CollectiveName>Study group</CollectiveName></Author></AuthorList>
        <Abstract><AbstractText Label="RESULTS">A <b>result</b>.</AbstractText></Abstract>
        <PublicationTypeList><PublicationType>Journal Article</PublicationType></PublicationTypeList>
        <Language>eng</Language></Article><MeshHeadingList><MeshHeading><DescriptorName UI="D1">Test</DescriptorName>
        </MeshHeading></MeshHeadingList></MedlineCitation><PubmedData><ArticleIdList>
        <ArticleId IdType="doi">10.test/example</ArticleId><ArticleId IdType="pmc">PMC456</ArticleId>
        </ArticleIdList></PubmedData></PubmedArticle></PubmedArticleSet>'''
        record = parse_pubmed(xml)[0]
        self.assertEqual(record['title'], 'A mixed title')
        self.assertEqual(record['abstract'][0]['text'], 'A result.')
        self.assertEqual(record['authors'][0]['CollectiveName'], 'Study group')
        self.assertEqual(record['dates']['journal']['MedlineDate'], '2023 Winter')
        self.assertEqual(record['doi'], '10.test/example')
        self.assertEqual(record['pmcid'], 'PMC456')
        self.assertEqual(record['mesh'][0]['id'], 'D1')

    def test_absent_fields_not_fabricated(self):
        record = parse_pubmed(b'<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>1</PMID><Article/></MedlineCitation></PubmedArticle></PubmedArticleSet>')[0]
        self.assertEqual(record['abstract'], [])
        self.assertEqual(record['authors'], [])
        self.assertIsNone(record['doi'])
        self.assertIsNone(record['pmcid'])

    def test_bad_xml_rejected(self):
        with self.assertRaises(Exception):
            parse_pubmed(b'<broken>')

    def test_countless_response_is_not_zero(self):
        with tempfile.TemporaryDirectory() as directory:
            client = Client(directory, 'unused@example.invalid')
            def fake(*args):
                client.runs.append({})
                return b'{"esearchresult":{"errorlist":{"fieldnotfound":["bad"]}}}'
            with patch.object(client, 'get', side_effect=fake):
                with self.assertRaises(RuntimeError): client.search('pubmed', 'bad')

    def test_retry_cache_timestamp_and_contact_redaction(self):
        with tempfile.TemporaryDirectory() as directory:
            client = Client(directory, 'private@example.invalid')
            limited = urllib.error.HTTPError('sanitized',429,'limited',{'Retry-After':'1'},None)
            with patch('urllib.request.urlopen', side_effect=[limited,io.BytesIO(b'payload')]) as request, patch('time.sleep'):
                self.assertEqual(client.get('efetch',{'db':'pubmed','id':'1'}), b'payload')
                self.assertEqual(request.call_count,2)
            timestamp = client.runs[-1]['retrieved_at']
            with patch('urllib.request.urlopen') as request:
                self.assertEqual(client.get('efetch',{'db':'pubmed','id':'1'}),b'payload')
                request.assert_not_called()
            self.assertEqual(client.runs[-1]['retrieved_at'],timestamp)
            self.assertNotIn('private@example.invalid',str(client.runs))

    def test_terminal_http_failure_preserves_unknown(self):
        with tempfile.TemporaryDirectory() as directory:
            client=Client(directory,'unused@example.invalid')
            failure=urllib.error.HTTPError('private-url',403,'forbidden',{},None)
            with patch('urllib.request.urlopen',side_effect=failure),patch('time.sleep'):
                with self.assertRaises(RuntimeError):client.get('esearch',{'db':'pubmed','term':'test'})
            self.assertEqual(client.runs[-1]['status'],'failed')
            self.assertIsNone(client.runs[-1]['response_sha256'])
            self.assertNotIn('private-url',str(client.runs))


if __name__ == '__main__':
    unittest.main()
