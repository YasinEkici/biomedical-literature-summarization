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
