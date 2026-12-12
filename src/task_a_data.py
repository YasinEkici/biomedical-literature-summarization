"""Plan 005 CPU data contract: R-main v2 / R-alt inputs, targets, frozen group folds, bundle.

Inputs come only from the hash-verified Plan 004 clean sources. Reference abstracts are training
targets and evaluation references; they never enter passage selection (D-012, D-016).
Use: python -m src.task_a_data --help
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import random
import re
import zipfile

from src.document_representation import ROOT, digest, load_json, write_json, portable, section_type, lexical_rank

PROMPT = 'Summarize the scientific article as an abstract: '
QWEN_SYSTEM = ('Write a scientific abstract using only the supplied article passages. Preserve numerical results, '
               'uncertainty and study populations. Do not invent information.')
ANAPHORA = re.compile(r'^(?:It|Its|This|These|They|Their|Them|Those|Such|Both|Each|He|She|Here|Thus|Hence|'
                      r'Therefore|However|Moreover|Furthermore|In addition|In contrast|Similarly|Consequently|'
                      r'Accordingly|Likewise|Nevertheless|Notably|Additionally|Also)\b')
# Sentence boundaries never follow these abbreviations (the Plan 004 splitter produced "et al." fragments).
NO_SPLIT = ('et al', 'Fig', 'Figs', 'e.g', 'i.e', 'vs', 'approx', 'ca', 'Eq', 'Eqs', 'No', 'Nos', 'Ref', 'Refs',
            'Dr', 'cf', 'resp', 'Inc', 'Ltd', 'St', 'Suppl', 'Tab', 'al', 'sp', 'spp', 'min', 'max', 'Ph.D', 'M.D')
NUMBERING = re.compile(r'^\s*(?:(?:\d+|[IVXLC]+|[A-Z])(?:\.\d+)*\.?|\(\w\))\s+')
TOKEN = re.compile(r'[A-Za-z0-9]+')
WORD = re.compile(r'[A-Za-z][A-Za-z\-]+')
CATEGORY_ORDER = ('results', 'methods', 'discussion', 'introduction', 'other')


def sha_json(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def records(path):
    with Path(path).open(encoding='utf8') as f:
        yield from (json.loads(line) for line in f if line.strip())


# ---------------------------------------------------------------- sentence candidates
def split_sentences(text):
    """Conservative splitter: no break after known abbreviations or inside open brackets."""
    pieces, start, depth = [], 0, 0
    for i, ch in enumerate(text):
        if ch in '([{': depth += 1
        elif ch in ')]}': depth = max(0, depth - 1)
        elif ch in '.!?' and depth == 0 and i + 1 < len(text) and text[i + 1] == ' ':
            nxt = text[i + 2:i + 3]
            if not nxt or not (nxt.isupper() or nxt.isdigit() or nxt in '"\'(['):
                continue
            word = re.search(r'([A-Za-z.]+)$', text[start:i])
            if ch == '.' and word and word.group(1).rstrip('.') in NO_SPLIT:
                continue
            if ch == '.' and re.search(r'(?:^|[\s(])[A-Za-z]$', text[start:i]):  # initials "J. Smith", "v. 2019"
                continue
            pieces.append(text[start:i + 1].strip()); start = i + 2
    tail = text[start:].strip()
    if tail: pieces.append(tail)
    return pieces


def is_fragment(sentence):
    """Number/citation/xref crumbs: fewer than three real words."""
    return len(WORD.findall(sentence)) < 3


def clean_heading(title):
    t = NUMBERING.sub('', title or '').strip(' .:-')
    return t if re.search(r'[A-Za-z]{2,}', t) and t != '[untitled]' else ''


def candidates(clean, tokenizer, max_piece=96):
    """Source-ordered content passages. Headings are not candidates; they are attached to bound
    content at packing time. Fragments are merged into a neighbour, never deleted."""
    out, dropped = [], []
    for bi, b in enumerate(clean['blocks']):
        if b['kind'] == 'heading':
            continue
        sents = split_sentences(b['text'])
        merged = []
        for s in sents:
            if merged and is_fragment(s):
                merged[-1] = merged[-1] + ' ' + s
            else:
                merged.append(s)
        if len(merged) > 1 and is_fragment(merged[0]):
            merged[1] = merged[0] + ' ' + merged[1]; merged = merged[1:]
        heading = clean_heading(b['sections'][-1]) if b['sections'] else ''
        if len(merged) == 1 and is_fragment(merged[0]):
            # A stand-alone crumb ("2.1.", "]).", "Study flow.") is never a candidate (TD-008).
            dropped.append({'block': bi, 'text': merged[0]}); continue
        for si, s in enumerate(merged):
            ids = tokenizer.encode(s, add_special_tokens=False)
            parts = [s]
            if len(ids) > max_piece:
                # Even token windows (no tiny tails), cut back to the previous space; characters preserved.
                offsets = tokenizer(s, add_special_tokens=False, return_offsets_mapping=True)['offset_mapping']
                n = -(-len(ids) // max_piece); size = -(-len(ids) // n)
                parts, cs = [], 0
                for k in range(1, n):
                    ce = offsets[k * size - 1][1]
                    sp = s.rfind(' ', cs + 1, ce + 1)
                    ce = sp if sp > cs else ce
                    parts.append(s[cs:ce].strip()); cs = ce
                parts.append(s[cs:].strip())
            for pi, part in enumerate(parts):
                out.append({'id': f'b{bi}:s{si}:p{pi}', 'block': bi, 'sentence': si, 'piece': pi,
                            'source_path': b['source_path'], 'kind': b['kind'], 'text': part,
                            'section': section_type(b['sections']), 'heading': heading,
                            'lead': si == 0 and pi == 0, 'fragment': is_fragment(part),
                            'anaphoric': pi == 0 and bool(ANAPHORA.match(part)), 'pieces': len(parts),
                            'tokens': len(tokenizer.encode(part, add_special_tokens=False))})
    candidates.dropped = dropped
    return out


# ---------------------------------------------------------------- abbreviation glossary
def _sh_long_form(words, abbr):
    """Schwartz-Hearst style: match abbreviation characters right-to-left in preceding words."""
    letters = [c.lower() for c in abbr if c.isalnum()]
    if len(letters) < 2: return None
    window = words[-min(len(words), len(letters) + 5):]
    text = ' '.join(window).lower()
    li, ti = len(letters) - 1, len(text) - 1
    while li >= 0:
        while ti >= 0 and (text[ti] != letters[li] or (li == 0 and ti > 0 and text[ti - 1].isalnum())):
            ti -= 1
        if ti < 0: return None
        li -= 1; ti -= 1
    start = text.rfind(' ', 0, ti + 1) + 1
    long = ' '.join(window)[start:].strip(' ,;:')
    return long if len(long) > len(abbr) and long.lower() != abbr.lower() else None


def definitions(clean):
    """First 'long form (ABBR)' definition per abbreviation in the clean body, source order."""
    found = {}
    for b in clean['blocks']:
        for m in re.finditer(r'\(([A-Za-z][A-Za-z0-9+\-]{1,9})\)', b['text']):
            abbr = m.group(1)
            if abbr in found or sum(ch.isupper() for ch in abbr) < 2 and not re.fullmatch(r'[A-Z][a-z]?[A-Z0-9].*', abbr): continue
            words = b['text'][:m.start()].split()
            long = _sh_long_form(words, abbr)
            if long: found[abbr] = long
    return found


def used_abbreviations(texts):
    """Tokens with >=2 capitals (ROT in 'ROT-induced', HCs -> HC); hyphens split tokens."""
    out = Counter()
    for t in texts:
        for tok in TOKEN.findall(t):
            if 2 <= len(tok) <= 10 and sum(c.isupper() for c in tok) >= 2:
                out[tok[:-1] if tok.endswith('s') and tok[:-1].isupper() else tok] += 1
    return out


# ---------------------------------------------------------------- representations
class Packer:
    def __init__(self, items, tokenizer, prompt=PROMPT):
        self.items, self.tok, self.prompt = items, tokenizer, prompt

    def lines(self, chosen, glossary=()):
        out = (['Abbreviations: ' + '; '.join(f'{a} = {d}' for a, d in glossary)] if glossary else [])
        last = None
        for i in sorted(chosen):
            p = self.items[i]
            if p['heading'] and p['heading'] != last:
                out.append(p['heading'] + ':')
            last = p['heading']
            out.append(p['text'])
        return out

    def text(self, chosen, glossary=()):
        return self.prompt + '\n'.join(self.lines(chosen, glossary))

    def count(self, chosen, glossary=()):
        return len(self.tok.encode(self.text(chosen, glossary), add_special_tokens=True))


def rmain_v2(items, tokenizer, limit=512, quotas=None, locked=(), locked_glossary=(), defs=None,
             glossary_reserve=40, prompt=PROMPT):
    """Section-quota selection, version 2 (TD-008). Deterministic and target-blind.

    Order inside each section: paragraph-lead round robin (k-th sentence of each paragraph, k=0,1,..)
    so the selection spreads over Results/Methods paragraphs; the packed text is in source order.
    A sentence opening with an anaphor is one unit with its preceding sentence in the same paragraph.
    Abbreviations used but not defined in the selected text get a glossary line built from their
    first in-article definition. `locked` (the 512 selection) is kept: 1024 is a superset of 512.
    """
    quotas = quotas or {'introduction': .15, 'methods': .25, 'results': .40, 'discussion': .20, 'other': 0}
    defs = defs or {}
    pk = Packer(items, tokenizer, prompt)
    chosen = set(locked); glossary = list(locked_glossary)
    sentence_members = defaultdict(list)
    for j, q in enumerate(items): sentence_members[(q['block'], q['sentence'])].append(j)
    state = {'reserve': glossary_reserve if defs and not locked_glossary else 0}
    state['count'] = pk.count(chosen, glossary)

    def unit(i):
        p = items[i]
        own = sentence_members[(p['block'], p['sentence'])]
        whole = sum(items[j]['tokens'] for j in own) <= 2 * max(items[j]['tokens'] for j in own) + 8
        own = own if whole else [i]  # sentences up to ~two windows stay atomic
        first = items[own[0]]
        prev = (sentence_members.get((p['block'], p['sentence'] - 1), [])
                if first['anaphoric'] and p['sentence'] > 0 else [])
        return prev + own

    prose = ('paragraph', 'text', 'list_item')

    def rank(category, kinds=prose):
        pool = [i for i, p in enumerate(items) if p['section'] == category and p['kind'] in kinds
                and not p['fragment'] and p['piece'] == 0]
        return sorted(pool, key=lambda i: (items[i]['sentence'], items[i]['piece'], items[i]['block']))

    spent = Counter()
    for i in chosen: spent[items[i]['section']] += items[i]['tokens']
    available = max(0, limit - pk.count(set()) - state['reserve'])

    def try_add(i, category=None, cap=None):
        members = [j for j in unit(i) if j not in chosen]
        if not members: return False
        cost = sum(items[j]['tokens'] for j in members)
        if cap is not None and spent[category] + cost > cap: return False
        ceiling = limit - state['reserve']
        if state['count'] + cost - 2 > ceiling: return False  # cheap exact-safe reject
        n = pk.count(chosen | set(members), glossary)
        if n > ceiling: return False
        chosen.update(members); state['count'] = n
        for j in members: spent[items[j]['section']] += items[j]['tokens']
        return True

    def extend_glossary():
        nonlocal glossary
        sel = [items[i]['text'] for i in chosen]
        used = used_abbreviations(sel)
        inside = {a for a in used if any(f'({a})' in t for t in sel)}
        for abbr, _ in sorted(used.items(), key=lambda x: (-x[1], x[0])):
            if abbr in defs and abbr not in inside and all(abbr != a for a, _ in glossary):
                trial = glossary + [(abbr, defs[abbr])]
                n = pk.count(chosen, trial)
                if n <= limit: glossary = trial; state['count'] = n

    for category in CATEGORY_ORDER:
        cap = int(available * quotas.get(category, 0))
        if cap > 0:
            for i in rank(category): try_add(i, category, cap)
    if defs and not locked_glossary:
        state['reserve'] = 0; extend_glossary()
    # Fill: prose round robin Results -> Methods -> Discussion -> Introduction -> other, then
    # figure captions and tables in the same order. Merged crumbs are never stand-alone candidates.
    floats = ('figure_caption', 'table')
    for i in [i for c in CATEGORY_ORDER for i in rank(c)] + [i for c in CATEGORY_ORDER for i in rank(c, floats)]:
        try_add(i)
    if defs and locked_glossary:
        extend_glossary()
    text = pk.text(chosen, glossary)
    ids = tokenizer.encode(text, add_special_tokens=True)
    if len(ids) > limit: raise AssertionError('R-main v2 over budget')
    if not set(locked) <= chosen or list(locked_glossary) != glossary[:len(locked_glossary)]:
        raise AssertionError('1024 input must contain the locked 512 selection')
    order = sorted(chosen); sel = [items[i]['text'] for i in order]
    used = used_abbreviations(sel)
    undefined = sorted(a for a in used if a in defs and a not in {g for g, _ in glossary} and not any(f'({a})' in t for t in sel))
    return {'method': 'rmain-v2', 'budget': limit, 'input_text': text, 'input_ids': ids, 'token_count': len(ids),
            'passage_ids': [items[i]['id'] for i in order], 'source_paths': [items[i]['source_path'] for i in order],
            'source_lines': pk.lines(chosen, glossary), 'glossary': glossary,
            'section_tokens': {c: sum(items[i]['tokens'] for i in order if items[i]['section'] == c) for c in CATEGORY_ORDER},
            'unresolved_anaphora': [items[i]['id'] for i in order if items[i]['anaphoric'] and items[i]['sentence'] == 0],
            'undefined_abbreviations_with_definition': undefined, 'partial_last_passage': False}


def ralt_lead(items, tokenizer, limit=512, prompt=PROMPT):
    """Equal-budget lead truncation over the same cleaned stream (headings bound, no glossary)."""
    pk = Packer(items, tokenizer, prompt)
    everything = set(range(len(items)))
    ids = tokenizer.encode(pk.text(everything), add_special_tokens=True)
    truncated = len(ids) > limit
    if truncated: ids = ids[:limit - 1] + [tokenizer.eos_token_id]
    used, size = [], len(tokenizer.encode(prompt, add_special_tokens=False))
    for i, p in enumerate(items):
        used.append(i); size += p['tokens'] + 1
        if size >= limit: break
    return {'method': 'ralt-lead', 'budget': limit, 'input_text': tokenizer.decode(ids, skip_special_tokens=True),
            'input_ids': ids, 'token_count': len(ids), 'passage_ids': [items[i]['id'] for i in used],
            'source_paths': [items[i]['source_path'] for i in used], 'partial_last_passage': truncated,
            'warnings': ['explicit_head_truncation'] if truncated else []}


def qwen_inputs(items, rep512, tokenizer, limit=4096):
    """L0: exactly the R-main v2 512 lines; L1: same lines kept, extended in source order to <=limit."""
    def chat(body):
        return tokenizer.apply_chat_template([{'role': 'system', 'content': QWEN_SYSTEM}, {'role': 'user', 'content': body}],
                                             tokenize=False, add_generation_prompt=True)
    l0_body = '\n'.join(rep512['source_lines'])
    l0 = chat(l0_body)
    if len(tokenizer.encode(l0)) > limit: raise ValueError('L0 exceeds Qwen context limit')
    chosen = {i for i, p in enumerate(items) if p['id'] in set(rep512['passage_ids'])}
    gloss = rep512['glossary']; pk = Packer(items, tokenizer, '')
    def body(ch): return '\n'.join(pk.lines(ch, gloss))
    current = len(tokenizer.encode(chat(body(chosen))))
    for i in range(len(items)):
        if i in chosen: continue
        cost = len(tokenizer.encode('\n' + items[i]['text'], add_special_tokens=False))
        if current + cost - 3 > limit: continue  # cheap exact-safe reject; exact count below
        n = len(tokenizer.encode(chat(body(chosen | {i}))))
        if n <= limit: chosen.add(i); current = n
    l1 = chat(body(chosen))
    return ({'text': l0, 'tokens': len(tokenizer.encode(l0)), 'passage_ids': rep512['passage_ids']},
            {'text': l1, 'tokens': len(tokenizer.encode(l1)), 'passage_ids': [items[i]['id'] for i in sorted(chosen)]})


# ---------------------------------------------------------------- targets
def target_text(structured):
    """Published abstract sections in order; labels kept once as published ("LABEL: text")."""
    return re.sub(r'\s+', ' ', ' '.join((p['label'] + ': ' if p.get('label') else '') + p['text'] for p in structured)).strip()


def strip_labels(text, labels):
    """Secondary scoring variant: remove known published section labels (both sides)."""
    for lab in sorted(labels, key=len, reverse=True):
        text = re.sub(r'(?:(?<=\s)|^)' + re.escape(lab) + r'\s*:\s*', '', text, flags=re.I)
    return re.sub(r'\s+', ' ', text).strip()


def target_ids(text, tokenizer):
    ids = tokenizer(text, add_special_tokens=True)['input_ids']
    if ids.count(tokenizer.eos_token_id) != 1 or ids[-1] != tokenizer.eos_token_id:
        raise ValueError('Target must end with exactly one EOS')
    return ids


def quantiles(values, ps=(.5, .9, .95, .99)):
    v = sorted(values); out = {}
    for p in ps:
        pos = p * (len(v) - 1); lo = int(pos); hi = min(lo + 1, len(v) - 1)
        out[f'p{int(p * 100)}'] = v[lo] + (v[hi] - v[lo]) * (pos - lo)
    out.update(min=v[0], max=v[-1], n=len(v)); return out


# ---------------------------------------------------------------- splits
def near_duplicate_edges(meta, title_threshold=.8, abstract_threshold=.5):
    """Title token Jaccard and abstract word-5-gram Jaccard (v4: title/abstract similarity)."""
    def toks(s): return set(re.findall(r'[a-z0-9]+', s.lower()))
    def grams(s, n=5):
        w = re.findall(r'[a-z0-9]+', s.lower()); return {tuple(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}
    keys = sorted(meta); T = {k: toks(meta[k]['title']) for k in keys}; A = {k: grams(meta[k]['abstract']) for k in keys}
    edges, worst = [], (0, 0, None)
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            tj = len(T[a] & T[b]) / max(1, len(T[a] | T[b])); aj = len(A[a] & A[b]) / max(1, len(A[a] | A[b]))
            worst = max(worst, (tj, aj, (a, b)))
            if tj >= title_threshold or aj >= abstract_threshold: edges.append((a, b, round(tj, 3), round(aj, 3)))
    return edges, {'max_title_jaccard_pair': worst}


def groups_from(meta, edges):
    parent = {k: k for k in meta}
    def find(x):
        while parent[x] != x: parent[x] = parent[parent[x]]; x = parent[x]
        return x
    by_family = defaultdict(list)
    for k, m in meta.items(): by_family[m['family']].append(k)
    for ks in by_family.values():
        for k in ks[1:]: parent[find(k)] = find(ks[0])
    for a, b, *_ in edges: parent[find(a)] = find(b)
    groups = defaultdict(list)
    for k in meta: groups[find(k)].append(k)
    return sorted((sorted(v) for v in groups.values()), key=lambda g: g[0])


def assign_folds(groups, meta, k=5, seed=2026):
    """Group-preserving folds with soft balance on year, body-length tertile and study class."""
    rng = random.Random(seed); order = groups[:]; rng.shuffle(order)
    order.sort(key=len, reverse=True)  # stable: big groups first, ties in shuffled order
    target = sum(map(len, groups)) / k
    folds = [[] for _ in range(k)]; strata = [Counter() for _ in range(k)]
    totals = Counter(s for g in groups for p in g for s in meta[p]['strata'])
    for g in order:
        gs = Counter(s for p in g for s in meta[p]['strata'])
        def cost(f):
            # increase in squared deviation from the per-fold targets (size weighted above strata)
            n = len(folds[f])
            size = ((n + len(g) - target) ** 2 - (n - target) ** 2) * 10
            bal = sum((strata[f][s] + c - totals[s] / k) ** 2 - (strata[f][s] - totals[s] / k) ** 2 for s, c in gs.items())
            return (size + bal, f)
        f = min(range(k), key=cost)
        folds[f].extend(g); strata[f].update(gs)
    return [sorted(f) for f in folds]


def inner_validation(train_groups, meta, seed, size=24):
    rng = random.Random(seed); order = train_groups[:]; rng.shuffle(order)
    val = []
    for g in order:
        if len(val) + len(g) <= size: val.extend(g)
        if len(val) == size: break
    return sorted(val)


def qwen_subset(test, meta, seed, n=10):
    rng = random.Random(seed); cells = defaultdict(list)
    for p in sorted(test): cells[(meta[p]['year'], meta[p]['length_bin'])].append(p)
    for c in cells.values(): rng.shuffle(c)
    keys = sorted(cells); chosen = []
    while len(chosen) < n and any(cells.values()):
        for c in keys:
            if cells[c] and len(chosen) < n: chosen.append(cells[c].pop())
    return sorted(chosen)


def make_splits(meta, config):
    edges, diag = near_duplicate_edges(meta, **config['near_duplicate'])
    groups = groups_from(meta, edges)
    folds = assign_folds(groups, meta, config['folds'], config['split_seed'])
    gid = {p: i for i, g in enumerate(groups) for p in g}
    out = []
    for k, test in enumerate(folds):
        test_set = set(test)
        train_groups = [g for g in groups if not set(g) & test_set]
        fold = k + 1  # folds are numbered 1..5; inner seed = split seed + fold
        val = inner_validation(train_groups, meta, config['split_seed'] + fold, config['inner_validation_size'])
        train = sorted(p for g in train_groups for p in g if p not in set(val))
        out.append({'fold': fold, 'train': train, 'validation': val, 'test': sorted(test),
                    'qwen_subset': qwen_subset(test, meta, config['split_seed'] + 100 + fold)})
    for f in out:
        groups_of = lambda ids: {gid[p] for p in ids}
        a, b, c = groups_of(f['train']), groups_of(f['validation']), groups_of(f['test'])
        if a & b or a & c or b & c: raise AssertionError('Group leakage across train/validation/test')
    tests = [p for f in out for p in f['test']]
    if sorted(tests) != sorted(meta) or len(set(tests)) != len(meta): raise AssertionError('Each PMID must be tested once')
    body = {'split_seed': config['split_seed'], 'folds': out, 'groups': groups, 'near_duplicate_edges': edges,
            'near_duplicate_diagnostic': diag, 'balance_keys': ['year', 'length_bin', 'study_class']}
    body['split_sha256'] = sha_json({'split_seed': body['split_seed'], 'folds': out})
    return body


# ---------------------------------------------------------------- extractive baselines
def extractive(items, n=3):
    pool = [i for i, p in enumerate(items) if p['kind'] in ('paragraph', 'text', 'list_item') and not p['fragment'] and p['piece'] == 0]
    lead = pool[:n]
    ranked = lexical_rank([items[i] for i in pool]) if pool else []
    textrank = sorted(pool[j] for j in ranked[:n])
    join = lambda ix: ' '.join(items[i]['text'] for i in ix)
    return ({'system': 'E0', 'text': join(lead), 'passage_ids': [items[i]['id'] for i in lead]},
            {'system': 'E1', 'text': join(textrank), 'passage_ids': [items[i]['id'] for i in textrank]})


# ---------------------------------------------------------------- preparation
def tokenizer_from(config, key, assets):
    from transformers import AutoTokenizer
    m = config['models'][key]
    path = Path(assets) / m['repo'].replace('/', '--') / m['revision']
    return AutoTokenizer.from_pretrained(path, local_files_only=True, trust_remote_code=False)


def prepare(config, out, assets, root=ROOT, pilot_only=False):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    clean_dir = root / config['clean_source']['dir']
    for name, h in config['clean_source']['sha256'].items():
        if digest(clean_dir / name) != h: raise ValueError(f'Plan 004 clean source hash mismatch: {name}')
    manifest = load_json(root / config['source_manifest'])['corpus_release']
    role_ids = {r: set(manifest[r + '_pmids']) for r in ('main', 'pilot')}
    if (len(role_ids['main']), len(role_ids['pilot']), len(manifest['accepted_reserve_pmids'])) != (300, 10, 7):
        raise ValueError('Frozen 300/10/7 contract violated')
    if role_ids['main'] & set(manifest['accepted_reserve_pmids']) or role_ids['pilot'] & set(manifest['accepted_reserve_pmids']):
        raise ValueError('Reserve overlaps main/pilot')
    flan = tokenizer_from(config, 'flan', assets); qwen = tokenizer_from(config, 'qwen', assets)
    rep = config['representation']
    meta, examples, reps, qwen_rows, extract, targets = {}, [], [], [], [], {}
    all_labels = set()
    roles = ('pilot',) if pilot_only else ('pilot', 'main')
    for role in roles:
        entry = manifest['artifacts'][role]; src = root / portable(entry['path'])
        if digest(src) != entry['sha256']: raise ValueError(f'{role}: Plan 003 source hash mismatch')
        for r in records(src):
            pmid = r['metadata']['pmid']
            sa = r['reference_target']['structured_abstract']
            all_labels.update(p['label'] for p in sa if p.get('label'))
            targets[pmid] = {'pmid': pmid, 'role': role, 'text': target_text(sa), 'title': r['metadata']['title'],
                             'year': r['source'].get('publication_year_stratum')}
    for role in roles:
        for c in records(clean_dir / f'{role}_clean.jsonl'):
            pmid = c['pmid']
            if pmid not in role_ids[role]: raise ValueError('Unexpected clean PMID')
            items = candidates(c, flan, rep['max_passage_tokens']); defs = definitions(c)
            r512 = rmain_v2(items, flan, 512, rep['section_quotas'], defs=defs, glossary_reserve=rep['glossary_reserve_tokens'])
            r1024 = rmain_v2(items, flan, 1024, rep['section_quotas'], locked={i for i, p in enumerate(items) if p['id'] in set(r512['passage_ids'])},
                             locked_glossary=r512['glossary'], defs=defs)
            a512, a1024 = ralt_lead(items, flan, 512), ralt_lead(items, flan, 1024)
            for name, x in (('rmain512', r512), ('rmain1024', r1024), ('ralt512', a512), ('ralt1024', a1024)):
                reps.append({'pmid': pmid, 'role': role, 'name': name, **x})
            l0, l1 = qwen_inputs(items, r512, qwen, config['qwen']['context_tokens'])
            qwen_rows.append({'pmid': pmid, 'role': role, 'L0': l0, 'L1': l1})
            e0, e1 = extractive(items)
            extract += [{'pmid': pmid, 'role': role, **e0}, {'pmid': pmid, 'role': role, **e1}]
            body_tokens = sum(p['tokens'] for p in items)
            meta[pmid] = {'role': role, 'family': c['family'].get('group_id', 'study-' + pmid), 'title': targets[pmid]['title'],
                          'year': targets[pmid]['year'], 'body_tokens': body_tokens, 'study_class': c['study_class'],
                          'candidate_passages': len(items)}
    for pmid, t in targets.items():
        t['label_ids'] = target_ids(t['text'], flan); t['target_tokens'] = len(t['label_ids'])
        t['text_unlabeled'] = strip_labels(t['text'], all_labels)
    main = sorted(p for p in meta if meta[p]['role'] == 'main')
    splits = None
    if not pilot_only:
        cuts = sorted(meta[p]['body_tokens'] for p in main); t1, t2 = cuts[len(cuts) // 3], cuts[2 * len(cuts) // 3]
        smeta = {}
        for p in main:
            m = meta[p]; m['length_bin'] = 0 if m['body_tokens'] < t1 else 1 if m['body_tokens'] < t2 else 2
            cls = m['study_class'] if m['study_class'] in ('clinical', 'preclinical_basic') else 'other_or_unknown'
            smeta[p] = {**m, 'abstract': targets[p]['text'], 'strata': [f'y{m["year"]}', f'l{m["length_bin"]}', f'c{cls}']}
        splits = make_splits(smeta, config['splits'])
        for f in splits['folds']:
            f['target_profile_train'] = quantiles([targets[p]['target_tokens'] for p in f['train']])
            f['train_target_cap'] = max(targets[p]['target_tokens'] for p in f['train'])
            over = [p for p in f['validation'] + f['test'] if targets[p]['target_tokens'] > f['train_target_cap']]
            f['eval_targets_longer_than_train_max'] = len(over)  # kept untruncated; counted only
        hard = config['training']['hard_target_cap']
        if any(f['train_target_cap'] > hard for f in splits['folds']):
            raise ValueError('A train target exceeds the hard cap: stop and request an explicit revision')
        write_json(out / 'splits.json', splits)
    def dump(name, rows):
        with (out / name).open('w', encoding='utf8') as f:
            for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    dump('representations.jsonl', reps); dump('targets.jsonl', targets.values()); dump('qwen_inputs.jsonl', qwen_rows)
    dump('extractive.jsonl', extract)
    write_json(out / 'meta.json', {'labels': sorted(all_labels), 'records': meta})
    summary = {'schema': 'plan005-data-v1', 'pilot_only': pilot_only, 'counts': Counter(m['role'] for m in meta.values()),
               'representation_version': rep['version'], 'flan_revision': config['models']['flan']['revision'],
               'qwen_revision': config['models']['qwen']['revision'], 'main_targets_used_for_selection': False,
               'split_sha256': splits['split_sha256'] if splits else None,
               'max_tokens': {n: max(r['token_count'] for r in reps if r['name'] == n) for n in ('rmain512', 'rmain1024', 'ralt512', 'ralt1024')},
               'qwen_max_tokens': {k: max(q[k]['tokens'] for q in qwen_rows) for k in ('L0', 'L1')},
               'target_profile_main': quantiles([targets[p]['target_tokens'] for p in main]) if main else None,
               'implementation_sha256': {f: digest(root / f) for f in ('src/task_a_data.py', 'src/document_representation.py', 'uv.lock')}}
    summary['artifact_sha256'] = {f.name: digest(f) for f in sorted(out.iterdir()) if f.suffix in ('.jsonl', '.json') and f.name != 'preparation.json'}
    write_json(out / 'preparation.json', summary)
    return summary


BUNDLE_FILES = ('representations.jsonl', 'targets.jsonl', 'qwen_inputs.jsonl', 'extractive.jsonl', 'meta.json',
                'splits.json', 'preparation.json')


def bundle(out, name):
    out = Path(out); path = out / name
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in BUNDLE_FILES:
            info = zipfile.ZipInfo(f, date_time=(2026, 12, 13, 0, 0, 0)); info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, (out / f).read_bytes())
    return {'filename': name, 'sha256': digest(path), 'bytes': path.stat().st_size}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--config', default='configs/plan005_task_a.json')
    p.add_argument('--output', default='data/processed/plan005')
    p.add_argument('--assets', default='runs/plan004/workspace/assets')
    p.add_argument('--bundle', action='store_true', help='write the Colab input ZIP and record its hash in the config')
    a = p.parse_args(); config = load_json(a.config)
    summary = prepare(config, a.output, a.assets)
    if a.bundle:
        config['colab_input_bundle'] = bundle(a.output, config['colab_input_bundle']['filename'])
        write_json(a.config, config)
    print(json.dumps({k: summary[k] for k in ('counts', 'split_sha256', 'max_tokens', 'qwen_max_tokens', 'target_profile_main')}, ensure_ascii=False))


if __name__ == '__main__':
    main()
