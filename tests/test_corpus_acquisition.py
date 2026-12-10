import io
import gzip
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch
from src.corpus_acquisition import AcquisitionClient
from src.ncbi_policy import SharedPolicy, PolicyStop


class Response(io.BytesIO):
    def __init__(self, data=b'<ok/>', encoding=''):
        super().__init__(data)
        self.headers={'Content-Encoding':encoding}


class AcquisitionTests(unittest.TestCase):
    def test_core_frame_order_preserves_exclusions_and_seed_without_length_ranking(self):
        from src.corpus_acquisition import core_candidate_order
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);folder=root/'results/feasibility';folder.mkdir(parents=True)
            (folder/'s3_sample.json').write_text('{"articles":[{"pmcid":"PMC2"}]}')
            (folder/'plan003_development_exposure.json').write_text('{"records":[]}')
            report={'records':[{'pmcid':'PMC1'}], 'core_frame':{'years':{'2023':{'pmcids':['PMC1','PMC2','PMC3','PMC4']},'2024':{'pmcids':['PMC4','PMC5','PMC6']}}}}
            with patch('src.corpus_acquisition.ROOT',root):
                first=core_candidate_order(report);second=core_candidate_order(report)
            self.assertEqual(first,second)
            self.assertEqual({p for y,p in first},{'PMC3','PMC4','PMC5','PMC6'})
            self.assertEqual(len(first),4)

    def test_bulk_preserves_spending_and_enforces_shared_limits(self):
        with tempfile.TemporaryDirectory() as d:
            c=self.client(d)
            with c.budget.state() as s:s.update(requests=135,bytes=4722535,storage_bytes=21143895)
            c.begin_bulk();c.begin_bulk()
            c.admit_candidates(['PMC'+str(i) for i in range(800)])
            with self.assertRaises(PolicyStop):c.admit_candidates(['PMC9999'])
            with patch.object(c.opener,'open',return_value=Response(b'{"esearchresult":{"count":"0"}}')):
                c.get('esearch',dict(db='pmc',term='smoke',retmode='json'))
            with c.budget.state() as s:
                self.assertEqual(s['requests'],136)
                self.assertEqual(s['bulk']['baseline']['requests'],135)
                s['requests']=235
            with patch.object(c.opener,'open') as op,self.assertRaises(PolicyStop):
                c.get('esearch',dict(db='pmc',term='different',retmode='json'))
            op.assert_not_called()
        with tempfile.TemporaryDirectory() as d:
            c=self.client(d);c.begin_bulk()
            with patch.object(c.opener,'open') as op,self.assertRaises(ValueError):
                c.get('efetch',dict(db='pmc',id='1',retmode='xml'))
            op.assert_not_called()
            c.admit_candidates(['PMC1'])
            with c.budget.state() as s:s['bytes']=1024**3
            with patch.object(c.opener,'open') as op,self.assertRaises(PolicyStop):
                c.get('efetch',dict(db='pmc',id='1',retmode='xml'))
            op.assert_not_called()
        with tempfile.TemporaryDirectory() as d:
            c=self.client(d);c.begin_bulk()
            with c.budget.state() as s:s['bulk']['completed']=True
            with self.assertRaises(PolicyStop):c.begin_bulk()

    def test_new_cycle_expansion_requires_prior_qc(self):
        with tempfile.TemporaryDirectory() as d:
            c=self.client(d)
            with c.budget.state() as s:
                s['cycle2']={'requests':65,'bytes':0,'storage_bytes':0}
                s['batches']=[dict(ids=[str(i)],completed=True) for i in range(5)]
            with self.assertRaises(PolicyStop):c.begin_batch(['9'])
            with c.budget.state() as s:s['batches'][-1]['qc_checked']=True
            c.begin_batch(['9'])
            with c.budget.state() as s:
                s['candidate_ids']=list(map(str,range(200)));s['batches'][-1].update(completed=True,qc_checked=True)
            with self.assertRaises(PolicyStop):c.begin_batch(['201'])

    def test_prescreen_keeps_uncertain_and_systematic_case_series(self):
        from src.corpus_acquisition import definite_type_exclusion
        def record(types,title,abstract):return dict(publication_types=types,title=title,abstract=[{'text':abstract}])
        self.assertEqual(definite_type_exclusion(record(['Review'],'PD','summary')),'definite_publication_type')
        self.assertEqual(definite_type_exclusion(record(['Case Reports'],'Case report','We present a case of PD.')),'single_case_report')
        self.assertIsNone(definite_type_exclusion(record(['Case Reports'],'A comparative case series','We compared 166 patients.')))
        self.assertIsNone(definite_type_exclusion(record(['Journal Article'],'Mixed disorders','PD and other diseases were investigated.')))

    def test_second_cycle_counters_are_not_reset(self):
        with tempfile.TemporaryDirectory() as d:
            c=self.client(d)
            with c.budget.state() as s:
                s.update(requests=65,bytes=2261810,storage_bytes=10085551,cycle2=dict(requests=65,bytes=2261810,storage_bytes=10085551))
            with patch.object(c.opener,'open',return_value=Response()):self.fetch(c)
            s=json.loads((c.budget.directory/'state.json').read_text())
            self.assertEqual(s['requests'],66);self.assertEqual(s['bytes'],2261815)
            with c.budget.state() as s:s['requests']=165
            with patch.object(c.opener,'open') as op,self.assertRaises(PolicyStop):c.get('efetch',dict(db='pubmed',id='1',retmode='text'))
            op.assert_not_called()

    def test_license_prescreen_unknown_and_conditional_are_not_core(self):
        from src.corpus_acquisition import license_prescreen
        content='pmcid,license_index,retrieved_at\nPMC1,conditional_cc,2026-12-08\nPMC2,core,2026-12-08\n'
        with patch.object(Path,'open',side_effect=lambda **kwargs:io.StringIO(content)):
            self.assertEqual(license_prescreen('PMC1')['label'],'conditional_cc')
            self.assertEqual(license_prescreen('PMC2')['label'],'core')
            unknown=license_prescreen('PMC3')
            self.assertEqual(unknown['label'],'unknown')
            self.assertEqual(unknown['status'],'historical_index_not_final_license')

    def test_oai_item_error_vs_ambiguous_and_access_denial(self):
        from src.corpus_acquisition import oai_error_details
        xml=b'<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/"><request verb="GetRecord" identifier="oai:pubmedcentral.nih.gov:2" metadataPrefix="pmc">endpoint</request><error code="cannotDisseminateFormat">not available</error></OAI-PMH>'
        self.assertEqual(oai_error_details(xml,{'pmcid':'PMC2'},400)['classification'],'record_format_unavailable')
        no_echo=b'<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/"><request>https://pmc.ncbi.nlm.nih.gov/api/oai/v1/mh/</request><error code="cannotDisseminateFormat">The document is unsupported for the given prefix.</error></OAI-PMH>'
        self.assertEqual(oai_error_details(no_echo,{'pmcid':'PMC2'},400,trusted_request=True)['classification'],'record_format_unavailable')
        self.assertEqual(oai_error_details(no_echo,{'pmcid':'PMC2'},400)['classification'],'ambiguous_service_error')
        for payload,params,status in [(xml,{'pmcid':'PMC3'},400),(xml,{'pmcid':'PMC2'},403),(b'<html>unknown</html>',{'pmcid':'PMC2'},400)]:
            self.assertEqual(oai_error_details(payload,params,status)['classification'],'ambiguous_service_error')
        with tempfile.TemporaryDirectory() as d:
            c=self.client(d)
            with c.budget.state() as s:s['batches'][-1]['allowed_pmcids']=['PMC2']
            error=urllib.error.HTTPError('redacted',400,'bad',{},io.BytesIO(xml))
            with patch.object(c.opener,'open',side_effect=error) as op:
                self.assertEqual(c.get('oai',{'pmcid':'PMC2'}),xml)
                self.assertEqual(op.call_count,1)
            state=json.loads((c.budget.directory/'state.json').read_text())
            self.assertNotIn('stopped',state);self.assertEqual(state['bytes'],len(xml))
            self.assertEqual(state['attempts'][0]['oai_error_codes'],['cannotDisseminateFormat'])
            self.assertIn('started_at_utc',state['attempts'][0])

    def test_error_body_is_bounded_redacted_and_diagnostic_never_retries(self):
        with tempfile.TemporaryDirectory() as d:
            c=self.client(d)
            payload=b'<html>private@example.invalid '+b'x'*10000
            error=urllib.error.HTTPError('redacted',400,'bad',{},io.BytesIO(payload))
            with patch.object(c.opener,'open',side_effect=error),self.assertRaises(PolicyStop):self.fetch(c)
            s=json.loads((c.budget.directory/'state.json').read_text())
            self.assertEqual(s['bytes'],8192);self.assertLessEqual(len(s['attempts'][0]['safe_response']),4096)
            self.assertNotIn('private@example.invalid',json.dumps(s))
        with tempfile.TemporaryDirectory() as d:
            c=self.client(d)
            failure=urllib.error.HTTPError('redacted',503,'busy',{},io.BytesIO(b''))
            with patch.object(c.opener,'open',side_effect=failure) as op,self.assertRaises(PolicyStop):
                c.get('efetch',dict(db='pubmed',id='1',retmode='xml'),diagnostic=True)
            self.assertEqual(op.call_count,1)

    def client(self, d):
        c=AcquisitionClient(Path(d)/'raw','private@example.invalid',policy=SharedPolicy(Path(d)/'shared'))
        c.begin_batch(['1'])
        return c

    def fetch(self,c): return c.get('efetch',dict(db='pubmed',id='1',retmode='xml'))

    def test_scope_and_unique_candidate_limits(self):
        with tempfile.TemporaryDirectory() as d:
            c=self.client(d)
            for ids in (list(map(str,range(26))),['1','1']):
                with self.assertRaises(ValueError):c.begin_batch(ids)
            with self.assertRaises(ValueError):c.get('oai',{'pmcid':'PMC2'})
            with self.assertRaises(ValueError):c.get('esearch',{'db':'pubmed'})
            with c.budget.state() as s:
                s['candidate_ids']=list(map(str,range(100)));s['batches'][-1]['completed']=True
            with self.assertRaises(PolicyStop):c.begin_batch(['101'])

    def test_gzip_cache_integrity_and_private_contact(self):
        with tempfile.TemporaryDirectory() as d:
            c=self.client(d)
            with patch.object(c.opener,'open',return_value=Response(gzip.compress(b'<ok/>'),'gzip')) as op:
                self.assertEqual(self.fetch(c),b'<ok/>');self.assertEqual(self.fetch(c),b'<ok/>');self.assertEqual(op.call_count,1)
            p=c.budget.directory/'state.json';s=json.loads(p.read_text())
            self.assertEqual(s['requests'],1);self.assertEqual(s['batches'][0]['cache_hits'],1)
            self.assertNotIn('private@example.invalid',p.read_text())
            next(c.cache.glob('*.xml')).write_bytes(b'changed')
            with self.assertRaises(PolicyStop):self.fetch(c)

    def test_retry_counts_and_denial_persists_stop(self):
        with tempfile.TemporaryDirectory() as d:
            c=self.client(d)
            failure=urllib.error.HTTPError('redacted',503,'busy',{},None)
            with patch.object(c.opener,'open',side_effect=[failure,Response()]) as op,patch('time.sleep'):
                self.fetch(c);self.assertEqual(op.call_count,2)
            s=json.loads((c.budget.directory/'state.json').read_text());self.assertEqual(s['requests'],2);self.assertEqual(s['batches'][0]['retries'],1)
        with tempfile.TemporaryDirectory() as d:
            c=self.client(d)
            failure=urllib.error.HTTPError('redacted',429,'limit',{},None)
            with patch.object(c.opener,'open',side_effect=failure) as op:
                for _ in range(2):
                    with self.assertRaises(PolicyStop):self.fetch(c)
                self.assertEqual(op.call_count,1)

    def test_request_and_byte_limits_before_network(self):
        for key,value in [('requests',120),('bytes',200*1024**2),('storage_bytes',200*1024**2)]:
            with tempfile.TemporaryDirectory() as d:
                c=self.client(d)
                with c.budget.state() as s:s[key]=value
                with patch.object(c.opener,'open') as op,self.assertRaises(PolicyStop):self.fetch(c)
                op.assert_not_called()
        with tempfile.TemporaryDirectory() as d:
            c=self.client(d)
            with c.budget.state() as s:s['batches'][-1]['bytes']=50*1024**2-2
            with patch.object(c.opener,'open',return_value=Response(b'long response')),self.assertRaises(PolicyStop):self.fetch(c)
            self.assertEqual(json.loads((c.budget.directory/'state.json').read_text())['batches'][0]['bytes'],50*1024**2)

    def test_decompression_and_malformed_challenge_stop(self):
        for payload,encoding in [(b'<bad>',''),(b'<html>challenge</html>',''),(gzip.compress(b'x'*100),'gzip')]:
            with tempfile.TemporaryDirectory() as d:
                c=self.client(d)
                if encoding:
                    with c.budget.state() as s:s['batches'][-1]['storage_bytes']=50*1024**2-2
                with patch.object(c.opener,'open',return_value=Response(payload,encoding)),self.assertRaises(PolicyStop):self.fetch(c)
                self.assertFalse(list(c.cache.glob('*.xml')))
