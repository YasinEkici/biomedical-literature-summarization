"""Plan004 CPU preparation and bounded, resumable real Colab pilot.

Use python -m src.representation_pilot --help. Main targets never enter selectors.
"""
from __future__ import annotations
import argparse
from collections import Counter
import gc
import hashlib
import json
import os
from pathlib import Path
import platform
import random
import shutil
import subprocess
import time
import zipfile
from statistics import median

from src.document_representation import (ROOT,digest,load_json,write_json,prepare,passages,select,semantic_rank)
from src.pilot_resources import Budget,BudgetStop,AccessStop,acquire_model,resolve_models,utc

# Runnable experiment groups in D-018 priority order. P3/P4 never run before P1 and P2.
GROUPS=('flan','smoke','qwen','native','p3','biobart')
STRICT_IMPLEMENTATION={'src/document_representation.py','uv.lock'}
# Approved mid-run amendments may only touch call ceilings and hierarchy bounds; anything that
# shapes completed outputs (models, prompts, decoding, selection, data) stays frozen.
AMENDABLE_CONFIG_KEYS=('budget.generation_calls','hierarchy.')
# A 64-token intermediate summary re-encodes to <=64 tokens, so >=7 fit one 512-token reduce
# prompt; 6 keeps the call bound conservative.
HIERARCHY_MIN_FAN_IN=6


def config_sha(config):
    return hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()


def previous_configs(config):
    """Walk approved amendments back: each entry must reproduce the exact earlier config hash."""
    import copy
    cur=copy.deepcopy(config)
    while cur.get('config_lineage'):
        entry=cur['config_lineage'][-1];prev=copy.deepcopy(cur);prev['config_lineage']=prev['config_lineage'][:-1]
        if not prev['config_lineage']:del prev['config_lineage']
        changed=list(entry['previous_values'])+list(entry.get('added_keys',[]))
        if any(k!=AMENDABLE_CONFIG_KEYS[0] and not k.startswith(AMENDABLE_CONFIG_KEYS[1]) for k in changed):
            raise ValueError('Config amendment touches a frozen setting')
        for dotted,value in entry['previous_values'].items():
            *path,last=dotted.split('.');node=prev
            for part in path:node=node[part]
            node[last]=value
        for dotted in entry.get('added_keys',[]):
            *path,last=dotted.split('.');node=prev
            for part in path:node=node[part]
            del node[last]
        if config_sha(prev)!=entry['previous_sha256']:raise ValueError('Config lineage does not reproduce the earlier config hash')
        yield entry['previous_sha256'],entry
        cur=prev


