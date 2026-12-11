"""Bounded official model access and persistent pilot budget accounting.

No NCBI calls. No token values, signed URLs or request headers enter manifests.
"""
from __future__ import annotations
import hashlib
import http.client
import json
import os
from pathlib import Path
import shutil
import stat
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

from src.document_representation import digest, load_json, write_json


def utc(): return datetime.now(timezone.utc).isoformat()


# A dead session cannot report when it stopped. The time up to its last heartbeat is
# charged as observed; the unknown remainder is charged up to this cap (longer than any
# single heartbeat-free operation: one model load or one generation call).
UNOBSERVED_GAP_CAP_SECONDS=900


class BudgetStop(RuntimeError): pass
class AccessStop(RuntimeError): pass
class TransientDownload(RuntimeError): pass


class Budget:
    """Single runner per shared workspace; interrupted reservations are not refunded."""
    def __init__(self, root, limits, ledger=None):
        self.root=Path(root); self.root.mkdir(parents=True, exist_ok=True)
        self.path=Path(ledger) if ledger else self.root/'budget.json';self.limits=limits
        self.state=load_json(self.path) if self.path.exists() else {'asset_bytes':0,'generation_calls':0,'gpu_seconds':0,'events':[]}
        self.check();self.save()

    def save(self): write_json(self.path,self.state)

    def beat(self):
        # Heartbeat bounds the unobserved part of an interrupted GPU interval.
        if self.state.get('active_gpu_started') is not None:
            self.state['active_gpu_last_seen']=time.time();self.save()

    def workspace_size(self):
        # Hard links (uv cache <-> venv) occupy disk once; count each inode once.
        seen=set();size=0
        for p in self.root.rglob('*'):
            try:info=p.stat()
            except (FileNotFoundError,NotADirectoryError):continue
            if stat.S_ISREG(info.st_mode) and (info.st_dev,info.st_ino) not in seen:
                seen.add((info.st_dev,info.st_ino));size+=info.st_size
        return size

    def check(self):
        for used,cap in [('asset_bytes','new_asset_bytes'),('generation_calls','generation_calls'),('gpu_seconds','gpu_seconds')]:
            if self.state[used]>self.limits[cap]: raise BudgetStop(f'Exceeded {cap}')
        size=self.workspace_size()
        if size>self.limits['workspace_bytes']: raise BudgetStop('Workspace disk ceiling')
        return size

    def require_disk(self,size):
        if self.check()+size>self.limits['workspace_bytes']:raise BudgetStop('Workspace disk ceiling')
        if shutil.disk_usage(self.root).free<size+256*1024**2:raise BudgetStop('Insufficient disk space')

    def reserve_asset(self,size):
        if size<0 or self.state['asset_bytes']+size>self.limits['new_asset_bytes']: raise BudgetStop('Asset ceiling')
        self.require_disk(size)
        self.state['asset_bytes']+=size;self.beat();self.save()

    def reserve_repeat_asset(self,size):
        # Re-fetching a file already verified in an earlier (lost) session is not a new
        # model file; it is tallied separately, bounded and still disk-checked.
        if size<0 or self.state.get('repeat_asset_bytes',0)+size>self.limits['new_asset_bytes']: raise BudgetStop('Repeat download ceiling')
        self.require_disk(size)
        self.state['repeat_asset_bytes']=self.state.get('repeat_asset_bytes',0)+size;self.beat();self.save()

    def record_asset(self,key,sha256,size):
        self.state.setdefault('asset_files',{})[key]={'sha256':sha256,'bytes':size};self.save()

    def generation(self):
        self.check()
        if self.state['generation_calls']>=self.limits['generation_calls']: raise BudgetStop('Generation ceiling')
        if self.elapsed_gpu()>=self.limits['gpu_seconds']: raise BudgetStop('GPU time ceiling')
        self.state['generation_calls']+=1;self.beat();self.save()

    def start_gpu(self):
        # An unclosed interval (crash, kill, disconnect) is charged on resume: observed time up
        # to the last heartbeat plus a capped unobserved remainder. Never silently reset.
        if self.state.get('active_gpu_started') is not None:
            now=time.time();started=self.state.pop('active_gpu_started')
            last=min(max(self.state.pop('active_gpu_last_seen',started),started),now)
            observed=last-started;unobserved=min(max(0,now-last),UNOBSERVED_GAP_CAP_SECONDS)
            self.state['gpu_seconds']+=observed+unobserved
            self.state['interrupted_observed_seconds']=self.state.get('interrupted_observed_seconds',0)+observed
            self.state['unobserved_resume_charge_seconds']=self.state.get('unobserved_resume_charge_seconds',0)+unobserved
            self.save()
        self.check()
        if self.state['gpu_seconds']>=self.limits['gpu_seconds']: raise BudgetStop('GPU time ceiling')
        self.state['active_gpu_started']=time.time();self.state['active_gpu_last_seen']=self.state['active_gpu_started'];self.save()

    def elapsed_gpu(self):
        return self.state['gpu_seconds']+max(0,time.time()-self.state.get('active_gpu_started',time.time()))

    def end_gpu(self):
        if 'active_gpu_started' in self.state:
            self.state['gpu_seconds']+=max(0,time.time()-self.state.pop('active_gpu_started'))
            self.state.pop('active_gpu_last_seen',None);self.save()


