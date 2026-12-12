"""Plan 005 Colab runner: FLAN full FT / LoRA training, fold-local HPO, decoding selection, OOF,
G0 and Qwen inference, and the S3 profiler. One writer per durable run directory.

Durable layout (Drive): <run>/budget.json, <run>/jobs/<job_id>/{state-NNNNNN,best-NNNNNN}/MANIFEST.json,
<run>/jobs/<job_id>/COMPLETE.json, <run>/folds/f<k>/{lr_selection,decoding,COMPLETE}.json,
<run>/predictions/<key>.jsonl (+ .COMPLETE.json), <run>/profile/profile.json.
A directory without a verified MANIFEST/COMPLETE marker is never treated as done.
Test references are never scored here; scoring of test predictions belongs to src.task_a_eval.
"""
from __future__ import annotations

import argparse
from collections import Counter
import errno
import gc
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import random
import shutil
import time

from src.document_representation import digest, load_json, write_json
from src.pilot_resources import utc

STOP_SESSION = 3  # exit code: graceful, resumable stop (time/CU guard)


class SessionStop(RuntimeError):
    """Graceful stop at a safe boundary; state is durable and the queue can resume."""


class QueueStop(RuntimeError):
    """Safety stop (OOM, NaN/Inf, hash mismatch, disk): requires inspection, no automatic change."""


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def same_code(path, h):
    """Source hash check independent of checkout line endings (Windows CRLF preparation vs Linux LF clone)."""
    lf = Path(path).read_bytes().replace(b'\r\n', b'\n')
    return h in (sha_bytes(lf), sha_bytes(lf.replace(b'\n', b'\r\n')))


def stable_int(*parts):
    return int(hashlib.sha256(':'.join(map(str, parts)).encode()).hexdigest()[:12], 16)


def records(path):
    """JSONL reader that ignores a truncated final line (interrupted append)."""
    out = []
    p = Path(path)
    if not p.exists(): return out
    for line in p.read_text(encoding='utf8').splitlines():
        if not line.strip(): continue
        try: out.append(json.loads(line))
        except ValueError: break
    return out


# ============================================================== durable storage
class Store:
    """Local scratch + durable copy. Snapshots are versioned directories; the MANIFEST is written
    last after read-back verification; older versions are removed only after the new one verifies."""

    def __init__(self, durable, local):
        self.durable = Path(durable); self.local = Path(local)
        self.durable.mkdir(parents=True, exist_ok=True); self.local.mkdir(parents=True, exist_ok=True)

    def job(self, job_id):
        return self.durable / 'jobs' / job_id

    def _versions(self, job_id, tag):
        d = self.job(job_id)
        return sorted((p for p in d.glob(tag + '-*') if p.is_dir()), key=lambda p: p.name, reverse=True) if d.exists() else []

    def save(self, job_id, tag, files, meta):
        """files: name -> writer(path). Returns (durable_dir, manifest, seconds, bytes)."""
        start = time.perf_counter()
        versions = self._versions(job_id, tag)
        seq = int(versions[0].name.rsplit('-', 1)[1]) + 1 if versions else 1
        name = f'{tag}-{seq:06d}'
        local = self.local / 'snap' / job_id / name; local.mkdir(parents=True, exist_ok=True)
        dest = self.job(job_id) / name
        manifest = {'files': {}, 'meta': meta, 'written_utc': utc()}
        try:
            for fname, writer in files.items():
                writer(local / fname)
                manifest['files'][fname] = {'sha256': digest(local / fname), 'bytes': (local / fname).stat().st_size}
            need = sum(f['bytes'] for f in manifest['files'].values())
            if shutil.disk_usage(self.durable).free < need + 64 * 1024 ** 2:
                raise QueueStop('Insufficient durable (Drive) space for snapshot')
            dest.mkdir(parents=True, exist_ok=True)
            for fname, info in manifest['files'].items():
                shutil.copyfile(local / fname, dest / fname)
                if (dest / fname).stat().st_size != info['bytes'] or digest(dest / fname) != info['sha256']:
                    raise QueueStop(f'Durable read-back mismatch: {job_id}/{name}/{fname}')
            write_json(dest / 'MANIFEST.json', manifest)
        except OSError as e:
            if e.errno == errno.ENOSPC: raise QueueStop('Disk full while writing snapshot') from None
            raise
        finally:
            shutil.rmtree(local, ignore_errors=True)
        for old in versions:  # only now that the new version verified
            shutil.rmtree(old, ignore_errors=True)
        return dest, manifest, time.perf_counter() - start, sum(f['bytes'] for f in manifest['files'].values())

    def latest(self, job_id, tag, verify_hash=True):
        """Newest version whose manifest and files verify; half-written versions are skipped."""
        for d in self._versions(job_id, tag):
            m = d / 'MANIFEST.json'
            if not m.exists(): continue
            try: manifest = load_json(m)
            except ValueError: continue
            ok = all((d / f).exists() and (d / f).stat().st_size == i['bytes'] and (not verify_hash or digest(d / f) == i['sha256'])
                     for f, i in manifest['files'].items())
            if ok: return d, manifest
        return None, None

    def complete(self, job_id):
        p = self.job(job_id) / 'COMPLETE.json'
        if not p.exists(): return None
        try: return load_json(p)
        except ValueError: return None

    def mark_complete(self, job_id, result):
        write_json(self.job(job_id) / 'COMPLETE.json', {**result, 'completed_utc': utc()})

    def drop(self, job_id, tag):
        for d in self._versions(job_id, tag): shutil.rmtree(d, ignore_errors=True)


# ============================================================== budget ledger
class Ledger:
    """Session wall time and compute units. Interrupted sessions are charged up to the last
    heartbeat plus a capped unobserved gap; counters are never reset."""
    GAP_CAP = 900

    def __init__(self, path, settings):
        self.path = Path(path); self.s = settings
        self.state = load_json(self.path) if self.path.exists() else {'sessions': [], 'cu_charged': 0.0, 'seconds_charged': 0.0}
        last = self.state['sessions'][-1] if self.state['sessions'] else None
        if last and 'ended_utc_epoch' not in last:
            observed = last['last_seen'] - last['started']; gap = min(self.GAP_CAP, max(0, time.time() - last['last_seen']))
            self._charge(last, observed + gap, unobserved=gap); last['ended_utc_epoch'] = last['last_seen'] + gap; last['status'] = 'interrupted'
        self.session = {'started': time.time(), 'last_seen': time.time(), 'gpu': settings.get('gpu'), 'cu_per_hour': settings['cu_per_hour'],
                        'mode': settings.get('mode'), 'setup_seconds': settings.get('setup_seconds', 0), 'charged': 0.0}
        self.state['sessions'].append(self.session)
        if settings.get('setup_seconds'): self._charge(self.session, settings['setup_seconds'])
        self.save()

    def _charge(self, sess, seconds, unobserved=0):
        sess['charged'] = sess.get('charged', 0) + seconds
        self.state['seconds_charged'] += seconds; self.state['cu_charged'] += seconds / 3600 * sess['cu_per_hour']
        if unobserved: self.state['unobserved_seconds'] = self.state.get('unobserved_seconds', 0) + unobserved

    def save(self):
        write_json(self.path, self.state)

    def beat(self, force=False):
        now = time.time(); delta = now - self.session['last_seen']
        self._charge(self.session, delta); self.session['last_seen'] = now
        if force or now - getattr(self, '_saved', 0) >= 30: self.save(); self._saved = now

    def session_hours(self):
        return (time.time() - self.session['started'] + self.session.get('setup_seconds', 0)) / 3600

    def project_cu(self):
        return self.s.get('cu_used_before', 0.0) + self.state['cu_charged']

    def check(self, reserve_seconds=0):
        """Raise SessionStop if continuing would cross the session-hour or CU limits."""
        self.beat()
        extra_h = reserve_seconds / 3600
        if self.session_hours() + extra_h > self.s['max_session_hours']:
            raise SessionStop('Session hour limit reached; state is durable, resume in a new session')
        if self.project_cu() + extra_h * self.session['cu_per_hour'] > self.s['cu_cap']:
            raise SessionStop('Project CU cap reached; no automatic extension')

    def close(self, status):
        self.beat(force=True); self.session['ended_utc_epoch'] = time.time(); self.session['status'] = status; self.save()


