"""Immutable Plan003 sources -> traced clean blocks and target-blind selections.

No network, model inference or corpus acceptance decisions in this module.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
TARGET_TAGS = {'abstract', 'trans-abstract', 'kwd-group', 'kwd'}
SECONDARY = {'ref-list', 'ack', 'funding-group', 'funding-statement', 'bio', 'sub-article',
             'response', 'permissions', 'copyright-statement', 'related-article'}
TARGET_NAMES = {'abstract', 'author summary', 'lay summary', 'plain language summary',
                'highlights', 'graphical abstract', 'translated abstract', 'keywords'}
SPACE = re.compile(r'\s+')


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda: f.read(1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()


def write_json(path, value):
    p = Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + '.tmp')
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    tmp.replace(p)


def load_json(path):
    return json.loads(Path(path).read_text(encoding='utf8'))


def portable(path):
    return Path(str(path).replace('\\', '/'))


def walk(n):
    yield n
    for c in n.get('children', []):
        yield from walk(c)


def plain(n):
    return n.get('text', '') + ''.join(plain(c) + c.get('tail', '') for c in n.get('children', []))


def norm(text):
    return SPACE.sub(' ', text).strip()


def under(path, roots):
    return any(path == r or path.startswith(r + '/') for r in roots)


def exclusion_paths(record):
    x = record['future_input_exclusions']
    paths = set(x.get('B_source_paths', []) + x.get('explicit_third_party_component_paths', []))
    paths.update(n['path'] for n in x.get('all_isolated_targets', []))
    return paths


class Serializer:
    """One traversal, with component de-duplication and per-block source paths."""
    def __init__(self, excluded):
        self.excluded = set(excluded)
        self.warnings = []
        self.seen = set()
        self.blocks = []
        self.sections = []

    def forbidden(self, n):
        if under(n['path'], self.excluded):
            return True
        if any('/'+t+'[' in n['path'] for t in TARGET_TAGS | SECONDARY | {'supplementary-material'}):
            return True
        if n['tag'] in TARGET_TAGS | SECONDARY or n['tag'] in {'graphic', 'inline-graphic', 'media', 'supplementary-material'}:
            return True
        title = next((norm(plain(c)).lower().strip(' :.-') for c in n['children'] if c['tag'] == 'title'), '')
        role = norm(n.get('attributes', {}).get('sec-type', '').replace('-', ' ')).lower()
        return n['tag'] in {'sec', 'boxed-text'} and (title in TARGET_NAMES or role in TARGET_NAMES)

    def inline(self, n):
        if self.forbidden(n):
            return ''
        tag = n['tag']; children = n['children']
        if tag == 'alternatives':
            # Prefer structured content, never concatenate TeX, MathML and image alternatives.
            choice = next((c for t in ('math', 'table', 'tex-math') for c in children if c['tag'] == t), None)
            return self.inline(choice) if choice else ''
        if tag in {'math', 'mrow', 'mi', 'mn', 'mo', 'mtext', 'semantics'}:
            useful = [c for c in children if c['tag'] not in {'annotation', 'annotation-xml'}]
            return n['text'] + ''.join(self.inline(c) + c['tail'] for c in useful)
        if tag in {'mfrac', 'msub', 'msup', 'msubsup', 'msqrt', 'mroot'}:
            parts = [self.inline(c) for c in children]
            if tag == 'mfrac' and len(parts) == 2: return '(' + parts[0] + ')/(' + parts[1] + ')'
            if tag == 'msub' and len(parts) == 2: return parts[0] + '_(' + parts[1] + ')'
            if tag == 'msup' and len(parts) == 2: return parts[0] + '^(' + parts[1] + ')'
            if tag == 'msubsup' and len(parts) == 3: return parts[0] + '_(' + parts[1] + ')^(' + parts[2] + ')'
            if tag == 'msqrt': return 'sqrt(' + ''.join(parts) + ')'
        if tag == 'tex-math':
            self.warnings.append({'code': 'tex_preserved_unrendered', 'path': n['path']})
            return '[TeX: ' + plain(n) + ']'
        if tag.startswith('m') and 'MathML' in n.get('qualified_tag', ''):
            self.warnings.append({'code': 'complex_math_structure_preserved', 'path': n['path'], 'tag': tag})
            return '[' + tag + ' ' + n['text'] + ''.join(self.inline(c) + c['tail'] for c in children) + ']'
        text = n['text'] + ''.join(self.inline(c) + c['tail'] for c in children)
        if tag == 'sup': return '^(' + text + ')'
        if tag == 'sub': return '_(' + text + ')'
        if tag == 'xref': return '[' + text.strip() + ']'
        return text

    def add(self, n, kind, text):
        text = norm(text)
        if text and n['path'] not in self.seen:
            if '/list-item[' in n['path']:
                kind = 'list_item'; text = '- ' + text
            self.seen.add(n['path'])
            self.blocks.append({'block_id': n['path'], 'source_path': n.get('source_path',n['path']),
                                'source_node_path':n.get('source_node_path',n['path']),'source_field':n.get('source_field','content'),'kind': kind,
                                'sections': list(self.sections), 'text': text})

    def table(self, n):
        if self.forbidden(n) or n['path'] in self.seen: return
        # Exclusions may address a cell/caption, not only the containing table.
        allowed = [x for x in walk(n) if not under(x['path'], self.excluded)]
        caption = [self.inline(x) for x in n['children'] if x['tag'] in {'label', 'caption'}]
        rows = []
        for tr in (x for x in allowed if x['tag'] == 'tr'):
            cells = []
            for c in tr['children']:
                if c['tag'] not in {'td', 'th'}: continue
                if self.forbidden(c):
                    cells.append('[excluded cell]'); continue
                attrs = c['attributes']; spans = ''.join(f' {k}={attrs[k]}' for k in ('rowspan', 'colspan') if k in attrs)
                cells.append(f'{c["tag"]}{spans}: {norm(self.inline(c))}')
            rows.append(' | '.join(cells))
        foot = [self.inline(x) for x in n['children'] if x['tag'] == 'table-wrap-foot']
        if not rows:
            self.warnings.append({'code': 'table_no_machine_readable_cells', 'path': n['path']})
        self.add(n, 'table', '[Table ' + str(n.get('id') or n['path']) + '] ' + ' '.join(caption) +
                 ' ' + ' '.join(f'Row {i+1}: {r}' for i, r in enumerate(rows)) + ' Footnotes: ' + ' '.join(foot))

    def visit(self, n):
        if self.forbidden(n): return
        tag = n['tag']
        if tag == 'table-wrap':
            self.table(n); return
        if tag == 'fig':
            for c in n['children']:
                if c['tag'] == 'caption' and not self.forbidden(c): self.add(c, 'figure_caption', self.inline(c))
            return
        if tag == 'sec':
            title = next((norm(self.inline(c)) for c in n['children'] if c['tag'] == 'title'), '')
            self.sections.append(title or '[untitled]')
            for c in n['children']:
                self.visit(c)
                if norm(c['tail']): self.tail(c,n)
            self.sections.pop(); return
        if tag in {'p', 'title', 'disp-formula', 'statement', 'verse-line', 'preformat'}:
            # Embedded floats/targets have their own blocks; preserve surrounding mixed text.
            floats = [c for c in walk(n) if c is not n and c['tag'] in {'table-wrap', 'fig'}]
            if floats:
                pending='';part=0
                for kind,value in self.mixed_events(n):
                    if kind=='text':pending+=value
                    else:
                        self.add(dict(n,path=n['path']+f'/segment[{part}]',source_path=n['path']),'paragraph',pending)
                        pending='';part+=1;self.visit(value)
                self.add(dict(n,path=n['path']+f'/segment[{part}]',source_path=n['path']),'paragraph',pending)
            else:self.add(n, 'heading' if tag == 'title' else 'paragraph', self.inline(n))
            return
        if norm(n['text']): self.add(dict(n, path=n['path'] + '/text'), 'text', n['text'])
        for c in n['children']:
            self.visit(c)
            if norm(c['tail']): self.tail(c,n)

    def tail(self,child,parent):
        # Tail is following text owned lexically by the child, outside its subtree.
        n=dict(child,path=parent['path']+'/tail-after-'+child['path'].rsplit('/',1)[-1],
               source_path=parent['path'],source_node_path=child['path'],source_field='tail')
        self.add(n,'text',child['tail'])

    def inline_without_floats(self, n):
        if n['tag'] in {'table-wrap', 'fig'} or self.forbidden(n): return ''
        if any(c['tag'] in {'table-wrap', 'fig'} for c in walk(n) if c is not n):
            return n['text'] + ''.join(self.inline_without_floats(c) + c['tail'] for c in n['children'])
        return self.inline(n)

    def mixed_events(self,n):
        if self.forbidden(n):return
        yield 'text',n['text']
        for c in n['children']:
            if c['tag'] in {'table-wrap','fig'}:yield 'float',c
            elif any(x['tag'] in {'table-wrap','fig'} for x in walk(c)):
                yield from self.mixed_events(c)
            else:yield 'text',self.inline(c)
            yield 'text',c['tail']


def clean_record(record):
    """Does not inspect the abstract for overlap, selection or study-class inference."""
    s = Serializer(exclusion_paths(record)); j = record['structured_jats']
    s.visit(j['body'])
    # Main-article floats can be outside body. Sub-article scope never contributes.
    for t in j['tables']:
        if t.get('scope', 'main_article') != 'main_article' or '/sub-article[' in t['path']: continue
        s.table(t['node'])
    for f in j['figures']:
        if f.get('scope', 'main_article') == 'main_article' and '/sub-article[' not in f['path']:
            s.visit(f['node'])
    family = record['qc'].get('family_screen', {})
    known_class = record['qc'].get('scientific_review', {}).get('study_class')
    known_class = {'clinical_human':'clinical','preclinical_or_basic':'preclinical_basic','mixed_human_preclinical':'mixed'}.get(known_class,known_class)
    study_class=known_class or 'unknown';basis='existing_QC' if known_class else 'insufficient_existing_evidence';class_paths=[]
    if not known_class:
        methods=[b for b in s.blocks if section_type(b['sections'])=='methods']
        method_text=' '.join(b['text'] for b in methods)
        animal=bool(re.search(r'\b(mice|rats|zebrafish|SH-SY5Y|cell line|murine)\b',method_text,re.I))
        clinical=bool(re.search(r'\b(recruited|enrolled|prospective clinical trial)\b',method_text,re.I) and re.search(r'\b(patients|participants|subjects)\b',method_text,re.I))
        computational=bool(re.search(r'\b(machine learning|deep learning|support vector machine|convolutional neural|in silico)\b',method_text,re.I))
        if sum((animal,clinical,computational))==1:
            study_class='preclinical_basic' if animal else 'clinical' if clinical else 'computational'
            basis='provisional_explicit_Methods_cues_not_expert_annotation';class_paths=[b['source_path'] for b in methods]
        # Mixed/weak evidence is deliberately unknown, not forced into a class.
    nodes=[j['body']]+[x['node'] for x in j['tables']+j['figures']]+([j['front']] if j['front'] else [])
    locatable={n['path'] for tree in nodes for n in walk(tree)}
    mandatory=set(record['future_input_exclusions'].get('B_source_paths',[])+record['future_input_exclusions'].get('explicit_third_party_component_paths',[]))
    missing=mandatory-locatable
    if missing:s.warnings.append({'code':'unlocatable_mandatory_exclusion','paths':sorted(missing)})
    s.warnings=list({json.dumps(w,sort_keys=True):w for w in s.warnings}.values())
    return {'schema_version': 'plan004-clean-v1', 'pmid': record['metadata']['pmid'],
            'pmcid': record['metadata']['pmcid'], 'subset_role': record['subset_role'],
            'raw_sha256': record['source']['raw_sha256'], 'source_container_article_index': record['source']['container_article_index'],
            'blocks': s.blocks, 'excluded_paths': sorted(s.excluded), 'warnings': s.warnings,
            'study_class':study_class,'study_class_basis':basis,'study_class_source_paths':class_paths,
            'family':family,'clean_source_ready':bool(s.blocks) and not missing,
            'model_input_ready':False,'readiness_scope':'common_source; generator-specific inputs are separate representations', 'images_used':False}


def sources(config, root=ROOT):
    manifest = load_json(root / config['source_manifest'])['corpus_release']
    roles = [manifest[k] for k in ('main_pmids', 'pilot_pmids', 'accepted_reserve_pmids')]
    if [len(x) for x in roles] != [300, 10, 7] or len(set(sum(roles, []))) != 317:
        raise ValueError('Frozen 300/10/7 ID contract violated')
    for role in ('main', 'pilot'):
        entry = manifest['artifacts'][role]; p = root / portable(entry['path'])
        if digest(p) != entry['sha256']: raise ValueError(f'{role}: source hash mismatch')
        yield role, p, entry, set(manifest[role + '_pmids'])


def prepare(config, output, root=ROOT):
    output = Path(output); output.mkdir(parents=True, exist_ok=True)
    summary = {'source_hashes': {}, 'subsets': {}, 'main_targets_read_for_selection': False}
    for role, path, entry, ids in sources(config, root):
        seen = set(); warning_counts = Counter(); class_counts = Counter(); words = []
        target_path = output / 'pilot_targets.jsonl'
        with path.open(encoding='utf8') as f, (output / f'{role}_clean.jsonl').open('w', encoding='utf8') as dst:
            target_out = target_path.open('w', encoding='utf8') if role == 'pilot' else None
            try:
                for line in f:
                    r = json.loads(line); item = clean_record(r); pmid = item['pmid']
                    if pmid in seen or pmid not in ids: raise ValueError('Duplicate/unexpected source PMID')
                    seen.add(pmid); dst.write(json.dumps(item, ensure_ascii=False) + '\n')
                    words.append(sum(len(b['text'].split()) for b in item['blocks']))
                    warning_counts.update(w['code'] for w in item['warnings']); class_counts[item['study_class']] += 1
                    if target_out:
                        target_out.write(json.dumps({'pmid': pmid, 'reference_target': r['reference_target'],
                                                     'raw_sha256': item['raw_sha256']}, ensure_ascii=False) + '\n')
            finally:
                if target_out: target_out.close()
        if seen != ids: raise ValueError('Incomplete source IDs')
        summary['source_hashes'][role] = entry['sha256']
        summary['subsets'][role] = {'n': len(seen), 'words_min': min(words), 'words_median': median(words),
                                    'words_max': max(words), 'warnings': dict(warning_counts), 'study_classes': dict(class_counts),
                                    'clean_sha256': digest(output / f'{role}_clean.jsonl')}
        if digest(path) != entry['sha256']: raise ValueError('Source mutated during preparation')
    write_json(output / 'preparation.json', summary)
    return summary


def section_type(names):
    text = ' '.join(names).lower()
    for name, pattern in [('results', r'results|findings'), ('methods', r'method|materials|participants|patients|experimental'),
                          ('discussion', r'discussion|conclu|interpretation'), ('introduction', r'intro|background|aim|objective')]:
        if re.search(pattern, text): return name
    return 'other'


def passages(clean, tokenizer, max_piece=192):
    """Shared, source-only candidates; overlong sentences have explicit token offsets."""
    result = []
    for b in clean['blocks']:
        for i, sentence in enumerate(re.split(r'(?<=[.!?])\s+(?=[A-Z0-9Α-Ωα-ω])', b['text'])):
            ids = tokenizer.encode(sentence, add_special_tokens=False)
            if len(ids)>max_piece:
                # Decoding token windows can drop <unk>/Unicode or normalize scientific text.
                # Offset maps preserve the original characters, even if a generator cannot encode them.
                offsets=tokenizer(sentence,add_special_tokens=False,return_offsets_mapping=True)['offset_mapping']
            char_start=0
            for start in range(0, len(ids), max_piece):
                char_end=len(sentence) if start+max_piece>=len(ids) else offsets[start+max_piece-1][1]
                part=sentence[char_start:char_end]
                result.append({'id': f'{b["block_id"]}#s{i}:t{start}', 'source_path': b['source_path'],
                               'text': part, 'section': section_type(b['sections']), 'kind': b['kind'],
                               'split': len(ids) > max_piece, 'source_token_start': start,
                               'sentence_char_start':char_start,'sentence_char_end':char_end})
                char_start=char_end
    return result


def lexical_rank(items):
    import numpy as np
    counts = [Counter(re.findall(r'\b\w+\b', p['text'].lower())) for p in items]
    n = len(items)
    if not n: return []
    matrix = np.zeros((n, n), dtype='float32')
    for i in range(n):
        for k in range(i):
            common = len(counts[i].keys() & counts[k].keys())
            matrix[i, k] = matrix[k, i] = common / max(1, __import__('math').log(1+sum(counts[i].values())) + __import__('math').log(1+sum(counts[k].values())))
    sums = matrix.sum(axis=1, keepdims=True)
    transition = np.divide(matrix, sums, out=np.full_like(matrix, 1/n), where=sums != 0)
    scores = np.full(n, 1/n)
    for _ in range(60):
        updated = .15/n + .85 * (transition.T @ scores)
        if np.max(np.abs(updated-scores)) < 1e-7: break
        scores = updated
    return sorted(range(n), key=lambda i: (-float(scores[i]), i))


def semantic_rank(items, encoder, encoder_tokenizer, mmr_weight=.7):
    import torch
    import numpy as np
    vectors = []; device = next(encoder.parameters()).device
    encoder.eval()
    # Identical text/pooling/window rule for BERT and BioBERT. No target query.
    with torch.inference_mode():
        windows=[]; owners=[]
        for owner,p in enumerate(items):
            ids = encoder_tokenizer.encode(p['text'], add_special_tokens=False)
            for start in range(0, len(ids), 510):
                windows.append(encoder_tokenizer.prepare_for_model(ids[start:start+510], truncation=False));owners.append(owner)
        pooled=[]
        for start in range(0,len(windows),16):
            batch=encoder_tokenizer.pad(windows[start:start+16],padding=True,return_tensors='pt')
            batch={k:v.to(device) for k,v in batch.items()}
            out=encoder(**batch).last_hidden_state
            mask=batch['attention_mask'].clone();lengths=mask.sum(1);mask[:,0]=0
            for row,length in enumerate(lengths):mask[row,int(length)-1]=0
            pooled.extend(((out*mask.unsqueeze(-1)).sum(1)/mask.sum(1).clamp_min(1).unsqueeze(-1)).cpu().numpy())
        for owner in range(len(items)):
            vectors.append(np.mean([p for p,o in zip(pooled,owners) if o==owner],axis=0))
    if not vectors: return []
    v = np.asarray(vectors); v /= np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-12)
    centroid = v.mean(0); centroid /= max(np.linalg.norm(centroid), 1e-12)
    rel = v @ centroid; chosen = []; remaining = set(range(len(v))); redundancy = np.zeros(len(v))
    while remaining:
        best = min(remaining, key=lambda i: (-(mmr_weight * rel[i] - (1-mmr_weight) * redundancy[i]), i))
        chosen.append(best); remaining.remove(best); redundancy = np.maximum(redundancy, v @ v[best])
    return chosen


def select(items, tokenizer, method, limit=512, ranked=None, section_weights=None):
    prompt = 'Summarize the scientific article as an abstract: '
    def pack(indices):
        indices = sorted(indices)
        return prompt + '\n'.join(items[i]['text'] for i in indices)
    def count(text): return len(tokenizer.encode(text, add_special_tokens=True))
    selected = []; warnings = []
    if method == 'R0':
        text = pack(list(range(len(items)))); ids = tokenizer.encode(text, add_special_tokens=True)
        # Preserve actual original IDs; decode/encode is not guaranteed reversible.
        input_ids = ids[:limit-1] + [tokenizer.eos_token_id] if len(ids) > limit else ids
        used = []; size = count(prompt)
        for i,p in enumerate(items):
            used.append(i); size += len(tokenizer.encode(p['text'], add_special_tokens=False))
            if size >= limit: break
        return {'method': method, 'input_text': tokenizer.decode(input_ids, skip_special_tokens=True),
                'input_ids': input_ids, 'passage_ids': [items[i]['id'] for i in used],
                'source_passage_texts': [items[i]['text'] for i in used], 'partial_last_passage': len(ids)>limit,
                'token_count': len(input_ids), 'budget': limit, 'warnings': ['explicit_head_truncation'] if len(ids)>limit else []}
    if method == 'R1':
        # Per-category quotas; unused space is redistributed by deterministic source order.
        available = max(0, limit-count(prompt)); weights = section_weights or {'introduction': .15,'methods': .25,'results': .40,'discussion': .20,'other': 0}
        for category, weight in weights.items():
            spent = 0
            for i,p in enumerate(items):
                cost = len(tokenizer.encode(p['text'], add_special_tokens=False))
                if p['section'] == category and spent+cost <= int(available*weight) and count(pack(selected+[i])) <= limit:
                    selected.append(i); spent += cost
        order = list(range(len(items)))
    elif method in {'R2','R3','R4'}:
        order = lexical_rank(items) if method == 'R2' else ranked
        if order is None: raise ValueError('Semantic ranking missing')
    else: raise ValueError('Unknown representation')
    for i in order:
        if i not in selected and count(pack(selected+[i])) <= limit: selected.append(i)
    text = pack(selected); ids = tokenizer.encode(text, add_special_tokens=True)
    if len(ids)>limit: raise AssertionError('Representation over budget')
    if not selected: warnings.append('no_complete_passage_fits')
    return {'method':method, 'input_text':text, 'input_ids':ids, 'passage_ids':[items[i]['id'] for i in sorted(selected)],
            'source_passage_texts':[items[i]['text'] for i in sorted(selected)], 'partial_last_passage':False,
            'token_count':len(ids),'budget':limit,'warnings':warnings}


def main():
    p=argparse.ArgumentParser();p.add_argument('--config', default='configs/plan004_representation_pilot.json');p.add_argument('--output', default='data/processed/plan004');p.add_argument('--check',action='store_true')
    args=p.parse_args(); config=load_json(args.config)
    if args.check:
        print(json.dumps({'source_contract':'passed','subsets':[r for r,*_ in sources(config)]}));return
    print(json.dumps(prepare(config,args.output)))


if __name__ == '__main__': main()
