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

    def test_interrupted_session_charges_to_heartbeat_plus_capped_gap(self):
        from src.pilot_resources import UNOBSERVED_GAP_CAP_SECONDS
        limits=dict(self.limits,gpu_seconds=10**6)
        with patch('src.pilot_resources.time.time',return_value=100):Budget(self.root,limits).start_gpu()
        with patch('src.pilot_resources.time.time',return_value=160):Budget(self.root,limits).beat()
        # Session lost; the researcher resumes a day later. Idle wall time is not GPU use.
        with patch('src.pilot_resources.time.time',return_value=100+86400):b=Budget(self.root,limits);b.start_gpu()
        self.assertEqual(b.state['gpu_seconds'],60+UNOBSERVED_GAP_CAP_SECONDS)
        self.assertEqual(b.state['interrupted_observed_seconds'],60)
        self.assertEqual(b.state['unobserved_resume_charge_seconds'],UNOBSERVED_GAP_CAP_SECONDS)

    def _serve_asset(self,payload):
        import io
        model={'repo':'official/test','revision':'b'*40,'license':'apache-2.0'}
        def fresh_workspace(root):
            base=Path(root)/'assets'/'official--test'/('b'*40);base.mkdir(parents=True,exist_ok=True)
            write_json(base/'inventory.json',[{'name':'model.safetensors','bytes':len(payload),'expected_sha256':None}])
            return base
        return model,fresh_workspace,lambda *a,**k:io.BytesIO(payload)

    def test_lost_ephemeral_disk_redownload_not_charged_as_new_asset(self):
        payload=b'w'*40;model,fresh,serve=self._serve_asset(payload)
        ledger=self.root/'drive'/'budget.json'
        with patch('urllib.request.urlopen',side_effect=serve):
            b=Budget(self.root/'vm1',self.limits,ledger);fresh(self.root/'vm1');acquire_model(model,b,weights=True)
            self.assertEqual(b.state['asset_bytes'],40)
            # New Colab VM: workspace empty, durable ledger kept.
            b=Budget(self.root/'vm2',self.limits,ledger);fresh(self.root/'vm2');acquire_model(model,b,weights=True)
        self.assertEqual(b.state['asset_bytes'],40);self.assertEqual(b.state['repeat_asset_bytes'],40)
        self.assertTrue((self.root/'vm2'/'assets'/'official--test'/('b'*40)/'model.safetensors').exists())

    def test_transient_network_error_retries_once_with_conservative_charge(self):
        import io
        payload=b'w'*30;model,fresh,_=self._serve_asset(payload)
        b=Budget(self.root,self.limits);fresh(self.root)
        with patch('src.pilot_resources.time.sleep'),patch('urllib.request.urlopen',side_effect=[ConnectionResetError('reset'),io.BytesIO(payload)]):
            acquire_model(model,b,weights=True)
        self.assertEqual(b.state['asset_bytes'],60)
        b2=Budget(self.root/'other',self.limits);fresh(self.root/'other')
        with patch('src.pilot_resources.time.sleep'),patch('urllib.request.urlopen',side_effect=ConnectionResetError('reset')):
            with self.assertRaisesRegex(RuntimeError,'after retry'):acquire_model(model,b2,weights=True)

    def test_hard_linked_files_count_once_in_workspace(self):
        import os
        (self.root/'cache').mkdir();(self.root/'venv').mkdir()
        (self.root/'cache'/'lib.so').write_bytes(b'x'*1000);os.link(self.root/'cache'/'lib.so',self.root/'venv'/'lib.so')
        self.assertLess(Budget(self.root,self.limits).workspace_size(),2000)

    def test_stale_lock_is_archived_but_live_lock_refuses(self):
        from src.representation_pilot import acquire_lock,boot_id
        import os
        lock=self.root/'runner.lock'
        lock.write_text(json.dumps({'pid':12345,'boot_id':'previous-colab-vm'}),encoding='utf8')
        self.assertEqual(acquire_lock(lock)['pid'],os.getpid())
        stale=[json.loads(x) for x in (self.root/'stale_locks.jsonl').read_text(encoding='utf8').splitlines()]
        self.assertEqual(stale[0]['reason'],'previous VM')
        lock.write_text(json.dumps({'pid':os.getpid(),'boot_id':boot_id()}),encoding='utf8')
        with self.assertRaisesRegex(RuntimeError,'Another runner'):acquire_lock(lock)
        with patch('src.representation_pilot.pid_alive',return_value=False):
            acquire_lock(lock)
        self.assertEqual(len((self.root/'stale_locks.jsonl').read_text(encoding='utf8').splitlines()),2)

    def _pilot_stub(self,report,done):
        from types import SimpleNamespace
        pilot=[{'pmid':str(i),'blocks':[{'text':'x'*i}]} for i in range(1,11)]
        obj=Pilot.__new__(Pilot);obj.pilot=pilot;obj.done=done;obj.report=report;obj.config={'seed':42}
        obj.durable=self.root;obj.report_path=self.root/'run.json'
        obj.budget=SimpleNamespace(state={'generation_calls':0,'gpu_seconds':0,'asset_bytes':0},start_gpu=lambda:None,end_gpu=lambda:None)
        props=SimpleNamespace(total_memory=1)
        obj.torch=SimpleNamespace(__version__='test',version=SimpleNamespace(cuda='test'),
            cuda=SimpleNamespace(is_available=lambda:True,get_device_name=lambda i:'TestGPU',get_device_properties=lambda i:props,empty_cache=lambda:None))
        obj.load=lambda key:(_ for _ in ()).throw(AssertionError('completed group reloaded '+key))
        return obj

    def test_completed_groups_are_skipped_without_model_load(self):
        gen={'status':'generated','priority':'P1','cap_reached':False};pmids=[str(i) for i in range(1,11)]
        done={p+':'+m:gen for p in pmids for m in ('R0','R1','R2','R3','R4','L0','L1')}
        report={'flan:full:smoke':{'status':'passed'},'flan:lora:smoke':{'status':'passed'},'P2_status':'complete','P3_status':'complete','P4_status':'complete','tasks':{}}
        obj=self._pilot_stub(report,done);obj.run()
        self.assertEqual(obj.report['status'],'pilot_executed_pending_researcher_review')
        self.assertEqual(obj.report['P1_status'],'complete')
        self.assertTrue(json.loads((self.root/'summary.json').read_text())['groups_done']['qwen'])

    def test_earlier_stop_does_not_describe_later_successful_session(self):
        # Mirrors the real S3 run: session 1 interrupted (legacy record), session 2 succeeded.
        gen={'status':'generated','priority':'P1','cap_reached':False}
        done={str(i)+':'+m:gen for i in range(1,11) for m in ('R0','R1','R2','R3','R4')}
        report={'tasks':{},'flan:full:smoke':{'status':'passed'},'flan:lora:smoke':{'status':'passed'},
                'failure_type':'KeyboardInterrupt','stop_reason':'old stop','session_number':1,
                'sessions':[{'session':1,'groups':['flan','smoke']}]}
        obj=self._pilot_stub(report,done);obj.run(['flan','smoke'])
        self.assertNotIn('failure_type',obj.report);self.assertNotIn('stop_reason',obj.report)
        self.assertEqual(obj.report['earlier_unattributed_stops'][0]['failure_type'],'KeyboardInterrupt')
        self.assertEqual(obj.report['sessions'][-1]['status'],'requested_groups_executed_pilot_incomplete')
        self.assertNotIn('failure_type',obj.report['sessions'][-1])
        with self.assertRaises(BudgetStop):obj.run(['p3'])
        self.assertEqual(obj.report['sessions'][-1]['failure_type'],'BudgetStop')
        obj.run(['flan'])
        self.assertEqual(len(obj.report['earlier_unattributed_stops']),1) # attributed stops are not re-filed

    def _qwen_stub(self,gpu_bytes,oom_stage='L1'):
        class OOM(RuntimeError):pass
        gen={'status':'generated','priority':'P1','cap_reached':False}
        done={str(i)+':'+m:dict(gen) for i in range(1,11) for m in ('R0','R1','R2','R3','R4')}
        obj=self._pilot_stub({'tasks':{},'flan:full:smoke':{'status':'passed'},'flan:lora:smoke':{'status':'passed'},
                              'gpu':'Tesla T4' if gpu_bytes<2*10**10 else 'NVIDIA L4','gpu_total_bytes':gpu_bytes},done)
        obj.torch.cuda.OutOfMemoryError=OOM;obj.config={'seed':42,'large_budget':4096};obj.calls=[]
        obj.reps={(r['pmid'],'R1'):{'passage_ids':['p']} for r in obj.pilot}
        obj.load=lambda key:(object(),object())
        obj.expanded=lambda r,tok,limit,causal=False:('short','long',['p','q'])
        def fake_generate(task,priority,pmid,model,tok,text,limit=512,passage_ids=None,warmup=False,**k):
            obj.calls.append(task)
            if oom_stage and task.endswith(':'+oom_stage):raise OOM('CUDA out of memory')
            obj.done[task]=dict(gen)
        obj.generate=fake_generate
        return obj

    def test_qwen_long_context_oom_keeps_all_feasible_compact_runs(self):
        obj=self._qwen_stub(15637086208);obj.run_qwen(1)
        self.assertTrue(obj.qwen_rows_done(('L0',)))
        self.assertEqual(obj.report['qwen_blocker']['stage'],'L1')
        self.assertTrue(obj.group_done('qwen')) # nothing runnable left on this GPU size
        obj.update_p1();self.assertEqual(obj.report['P1_status'],'complete_with_recorded_large_model_blocker')
        self.assertIn('qwen_blocker',obj.report)
        obj.calls.clear();obj.run_qwen(2)
        self.assertFalse(any(c.endswith(':L1') for c in obj.calls)) # same GPU: no repeated OOM
        # A larger GPU retries L1; success clears the blocker and completes P1.
        big=self._qwen_stub(23*10**9,oom_stage=None);big.done=obj.done;big.report=obj.report
        big.report.update(gpu='NVIDIA L4',gpu_total_bytes=23*10**9)
        self.assertFalse(big.group_done('qwen'))
        big.run_qwen(3);big.update_p1()
        self.assertTrue(big.qwen_rows_done());self.assertNotIn('qwen_blocker',big.report);self.assertEqual(big.report['P1_status'],'complete')

    def test_legacy_interleaved_qwen_blocker_is_read_as_long_context(self):
        obj=self._qwen_stub(15637086208)
        obj.done[obj.pilot[0]['pmid']+':L0']={'status':'generated','priority':'P1','cap_reached':True}
        obj.report['qwen_blocker']={'type':'OutOfMemoryError','gpu':'Tesla T4','completed_rows':1}
        self.assertTrue(obj.qwen_l1_blocked_here())
        obj.run_qwen(3)
        self.assertTrue(obj.qwen_rows_done(('L0',)));self.assertFalse(any(c.endswith(':L1') for c in obj.calls))

    def test_config_amendment_lineage_reproduces_frozen_hash(self):
        import copy
        from src.representation_pilot import previous_configs,config_sha
        root=Path(__file__).resolve().parents[1]
        config=json.loads((root/'configs/plan004_representation_pilot.json').read_text(encoding='utf8'))
        # The hash under which FLAN/smoke/LongT5 rows were produced must be reproducible.
        self.assertIn('b05b224bc1ad4b15afa424fc1361642737634b8f9263c3ef69fd5f530e071b00',[h for h,_ in previous_configs(config)])
        drifted=copy.deepcopy(config);drifted['generation']['num_beams']=2
        with self.assertRaisesRegex(ValueError,'reproduce'):list(previous_configs(drifted))
        frozen=copy.deepcopy(config);frozen['config_lineage'][-1]['previous_values']['generation.num_beams']=4
        with self.assertRaisesRegex(ValueError,'frozen'):list(previous_configs(frozen))
        self.assertNotEqual(config_sha(config),'b05b224bc1ad4b15afa424fc1361642737634b8f9263c3ef69fd5f530e071b00')

    def test_hierarchy_call_bound_from_measured_leaves(self):
        from src.representation_pilot import hierarchy_call_bound
        self.assertEqual([hierarchy_call_bound(n,4) for n in (21,35,48)],[26,42,59])
        root=Path(__file__).resolve().parents[1]
        h=json.loads((root/'configs/plan004_representation_pilot.json').read_text(encoding='utf8'))['hierarchy']
        self.assertEqual((h['max_leaf_chunks'],h['max_levels'],h['max_calls_per_article'],h['max_total_calls']),(48,4,59,127))
        self.assertIsNone(hierarchy_call_bound(10**4,2)) # cannot reach one abstract: reported, never truncated

    def test_hierarchy_and_optional_arms_never_precede_core(self):
        obj=self._pilot_stub({'tasks':{}},{})
        for group in ('p3','biobart'):
            with self.assertRaisesRegex(BudgetStop,'requires completed P1 and P2'):obj.run([group])
        obj=self._pilot_stub({'tasks':{},'qwen_blocker':{'type':'OutOfMemoryError'},'flan:full:smoke':{'status':'passed'},'flan:lora:smoke':{'status':'passed'}},
                             {str(i)+':'+m:{'status':'generated','priority':'P1','cap_reached':False} for i in range(1,11) for m in ('R0','R1','R2','R3','R4')})
        obj.update_p1()
        self.assertEqual(obj.report['P1_status'],'complete_with_recorded_large_model_blocker')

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
        cell=lambda i:''.join(next(c for c in nb['cells'] if c['id']==i)['source'])
        self.assertIn('--stage',cell('pilot'));self.assertIn('--groups',cell('pilot'));self.assertIn('logs',cell('pilot'))
        # Plan 004 must refuse CPU runtimes and accept GPU ones (the Plan 000 CPU-only guard is gone).
        self.assertNotIn('None/CPU',cell('preflight'));self.assertIn('gerçek GPU ister',cell('preflight'))
        self.assertIn('RUN_GROUPS',cell('settings'));self.assertIn('logs',cell('delivery'))


if __name__=='__main__':unittest.main()