def request_json(url):
    # URLs are constructed only from fixed public model IDs; no account tokens required.
    for attempt in range(2):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'plan004-research-pilot'}), timeout=60) as r:
                b=r.read(4*1024*1024+1)
                if len(b)>4*1024*1024: raise RuntimeError('Oversized model metadata')
                return json.loads(b)
        except urllib.error.HTTPError as e:
            if e.code in (401,403,429): raise AccessStop(f'Model access stopped: HTTP {e.code}') from None
            if e.code<500 or attempt: raise RuntimeError(f'Model metadata HTTP {e.code}') from None
            time.sleep(2)
    raise RuntimeError('Metadata unavailable')


def resolve_models(config):
    """Pin official commit IDs and license evidence, without downloading weights."""
    for key,model in config['models'].items():
        info=request_json('https://huggingface.co/api/models/'+model['repo']+('/revision/'+model['revision'] if model.get('revision') else ''))
        license_=(info.get('cardData') or {}).get('license')
        if license_!=model['license'] and not model.get('license_url'):
            raise RuntimeError(f'{key}: license needs review')
        if license_!=model['license']:
            with urllib.request.urlopen(model['license_url'],timeout=60) as r:license_text=r.read(256*1024)
            if b'Apache License' not in license_text or b'Version 2.0' not in license_text:raise RuntimeError(f'{key}: external license mismatch')
            model['license_evidence_sha256']=hashlib.sha256(license_text).hexdigest()
        model.update(revision=info['sha'],access_checked_utc=utc(),license_evidence='model_card' if license_==model['license'] else model['license_url'])
    return config


def asset_files(repo,revision,weights):
    info=request_json(f'https://huggingface.co/api/models/{repo}/revision/{revision}?blobs=true')
    entries=info.get('siblings',[]);names={e['rfilename'] for e in entries}
    selected=[]
    has_safe='model.safetensors' in names or 'model.safetensors.index.json' in names
    for e in entries:
        name=e['rfilename']
        if '/' in name:continue
        metadata=name in {'config.json','generation_config.json','tokenizer_config.json','special_tokens_map.json','tokenizer.json','spiece.model','vocab.txt','vocab.json','merges.txt','added_tokens.json','README.md','LICENSE','LICENSE.txt'}
        weight=weights and (name.endswith('.safetensors') if has_safe else name=='pytorch_model.bin')
        index=weights and name=='model.safetensors.index.json'
        if metadata or weight or index:
            selected.append({'name':name,'bytes':e.get('size') or (e.get('lfs') or {}).get('size'),
                             'expected_sha256':(e.get('lfs') or {}).get('sha256')})
    if any(e['bytes'] is None for e in selected):raise RuntimeError('Unknown asset size')
    if weights and not any(e['name'].endswith(('.safetensors','.bin')) for e in selected):raise RuntimeError('No supported weights')
    return selected


