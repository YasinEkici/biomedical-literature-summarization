import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
import io
import urllib.error
import subprocess
import sys
import xml.etree.ElementTree as ET
from src.feasibility import Client, parse_pubmed, sample_ids
from src.ncbi_policy import SharedPolicy, PolicyStop
from scripts.summarize_feasibility import derive


class MetadataTests(unittest.TestCase):
    def test_stratum_weights_and_unknown_frame(self):
        row=dict(candidate_id='c',research_potential='100',metadata_core_index='1')
        audit=[dict(candidate_id='c',pmid='1',license_index='core',record_kind='journal_article'),dict(candidate_id='c',pmid='2',license_index='conditional_cc',record_kind='journal_article')]
        for record in audit:
            record.update({field+'_present':'True' for field in ('title','abstract','authors','journal','date','publication_type')})
        sample={'c':{'2023':{'selected_pmids':['1','2'],'unique_frame_n':100}}}
        rows,analysis=derive([row],audit,sample,[200],10,[.3])
        self.assertEqual(rows[0]['estimated_core_metadata_pool'],50)
        self.assertEqual(rows[0]['metadata_a_core_complete_candidates'],1)
        self.assertEqual(rows[0]['metadata_b_complete_candidates'],2)
        self.assertEqual(rows[0]['observed_index_surplus_N200'],-209)
        sample['c']['2023']['unique_frame_n']=101
        rows,_=derive([row],audit,sample,[200],10,[.3])
        self.assertIsNone(rows[0]['estimated_core_metadata_pool'])
    def test_books_are_explicit_exclusions_not_silent_missing_pmids(self):
        records=parse_pubmed(b'<PubmedArticleSet><PubmedBookArticle><BookDocument><PMID>1</PMID><ArticleTitle>Chapter</ArticleTitle></BookDocument></PubmedBookArticle></PubmedArticleSet>')
        self.assertEqual(records[0]['pmid'],'1')
        self.assertEqual(records[0]['record_kind'],'book')
        self.assertEqual(records[0]['journal'],'')

    def test_fulltext_and_contact_provenance_are_blocked(self):
        with tempfile.TemporaryDirectory() as directory:
            client=Client(directory,'unused@example.invalid',policy=SharedPolicy(Path(directory)/'policy'))
            with self.assertRaises(ValueError):client.get('efetch',{'db':'pmc','id':'1'})
            with self.assertRaises(ValueError):client.get('esearch',{'db':'pubmed','email':'unsafe'})
            self.assertEqual(client.runs,[])
    def test_shared_rate_across_processes(self):
        with tempfile.TemporaryDirectory() as directory:
            code='from src.ncbi_policy import SharedPolicy; import sys,time; SharedPolicy(sys.argv[1]).acquire(); print(time.time())'
            processes=[subprocess.Popen([sys.executable,'-c',code,directory],stdout=subprocess.PIPE,text=True) for _ in range(3)]
            stamps=sorted(float(p.communicate(timeout=15)[0]) for p in processes)
            self.assertTrue(all(b-a>=.5 for a,b in zip(stamps,stamps[1:])))

    def test_repeated_429_stops_other_clients(self):
        with tempfile.TemporaryDirectory() as directory:
            one,two=SharedPolicy(directory),SharedPolicy(directory)
            one.signal(429)
            with self.assertRaises(PolicyStop):two.signal(429)
            with self.assertRaises(PolicyStop):one.acquire()

    def test_reflected_contact_is_not_cached(self):
        with tempfile.TemporaryDirectory() as directory:
            client=Client(directory,'private@example.invalid',policy=SharedPolicy(Path(directory)/'policy'))
            with patch.object(client.opener,'open',return_value=io.BytesIO(b'private@example.invalid')):
                self.assertEqual(client.get('efetch',{'db':'pubmed','id':'1'}),b'[REDACTED]')
            self.assertNotIn(b'private@example.invalid',next(Path(directory).glob('*.response')).read_bytes())

    def test_5xx_retry_is_bounded(self):
        with tempfile.TemporaryDirectory() as directory:
            client=Client(directory,'unused@example.invalid',policy=SharedPolicy(Path(directory)/'policy'))
            error=urllib.error.HTTPError('safe',503,'busy',{},None)
            with patch.object(client.opener,'open',side_effect=error) as request,patch('time.sleep') as sleep:
                with self.assertRaises(RuntimeError):client.get('esearch',{'db':'pubmed','term':'test'})
                self.assertEqual(request.call_count,4)
                self.assertTrue(all(x in [a.args[0] for a in sleep.call_args_list] for x in (1,2,4)))

    def test_http_200_rate_error_is_not_cached(self):
        with tempfile.TemporaryDirectory() as directory:
            client=Client(directory,'unused@example.invalid',policy=SharedPolicy(Path(directory)/'policy'))
            with patch.object(client.opener,'open',return_value=io.BytesIO(b'{"error":"API rate limit exceeded"}')):
                with self.assertRaises(PolicyStop):client.get('esearch',{'db':'pubmed','term':'test'})
            self.assertFalse(list(Path(directory).glob('*.response')))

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
        with self.assertRaises(ET.ParseError):
            parse_pubmed(b'<broken>')

    def test_countless_response_is_not_zero(self):
        with tempfile.TemporaryDirectory() as directory:
            client = Client(directory, 'unused@example.invalid', policy=SharedPolicy(Path(directory)/'policy'))
            def fake(*args):
                client.runs.append({})
                return b'{"esearchresult":{"errorlist":{"fieldnotfound":["bad"]}}}'
            with patch.object(client, 'get', side_effect=fake):
                with self.assertRaises(RuntimeError): client.search('pubmed', 'bad')

    def test_unknown_quoted_phrase_warning_blocks_acceptance(self):
        with tempfile.TemporaryDirectory() as directory:
            client=Client(directory,'unused@example.invalid',policy=SharedPolicy(Path(directory)/'policy'))
            def fake(*args):
                client.runs.append({})
                return b'{"esearchresult":{"count":"10","warninglist":{"quotedphrasesnotfound":["bad"]}}}'
            with patch.object(client,'get',side_effect=fake):
                with self.assertRaises(RuntimeError):client.search('pubmed','bad')

    def test_retry_cache_timestamp_and_contact_redaction(self):
        with tempfile.TemporaryDirectory() as directory:
            client = Client(directory, 'private@example.invalid', policy=SharedPolicy(Path(directory)/'policy'))
            limited = urllib.error.HTTPError('sanitized',429,'limited',{'Retry-After':'1'},None)
            with patch.object(client.opener, 'open', side_effect=[limited,io.BytesIO(b'payload')]) as request, patch('time.sleep'):
                self.assertEqual(client.get('efetch',{'db':'pubmed','id':'1'}), b'payload')
                self.assertEqual(request.call_count,2)
            timestamp = client.runs[-1]['retrieved_at']
            with patch.object(client.opener, 'open') as request:
                self.assertEqual(client.get('efetch',{'db':'pubmed','id':'1'}),b'payload')
                request.assert_not_called()
            self.assertEqual(client.runs[-1]['retrieved_at'],timestamp)
            self.assertNotIn('private@example.invalid',str(client.runs))

    def test_terminal_http_failure_preserves_unknown(self):
        with tempfile.TemporaryDirectory() as directory:
            client=Client(directory,'unused@example.invalid',policy=SharedPolicy(Path(directory)/'policy'))
            failure=urllib.error.HTTPError('private-url',403,'forbidden',{},None)
            with patch.object(client.opener, 'open',side_effect=failure),patch('time.sleep'):
                with self.assertRaises(RuntimeError):client.get('esearch',{'db':'pubmed','term':'test'})
            self.assertEqual(client.runs[-1]['status'],'stopped')
            self.assertIsNone(client.runs[-1]['response_sha256'])
            self.assertNotIn('private-url',str(client.runs))


if __name__ == '__main__':
    unittest.main()