# ============================================================== data
def load_bundle(data_dir):
    data = Path(data_dir)
    prep = load_json(data / 'preparation.json')
    for name, h in prep['artifact_sha256'].items():
        if digest(data / name) != h: raise QueueStop(f'Prepared artifact hash mismatch: {name}')
    root = Path(__file__).resolve().parents[1]
    for name in ('src/task_a_data.py', 'src/document_representation.py'):  # bundle must match this commit's data code
        h = prep.get('implementation_sha256', {}).get(name)
        if h and not same_code(root / name, h): raise QueueStop(f'Input bundle was prepared with a different {name}')
    reps = {(r['pmid'], r['name']): r for r in records(data / 'representations.jsonl')}
    targets = {t['pmid']: t for t in records(data / 'targets.jsonl')}
    splits = load_json(data / 'splits.json') if (data / 'splits.json').exists() else None
    meta = load_json(data / 'meta.json')
    qwen = {q['pmid']: q for q in records(data / 'qwen_inputs.jsonl')}
    return {'prep': prep, 'reps': reps, 'targets': targets, 'splits': splits, 'meta': meta, 'qwen': qwen}


def examples(bundle, pmids, rep_name):
    return [{'pmid': p, 'input_ids': bundle['reps'][(p, rep_name)]['input_ids'], 'labels': bundle['targets'][p]['label_ids']} for p in pmids]


def collate(torch, batch, pad_id, device):
    n = max(len(b['input_ids']) for b in batch); m = max(len(b['labels']) for b in batch)
    ids = torch.full((len(batch), n), pad_id, dtype=torch.long); mask = torch.zeros((len(batch), n), dtype=torch.long)
    lab = torch.full((len(batch), m), -100, dtype=torch.long)
    for i, b in enumerate(batch):
        ids[i, :len(b['input_ids'])] = torch.tensor(b['input_ids']); mask[i, :len(b['input_ids'])] = 1
        lab[i, :len(b['labels'])] = torch.tensor(b['labels'])
    return {'input_ids': ids.to(device), 'attention_mask': mask.to(device), 'labels': lab.to(device)}


def windows(n, order_seed, effective, micro):
    """One epoch: deterministic permutation, effective-batch windows split into microbatches.
    The last incomplete window is kept (not dropped)."""
    order = list(range(n)); random.Random(order_seed).shuffle(order)
    out = []
    for s in range(0, n, effective):
        w = order[s:s + effective]
        out.append([w[i:i + micro] for i in range(0, len(w), micro)])
    return out


def token_nll_sum(torch, model, batch, autocast):
    with autocast():
        logits = model(input_ids=batch['input_ids'], attention_mask=batch['attention_mask'], labels=batch['labels']).logits
    return torch.nn.functional.cross_entropy(logits.float().reshape(-1, logits.size(-1)), batch['labels'].reshape(-1),
                                             ignore_index=-100, reduction='sum')


# ============================================================== model
class Env:
    """Torch/transformers context; device and precision are explicit, never changed automatically."""

    def __init__(self, precision='fp32', allow_cpu=False):
        import torch
        self.torch = torch
        if not torch.cuda.is_available() and not allow_cpu:
            raise RuntimeError('Plan 005 GPU stages require a real CUDA runtime; no CPU substitute')
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        if precision == 'bf16' and self.device == 'cuda' and not torch.cuda.is_bf16_supported():
            raise QueueStop('BF16 requested but not supported on this GPU; choose fp32 explicitly')
        self.precision = precision

    def autocast(self):
        import contextlib
        if self.precision == 'bf16': return self.torch.autocast(self.device, dtype=self.torch.bfloat16)
        return contextlib.nullcontext()

    def sync(self):
        if self.device == 'cuda': self.torch.cuda.synchronize()

    def peak(self):
        if self.device != 'cuda': return {}
        return {'peak_allocated_bytes': self.torch.cuda.max_memory_allocated(), 'peak_reserved_bytes': self.torch.cuda.max_memory_reserved()}

    def reset_peak(self):
        if self.device == 'cuda': self.torch.cuda.reset_peak_memory_stats()

    def free(self):
        gc.collect()
        if self.device == 'cuda': self.torch.cuda.empty_cache()

    def rng_state(self):
        import numpy as np
        st = {'python': random.getstate(), 'numpy': np.random.get_state(), 'torch': self.torch.get_rng_state()}
        if self.device == 'cuda': st['cuda'] = self.torch.cuda.get_rng_state_all()
        return st

    def set_rng_state(self, st):
        import numpy as np
        random.setstate(st['python']); np.random.set_state(st['numpy']); self.torch.set_rng_state(st['torch'].cpu())
        if self.device == 'cuda' and 'cuda' in st: self.torch.cuda.set_rng_state_all([s.cpu() for s in st['cuda']])

    def seed(self, seed):
        import numpy as np
        random.seed(seed); np.random.seed(seed % 2 ** 32); self.torch.manual_seed(seed)
        if self.device == 'cuda': self.torch.cuda.manual_seed_all(seed)


def build_model(env, model_path, method, seed, lora_cfg, expected=None, gradient_checkpointing=False, model_factory=None):
    """Fresh model from the original pretrained revision (never a previous trial)."""
    env.seed(seed)
    if model_factory: model = model_factory()
    else:
        from transformers import AutoModelForSeq2SeqLM
        model = AutoModelForSeq2SeqLM.from_pretrained(model_path, local_files_only=True, trust_remote_code=False)
    if method == 'lora':
        from peft import LoraConfig, get_peft_model
        model = get_peft_model(model, LoraConfig(task_type='SEQ_2_SEQ_LM', r=lora_cfg['r'], lora_alpha=lora_cfg['alpha'],
                                                 lora_dropout=lora_cfg['dropout'], bias=lora_cfg['bias'], target_modules=lora_cfg['target_modules']))
        if any(p.requires_grad and 'lora_' not in n for n, p in model.named_parameters()):
            raise QueueStop('LoRA base parameters are not frozen')
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    if expected is not None and trainable != expected:
        raise QueueStop(f'Unexpected trainable parameter count {trainable} != {expected}')
    if gradient_checkpointing:
        model.gradient_checkpointing_enable(); model.config.use_cache = False
        if method == 'lora': model.enable_input_require_grads()
    return model.to(env.device), trainable


def tied_aliases(model):
    """State-dict names that alias an earlier tensor (T5 shares input embeddings)."""
    seen, alias = {}, set()
    for k, v in model.state_dict().items():
        key = (v.data_ptr(), v.shape, v.dtype)
        if key in seen: alias.add(k)
        else: seen[key] = k
    return alias


def trainable_state(model, method):
    if method == 'lora':
        from peft import get_peft_model_state_dict
        return {k: v.detach().cpu().contiguous() for k, v in get_peft_model_state_dict(model).items()}
    alias = tied_aliases(model)
    return {k: v.detach().cpu().clone().contiguous() for k, v in model.state_dict().items() if k not in alias}


def load_trainable(model, method, state):
    if method == 'lora':
        from peft import set_peft_model_state_dict
        res = set_peft_model_state_dict(model, state)
        if getattr(res, 'unexpected_keys', None): raise QueueStop('Adapter state has unexpected keys')
    else:
        res = model.load_state_dict(state, strict=False)
        if res.unexpected_keys or set(res.missing_keys) - tied_aliases(model):
            raise QueueStop('Model state does not match the architecture')


def optimizer_for(torch, model, lr, wd, no_decay):
    decay, plain = [], []
    for n, p in model.named_parameters():
        if not p.requires_grad: continue
        (plain if p.ndim < 2 or any(k in n for k in no_decay) else decay).append(p)
    return torch.optim.AdamW([{'params': decay, 'weight_decay': wd}, {'params': plain, 'weight_decay': 0.0}], lr=lr)


def scheduler_for(torch, optimizer, planned_updates, warmup_fraction):
    warm = max(1, math.ceil(planned_updates * warmup_fraction))
    return torch.optim.lr_scheduler.LambdaLR(optimizer, lambda step: min(1.0, (step + 1) / warm)), warm