def acquire_model(model, budget, weights=False, offline=False):
    revision=model.get('revision')
    if not revision or len(revision)!=40: raise ValueError('Unpinned model revision')
    base=budget.root/'assets'/model['repo'].replace('/','--')/revision;base.mkdir(parents=True,exist_ok=True)
    manifest_path=base/'archive.json';archive=load_json(manifest_path) if manifest_path.exists() else {'repo':model['repo'],'revision':revision,'license':model['license'],'files':{}}
    inventory=base/'inventory.json'
    if not inventory.exists():
        if offline: raise FileNotFoundError('Asset inventory not cached')
        write_json(inventory,asset_files(model['repo'],revision,True))
    for entry in load_json(inventory):
        name=entry['name'];dest=base/name;prior=archive['files'].get(name)
        if not weights and (name.endswith(('.safetensors','.bin','.index.json'))): continue
        if prior and dest.exists() and dest.stat().st_size==entry['bytes'] and digest(dest)==prior['sha256']:
            continue
        if offline: raise FileNotFoundError(f'Verified cache missing: {name}')
        key=f'{model["repo"]}@{revision}/{name}';known=budget.state.get('asset_files',{}).get(key)
        partial=dest.with_suffix(dest.suffix+'.partial')
        for attempt in range(2):
            # Retries and partial attempts consume conservative byte budget; a file verified in
            # an earlier session (ephemeral disk lost) is charged to the separate repeat tally.
            if known:budget.reserve_repeat_asset(entry['bytes'])
            else:budget.reserve_asset(entry['bytes'])
            url=f'https://huggingface.co/{model["repo"]}/resolve/{revision}/{name}'
            try:
                req=urllib.request.Request(url,headers={'User-Agent':'plan004-research-pilot','Accept-Encoding':'identity'})
                received=0
                with urllib.request.urlopen(req,timeout=120) as response, partial.open('wb') as out:
                    while True:
                        chunk=response.read(min(1024*1024,entry['bytes']-received+1))
                        if not chunk:break
                        received+=len(chunk)
                        if received>entry['bytes']:raise RuntimeError('Asset exceeds declared size')
                        out.write(chunk)
                if received!=entry['bytes']:raise TransientDownload('Incomplete asset')
                h=digest(partial)
                if entry['expected_sha256'] and h!=entry['expected_sha256']:raise RuntimeError('Model LFS hash mismatch')
                if known and h!=known['sha256']:raise RuntimeError('Re-downloaded asset differs from ledger record')
                partial.replace(dest)
                archive['files'][name]={'bytes':received,'sha256':h,'source_url':url,'accessed_utc':utc()}
                write_json(manifest_path,archive)
                if not known:budget.record_asset(key,h,received)
                break
            except urllib.error.HTTPError as e:
                write_json(base/'access_error.json',{'http_status':e.code,'file':name,'timestamp':utc()})
                if e.code in (401,403,429):raise AccessStop(f'Asset access stopped HTTP {e.code}') from None
                if e.code<500 or attempt:raise RuntimeError(f'Asset access stopped HTTP {e.code}') from None
                time.sleep(2)
            except (urllib.error.URLError,http.client.HTTPException,TransientDownload,OSError) as e:
                # Connection reset/timeout/short read on large shards: one bounded retry.
                partial.unlink(missing_ok=True)
                write_json(base/'access_error.json',{'error_type':type(e).__name__,'file':name,'attempt':attempt+1,'timestamp':utc()})
                if attempt:raise RuntimeError(f'Asset download failed after retry: {name} ({type(e).__name__})') from None
                time.sleep(5)
    return base