def hierarchy_call_bound(leaves,max_levels,fan_in=HIERARCHY_MIN_FAN_IN):
    """Leaf + reduce + final calls at worst-case fan-in; None if levels cannot reach one abstract."""
    calls=n=leaves
    for _ in range(1,max_levels):
        if n<=fan_in:return calls+1
        n=-(-n//fan_in);calls+=n
    return None


def records(path):
    with Path(path).open(encoding='utf8') as f:
        yield from (json.loads(line) for line in f if line.strip())


def read_pilot(data):
    items=list(records(data/'pilot_clean.jsonl'))
    if len(items)!=10 or len({p['pmid'] for p in items})!=10 or any(p['subset_role']!='pilot' for p in items):
        raise ValueError('Independent ten-pilot contract violated')
    if any(not p.get('clean_source_ready') for p in items):raise ValueError('Unresolved clean-source blocker')
    return items


def reference_text(target):
    return ' '.join((p.get('label','')+': ' if p.get('label') else '')+p['text'] for p in target['reference_target']['structured_abstract'])


def generation_stop(token_ids,cap,eos_ids):
    eos_ids=eos_ids if isinstance(eos_ids,(list,tuple,set)) else [eos_ids]
    ended=any(i in token_ids for i in eos_ids if i is not None)
    # IDs and cap must use the same convention; caller removes decoder-start.
    capped=len(token_ids)>=cap
    return ended,capped,not ended and not capped


def select_three(pilot):
    ordered=sorted(pilot,key=lambda r:(sum(len(b['text']) for b in r['blocks']),r['pmid']))
    return [ordered[0],ordered[len(ordered)//2],ordered[-1]]


def local_prepare(config,data,workspace,offline=False):
    import torch
    from transformers import AutoTokenizer,AutoModel
    torch.set_num_threads(min(4,os.cpu_count() or 1))
    summary=prepare(config,data)
    budget=Budget(workspace,config['budget'])
    tokenizers={}
    for key in ('flan','bert','biobert','qwen','longt5'):
        print('Verifying cached official assets:',key,flush=True)
        path=acquire_model(config['models'][key],budget,weights=key in {'bert','biobert'},offline=offline)
        tokenizers[key]=AutoTokenizer.from_pretrained(path,local_files_only=True,trust_remote_code=False)
    # This controlled pair must share the vocabulary and embedding architecture.
    if tokenizers['bert'].get_vocab()!=tokenizers['biobert'].get_vocab():raise ValueError('BERT/BioBERT vocabulary mismatch')
    pilot=read_pilot(data); tok=tokenizers['flan']
    candidate={r['pmid']:passages(r,tok,config['max_passage_tokens']) for r in pilot}
    representations=[]; timings={}; rankings={}
    for key,method in [('bert','R3'),('biobert','R4')]:
        path=acquire_model(config['models'][key],budget,weights=True,offline=offline)
        encoder=AutoModel.from_pretrained(path,local_files_only=True,trust_remote_code=False)
        if encoder.config.model_type!='bert' or encoder.config.hidden_size!=768:raise ValueError('Unexpected controlled encoder')
        for r in pilot:
            print('Target-blind CPU selector:',key,r['pmid'],flush=True)
            recipe=f"raw_span_masked_mean_centroid_MMR_{config['selection']['mmr_weight']:g}_v2"
            signature=hashlib.sha256(json.dumps([candidate[r['pmid']],config['models'][key]['revision'],recipe],sort_keys=True).encode()).hexdigest()
            cache=workspace/'selector-cache'/(key+'-'+signature+'.json')
            if cache.exists():result=load_json(cache)
            else:
                start=time.perf_counter();rank=semantic_rank(candidate[r['pmid']],encoder,tokenizers[key],config['selection']['mmr_weight'])
                result={'rank':rank,'seconds':time.perf_counter()-start};write_json(cache,result)
            rankings[(r['pmid'],method)]=result['rank'];timings[r['pmid']+':'+method]=result['seconds']
        del encoder;gc.collect()
    for r in pilot:
        items=candidate[r['pmid']]
        for method in ('R0','R1','R2','R3','R4'):
            start=time.perf_counter(); rep=select(items,tok,method,config['encoder_budget'],rankings.get((r['pmid'],method)),config['selection']['section_quotas'])
            rep.update(pmid=r['pmid'],representation_seconds=time.perf_counter()-start+timings.get(r['pmid']+':'+method,0),
                       generator='flan',model_input_ready=True,
                       source_paths=[p['source_path'] for p in items if p['id'] in rep['passage_ids']],
                       candidate_count=len(items),raw_sha256=r['raw_sha256'],tokenizer_revision=config['models']['flan']['revision'])
            full_tokens=len(tok.encode('\n'.join(b['text'] for b in r['blocks']),add_special_tokens=False))
            selected_tokens=len(tok.encode('\n'.join(rep['source_passage_texts']),add_special_tokens=False))
            if method=='R0':selected_tokens=max(0,rep['token_count']-len(tok.encode('Summarize the scientific article as an abstract: ')))
            rep.update(full_source_tokens=full_tokens,selected_source_tokens=selected_tokens,
                       unknown_input_tokens=rep['input_ids'].count(tok.unk_token_id) if tok.unk_token_id is not None else 0,
                       token_coverage=selected_tokens/full_tokens if full_tokens else None,
                       coverage_scope='descriptive_generator_token_coverage_not_evidence_coverage; head_prompt_subtraction_approximate')
            representations.append(rep)
    with (data/'representations.jsonl').open('w',encoding='utf8') as f:
        for r in representations:f.write(json.dumps(r,ensure_ascii=False)+'\n')
    profiles=[]
    for role in ('main','pilot'):
        for r in records(data/f'{role}_clean.jsonl'):
            text='\n'.join(b['text'] for b in r['blocks'])
            for key in ('flan','qwen','longt5'):
                ids=tokenizers[key].encode(text,add_special_tokens=False)
                profiles.append({'pmid':r['pmid'],'subset_role':role,'tokenizer':key,'tokens':len(ids),
                                 'unknown_tokens':ids.count(tokenizers[key].unk_token_id) if tokenizers[key].unk_token_id is not None else 0,
                                 'source_sha256':r['raw_sha256']})
    write_json(data/'token_profiles.json',profiles)
    pilot_targets={t['pmid']:t for t in records(data/'pilot_targets.jsonl')}
    summary['pilot_reference_tokens']={p:len(tok.encode(reference_text(t))) for p,t in pilot_targets.items()}
    summary['token_profiles']={}
    for role in ('main','pilot'):
        for key in ('flan','qwen','longt5'):
            lengths=sorted(p['tokens'] for p in profiles if p['subset_role']==role and p['tokenizer']==key)
            pos=.95*(len(lengths)-1);lo=int(pos);hi=min(lo+1,len(lengths)-1)
            summary['token_profiles'][role+':'+key]={'n':len(lengths),'min':min(lengths),'median':median(lengths),
                                                   'p95':lengths[lo]+(lengths[hi]-lengths[lo])*(pos-lo),'max':max(lengths),'quantile_method':'linear'}
    summary.update(representation_count=len(representations),local_status='complete',semantic_pair='same_vocabulary_pooling_centroid_MMR_0.7',
                   S3_status='not_run',local_torch=str(torch.__version__),local_cuda_available=torch.cuda.is_available(),
                   asset_archives={k:load_json(workspace/'assets'/config['models'][k]['repo'].replace('/','--')/config['models'][k]['revision']/'archive.json') for k in tokenizers},
                   artifact_hashes={f.name:digest(f) for f in data.iterdir() if f.is_file() and f.name in {'main_clean.jsonl','pilot_clean.jsonl','pilot_targets.jsonl','representations.jsonl','token_profiles.json'}})
    summary['implementation_sha256']={f:digest(ROOT/f) for f in ['src/document_representation.py','src/representation_pilot.py','src/pilot_resources.py','uv.lock']}
    write_json(data/'preparation.json',summary)
    print(json.dumps(summary,ensure_ascii=True))
    return summary


class Pilot:
    def __init__(self,config,data,workspace,durable=None):
        import torch
        self.torch=torch;self.config=config;self.data=Path(data);self.workspace=Path(workspace)
        self.durable=Path(durable) if durable else self.workspace/'delivery'
        self.durable.mkdir(parents=True,exist_ok=True)
        self.budget=Budget(workspace,config['budget'],self.durable/'budget.json')
        self.log=self.durable/'predictions.jsonl';self.report_path=self.durable/'run.json'
        self.pilot=read_pilot(self.data)
        self.reps={(r['pmid'],r['method']):r for r in records(self.data/'representations.jsonl')}
        self.targets={t['pmid']:reference_text(t) for t in records(self.data/'pilot_targets.jsonl')}
        if set(self.targets)!={r['pmid'] for r in self.pilot}:raise ValueError('Reference IDs differ from independent pilot')
        self.done={r['task_id']:r for r in records(self.log)} if self.log.exists() else {}
        self.report=load_json(self.report_path) if self.report_path.exists() else {'stage':'S3','status':'not_run','models':{},'tasks':{},'limitations':[]}
        config_hash=config_sha(config)
        prep_hash=digest(self.data/'preparation.json')
        old=self.report.get('config_sha256',config_hash)
        if old!=config_hash:
            # Completed rows stay valid only under an approved, hash-verified amendment chain.
            approved={h:e for h,e in previous_configs(config)}
            if old not in approved:raise ValueError('Resume config/data mismatch; retain old run and use a new durable directory')
            self.report.setdefault('config_history',[]).append({'from_sha256':old,'to_sha256':config_hash,
                'decision':approved[old].get('decision'),'changed':sorted(list(approved[old]['previous_values'])+list(approved[old].get('added_keys',[]))),
                'rows_before_amendment':len(self.done),'recorded_utc':utc()})
        if self.report.get('preparation_sha256',prep_hash)!=prep_hash:
            raise ValueError('Resume config/data mismatch; retain old run and use a new durable directory')
        self.report.update(config_sha256=config_hash,preparation_sha256=prep_hash)
        for name,h in load_json(self.data/'preparation.json')['artifact_hashes'].items():
            if digest(self.data/name)!=h:raise ValueError('Prepared artifact hash mismatch')
        # Prepared artifacts are verified by their own hashes above. Source serialization/selection
        # code and the dependency lock must equal the preparation; runner/resource fixes after
        # preparation are allowed but both hashes are recorded for provenance.
        prepared=load_json(self.data/'preparation.json')['implementation_sha256'];runtime={}
        for name,h in prepared.items():
            runtime[name]=digest(ROOT/name)
            if name in STRICT_IMPLEMENTATION and runtime[name]!=h:raise ValueError('Prepared implementation differs from checkout: '+name)
        self.report['implementation_sha256']={'prepared':prepared,'runtime':runtime}

    def save(self):
        self.report['budget']=self.budget.state;write_json(self.report_path,self.report)

    def guard(self):
        self.budget.check();self.budget.beat()
        if self.budget.elapsed_gpu()>=self.config['budget']['gpu_seconds']:raise BudgetStop('GPU time ceiling')

    def load(self,key):
        from transformers import AutoTokenizer,AutoModelForSeq2SeqLM,AutoModelForCausalLM,BitsAndBytesConfig
        self.guard();start=time.perf_counter();model_config=self.config['models'][key]
        fetched=self.budget.state['asset_bytes']+self.budget.state.get('repeat_asset_bytes',0)
        path=acquire_model(model_config,self.budget,weights=True)
        acquire_seconds=time.perf_counter()-start
        fetched=self.budget.state['asset_bytes']+self.budget.state.get('repeat_asset_bytes',0)-fetched
        tok=AutoTokenizer.from_pretrained(path,local_files_only=True,trust_remote_code=False)
        if key=='qwen':
            quant=BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type='nf4',bnb_4bit_compute_dtype=self.torch.float16,bnb_4bit_use_double_quant=True)
            model=AutoModelForCausalLM.from_pretrained(path,local_files_only=True,trust_remote_code=False,quantization_config=quant,device_map={'':0},dtype=self.torch.float16)
        else:
            model=AutoModelForSeq2SeqLM.from_pretrained(path,local_files_only=True,trust_remote_code=False).to('cuda')
        self.torch.cuda.synchronize();model.eval()
        self.current_model=key
        self.report['models'][key]={'repo':model_config['repo'],'revision':model_config['revision'],'license':model_config['license'],
          'load_seconds':time.perf_counter()-start,'logical_parameters':model.num_parameters(),
          'stored_tensor_elements':sum(p.numel() for p in model.parameters()),
          'dtype':str(next(model.parameters()).dtype),'quantization':'NF4' if key=='qwen' else None,
          'allocated_gpu_bytes':self.torch.cuda.memory_allocated(),
          # Checkpoint defaults (e.g. Qwen repetition_penalty) stay active under the explicit
          # beam/do_sample/length settings; record them rather than silently overriding.
          'checkpoint_generation_defaults':model.generation_config.to_diff_dict(),
          'explicit_decoding':{'num_beams':self.config['generation']['num_beams'],'do_sample':False}}
        # Every load is kept: first (downloading) vs cached loads, download vs load time apart.
        self.report.setdefault('model_loads',[]).append({'model':key,'session':self.report.get('session_number'),
          'total_seconds':self.report['models'][key]['load_seconds'],'acquire_and_verify_seconds':acquire_seconds,
          'load_to_gpu_seconds':self.report['models'][key]['load_seconds']-acquire_seconds,
          'fetched_bytes_reserved':fetched,'timestamp_utc':utc()})
        self.save();return model,tok

    def tokenizer(self,key):
        from transformers import AutoTokenizer
        path=acquire_model(self.config['models'][key],self.budget,weights=False)
        return AutoTokenizer.from_pretrained(path,local_files_only=True,trust_remote_code=False)

    def generate(self,task,priority,pmid,model,tok,text,input_ids=None,limit=512,output_cap=None,intermediate=False,passage_ids=None,warmup=False):
        if task in self.done:
            row=self.done[task]
            if row.get('model')!=self.current_model or row.get('revision')!=self.config['models'][self.current_model]['revision']:
                raise ValueError('Cannot mix checkpoint families on resume')
            if row['status']=='generated':return row
        self.guard()
        if output_cap is None:
            output_cap=self.config['generation']['seq2seq_max_length' if model.config.is_encoder_decoder else 'causal_max_new_tokens']
        ids=input_ids if input_ids is not None else tok.encode(text,add_special_tokens=True)
        if len(ids)>limit:raise ValueError('Input overflow: refusing silent truncation')
        self.budget.generation();self.torch.cuda.synchronize();self.torch.cuda.reset_peak_memory_stats()
        start=time.perf_counter();budget_remaining=self.config['budget']['gpu_seconds']-self.budget.elapsed_gpu()
        model.eval();batch=self.torch.tensor([ids],device='cuda')
        kwargs={'num_beams':self.config['generation']['num_beams'],'do_sample':False,'max_time':max(.01,budget_remaining)}
        if model.config.is_encoder_decoder:kwargs['max_length']=output_cap
        else:kwargs['max_new_tokens']=output_cap
        if model.config.model_type=='led':kwargs['global_attention_mask']=self.torch.tensor([[1]+[0]*(len(ids)-1)],device='cuda')
        with self.torch.inference_mode():
            output=model.generate(input_ids=batch,attention_mask=self.torch.ones_like(batch),**kwargs)[0]
        if not model.config.is_encoder_decoder:output=output[len(ids):]
        self.torch.cuda.synchronize();elapsed=time.perf_counter()-start
        decoded=tok.decode(output,skip_special_tokens=True)
        eos=model.generation_config.eos_token_id
        if model.config.is_encoder_decoder:
            ended,capped,partial=generation_stop(output.tolist()[1:],output_cap-1,eos)
        else:ended,capped,partial=generation_stop(output.tolist(),output_cap,eos)
        row={'task_id':task,'priority':priority,'pmid':pmid,'status':'partial_stop' if partial else 'generated','intermediate':intermediate,'text':decoded,
             'model':self.current_model,'revision':self.config['models'][self.current_model]['revision'],
             'source_passage_ids':passage_ids or [],'warmup':warmup,'measurement':'warmup' if warmup else 'measured_after_warmup',
             'input_tokens':len(ids),'input_sha256':hashlib.sha256(json.dumps(ids).encode()).hexdigest(),
             'output_tokens':len(output),'output_cap':output_cap,'ended_with_eos':ended,
             'generated_tokens_excluding_decoder_start':len(output)-(1 if model.config.is_encoder_decoder else 0),
             'empty_output':not bool(decoded.strip()),'cap_reached':capped,'possible_truncation':capped and not ended,
             'seconds':elapsed,'peak_allocated_bytes':self.torch.cuda.max_memory_allocated(),
             'peak_reserved_bytes':self.torch.cuda.max_memory_reserved(),'timestamp_utc':utc()}
        if not intermediate and not warmup and pmid in self.targets:
            from rouge_score.rouge_scorer import RougeScorer
            row['rouge_reference_F1']={k:v.fmeasure for k,v in RougeScorer(['rouge1','rouge2','rougeL'],use_stemmer=True).score(self.targets[pmid],decoded).items()}
        with self.log.open('a',encoding='utf8') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n');f.flush()
        self.done[task]=row;self.report['tasks'][task]={k:row[k] for k in ('priority','status','seconds','cap_reached')};self.save()
        print(priority,task,'seconds=',round(elapsed,2),'calls=',self.budget.state['generation_calls'],flush=True)
        if partial:raise BudgetStop('Generation stopped before EOS or output cap; retain partial result')
        return row

    def expanded(self,r,tok,limit,causal=False):
        from src.document_representation import passages
        # Build candidates with exactly the FLAN source strings used by R1, not an abstract query.
        flan_tok=self.flan_tok
        items=passages(r,flan_tok,self.config['max_passage_tokens']);rep=self.reps[(r['pmid'],'R1')]
        chosen=[i for i,p in enumerate(items) if p['id'] in rep['passage_ids']]
        def text(indices):
            body='\n'.join(items[i]['text'] for i in sorted(indices))
            if causal:
                return tok.apply_chat_template([{'role':'system','content':'Write a scientific abstract using only the supplied article passages. Preserve numerical results, uncertainty and study populations. Do not invent information.'},
                                                {'role':'user','content':body}],tokenize=False,add_generation_prompt=True)
            return 'Summarize the scientific article as an abstract: '+body
        short=text(chosen)
        if len(tok.encode(short))>limit:raise ValueError('Compact evidence exceeds context; do not change matched passages')
        for i in range(len(items)):
            if i not in chosen and len(tok.encode(text(chosen+[i])))<=limit:chosen.append(i)
        return short,text(chosen),[items[i]['id'] for i in sorted(chosen)]

    def train_step(self,model,tok,record,optimizer,limit):
        self.guard();text=' '.join(b['text'] for b in record['blocks'])
        ids=tok.encode('Summarize the scientific article as an abstract: '+text,add_special_tokens=True)
        if len(ids)>limit:ids=ids[:limit-1]+[tok.eos_token_id]
        labels=tok.encode(self.targets[record['pmid']],add_special_tokens=True)
        if len(labels)>1024:raise ValueError('Smoke target exceeds safe cap; no silent target truncation')
        batch={'input_ids':self.torch.tensor([ids],device='cuda'),'attention_mask':self.torch.ones((1,len(ids)),device='cuda',dtype=self.torch.long),
               'labels':self.torch.tensor([labels],device='cuda')}
        if model.config.model_type=='led':batch['global_attention_mask']=self.torch.tensor([[1]+[0]*(len(ids)-1)],device='cuda')
        model.train();optimizer.zero_grad(set_to_none=True);loss=model(**batch).loss
        if not self.torch.isfinite(loss):raise RuntimeError('Nonfinite training loss')
        loss.backward()
        if any(p.grad is not None and not self.torch.isfinite(p.grad).all() for p in model.parameters()):raise RuntimeError('Nonfinite gradients')
        optimizer.step();self.torch.cuda.synchronize()
        self.last_training={'input_tokens':len(ids),'target_tokens':len(labels),'explicit_source_truncation':len(tok.encode(text))>limit}
        return float(loss.detach())

    def smoke(self,key,method,limit=512,steps=10):
        import numpy as np
        task=key+':'+method+':smoke'
        if self.report.get(task,{}).get('status')=='passed':return
        random.seed(self.config['seed']);np.random.seed(self.config['seed']);self.torch.manual_seed(self.config['seed']);self.torch.cuda.manual_seed_all(self.config['seed'])
        model,tok=self.load(key)
        if method=='lora':
            from peft import LoraConfig,get_peft_model
            model=get_peft_model(model,LoraConfig(task_type='SEQ_2_SEQ_LM',r=8,lora_alpha=16,target_modules=['q','v']))
            if any(p.requires_grad and 'lora_' not in n for n,p in model.named_parameters()):raise RuntimeError('Unexpected unfrozen LoRA base')
        model.gradient_checkpointing_enable();model.config.use_cache=False
        if method=='lora':model.enable_input_require_grads()
        trainable=[p for p in model.parameters() if p.requires_grad]
        optimizer=self.torch.optim.AdamW(trainable,lr=self.config['smoke']['learning_rate'])
        scheduler=self.torch.optim.lr_scheduler.LambdaLR(optimizer,lambda _:1.)
        # Independent pilot-only groups: two training records and one distinct debug record.
        train=[];groups=set();debug=None
        for r in self.pilot:
            group=r['family'].get('group_id',r['pmid'])
            if group in groups:continue
            groups.add(group)
            if len(train)<2:train.append(r)
            else:debug=r;break
        if len(train)!=2 or debug is None:raise ValueError('Insufficient independent pilot smoke groups')
        self.torch.cuda.reset_peak_memory_stats();start=time.perf_counter();losses=[]
        probe=trainable[0];before=probe.detach().clone()
        for step in range(max(0,steps-1)):
            losses.append(self.train_step(model,tok,train[step%2],optimizer,limit));scheduler.step()
        checkpoint=self.workspace/(key+'-'+method+'-smoke.pt');tmp=checkpoint.with_suffix('.tmp')
        state={'model':model.state_dict(),'optimizer':optimizer.state_dict(),'scheduler':scheduler.state_dict(),
               'torch_rng':self.torch.get_rng_state(),'cuda_rng':self.torch.cuda.get_rng_state_all(),'python_rng':random.getstate(),
               'numpy_rng':np.random.get_state(),'step':len(losses),'config_sha256':self.report['config_sha256']}
        self.guard();self.budget.require_disk(sum(p.numel()*p.element_size() for p in model.parameters())*4+16*1024**2)
        save_start=time.perf_counter();self.torch.save(state,tmp);tmp.replace(checkpoint);save_seconds=time.perf_counter()-save_start
        saved_probe=probe.detach().clone()
        with self.torch.no_grad():probe.add_(1)
        # Only load our own checkpoint, never untrusted user/publisher pickle.
        loaded=self.torch.load(checkpoint,map_location='cuda',weights_only=False)
        if loaded['step']!=steps-1 or loaded['config_sha256']!=self.report['config_sha256']:raise ValueError('Checkpoint step/config mismatch')
        model.load_state_dict(loaded['model']);optimizer.load_state_dict(loaded['optimizer']);scheduler.load_state_dict(loaded['scheduler'])
        if not self.torch.equal(saved_probe,probe.detach()):raise RuntimeError('Checkpoint did not restore probe parameter')
        self.torch.set_rng_state(loaded['torch_rng'].cpu());self.torch.cuda.set_rng_state_all([v.cpu() for v in loaded['cuda_rng']]);random.setstate(loaded['python_rng']);np.random.set_state(loaded['numpy_rng'])
        losses.append(self.train_step(model,tok,train[-1],optimizer,limit));scheduler.step()
        changed=not self.torch.equal(before,probe.detach())
        if not changed:raise RuntimeError('No optimizer parameter update')
        adapter_hash=None
        if method=='lora':
            from peft import get_peft_model_state_dict,set_peft_model_state_dict
            from safetensors.torch import save_file,load_file
            adapter=self.workspace/'flan-smoke-adapter.safetensors'
            save_file({k:v.detach().cpu().contiguous() for k,v in get_peft_model_state_dict(model).items()},adapter)
            saved_adapter_probe=probe.detach().clone()
            with self.torch.no_grad():probe.add_(1)
            set_peft_model_state_dict(model,load_file(adapter))
            if not self.torch.equal(saved_adapter_probe,probe.detach()):raise RuntimeError('Adapter reload failed')
            adapter_hash=digest(adapter)
        training_peak=self.torch.cuda.max_memory_allocated();training_peak_reserved=self.torch.cuda.max_memory_reserved()
        model.eval();rep=self.reps[(debug['pmid'],'R1')]
        self.generate(task+':debug','P1',debug['pmid'],model,tok,rep['input_text'],rep['input_ids'])
        self.report[task]={'status':'passed','steps':len(losses),'losses':losses,'train_pmids':[r['pmid'] for r in train],'debug_pmid':debug['pmid'],
                          'pilot_groups_disjoint':True,'trainable_parameters':sum(p.numel() for p in trainable),'parameter_changed':changed,
                          'save_load_resume':True,'checkpoint_sha256':digest(checkpoint),'checkpoint_bytes':checkpoint.stat().st_size,
                          'save_seconds':save_seconds,'seconds':time.perf_counter()-start,'training_peak_bytes':training_peak,
                          'training_peak_reserved_bytes':training_peak_reserved,
                          'training_lengths':self.last_training,'adapter_sha256':adapter_hash,'base_revision':self.config['models'][key]['revision'],
                          'scope':'engineering_only_not_task_learning_or_validation_HPO'}
        self.save();del model,optimizer,scheduler,state,loaded,trainable,probe,before,saved_probe;gc.collect();self.torch.cuda.empty_cache()

    def hierarchy(self,r,model,tok):
        conf=self.config['hierarchy'];items=passages(r,tok,self.config['max_passage_tokens']);chunks=[];chunk_ids=[];current=[];current_ids=[]
        for p in items:
            candidate='Summarize this scientific source chunk: '+'\n'.join(current+[p['text']])
            if len(tok.encode(candidate))>512 and current:
                chunks.append(current);chunk_ids.append(current_ids);current=[];current_ids=[]
            current.append(p['text']);current_ids.append(p['id'])
        if current:chunks.append(current);chunk_ids.append(current_ids)
        bound=hierarchy_call_bound(len(chunks),conf['max_levels'])
        if len(chunks)>conf['max_leaf_chunks'] or bound is None or bound>conf['max_calls_per_article']:
            self.report['tasks'][r['pmid']+':H']={'status':'not_feasible','reason':'leaf_chunk_or_call_cap','leaves':len(chunks),'call_bound':bound};self.save();return
        # Reserve this article's worst-case remaining calls (actual leaves) before starting it.
        done_here=sum(1 for t in self.done if t.startswith(r['pmid']+':H:'));done_all=sum(1 for t in self.done if ':H:' in t)
        remaining=max(0,bound-done_here)
        if done_all+remaining>conf['max_total_calls'] or self.budget.state['generation_calls']+remaining>self.config['budget']['generation_calls']:
            self.report['tasks'][r['pmid']+':H']={'status':'deferred_budget','call_bound':bound,'remaining_reserved':remaining};self.save();return
        calls=0;summaries=[]
        self.report.setdefault('hierarchy',{})[r['pmid']]={'leaf_chunks':len(chunks),'source_passages':len(items),'all_source_assigned_to_leaves':True,
            'call_bound':bound,'min_fan_in_assumed':HIERARCHY_MIN_FAN_IN,'max_levels':conf['max_levels'],'final_complete':False}
        for i,c in enumerate(chunks):
            out=self.generate(f'{r["pmid"]}:H:leaf:{i}','P3',r['pmid'],model,tok,'Summarize this scientific source chunk: '+'\n'.join(c),output_cap=conf['intermediate_tokens'],intermediate=True,passage_ids=chunk_ids[i])
            summaries.append(out['text']);calls+=1
        for level in range(1,conf['max_levels']):
            text='Summarize the following source-derived summaries as a scientific abstract: '+'\n'.join(summaries)
            if len(tok.encode(text))<=512:
                self.generate(r['pmid']+':H:final','P3',r['pmid'],model,tok,text)
                self.report['hierarchy'][r['pmid']]['final_complete']=True
                self.report['tasks'][r['pmid']+':H']={'status':'complete_full_source','calls':calls+1,'call_bound':bound,'levels_used':level+1};self.save();return
            groups=[];cur=[]
            for s in summaries:
                if len(tok.encode('Summarize: '+'\n'.join(cur+[s])))>512 and cur:groups.append(cur);cur=[]
                cur.append(s)
            if cur:groups.append(cur)
            next_summaries=[]
            if calls+len(groups)+1>conf['max_calls_per_article']:
                # Never drop chunks silently: the article is recorded as incomplete, not full coverage.
                self.report['tasks'][r['pmid']+':H']={'status':'bounded_incomplete','reason':'per_article_call_cap','calls':calls};self.save();return
            for i,g in enumerate(groups):
                out=self.generate(f'{r["pmid"]}:H:reduce:{level}:{i}','P3',r['pmid'],model,tok,'Summarize: '+'\n'.join(g),output_cap=conf['intermediate_tokens'],intermediate=True)
                next_summaries.append(out['text']);calls+=1
            summaries=next_summaries
        self.report['tasks'][r['pmid']+':H']={'status':'bounded_incomplete','reason':'reduce_depth_cap'};self.save()

    def generated(self,task):
        return self.done.get(task,{}).get('status')=='generated'

    def group_done(self,group):
        three=select_three(self.pilot)
        if group=='flan':return all(self.generated(r['pmid']+':'+m) for r in self.pilot for m in ('R0','R1','R2','R3','R4'))
        if group=='smoke':return all(self.report.get('flan:'+m+':smoke',{}).get('status')=='passed' for m in ('full','lora'))
        # Nothing runnable left: all rows, or all L0 with L1 already OOM-blocked on this GPU size.
        if group=='qwen':return self.qwen_rows_done() or (self.qwen_rows_done(('L0',)) and self.qwen_l1_blocked_here())
        if group=='native':return self.report.get('P2_status')=='complete'
        if group=='p3':return self.report.get('P3_status')=='complete'
        if group=='biobart':return self.report.get('P4_status')=='complete' or all(self.generated(r['pmid']+':BioBART') for r in three)
        raise ValueError('Unknown group '+group)

    def qwen_rows_done(self,stages=('L0','L1')):
        return all(self.generated(r['pmid']+':'+n) for r in self.pilot for n in stages)

    def update_p1(self):
        if self.group_done('flan') and self.group_done('smoke'):
            if self.qwen_rows_done():self.report['P1_status']='complete';self.report.pop('qwen_blocker',None)
            elif self.report.get('qwen_blocker'):self.report['P1_status']='complete_with_recorded_large_model_blocker'
        self.save()

    def require_core(self,group):
        # Expensive/optional arms never run ahead of the P1/P2 core (D-018).
        if self.report.get('P1_status') not in ('complete','complete_with_recorded_large_model_blocker') or self.report.get('P2_status')!='complete':
            raise BudgetStop(f'{group} requires completed P1 and P2; run groups flan,smoke,qwen,native first')

    def release(self,*objects):
        del objects;gc.collect();self.torch.cuda.empty_cache()

    def run_flan(self,session):
        model,self.flan_tok=self.load('flan')
        warm=self.reps[(self.pilot[0]['pmid'],'R1')]
        self.generate(f'warmup:flan:{session}','P1',self.pilot[0]['pmid'],model,self.flan_tok,warm['input_text'],warm['input_ids'],warmup=True)
        for r in self.pilot:
            for method in ('R0','R1','R2','R3','R4'):
                rep=self.reps[(r['pmid'],method)]
                out=self.generate(r['pmid']+':'+method,'P1',r['pmid'],model,self.flan_tok,rep['input_text'],rep['input_ids'],passage_ids=rep['passage_ids'])
                if out['status']!='generated':raise RuntimeError('Core generation failed')
        del model;self.release()

    def qwen_l1_blocked_here(self):
        """True if L1 already hit CUDA OOM on a GPU no larger than this one (do not re-OOM)."""
        b=self.report.get('qwen_blocker') or {}
        stage=b.get('stage')
        if stage is None and b:
            # Legacy record (interleaved order): first pilot's L0 done and its L1 missing => L1 failed.
            p=self.pilot[0]['pmid'];stage='L1' if self.generated(p+':L0') and not self.generated(p+':L1') else None
        if stage!='L1':return False
        if b.get('gpu_total_bytes'):return self.report.get('gpu_total_bytes',0)<=b['gpu_total_bytes']
        return self.report.get('gpu')==b.get('gpu')

    def run_qwen(self,session):
        model=None;stage='load';skip_l1=self.qwen_l1_blocked_here()
        try:
            model,tok=self.load('qwen')
            warm_text,_,_=self.expanded(self.pilot[0],tok,self.config['large_budget'],causal=True)
            self.generate(f'warmup:qwen:{session}','P1',self.pilot[0]['pmid'],model,tok,warm_text,limit=self.config['large_budget'],warmup=True)
            # All compact L0 conditions first: an L1 (long-context) OOM must not discard feasible L0 runs.
            for stage in ('L0','L1'):
                if stage=='L1' and skip_l1:
                    print('Skipping Qwen L1: already CUDA OOM on this GPU size; blocker kept.',flush=True);break
                for r in self.pilot:
                    short,long,ids=self.expanded(r,tok,self.config['large_budget'],causal=True)
                    text,evidence=(short,self.reps[(r['pmid'],'R1')]['passage_ids']) if stage=='L0' else (long,ids)
                    self.generate(r['pmid']+':'+stage,'P1',r['pmid'],model,tok,text,limit=self.config['large_budget'],passage_ids=evidence)
            if not skip_l1:self.report.pop('qwen_blocker',None)
        except self.torch.cuda.OutOfMemoryError as e:
            # A measured large-model blocker is an S3 outcome; completed rows are kept and the
            # group can be retried later on a larger GPU. No silent 1.5B/8k substitution.
            self.report['qwen_blocker']={'type':type(e).__name__,'stage':stage,'message':str(e)[:300],'gpu':self.report.get('gpu'),
                                         'gpu_total_bytes':self.report.get('gpu_total_bytes'),
                                         'completed_rows':sum(self.generated(r['pmid']+':'+n) for r in self.pilot for n in ('L0','L1')),'timestamp_utc':utc()}
            self.save();print(f'Qwen {stage} blocked by CUDA OOM; recorded as large-model blocker.',flush=True)
        finally:
            del model;self.release()

    def run_native(self,session):
        t=self.torch
        # P2: failure is explicit; LED fallback requires a recorded technical reason and is sticky on resume.
        native_key='led' if self.report.get('native_fallback') else 'longt5';model=None
        try:model,tok=self.load(native_key)
        except (ImportError,NotImplementedError,t.cuda.OutOfMemoryError) as e:
            if native_key!='longt5':raise
            self.report['longt5_failure_type']=type(e).__name__;self.report['native_fallback']='LED due to LongT5 load/compatibility failure';self.save()
            native_key='led';model=None
        if model is None:
            self.release();model,tok=self.load(native_key)
        three=select_three(self.pilot)
        warm_text,_,_=self.expanded(three[0],tok,self.config['native_budget'])
        self.generate(f'warmup:native:{session}','P2',three[0]['pmid'],model,tok,warm_text,limit=self.config['native_budget'],warmup=True)
        for r in three:
            short,long,ids=self.expanded(r,tok,self.config['native_budget'])
            self.generate(r['pmid']+':native-short','P2',r['pmid'],model,tok,short,limit=self.config['native_budget'],passage_ids=self.reps[(r['pmid'],'R1')]['passage_ids'])
            self.generate(r['pmid']+':native-long','P2',r['pmid'],model,tok,long,limit=self.config['native_budget'],passage_ids=ids)
        model.gradient_checkpointing_enable();model.config.use_cache=False
        optimizer=t.optim.AdamW(model.parameters(),lr=self.config['smoke']['learning_rate'])
        t.cuda.reset_peak_memory_stats();start=time.perf_counter();loss=self.train_step(model,tok,three[0],optimizer,self.config['native_budget'])
        self.report['P2_status']='complete';self.report['native_optimizer_step']={'model':native_key,'loss':loss,'seconds':time.perf_counter()-start,
         'training_peak_bytes':t.cuda.max_memory_allocated(),'training_peak_reserved_bytes':t.cuda.max_memory_reserved(),
         'lengths':self.last_training,'scope':'engineering_only'}
        self.save();del model,optimizer;self.release()

    def run_p3(self,session):
        self.require_core('p3')
        three=select_three(self.pilot)
        model,tok=self.load('flan');warm=self.reps[(self.pilot[0]['pmid'],'R1')]
        self.generate(f'warmup:flan-P3:{session}','P3',self.pilot[0]['pmid'],model,tok,warm['input_text'],warm['input_ids'],warmup=True)
        for r in three:
            candidates=passages(r,tok,self.config['max_passage_tokens'])
            for method in ('R0','R1'):
                rep=select(candidates,tok,method,1024,section_weights=self.config['selection']['section_quotas'])
                self.generate(r['pmid']+':'+method+':1024','P3',r['pmid'],model,tok,rep['input_text'],rep['input_ids'],limit=1024,passage_ids=rep['passage_ids'])
        capped=[r for r in self.pilot if self.done[r['pmid']+':R1']['cap_reached']]
        wide=list({r['pmid']:r for r in capped+three}.values())[:2]
        for r in wide:
            rep=self.reps[(r['pmid'],'R1')]
            self.generate(r['pmid']+':R1:300','P3',r['pmid'],model,tok,rep['input_text'],rep['input_ids'],output_cap=300)
        for r in three:self.hierarchy(r,model,tok)
        self.report['P3_status']='complete';self.save()
        del model;self.release()

    def run_biobart(self,session):
        self.require_core('biobart')
        # P4 never displaces P1/P2. Four calls would include a warm-up; here three are needed.
        if self.config['budget']['generation_calls']-self.budget.state['generation_calls']<4:
            self.report['P4_status']='deferred_budget';self.save();return
        three=select_three(self.pilot)
        model,tok=self.load('biobart')
        warm_text='Summarize the scientific article as an abstract: '+'\n'.join(self.reps[(three[0]['pmid'],'R1')]['source_passage_texts'])
        self.generate(f'warmup:biobart:{session}','P4',three[0]['pmid'],model,tok,warm_text,limit=1024,warmup=True)
        for r in three:
            rep=self.reps[(r['pmid'],'R1')];text='Summarize the scientific article as an abstract: '+'\n'.join(rep['source_passage_texts'])
            self.generate(r['pmid']+':BioBART','P4',r['pmid'],model,tok,text,limit=1024)
        self.report['P4_status']='complete';self.save()
        del model;self.release()

    def run(self,groups=GROUPS):
        t=self.torch
        groups=[g for g in GROUPS if g in set(groups)]
        if not t.cuda.is_available():raise RuntimeError('S3 requires a real Colab CUDA GPU; no CPU substitute')
        self.budget.start_gpu()
        self.report.update(status='running',started_utc=utc(),gpu=t.cuda.get_device_name(0),gpu_total_bytes=t.cuda.get_device_properties(0).total_memory,
                           torch=str(t.__version__),cuda=t.version.cuda,python=platform.python_version(),training_seed=self.config['seed'],
                           code_commit=os.environ.get('PLAN004_CODE_COMMIT','not_supplied'),requested_groups=groups)
        session=int(self.report.get('session_number',0))+1;self.report['session_number']=session
        # A stop belongs to the session that raised it; never let it describe a later session.
        stale={k:self.report.pop(k) for k in ('failure_type','stop_reason') if k in self.report}
        if stale and 'status' not in (self.report.get('sessions') or [{}])[-1]:
            self.report.setdefault('earlier_unattributed_stops',[]).append(dict(stale,cleared_at_session=session))
        self.report.setdefault('sessions',[]).append({'session':session,'started_utc':utc(),'groups':groups,'gpu':self.report['gpu'],
                                                      'code_commit':self.report['code_commit']})
        try:
            self.update_p1()
            for group in groups:
                if self.group_done(group):
                    print('Skipping completed group:',group,flush=True);continue
                print('Running group:',group,flush=True)
                if group in ('qwen','native') and not hasattr(self,'flan_tok'):self.flan_tok=self.tokenizer('flan')
                if group=='flan':self.run_flan(session)
                elif group=='smoke':
                    self.smoke('flan','full',steps=self.config['smoke']['optimizer_steps']);self.smoke('flan','lora',steps=self.config['smoke']['optimizer_steps'])
                elif group=='qwen':self.run_qwen(session)
                elif group=='native':self.run_native(session)
                elif group=='p3':self.run_p3(session)
                elif group=='biobart':self.run_biobart(session)
                self.update_p1()
            core=self.report.get('P1_status') in ('complete','complete_with_recorded_large_model_blocker') and self.report.get('P2_status')=='complete'
            finished=core and self.report.get('P3_status')=='complete' and self.report.get('P4_status') in ('complete','deferred_budget')
            self.report['status']='pilot_executed_pending_researcher_review' if finished else 'requested_groups_executed_pilot_incomplete'
        except (BudgetStop,RuntimeError,ValueError,OSError) as e:
            self.report.update(status='partial_or_blocked',failure_type=type(e).__name__,stop_reason=str(e)[:300] if isinstance(e,(BudgetStop,ValueError)) else 'Runtime/access failure; see logs/ session log traceback')
            self.save();raise
        except KeyboardInterrupt:
            self.report.update(status='interrupted_resumable',failure_type='KeyboardInterrupt',stop_reason='Stopped by user or GPU-time deadline; completed rows kept');self.save();raise
        except Exception as e:
            self.report.update(status='failed_unexpected',failure_type=type(e).__name__);self.save();raise
        finally:
            self.budget.end_gpu()
            self.report['sessions'][-1].update(ended_utc=utc(),status=self.report['status'],
                **{k:self.report[k] for k in ('failure_type','stop_reason') if k in self.report})
            self.save();self.export()

    def export(self):
        rows=list(self.done.values());summary={'status':self.report['status'],'P1_status':self.report.get('P1_status','incomplete'),
          'P2_status':self.report.get('P2_status','incomplete'),'P3_status':self.report.get('P3_status','incomplete'),
          'P4_status':self.report.get('P4_status','incomplete'),'qwen_blocker':self.report.get('qwen_blocker'),
          'qwen_rows':{n:sum(self.generated(r['pmid']+':'+n) for r in self.pilot) for n in ('L0','L1')},
          'groups_done':{g:self.group_done(g) for g in GROUPS},'outputs':len(rows),'cap_reached':dict(Counter(r['priority'] for r in rows if r['cap_reached'])),
          'calls_charged':self.budget.state['generation_calls'],'gpu_seconds_charged':self.budget.state['gpu_seconds'],
          'gpu_seconds_observed':self.budget.state['gpu_seconds']-self.budget.state.get('unobserved_resume_charge_seconds',0),
          'gpu_seconds_unobserved_conservative_reservation':self.budget.state.get('unobserved_resume_charge_seconds',0),
          'new_asset_bytes_reserved':self.budget.state['asset_bytes'],'scope':'pilot_only_not_model_superiority','report_sha256':digest(self.report_path)}
        write_json(self.durable/'summary.json',summary)
        with zipfile.ZipFile(self.durable/'plan004-delivery.zip','w',zipfile.ZIP_DEFLATED) as z:
            for name in ('summary.json','run.json','predictions.jsonl','budget.json','stale_locks.jsonl'):
                if (self.durable/name).exists():z.write(self.durable/name,name)
            for log in sorted((self.durable/'logs').glob('*.log')):z.write(log,'logs/'+log.name)
        return summary


def boot_id():
    try:return Path('/proc/sys/kernel/random/boot_id').read_text().strip()
    except OSError:return 'node:'+platform.node()


def pid_alive(pid):
    if os.name!='posix':return True # cannot probe safely; treat as alive (conservative)
    try:os.kill(int(pid),0)
    except ProcessLookupError:return False
    except (PermissionError,ValueError,TypeError):return True
    return True


def acquire_lock(lock):
    """Exclusive runner lock that survives on Drive. A lock left by a dead process or by a
    previous (disconnected) Colab VM is stale: it is archived and replaced, never ignored silently."""
    ident={'pid':os.getpid(),'boot_id':boot_id(),'created_utc':utc()}
    for _ in range(2):
        try:
            with lock.open('x',encoding='utf8') as f:f.write(json.dumps(ident))
            return ident
        except FileExistsError:
            raw=lock.read_text(encoding='utf8').strip()
            try:old=json.loads(raw)
            except ValueError:old={'pid':raw}
            if not isinstance(old,dict):old={'pid':raw}
            same_host=old.get('boot_id',ident['boot_id'])==ident['boot_id']
            if same_host and pid_alive(old.get('pid')):
                raise RuntimeError('Another runner holds the lock on this machine; wait for it or stop it first') from None
            with (lock.parent/'stale_locks.jsonl').open('a',encoding='utf8') as f:
                f.write(json.dumps({'stale_lock':old,'retired_by':ident,'reason':'previous VM' if not same_host else 'dead process'})+'\n')
            lock.unlink(missing_ok=True)
    raise RuntimeError('Could not acquire runner lock')


def main():
    p=argparse.ArgumentParser();p.add_argument('--config',default='configs/plan004_representation_pilot.json');p.add_argument('--data-dir',default='data/processed/plan004');p.add_argument('--workspace',default='runs/plan004/workspace');p.add_argument('--durable-dir');p.add_argument('--offline',action='store_true');p.add_argument('--stage',choices=['resolve','local','pilot'],required=True)
    p.add_argument('--groups',default='all',help='Comma list of '+','.join(GROUPS)+' or all; completed groups are skipped')
    a=p.parse_args();config=load_json(a.config);data=Path(a.data_dir);workspace=Path(a.workspace)
    groups=GROUPS if a.groups.strip()=='all' else tuple(g.strip() for g in a.groups.split(',') if g.strip())
    if not groups or set(groups)-set(GROUPS):p.error('--groups must be all or a comma list of '+','.join(GROUPS))
    if a.stage=='resolve':write_json(a.config,resolve_models(config))
    else:
        workspace.mkdir(parents=True,exist_ok=True)
        lock=(Path(a.durable_dir) if a.stage=='pilot' and a.durable_dir else workspace)/'runner.lock'
        lock.parent.mkdir(parents=True,exist_ok=True)
        acquire_lock(lock)
        try:
            if a.stage=='local':local_prepare(config,data,workspace,a.offline)
            else:Pilot(config,data,workspace,a.durable_dir).run(groups)
        finally:lock.unlink(missing_ok=True)


if __name__=='__main__':main()