def evaluate_nll(env, model, exs, pad_id, micro):
    torch = env.torch; model.eval(); total = 0.0; tokens = 0
    with torch.no_grad():
        for s in range(0, len(exs), micro):
            b = collate(torch, exs[s:s + micro], pad_id, env.device)
            nll = token_nll_sum(torch, model, b, env.autocast)
            if not torch.isfinite(nll): raise QueueStop('Non-finite validation loss')
            total += float(nll); tokens += int((b['labels'] != -100).sum())
    return total / tokens, tokens


# ============================================================== training job
def train(env, store, spec, train_ex, val_ex, cfg, guard, model_path=None, model_factory=None, pad_id=0, log=print):
    """Resumable training with token-normalized accumulation, per-epoch validation NLL and
    patience early stopping. Returns the COMPLETE record. spec: job_id, fold, method, lr, seed."""
    torch = env.torch
    done = store.complete(spec['job_id'])
    if done: return done
    tc = cfg['training']; eff = tc['effective_batch']; micro = spec['micro_batch']
    updates_per_epoch = math.ceil(len(train_ex) / eff); planned = tc['max_epochs'] * updates_per_epoch
    model, trainable = build_model(env, model_path, spec['method'], spec['seed'], tc['lora'], spec.get('expected_trainable'),
                                   spec.get('gradient_checkpointing', False), model_factory)
    opt = optimizer_for(torch, model, spec['lr'], tc['weight_decay'], tc['no_decay'])
    sched, warm = scheduler_for(torch, opt, planned, tc['warmup_fraction'])
    st = {'epoch': 1, 'cursor': 0, 'update': 0, 'best_nll': None, 'best_epoch': None, 'bad': 0, 'history': [], 'resumes': 0}
    snap_dir, man = store.latest(spec['job_id'], 'state')
    if snap_dir is not None:
        if man['meta']['spec_sha256'] != spec['spec_sha256']: raise QueueStop('Snapshot belongs to a different spec; keep it and use a new run')
        load_trainable(model, spec['method'], torch.load(snap_dir / 'trainable.pt', map_location=env.device, weights_only=False))
        aux = torch.load(snap_dir / 'aux.pt', map_location='cpu', weights_only=False)
        opt.load_state_dict(aux['optimizer']); sched.load_state_dict(aux['scheduler']); env.set_rng_state(aux['rng'])
        st = aux['progress']; st['resumes'] = st.get('resumes', 0) + 1
        log(f"resume {spec['job_id']} epoch={st['epoch']} cursor={st['cursor']} update={st['update']}")
    best_local = store.local / 'best' / spec['job_id']; best_local.mkdir(parents=True, exist_ok=True)
    timing = Counter(); last_durable = time.time()

    def snapshot(reason):
        nonlocal last_durable
        if st.get('best_dirty'):  # best weights first, so a saved state never points to a missing best file
            src = best_local / 'best.safetensors'
            _, _, bsecs, _ = store.save(spec['job_id'], 'best', {'model.safetensors': lambda p: shutil.copyfile(src, p)},
                                        {'spec_sha256': spec['spec_sha256'], 'epoch': st['best_epoch'], 'val_nll': st['best_nll']})
            st['best_dirty'] = False; timing['best_save_seconds'] += bsecs
        if reason == 'final':
            last_durable = time.time(); return
        files = {'trainable.pt': lambda p: torch.save(trainable_state(model, spec['method']), p),
                 'aux.pt': lambda p: torch.save({'optimizer': opt.state_dict(), 'scheduler': sched.state_dict(), 'rng': env.rng_state(), 'progress': st}, p)}
        _, _, secs, size = store.save(spec['job_id'], 'state', files, {'spec_sha256': spec['spec_sha256'], 'reason': reason, 'progress': {k: st[k] for k in ('epoch', 'cursor', 'update')}})
        timing['snapshot_seconds'] += secs; timing['snapshots'] += 1; timing['snapshot_bytes'] = size; last_durable = time.time()

    reason = 'max_epochs'
    env.reset_peak(); t0 = time.perf_counter()
    try:
        while st['epoch'] <= tc['max_epochs']:
            plan = windows(len(train_ex), stable_int('order', spec['seed'], spec['fold'], st['epoch']), eff, micro)
            model.train()
            for wi in range(st['cursor'], len(plan)):
                guard(spec)  # may raise SessionStop before a new update starts
                n_tok = sum(len(train_ex[j]['labels']) for mb in plan[wi] for j in mb)
                env.sync(); u0 = time.perf_counter()
                for mb in plan[wi]:
                    b = collate(torch, [train_ex[j] for j in mb], pad_id, env.device)
                    loss = token_nll_sum(torch, model, b, env.autocast) / n_tok
                    if not torch.isfinite(loss): raise QueueStop('Non-finite training loss')
                    loss.backward()
                norm = torch.nn.utils.clip_grad_norm_([p for p in model.parameters() if p.requires_grad], tc['grad_clip_norm'])
                if not torch.isfinite(norm): raise QueueStop('Non-finite gradient norm')
                opt.step(); sched.step(); opt.zero_grad(set_to_none=True)
                env.sync(); timing['update_seconds'] += time.perf_counter() - u0; timing['updates'] += 1
                st['update'] += 1; st['cursor'] = wi + 1
            env.sync(); v0 = time.perf_counter()
            nll, vtok = evaluate_nll(env, model, val_ex, pad_id, micro * 2)
            timing['val_seconds'] += time.perf_counter() - v0
            improved = st['best_nll'] is None or nll < st['best_nll'] - tc['min_delta']
            st['history'].append({'epoch': st['epoch'], 'val_nll': nll, 'val_tokens': vtok, 'update': st['update'], 'lr': sched.get_last_lr()[0], 'improved': improved})
            log(f"{spec['job_id']} epoch {st['epoch']} val_nll={nll:.5f}{' *' if improved else ''}")
            if improved:
                from safetensors.torch import save_file
                save_file(trainable_state(model, spec['method']), str(best_local / 'best.safetensors'))
                st.update(best_nll=nll, best_epoch=st['epoch'], bad=0, best_dirty=True)
            else:
                st['bad'] += 1
            st['epoch'] += 1; st['cursor'] = 0
            stop = st['bad'] >= tc['patience']
            if stop: reason = 'patience'; break
            small = timing.get('snapshot_bytes', 0) and timing['snapshot_bytes'] <= tc['snapshot']['every_epoch_max_bytes']
            if small or time.time() - last_durable >= tc['snapshot']['interval_minutes'] * 60:
                snapshot('epoch')
    except SessionStop:
        snapshot('session_stop'); env.free(); raise
    if st.get('best_dirty') or store.latest(spec['job_id'], 'best', verify_hash=False)[0] is None:
        snapshot('final')
    best_dir, best_man = store.latest(spec['job_id'], 'best')
    result = {'job_id': spec['job_id'], 'spec': {k: v for k, v in spec.items() if k != 'expected_trainable'}, 'stop_reason': reason,
              'best_epoch': st['best_epoch'], 'best_val_nll': st['best_nll'], 'history': st['history'], 'updates': st['update'],
              'updates_per_epoch': updates_per_epoch, 'warmup_updates': warm, 'trainable_parameters': trainable,
              'best_weights': {'dir': best_dir.name, 'sha256': best_man['files']['model.safetensors']['sha256']},
              'timing': dict(timing), 'wall_seconds': time.perf_counter() - t0, 'resumes': st['resumes'], **env.peak()}
    store.drop(spec['job_id'], 'state')  # optimizer state is not duplicated after completion
    store.mark_complete(spec['job_id'], result)
    shutil.rmtree(best_local, ignore_errors=True)
    del model, opt; env.free()
    return result


def load_best(env, store, job_id, method, model_path=None, model_factory=None, lora_cfg=None):
    from safetensors.torch import load_file
    d, man = store.latest(job_id, 'best')
    if d is None: raise QueueStop(f'Best weights missing for {job_id}')
    model, _ = build_model(env, model_path, method, 0, lora_cfg, model_factory=model_factory)
    load_trainable(model, method, load_file(str(d / 'model.safetensors'), device=env.device))
    model.eval(); return model


