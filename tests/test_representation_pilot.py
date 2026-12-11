import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src.pilot_resources import Budget,BudgetStop,AccessStop,acquire_model,request_json
from src.document_representation import digest,write_json
from src.representation_pilot import Pilot,reference_text,select_three,generation_stop


class PilotTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        self.limits={'gpu_seconds':10,'generation_calls':2,'new_asset_bytes':100,'workspace_bytes':10**7}

    def test_persistent_generation_reservation_not_refunded(self):
        b=Budget(self.root,self.limits);b.generation();Budget(self.root,self.limits).generation()
        with self.assertRaises(BudgetStop):Budget(self.root,self.limits).generation()
        self.assertEqual(Budget(self.root,self.limits).state['generation_calls'],2)

    def test_download_retry_reservations_and_disk_limit(self):
        b=Budget(self.root,self.limits);b.reserve_asset(60)
        with self.assertRaises(BudgetStop):b.reserve_asset(60)
        self.assertEqual(b.state['asset_bytes'],60)
        with self.assertRaises(BudgetStop):b.reserve_asset(-1)

    def test_gpu_elapsed_and_crash_resume_charge(self):
        with patch('src.pilot_resources.time.time',return_value=100):
            b=Budget(self.root,self.limits);b.start_gpu()
        with patch('src.pilot_resources.time.time',return_value=111):
            with self.assertRaises(BudgetStop):b.generation()
            with self.assertRaises(BudgetStop):b.start_gpu()
        self.assertEqual(json.loads((self.root/'budget.json').read_text())['gpu_seconds'],11)

    def test_verified_asset_cache_no_network_and_tamper_fails_offline(self):
        b=Budget(self.root,self.limits);model={'repo':'official/test','revision':'a'*40,'license':'apache-2.0'}
        base=self.root/'assets'/'official--test'/('a'*40);base.mkdir(parents=True)
        (base/'config.json').write_bytes(b'{}');write_json(base/'inventory.json',[{'name':'config.json','bytes':2,'expected_sha256':None}])
        write_json(base/'archive.json',{'repo':model['repo'],'revision':model['revision'],'license':model['license'],'files':{'config.json':{'sha256':digest(base/'config.json')}}})
        with patch('urllib.request.urlopen',side_effect=AssertionError('Network forbidden')):
            self.assertEqual(acquire_model(model,b,offline=True),base)
            (base/'config.json').write_bytes(b'xx')
            with self.assertRaises(FileNotFoundError):acquire_model(model,b,offline=True)

    def test_access_denial_and_rate_limit_stop_without_retry(self):
        from urllib.error import HTTPError
        for code in (401,403,429):
            with patch('urllib.request.urlopen',side_effect=HTTPError('https://huggingface.co/api/models/test',code,'access stopped',{},None)) as request:
                with self.assertRaises(AccessStop):request_json('https://huggingface.co/api/models/test')
                self.assertEqual(request.call_count,1)

    def test_source_only_three_selection_and_reference_separation(self):
        data=[{'pmid':str(i),'blocks':[{'text':'x'*i}]} for i in range(1,11)]
        self.assertEqual([r['pmid'] for r in select_three(data)],['1','6','10'])
        altered=copy.deepcopy(data)
        for r in altered:r['reference_target']='DO NOT USE FOR SELECTION'
        self.assertEqual([r['pmid'] for r in select_three(altered)],['1','6','10'])
        self.assertEqual(reference_text({'reference_target':{'structured_abstract':[{'label':'RESULTS','text':'n=10'}]}}),'RESULTS: n=10')

    def test_output_cap_exact_boundary_alternative_EOS_and_time_partial(self):
        self.assertEqual(generation_stop([5]*149,150,[1,2]),(False,False,True))
        self.assertEqual(generation_stop([5]*150,150,[1,2]),(False,True,False))
        self.assertEqual(generation_stop([5]*148+[2],150,[1,2]),(True,False,False))
        # LED decoder-start can equal EOS: the initial token is not an end event.
        led_output=[2]+[5]*10
        self.assertEqual(generation_stop(led_output[1:],149,[2]),(False,False,True))

    def test_matched_passage_expansion_and_no_cpu_GPU_substitute(self):
        from tests.test_document_representation import fixture,WordTokenizer
        from src.document_representation import clean_record,passages,select
        from types import SimpleNamespace
        tok=WordTokenizer();r=clean_record(fixture('<p>First evidence. Second evidence. Third evidence.</p>'))
        obj=Pilot.__new__(Pilot);obj.config={'max_passage_tokens':96};obj.flan_tok=tok
        rep=select(passages(r,tok,96),tok,'R1',15);obj.reps={(r['pmid'],'R1'):rep}
        short,long,ids=obj.expanded(r,tok,80)
        for text in rep['source_passage_texts']:
            self.assertIn(text,short);self.assertIn(text,long)
        self.assertTrue(set(rep['passage_ids'])<=set(ids));self.assertLessEqual(len(tok.encode(long)),80)
        obj.torch=SimpleNamespace(cuda=SimpleNamespace(is_available=lambda:False))
        with self.assertRaisesRegex(RuntimeError,'real Colab'):obj.run()

    def test_scientific_notebook_fingerprint_and_empty_outputs(self):
        import ast,hashlib,re
        root=Path(__file__).resolve().parents[1]
        nb=json.loads((root/'notebooks/004_representation_pilot.ipynb').read_text(encoding='utf8'))
        values=[];expected=None
        for c in nb['cells']:
            s=''.join(c['source'])
            if c['cell_type']=='code':ast.parse(s);self.assertEqual(c['outputs'],[])
            if c['id']=='preflight':expected=re.search(r'^BOOTSTRAP_FINGERPRINT = "([^"]+)"',s,re.M)[1]
            s='' if c['id']=='settings' else re.sub(r'(?m)^BOOTSTRAP_FINGERPRINT = "[^"]+"$','BOOTSTRAP_FINGERPRINT = "__BOOTSTRAP_FINGERPRINT__"',s)
            values.append({'id':c['id'],'cell_type':c['cell_type'],'source':s})
        self.assertEqual(hashlib.sha256(json.dumps(values,ensure_ascii=False,sort_keys=True).encode()).hexdigest(),expected)
        self.assertIn('--stage', ''.join(next(c for c in nb['cells'] if c['id']=='pilot')['source']))


if __name__=='__main__':unittest.main()