# ============================================================== generation
def decoding_kwargs(dec, fixed):
    kw = {k: fixed[k] for k in ('length_penalty', 'no_repeat_ngram_size', 'repetition_penalty', 'min_length', 'early_stopping')}
    kw.update(num_beams=dec['num_beams'], do_sample=dec['do_sample'], forced_eos_token_id=None)
    if dec['do_sample']: kw.update(temperature=dec['temperature'], top_k=fixed['top_k'], top_p=fixed['top_p'])
    if 'max_length' in dec: kw['max_length'] = dec['max_length']; cap_new = dec['max_length'] - 1  # includes decoder start
    else: kw['max_new_tokens'] = dec['max_new_tokens']; cap_new = dec['max_new_tokens']
    if 'min_new_tokens' in dec: kw['min_new_tokens'] = dec['min_new_tokens']  # profiler worst case only
    return kw, cap_new


def generate(env, model, tok, items, dec, fixed, batch_size=8, sampling_seed=None):
    """items: [{'pmid', 'input_ids'}]. Returns rows with stop diagnostics (TD-007)."""
    torch = env.torch; kw, cap = decoding_kwargs(dec, fixed); eos = tok.eos_token_id; rows = []
    model.eval()
    bs = 1 if dec['do_sample'] else batch_size
    for s in range(0, len(items), bs):
        chunk = items[s:s + bs]
        b = collate(torch, [{'input_ids': c['input_ids'], 'labels': [0]} for c in chunk], tok.pad_token_id, env.device)
        if dec['do_sample']:
            seed = (sampling_seed or 0) + int(chunk[0]['pmid'])
            torch.manual_seed(seed)
            if env.device == 'cuda': torch.cuda.manual_seed_all(seed)
        env.sync(); t0 = time.perf_counter()
        with torch.inference_mode(), env.autocast():
            out = model.generate(input_ids=b['input_ids'], attention_mask=b['attention_mask'], **kw)
        env.sync(); secs = (time.perf_counter() - t0) / len(chunk)
        for c, seq in zip(chunk, out.tolist()):
            gen = seq[1:]  # strip decoder start
            ended = eos in gen
            toks = gen[:gen.index(eos) + 1] if ended else gen  # unfinished rows are never padded
            rows.append({'pmid': c['pmid'], 'text': tok.decode(toks, skip_special_tokens=True), 'generated_tokens': len(toks),
                         'ended_with_eos': ended, 'cap_new_tokens': cap, 'cap_reached': len(toks) >= cap,
                         'stop_reason': 'eos' if ended else ('cap' if len(toks) >= cap else 'other'),
                         'seconds': secs, 'decoding': dec['name'], 'sampling_seed': seed if dec['do_sample'] else None})
    return rows


_ROUGE = None


def rouge(ref, pred):
    global _ROUGE
    if _ROUGE is None:
        from rouge_score.rouge_scorer import RougeScorer
        _ROUGE = RougeScorer(['rouge1', 'rouge2', 'rougeL'], use_stemmer=True)
    s = _ROUGE.score(ref, pred)
    return {f'{k}_{m}': getattr(v, a) for k, v in s.items() for m, a in (('p', 'precision'), ('r', 'recall'), ('f', 'fmeasure'))}


def macro(rows, refs):
    scores = [rouge(refs[r['pmid']], r['text']) for r in rows]
    return {k: sum(s[k] for s in scores) / len(scores) for k in scores[0]} if scores else {}


# ============================================================== queue
def refuse_if_alive(ledger_path, window):
    """One writer per run directory: refuse while another session's heartbeat is recent and it has not closed."""
    if not Path(ledger_path).exists(): return
    sessions = load_json(ledger_path).get('sessions', [])
    last = sessions[-1] if sessions else None
    if last and 'ended_utc_epoch' not in last and time.time() - last['last_seen'] < window:
        raise QueueStop(f'Another session wrote this run {time.time() - last["last_seen"]:.0f} s ago and has not closed; '
                        f'stop it, or wait {window // 60} minutes if it was disconnected')


def lr_key(lr): return f'{lr:.0e}'.replace('e-0', 'e-')


class Runner:
    def __init__(self, config, data_dir, durable, local, settings, log=print):
        self.config, self.settings, self.log = config, settings, log
        self.bundle = load_bundle(data_dir)
        self.store = Store(durable, local)
        self.durable = Path(durable)
        refuse_if_alive(self.durable / 'budget.json', settings.get('alive_window_seconds', 600))
        self.ledger = Ledger(self.durable / 'budget.json', settings)
        self.config_sha = hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()
        run_meta = self.durable / 'run.json'
        meta = load_json(run_meta) if run_meta.exists() else {'created_utc': utc(), 'sessions': []}
        if meta.get('split_sha256', self.bundle['prep']['split_sha256']) != self.bundle['prep']['split_sha256']:
            raise QueueStop('Run directory belongs to another split; use a new run directory')
        if meta.get('data_sha256', self.bundle['prep']['artifact_sha256']) != self.bundle['prep']['artifact_sha256']:
            raise QueueStop('Run directory belongs to other prepared data; use a new run directory')
        meta.update(split_sha256=self.bundle['prep']['split_sha256'], data_sha256=self.bundle['prep']['artifact_sha256'])
        meta['sessions'].append({'started_utc': utc(), 'mode': settings.get('mode'), 'commit': settings.get('commit'),
                                 'config_sha256': self.config_sha, 'gpu': settings.get('gpu'), 'python': platform.python_version()})
        self.run_meta_path = run_meta; self.meta = meta; write_json(run_meta, meta)
        self.model_path = settings.get('flan_path'); self.model_factory = settings.get('model_factory')
        self.tok = settings.get('tokenizer')

    # ---- guards
    def guard(self, spec=None):
        self.ledger.check(reserve_seconds=self.settings.get('reserve_seconds', 600))

    # ---- recipe
    def recipe(self):
        r = self.config.get('locked_recipe')
        if not r: raise QueueStop('No locked recipe: run the S3 profiler, review it and commit locked_recipe first')
        return r

    def spec(self, fold, arm, role, lr, seed):
        r = self.recipe(); tc = self.config['training']
        method = 'full' if arm == 'G1' else 'lora'
        rep = ('ralt' if arm == 'G2-alt' else 'rmain') + str(r['input_tokens'])
        s = {'job_id': f'f{fold}-{arm}-{role}-lr{lr_key(lr)}-s{seed}', 'fold': fold, 'arm': arm, 'role': role, 'method': method,
             'representation': rep, 'lr': lr, 'seed': seed, 'micro_batch': r['micro_batch'], 'precision': r['precision'],
             'gradient_checkpointing': r.get('gradient_checkpointing', False), 'max_epochs': tc['max_epochs'],
             'expected_trainable': tc['lora']['expected_trainable'] if method == 'lora' else tc['full_ft_expected_trainable'],
             'split_sha256': self.bundle['prep']['split_sha256'], 'flan_revision': self.config['models']['flan']['revision']}
        s['spec_sha256'] = hashlib.sha256(json.dumps({k: v for k, v in s.items() if k != 'job_id'}, sort_keys=True).encode()).hexdigest()
        return s

    def fold_ids(self, fold):
        f = next(x for x in self.bundle['splits']['folds'] if x['fold'] == fold); return f

    def run_train(self, env, spec):
        f = self.fold_ids(spec['fold'])
        tr = examples(self.bundle, f['train'], spec['representation']); va = examples(self.bundle, f['validation'], spec['representation'])
        if max(len(e['labels']) for e in tr) > self.config['training']['hard_target_cap']:
            raise QueueStop('Train target above hard cap')
        return train(env, self.store, spec, tr, va, self.config, self.guard, self.model_path, self.model_factory, self.tok.pad_token_id, self.log)

    # ---- predictions
    def predict(self, env, key, model, pmids, rep_name, dec, sampling_seed=None):
        """Idempotent per PMID; a complete file is never regenerated."""
        path = self.durable / 'predictions' / f'{key}.jsonl'; done_marker = path.with_suffix('.COMPLETE.json')
        if done_marker.exists(): return records(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        have = {r['pmid']: r for r in records(path)}
        todo = [p for p in pmids if p not in have]
        reps = self.bundle['reps']
        for s in range(0, len(todo), 8):
            self.guard()
            rows = generate(env, model, self.tok, [{'pmid': p, 'input_ids': reps[(p, rep_name)]['input_ids']} for p in todo[s:s + 8]],
                            dec, self.config['decoding']['fixed'], self.settings.get('generation_batch', 8), sampling_seed)
            with path.open('a', encoding='utf8') as fh:
                for r in rows:
                    fh.write(json.dumps({**r, 'key': key, 'representation': rep_name}, ensure_ascii=False) + '\n')
                fh.flush(); os.fsync(fh.fileno())
            have.update({r['pmid']: r for r in rows})
        rows = [have[p] for p in pmids]
        if len({r['pmid'] for r in rows}) != len(pmids): raise QueueStop(f'Incomplete predictions: {key}')
        write_json(done_marker, {'key': key, 'n': len(rows), 'sha256': digest(path), 'decoding': dec, 'completed_utc': utc()})
        return rows

    def refs(self):
        return {p: t['text'] for p, t in self.bundle['targets'].items()}

    # ---- fold pipeline
    def decoding_candidates(self, block, a_len=None, b_beam=None):
        bl = self.config['decoding']['blocks']
        if block == 'A': return [{'name': f'A-beam4-len{L}', 'num_beams': 4, 'do_sample': False, 'max_length': L} for L in bl['A']['max_length']]
        if block == 'B': return [{'name': f'B-beam{b}-len{a_len}', 'num_beams': b, 'do_sample': False, 'max_length': a_len} for b in bl['B']['num_beams']]
        if block == 'C': return [{'name': f'C-temp{t}-len{a_len}', 'num_beams': 1, 'do_sample': True, 'temperature': t, 'max_length': a_len} for t in bl['C']['temperature']]
        if block == 'D': return [{'name': f'D-beam{b_beam}-len{L}', 'num_beams': b_beam, 'do_sample': False, 'max_length': L} for L in bl['D']['max_length']]

    def fold(self, env, fold):
        marker = self.durable / 'folds' / f'f{fold}' / 'COMPLETE.json'
        if marker.exists(): self.log(f'fold {fold} complete; skipping'); return
        r = self.recipe(); scope = self.config['scopes'][r['scope']]; tc = self.config['training']
        grid = tc['lr_grid_scope_C'] if r['scope'] == 'C' else tc['lr_grid']
        f = self.fold_ids(fold); refs = self.refs(); hpo_dec = tc['hpo_selection']['decoding']
        fdir = self.durable / 'folds' / f'f{fold}'; fdir.mkdir(parents=True, exist_ok=True)
        # 1. HPO: equal LR count per adaptation, best validation-NLL checkpoint, greedy-512 val ROUGE-L
        cand = {}
        for arm, method in (('G1', 'full'), ('G2', 'lora')):
            for lr in grid[method]:
                sp = self.spec(fold, arm, 'hpo', lr, scope['hpo_seed']); res = self.run_train(env, sp)
                key = f"{sp['job_id']}--val--{hpo_dec['name']}"
                if not (self.durable / 'predictions' / f'{key}.COMPLETE.json').exists():
                    model = load_best(env, self.store, sp['job_id'], method, self.model_path, self.model_factory, tc['lora'])
                    rows = self.predict(env, key, model, f['validation'], sp['representation'], hpo_dec); del model; env.free()
                rows = records(self.durable / 'predictions' / f'{key}.jsonl')
                cand.setdefault(method, []).append({'job_id': sp['job_id'], 'lr': lr, 'best_val_nll': res['best_val_nll'],
                                                    'best_epoch': res['best_epoch'], **macro(rows, refs)})
        sel_path = fdir / 'lr_selection.json'
        if sel_path.exists(): sel = load_json(sel_path)
        else:
            sel = {'fold': fold, 'rule': 'max validation macro ROUGE-L F1; ties ROUGE-1 F1, then lower LR', 'candidates': cand, 'selected': {}}
            for method, cs in cand.items():
                best = sorted(cs, key=lambda c: (-round(c['rougeL_f'], 10), -round(c['rouge1_f'], 10), c['lr']))[0]
                sel['selected'][method] = {'lr': best['lr'], 'job_id': best['job_id']}
            write_json(sel_path, sel)
        winners = {m: s['job_id'] for m, s in sel['selected'].items()}
        self.sanity(env, fold, f, cand, winners)
        for method, cs in cand.items():  # losing HPO weights: keep scores and hashes, drop weights
            for c in cs:
                if c['job_id'] != winners[method]: self.store.drop(c['job_id'], 'best')
        # 2. Common decoding: both HPO winners, same validation PMIDs
        dec_path = fdir / 'decoding.json'
        if dec_path.exists(): dec_sel = load_json(dec_path)
        else: dec_sel = self.select_decoding(env, fold, f, winners, refs); write_json(dec_path, dec_sel)
        main_dec = dec_sel['selected']
        for method, job in winners.items():
            if not self.reused_as_final(job, r) and method == 'full': self.store.drop(job, 'best')
        # 3. Finals: three training seeds per arm, each from the original checkpoint with its own stopping
        for arm in scope['arms']:
            method = 'full' if arm == 'G1' else 'lora'; lr = sel['selected'][method]['lr']
            for seed in tc['training_seeds']:
                sp = self.spec(fold, arm, 'final', lr, seed)
                reuse = self.reuse_job(fold, arm, lr, seed, scope)
                job = reuse or sp['job_id']
                if not reuse: self.run_train(env, sp)
                self.final_predictions(env, job, method, sp['representation'], f, main_dec, fold, arm, seed)
        # 4. G0: adaptation-free FLAN, same representation and fold decoding
        g0_key = f'f{fold}-G0'
        need = [k for k in (f'{g0_key}--val--{main_dec["name"]}', f'{g0_key}--test--{main_dec["name"]}')
                if not (self.durable / 'predictions' / f'{k}.COMPLETE.json').exists()]
        if need:
            model, _ = build_model(env, self.model_path, 'full', 0, tc['lora'], model_factory=self.model_factory)
            rep = 'rmain' + str(r['input_tokens'])
            self.predict(env, f'{g0_key}--val--{main_dec["name"]}', model, f['validation'], rep, main_dec, self.sampling_seed(main_dec))
            self.predict(env, f'{g0_key}--test--{main_dec["name"]}', model, f['test'], rep, main_dec, self.sampling_seed(main_dec))
            del model; env.free()
        write_json(marker, {'fold': fold, 'scope': r['scope'], 'decoding': main_dec, 'lr': sel['selected'], 'completed_utc': utc()})

    def sanity(self, env, fold, f, cand, winners):
        """Technical gate (bug detector, not selection): adapted validation NLL below the untrained model,
        non-degenerate greedy outputs. Failure stops the queue before decoding selection and finals."""
        path = self.durable / 'folds' / f'f{fold}' / 'sanity.json'
        if path.exists():
            chk = load_json(path)
        else:
            tc = self.config['training']; r = self.recipe(); rep = 'rmain' + str(r['input_tokens'])
            model, _ = build_model(env, self.model_path, 'full', 0, tc['lora'], model_factory=self.model_factory)
            base, _ = evaluate_nll(env, model, examples(self.bundle, f['validation'], rep), self.tok.pad_token_id, r['micro_batch'] * 2)
            del model; env.free()
            g = self.config.get('sanity', {}); failures = []; rows_out = {}
            for method, cs in cand.items():
                best_nll = min(c['best_val_nll'] for c in cs)
                rows = records(self.durable / 'predictions' / f"{winners[method]}--val--{tc['hpo_selection']['decoding']['name']}.jsonl")
                empty = sum(not r_['text'].strip() for r_ in rows) / len(rows)
                mean_tok = sum(r_['generated_tokens'] for r_ in rows) / len(rows)
                distinct = len({r_['text'] for r_ in rows}) / len(rows)
                win = next(c for c in cs if c['job_id'] == winners[method])
                rows_out[method] = {'best_val_nll': best_nll, 'empty_rate': empty, 'mean_generated_tokens': mean_tok,
                                    'distinct_rate': distinct, 'winner_rougeL_f': win['rougeL_f']}
                if g.get('require_nll_below_untrained', True) and not best_nll < base: failures.append(f'{method}: best validation NLL {best_nll:.4f} not below untrained {base:.4f}')
                if empty > g.get('max_empty_rate', .1): failures.append(f'{method}: {empty:.0%} empty outputs')
                if mean_tok < g.get('min_mean_tokens', 20): failures.append(f'{method}: mean output {mean_tok:.0f} tokens')
                if distinct < g.get('min_distinct_rate', .5): failures.append(f'{method}: {distinct:.0%} distinct outputs')
                if win['rougeL_f'] < g.get('min_rougeL_f', .1): failures.append(f"{method}: winner ROUGE-L F1 {win['rougeL_f']:.3f}")
            chk = {'fold': fold, 'untrained_val_nll': base, 'methods': rows_out, 'failures': failures, 'checked_utc': utc(),
                   'role': 'technical gate only; never used for selection'}
            write_json(path, chk)
        self.log(f"fold {fold} sanity: " + json.dumps({m: {k: round(v, 4) for k, v in x.items()} for m, x in chk['methods'].items()}))
        if chk['failures']: raise QueueStop(f'Fold {fold} technical sanity gate failed: ' + '; '.join(chk['failures']))

    def sampling_seed(self, dec):
        return 31415 if dec.get('do_sample') else None

    def reused_as_final(self, job_id, recipe):
        scope = self.config['scopes'][recipe['scope']]
        return scope['hpo_seed'] in self.config['training']['training_seeds'] and job_id.endswith(f"-s{scope['hpo_seed']}")

    def reuse_job(self, fold, arm, lr, seed, scope):
        """B/C: the winning seed-23 HPO run is the seed-23 final only if every training field matches."""
        if arm == 'G2-alt' or seed != scope['hpo_seed']: return None
        hpo = self.spec(fold, arm, 'hpo', lr, seed); fin = self.spec(fold, arm, 'final', lr, seed)
        strip = lambda s: {k: v for k, v in s.items() if k not in ('job_id', 'role', 'spec_sha256')}
        done = self.store.complete(hpo['job_id'])
        if done and strip(hpo) == strip(fin): return hpo['job_id']
        return None

    def final_predictions(self, env, job, method, rep, f, dec, fold, arm, seed):
        keys = [f'{job}--{part}--{dec["name"]}' for part in ('val', 'test')]
        if all((self.durable / 'predictions' / f'{k}.COMPLETE.json').exists() for k in keys): return
        tc = self.config['training']
        model = load_best(env, self.store, job, method, self.model_path, self.model_factory, tc['lora'])
        self.predict(env, keys[0], model, f['validation'], rep, dec, self.sampling_seed(dec))
        self.predict(env, keys[1], model, f['test'], rep, dec, self.sampling_seed(dec))
        alias = self.durable / 'predictions' / f'f{fold}-{arm}-final-s{seed}.alias.json'
        write_json(alias, {'job': job, 'keys': keys, 'arm': arm, 'seed': seed, 'fold': fold})
        del model; env.free()
        if method == 'full' and not tc['retain_full_ft_weights_after_oof']: self.store.drop(job, 'best')

    def select_decoding(self, env, fold, f, winners, refs):
        tc = self.config['training']; r = self.recipe(); rep = 'rmain' + str(r['input_tokens'])
        models = {}
        def score(dec):
            vals = []; secs = 0.0
            for method, job in winners.items():
                key = f'{job}--val--{dec["name"]}'
                if not (self.durable / 'predictions' / f'{key}.COMPLETE.json').exists():
                    if method not in models: models[method] = load_best(env, self.store, job, method, self.model_path, self.model_factory, tc['lora'])
                    self.predict(env, key, models[method], f['validation'], rep, dec, self.sampling_seed(dec))
                rows = records(self.durable / 'predictions' / f'{key}.jsonl')
                m = macro(rows, refs); vals.append(m); secs += sum(x['seconds'] for x in rows)
            return {'decoding': dec, 'rougeL_f': sum(v['rougeL_f'] for v in vals) / len(vals),
                    'rouge1_f': sum(v['rouge1_f'] for v in vals) / len(vals), 'seconds': secs,
                    'cap_rate': None}
        order = []
        def best(results):
            return sorted(results, key=lambda x: (-round(x['rougeL_f'], 10), -round(x['rouge1_f'], 10), x['seconds'], order.index(x['decoding']['name'])))[0]
        res_a = [];
        for d in self.decoding_candidates('A'): order.append(d['name']); res_a.append(score(d))
        a_len = best(res_a)['decoding']['max_length']
        res_b = []
        for d in self.decoding_candidates('B', a_len=a_len):
            order.append(d['name']) if d['name'] not in order else None
            hit = next((x for x in res_a if x['decoding']['num_beams'] == d['num_beams'] and x['decoding']['max_length'] == a_len), None)
            res_b.append(hit or score(d))
        b_beam = best(res_b)['decoding']['num_beams']
        res_c = []
        for d in self.decoding_candidates('C', a_len=a_len): order.append(d['name']); res_c.append(score(d))
        res_d = []
        for d in self.decoding_candidates('D', b_beam=b_beam): order.append(d['name']); res_d.append(score(d))
        allr = {x['decoding']['name']: x for x in res_a + res_b + res_c + res_d}
        selected = best(list(allr.values()))['decoding']
        diag = self.temperature_diagnostic(env, f, winners, models, a_len, refs)
        for m in models.values(): del m
        models.clear(); env.free()
        return {'fold': fold, 'rule': self.config['decoding']['selection'], 'candidates': list(allr.values()),
                'block_winners': {'A_max_length': a_len, 'B_num_beams': b_beam}, 'selected': selected,
                'temperature_diagnostic': diag, 'distinct_configs': len(allr)}

    def temperature_diagnostic(self, env, f, winners, models, a_len, refs):
        cfg = self.config['decoding']['temperature_diagnostic']; tc = self.config['training']; rep = 'rmain' + str(self.recipe()['input_tokens'])
        job = winners['lora']; docs = f['validation'][:cfg['validation_docs']]; out = []
        if 'lora' not in models: models['lora'] = load_best(env, self.store, job, 'lora', self.model_path, self.model_factory, tc['lora'])
        for t in self.config['decoding']['blocks']['C']['temperature']:
            for s in cfg['extra_sampling_seeds']:
                dec = {'name': f'Cdiag-temp{t}-len{a_len}-seed{s}', 'num_beams': 1, 'do_sample': True, 'temperature': t, 'max_length': a_len}
                rows = self.predict(env, f'{job}--valdiag--{dec["name"]}', models['lora'], docs, rep, dec, s)
                out.append({'temperature': t, 'sampling_seed': s, **{k: v for k, v in macro(rows, refs).items() if k in ('rougeL_f', 'rouge1_f')}})
        return {'role': cfg['role'], 'docs': docs, 'rows': out}

    # ---- Qwen
    def qwen(self, env, mode):
        import torch
        from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
        q = self.config['qwen']; path = self.settings['qwen_path']
        tok = AutoTokenizer.from_pretrained(path, local_files_only=True)
        quant = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type='nf4', bnb_4bit_compute_dtype=torch.float16, bnb_4bit_use_double_quant=True)
        model = AutoModelForCausalLM.from_pretrained(path, local_files_only=True, quantization_config=quant, device_map={'': 0}, dtype=torch.float16)
        model.eval()
        if mode == 'qwen_pilot':
            pmids = sorted(p for p, m in self.bundle['meta']['records'].items() if m['role'] == 'pilot'); caps = q['max_new_tokens_candidates']
        else:
            r = self.recipe()
            if not r.get('qwen_max_new_tokens') or r.get('qwen_scope') not in ('all_300', 'prelocked_50'):
                raise QueueStop('Qwen cap/scope not locked: run qwen_pilot, review it and commit them first')
            caps = [r['qwen_max_new_tokens']]
            folds = self.bundle['splits']['folds']
            pmids = sorted(p for f in folds for p in (f['test'] if r['qwen_scope'] == 'all_300' else f['qwen_subset']))
        gen_cfg = {'num_beams': q['num_beams'], 'do_sample': False, 'repetition_penalty': q['repetition_penalty'],
                   'length_penalty': 1.0, 'no_repeat_ngram_size': 0, 'early_stopping': False}
        eos = model.generation_config.eos_token_id; eos = eos if isinstance(eos, list) else [eos]
        for cap in caps:
            for arm in ('L0', 'L1'):
                key = f'qwen-{mode}-{arm}-new{cap}'
                path_p = self.durable / 'predictions' / f'{key}.jsonl'; marker = path_p.with_suffix('.COMPLETE.json')
                if marker.exists(): continue
                path_p.parent.mkdir(parents=True, exist_ok=True)
                have = {r['pmid'] for r in records(path_p)}
                for p in pmids:
                    if p in have: continue
                    self.guard()
                    text = self.bundle['qwen'][p][arm]['text']; ids = tok(text, return_tensors='pt').to('cuda')
                    if ids['input_ids'].shape[1] > q['context_tokens']: raise QueueStop('Qwen input over context budget')
                    torch.cuda.synchronize(); t0 = time.perf_counter(); torch.cuda.reset_peak_memory_stats()
                    with torch.inference_mode():
                        out = model.generate(**ids, max_new_tokens=cap, **gen_cfg)[0][ids['input_ids'].shape[1]:].tolist()
                    torch.cuda.synchronize(); secs = time.perf_counter() - t0
                    ended = any(e in out for e in eos)
                    row = {'pmid': p, 'arm': arm, 'text': tok.decode(out, skip_special_tokens=True), 'generated_tokens': len(out),
                           'ended_with_eos': ended, 'cap_new_tokens': cap, 'cap_reached': len(out) >= cap and not ended,
                           'input_tokens': int(ids['input_ids'].shape[1]), 'seconds': secs, 'peak_allocated_bytes': torch.cuda.max_memory_allocated(),
                           'decoding': {**gen_cfg, 'max_new_tokens': cap}, 'checkpoint_generation_defaults': model.generation_config.to_diff_dict()}
                    with path_p.open('a', encoding='utf8') as fh:
                        fh.write(json.dumps(row, ensure_ascii=False) + '\n'); fh.flush(); os.fsync(fh.fileno())
                rows = records(path_p)
                write_json(marker, {'key': key, 'n': len(rows), 'sha256': digest(path_p), 'completed_utc': utc()})
        del model; env.free()


# ============================================================== profiler (S3)
def profile(runner, settings):
    """Measured costs only; no main-corpus scores, no selection. Weights are discarded."""
    import torch
    cfg = runner.config; tc = cfg['training']; cuda = torch.cuda.is_available()
    allow_cpu = settings.get('allow_cpu', False); factory = settings.get('model_factory')
    out = {'started_utc': utc(), 'gpu': torch.cuda.get_device_name(0) if cuda else 'cpu-test',
           'gpu_total_bytes': torch.cuda.get_device_properties(0).total_memory if cuda else None,
           'bf16_supported': bool(cuda and torch.cuda.is_bf16_supported()), 'torch': torch.__version__,
           'cuda': torch.version.cuda, 'commit': settings.get('commit'), 'cases': [], 'generation': [], 'checkpoint': {},
           'scope_note': 'timing/memory only; synthetic worst case, fold-1 TRAIN examples and pilots; no selection, weights discarded'}
    vocab = settings.get('vocab_size', 32000)
    prof_dir = runner.durable / 'profile'; prof_dir.mkdir(parents=True, exist_ok=True)
    def save(): write_json(prof_dir / 'profile.json', out)
    b = runner.bundle; f1 = runner.fold_ids(1)
    cap = settings.get('profile_target_tokens') or max(f['train_target_cap'] for f in b['splits']['folds'])
    precisions = settings.get('precisions') or (['bf16', 'fp32'] if out['bf16_supported'] else ['fp32'])
    lengths = settings.get('input_lengths') or [512, 1024]
    rng = random.Random(7)
    pilot = sorted(p for p, m in b['meta']['records'].items() if m['role'] == 'pilot')
    # (a) worst-case memory/time: synthetic max input x max train target, real update with accumulation
    for L in lengths:
        for method in ('full', 'lora'):
            for prec in precisions:
                for micro in tc['micro_batch_candidates']:
                    for gc_on in (False, True):
                        runner.guard()
                        case = {'input_tokens': L, 'method': method, 'precision': prec, 'micro_batch': micro, 'gradient_checkpointing': gc_on, 'target_tokens': cap}
                        env = Env(prec, allow_cpu); env.reset_peak()
                        try:
                            model, trainable = build_model(env, runner.model_path, method, 1, tc['lora'], gradient_checkpointing=gc_on, model_factory=factory)
                            opt = optimizer_for(torch, model, 1e-4, tc['weight_decay'], tc['no_decay'])
                            lo = min(100, vocab // 2)
                            ex = [{'input_ids': [rng.randrange(lo, vocab) for _ in range(L - 1)] + [1], 'labels': [rng.randrange(lo, vocab) for _ in range(cap - 1)] + [1]} for _ in range(tc['effective_batch'])]
                            times = []
                            for rep_i in range(3):
                                env.sync(); t0 = time.perf_counter(); n_tok = sum(len(e['labels']) for e in ex)
                                for s in range(0, len(ex), micro):
                                    bt = collate(torch, ex[s:s + micro], 0, env.device)
                                    (token_nll_sum(torch, model, bt, env.autocast) / n_tok).backward()
                                opt.step(); opt.zero_grad(set_to_none=True); env.sync(); times.append(time.perf_counter() - t0)
                            case.update(status='ok', worst_update_seconds=min(times[1:]), first_update_seconds=times[0], trainable=trainable, **env.peak())
                        except torch.cuda.OutOfMemoryError as e:
                            case.update(status='oom', message=str(e)[:200])
                        finally:
                            model = opt = bt = None; env.free()
                        out['cases'].append(case); save(); runner.log(json.dumps(case))
                        if case['status'] == 'ok' and not gc_on: break  # checkpointing only measured when needed
                    if out['cases'][-1]['status'] == 'ok': break  # smaller microbatch only if needed
    # (b) realistic update time on fold-1 TRAIN examples (timing only, weights discarded) and val NLL
    ok = [c for c in out['cases'] if c['status'] == 'ok']
    for L in lengths:
        for method in ('full', 'lora'):
            c = sorted((c for c in ok if c['input_tokens'] == L and c['method'] == method), key=lambda c: (c['precision'] != 'bf16', -c['micro_batch'], c['gradient_checkpointing']))
            if not c: continue
            c = c[0]; env = Env(c['precision'], allow_cpu); runner.guard(); env.reset_peak()
            model, _ = build_model(env, runner.model_path, method, 1, tc['lora'], gradient_checkpointing=c['gradient_checkpointing'], model_factory=factory)
            opt = optimizer_for(torch, model, 1e-4, tc['weight_decay'], tc['no_decay'])
            tr = examples(b, f1['train'], 'rmain' + str(L))
            plan = windows(len(tr), 11, tc['effective_batch'], c['micro_batch'])[:5]
            times = []
            model.train()
            for w in plan:
                n_tok = sum(len(tr[j]['labels']) for mb in w for j in mb); env.sync(); t0 = time.perf_counter()
                for mb in w: (token_nll_sum(torch, model, collate(torch, [tr[j] for j in mb], 0, env.device), env.autocast) / n_tok).backward()
                torch.nn.utils.clip_grad_norm_([p for p in model.parameters() if p.requires_grad], 1.0); opt.step(); opt.zero_grad(set_to_none=True)
                env.sync(); times.append(time.perf_counter() - t0)
            pv = examples(b, pilot, 'rmain' + str(L)); env.sync(); t0 = time.perf_counter()
            evaluate_nll(env, model, pv, 0, c['micro_batch'] * 2); env.sync(); val10 = time.perf_counter() - t0
            out.setdefault('real', []).append({'input_tokens': L, 'method': method, 'recipe': c, 'update_seconds_mean': sum(times[1:]) / max(1, len(times) - 1),
                                               'updates_measured': len(times) - 1, 'val_nll_seconds_per_doc': val10 / len(pv), **env.peak()})
            save()
            # (c) generation upper bounds on pilot inputs (EOS suppressed => worst case)
            if method == 'lora':
                tok = runner.tok
                for dec in ({'name': 'greedy-new512', 'num_beams': 1, 'do_sample': False, 'max_new_tokens': 512},
                            {'name': 'beam4-len150', 'num_beams': 4, 'do_sample': False, 'max_length': 150},
                            {'name': 'beam6-len150', 'num_beams': 6, 'do_sample': False, 'max_length': 150},
                            {'name': 'beam4-len640', 'num_beams': 4, 'do_sample': False, 'max_length': 640},
                            {'name': 'beam6-len640', 'num_beams': 6, 'do_sample': False, 'max_length': 640},
                            {'name': 'sample-len150', 'num_beams': 1, 'do_sample': True, 'temperature': 0.7, 'max_length': 150}):
                    runner.guard(); worst = dict(dec, min_new_tokens=(dec.get('max_new_tokens') or dec['max_length'] - 1))
                    items = [{'pmid': p, 'input_ids': b['reps'][(p, 'rmain' + str(L))]['input_ids']} for p in pilot[:8]]
                    env.reset_peak(); t0 = time.perf_counter()
                    rows = generate(env, model, tok, items, worst, cfg['decoding']['fixed'], settings.get('generation_batch', 8), 31415)
                    out['generation'].append({'input_tokens': L, 'decoding': dec['name'], 'docs': len(rows), 'seconds_per_doc_worst': (time.perf_counter() - t0) / len(rows),
                                              'tokens': [r['generated_tokens'] for r in rows][:3], **env.peak()})
                    save(); runner.log(json.dumps(out['generation'][-1]))
            del model, opt; env.free()
    # (d) durable checkpoint save/reload and an exact resume update (pilot data only)
    for method in ('full', 'lora'):
        c = next((r['recipe'] for r in out.get('real', []) if r['method'] == method), None)
        if not c: continue
        runner.guard(); env = Env(c['precision'], allow_cpu)
        exs = examples(b, pilot, 'rmain' + str(c['input_tokens']))
        spec = {'job_id': f'profile-{method}', 'fold': 0, 'method': method, 'lr': 1e-4, 'seed': 5, 'micro_batch': c['micro_batch'],
                'gradient_checkpointing': c['gradient_checkpointing'], 'spec_sha256': f'profile-{method}-{c}'}
        mini = dict(cfg, training=dict(tc, max_epochs=2, patience=5, effective_batch=4, snapshot=dict(tc['snapshot'], every_epoch_max_bytes=0, interval_minutes=0)))
        runner.store.drop(spec['job_id'], 'state'); runner.store.drop(spec['job_id'], 'best')
        cp = runner.store.job(spec['job_id']) / 'COMPLETE.json'
        if cp.exists(): cp.unlink()
        calls = {'n': 0}
        def stop_once(_s):
            calls['n'] += 1
            if calls['n'] == 2: raise SessionStop('profiler: simulated interruption after one update')
        t0 = time.perf_counter()
        n_train = len(exs) - 2
        try: train(env, runner.store, spec, exs[:n_train], exs[n_train:], mini, stop_once, runner.model_path, factory, 0, runner.log)
        except SessionStop: pass
        interrupted = time.perf_counter() - t0
        snap, man = runner.store.latest(spec['job_id'], 'state')
        t1 = time.perf_counter(); res = train(env, runner.store, spec, exs[:n_train], exs[n_train:], mini, lambda s: None, runner.model_path, factory, 0, runner.log)
        out['checkpoint'][method] = {'snapshot_bytes': sum(v['bytes'] for v in man['files'].values()) if man else None,
                                     'snapshot_seconds': res['timing'].get('snapshot_seconds'), 'interrupted_run_seconds': interrupted,
                                     'resumed_run_seconds': time.perf_counter() - t1, 'resumes': res['resumes'], 'updates': res['updates'],
                                     'history': res['history'], 'best_weights_bytes': (runner.store.latest(spec['job_id'], 'best')[1] or {'files': {'model.safetensors': {'bytes': None}}})['files']['model.safetensors']['bytes'],
                                     'resume_verified': res['resumes'] == 1 and res['updates'] == 2 * math.ceil(n_train / 4)}
        runner.store.drop(spec['job_id'], 'best'); save()
    out['finished_utc'] = utc(); save()
    return out


# ============================================================== entry point
MODES = ('profile', 'qwen_pilot', 'queue', 'qwen_main')


def fetch_models(config, local_dir, modes):
    """Pinned official revisions into runtime-local disk (never Drive); hash-checked by acquire_model."""
    from src.pilot_resources import Budget, acquire_model
    budget = Budget(Path(local_dir) / 'models', {'new_asset_bytes': 40 * 1024 ** 3, 'generation_calls': 10 ** 9,
                                                 'gpu_seconds': 10 ** 12, 'workspace_bytes': 120 * 1024 ** 3})
    paths = {'flan': acquire_model(config['models']['flan'], budget, weights=True)}
    if any(m.startswith('qwen') for m in modes): paths['qwen'] = acquire_model(config['models']['qwen'], budget, weights=True)
    return paths


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--config', default='configs/plan005_task_a.json')
    p.add_argument('--data-dir', required=True); p.add_argument('--durable-dir', required=True); p.add_argument('--local-dir', required=True)
    p.add_argument('--mode', required=True, help='comma list in order: ' + ','.join(MODES))
    p.add_argument('--cu-per-hour', type=float, required=True); p.add_argument('--cu-used-before', type=float, required=True)
    p.add_argument('--cu-cap', type=float, required=True); p.add_argument('--max-session-hours', type=float, required=True)
    p.add_argument('--setup-seconds', type=float, default=0); p.add_argument('--commit', default='not_supplied')
    p.add_argument('--folds', default='1,2,3,4,5'); p.add_argument('--input-lengths', default='512,1024')
    a = p.parse_args(); config = load_json(a.config)
    modes = [m.strip() for m in a.mode.split(',') if m.strip()]
    if not modes or set(modes) - set(MODES): p.error('unknown mode')
    import torch
    from transformers import AutoTokenizer
    if not torch.cuda.is_available(): raise SystemExit('Plan 005 GPU modes need a real CUDA runtime')
    paths = fetch_models(config, a.local_dir, modes)
    settings = {'mode': a.mode, 'cu_per_hour': a.cu_per_hour, 'cu_used_before': a.cu_used_before, 'cu_cap': a.cu_cap,
                'max_session_hours': a.max_session_hours, 'setup_seconds': a.setup_seconds, 'commit': a.commit,
                'gpu': torch.cuda.get_device_name(0), 'flan_path': str(paths['flan']), 'qwen_path': str(paths.get('qwen', '')),
                'tokenizer': AutoTokenizer.from_pretrained(paths['flan'], local_files_only=True),
                'input_lengths': [int(x) for x in a.input_lengths.split(',') if x]}
    runner = Runner(config, a.data_dir, a.durable_dir, a.local_dir, settings)
    status = 'failed'
    try:
        for mode in modes:
            print('MODE', mode, flush=True)
            if mode == 'profile': profile(runner, settings)
            elif mode == 'queue':
                env = Env(runner.recipe()['precision'])
                for k in [int(x) for x in a.folds.split(',')]: runner.fold(env, k)
            else: runner.qwen(Env('fp32'), mode)
        status = 'complete'
    except SessionStop as e:
        status = 'session_stop'; print('SESSION STOP:', e, flush=True)
    except QueueStop as e:
        status = 'queue_stop'; print('QUEUE STOP:', e, flush=True)
    except torch.cuda.OutOfMemoryError:
        status = 'oom'; raise
    finally:
        runner.ledger.close(status)
        runner.meta['sessions'][-1].update(status=status, ended_utc=utc(), cu_charged_total=runner.ledger.state['cu_charged'])
        write_json(runner.run_meta_path, runner.meta)
    if status == 'session_stop': raise SystemExit(STOP_SESSION)
    if status == 'queue_stop': raise SystemExit(4)


if __name__ == '__main__':
    main()
