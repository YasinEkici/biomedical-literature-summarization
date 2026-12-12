"""Read-only S4 analysis of the recorded Plan 004 pilot. Never loads model weights."""
import csv
import hashlib
import json
import re
import statistics as st
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from importlib.metadata import version
from itertools import combinations
from pathlib import Path

from src.document_representation import digest, load_json, passages, select
from src.representation_pilot import config_sha, reference_text, select_three

DATA = Path('data/processed/plan004')
RUN = Path('runs/plan004/pilot-delivery')
OUT = Path('results/plan004')
PROMPT = 'Summarize the scientific article as an abstract: '
METRICS = ('rouge1', 'rouge2', 'rougeL')
BASE = ['R0', 'R1', 'R2', 'R3', 'R4']
H = 'H:final'
HEADING = re.compile(r'^\s*(?:\*\*)?abstract\b(?:\*\*)?[:\s]*', re.I)


def records(path):
    return [json.loads(line) for line in path.read_text(encoding='utf8').splitlines()]


def table(name):
    with (OUT / name).open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def save(name, rows):
    with (OUT / name).open('w', encoding='utf8', newline='') as f:
        w = csv.DictWriter(f, rows[0], lineterminator='\n')
        w.writeheader()
        for row in rows:
            w.writerow({k: round(v, 7) if isinstance(v, float) else v for k, v in row.items()})


def kind(row):
    if row['status'] != 'generated':
        return 'failed'
    if row['warmup']:
        return 'warmup'
    if ':smoke:' in row['task_id']:
        return 'debug'
    return 'intermediate' if row['intermediate'] else 'final'


def tokens(text):
    return re.findall(r'\w+', text.casefold())


def grams(words, n):
    return list(zip(*(words[i:] for i in range(n))))


def repeated(words, n=3):
    g = grams(words, n)
    return 1 - len(set(g))/len(g) if g else None


def overlap(src, text):
    """Greedy longest source fragment starting at each remaining summary position."""
    x, y = tokens(src), tokens(text)
    positions = defaultdict(list)
    for i, w in enumerate(x):
        positions[w].append(i)
    i = total = squares = 0
    while i < len(y):
        best = 0
        for j in positions[y[i]]:
            k = 1
            while i+k < len(y) and j+k < len(x) and y[i+k] == x[j+k]:
                k += 1
            best = max(best, k)
        total += best
        squares += best**2
        i += max(1, best)
    result = dict(coverage=total/len(y) if y else None, density=squares/len(y) if y else None)
    for n in (1, 2):
        g, known = grams(y, n), set(grams(x, n))
        result[f'novel{n}'] = sum(v not in known for v in g)/len(g) if g else None
    return result


def stats(xs):
    xs = [v for v in xs if v is not None]
    if not xs:
        return [0, None, None, None, None, None]
    return [len(xs), st.mean(xs), st.median(xs), st.stdev(xs) if len(xs)>1 else None, min(xs), max(xs)]


def summarize(rows, groups, fields):
    grouped = defaultdict(list)
    for row in rows:
        grouped[tuple(row[k] for k in groups)].append(row)
    out = []
    for key, subset in grouped.items():
        for field in fields:
            values = stats([row[field] for row in subset])
            out.append(dict(zip([*groups, 'metric','n','mean','median','sd','min','max'], [*key, field, *values])))
    return out


def paired(rows):
    index = {(x['arm'], x['pmid']): x for x in rows}
    assert len(index) == len(rows)
    pairs = [(b,a) for a,b in combinations(BASE,2)] + [
        ('L0','R1'), ('L1','L0'), ('native-long','native-short'), (H,'R1'),
        ('R0:1024','R0'), ('R1:1024','R1'), ('R1:300','R1'), ('BioBART','R1')]
    out = []
    for b,a in pairs:
        for m in METRICS:
            delta = {p:r[m+'_f']-index[a,p][m+'_f'] for (arm,p),r in index.items()
                     if arm==b and (a,p) in index}
            wins = sum(v>1e-12 for v in delta.values())
            losses = sum(v< -1e-12 for v in delta.values())
            out.append(dict(arm=b, baseline=a, metric=m, n=len(delta), mean=st.mean(delta.values()),
                            median=st.median(delta.values()), win=wins, tie=len(delta)-wins-losses, loss=losses,
                            **{p:delta.get(p) for p in sorted({x['pmid'] for x in rows})}))
    return out


def verify_blocks(docs):
    """Bind both preselected evidence anchors to raw XML via immutable Plan 003 pointers."""
    raw = {r['metadata']['pmid']: r['source'] for r in records(DATA.parent/'plan003/pilot.jsonl')}
    for unit in table('units.csv'):
        p = unit['pmid']
        file = Path(raw[p]['raw_path'].replace('\\','/'))
        assert digest(file) == docs[p]['raw_sha256'] == raw[p]['raw_sha256']
        articles = [e for e in ET.parse(file).iter() if e.tag.split('}')[-1]=='article']
        article = articles[raw[p]['container_article_index']-1]
        assert p in [e.text for e in article.iter() if e.get('pub-id-type')=='pmid']
        for key in ('method_block','result_block'):
            b = docs[p]['blocks'][int(unit[key])]
            node = article
            for part in b['source_node_path'].split('/')[2:]:
                tag, n = part[:-1].split('[')
                node = [z for z in node if z.tag.split('}')[-1]==tag][int(n)-1]
            # Raw and rendered block may differ in xref brackets and MathML.
            raw_words = set(tokens(' '.join(node.itertext())))
            clean = set(tokens(b['text']))
            assert len(raw_words & clean)/len(clean) > .75, (p,key,b['source_path'])


def selection(rep, items, texts):
    idx = {v['id']: i for i,v in enumerate(items)}
    positions = [idx[v] for v in rep['passage_ids']]
    assert len(items)==rep['candidate_count'] and positions==sorted(set(positions))
    sections = Counter()
    for i,s in zip(positions,texts,strict=True):
        sections[items[i]['section']] += len(s.split())
    text = '\n'.join(texts)
    words = tokens(text)
    numbers = re.findall(r'\b\d+(?:[.,]\d+)*\b', text)
    return dict(pmid=rep['pmid'],arm=rep['method'],tokens_selected=rep['selected_source_tokens'],
                token_share=rep['token_coverage'],passages=len(positions),passage_share=len(positions)/len(items),
                first_quarter=sum(i<len(items)/4 for i in positions)/len(positions),
                **{s:sections[s]/sections.total() for s in ['introduction','methods','results','discussion','other']},
                sections=sum(v>0 for v in sections.values()), numbers=len(numbers),
                result_cues=len(re.findall(r'(?:\d\s*%|\bp\s*[=<>]|\b(?:OR|CI|ICC|F1|HR)\b)',text)),
                sample_cue=int(bool(re.search(r'\b(?:n\s*=|\d+\s+(?:patients|subjects|participants|controls|mice|rats))',text,re.I))),
                type_ratio=len(set(words))/len(words),source_repeat3=repeated(words),cpu_s=rep['representation_seconds'])


def reconstruct(row, arm, items, reps, tok, inter, config):
    p = row['pmid']
    ids = row['source_passage_ids']
    rep = reps[p,arm] if arm in BASE else reps[p,'R1']
    if arm.endswith(':1024'):
        rep = select(items,tok,arm[:2],1024,section_weights=config['selection']['section_quotas'])
    parts = {v['id']:v['text'] for v in items}
    if arm==H:
        leaves = [x for x in inter if ':leaf:' in x['task_id']]
        assert [v for x in leaves for v in x['source_passage_ids']]==list(parts)
        src = '\n'.join(x['text'] for x in inter if ':reduce:' in x['task_id'])
        encoded = tok.encode('Summarize the following source-derived summaries as a scientific abstract: '+src)
    elif arm in ('L1','native-long'):
        assert set(rep['passage_ids']) <= set(ids)
        return '\n'.join(parts[v] for v in ids), []
    else:
        if ids:
            assert ids==rep['passage_ids']
        texts = [parts[v] for v in rep['passage_ids']]
        assert texts==rep['source_passage_texts']
        if arm.startswith('R0'):
            # The last listed passage is only partially visible. Bind to actual token offsets.
            whole = PROMPT+'\n'.join(v['text'] for v in items)
            offsets = tok(whole,return_offsets_mapping=True)['offset_mapping']
            last = offsets[len(rep['input_ids'])-2][1]
            texts = whole[len(PROMPT):last].split('\n')
            assert len(texts)==len(ids)
        src = '\n'.join(texts)
        if arm in ('L0','native-short','BioBART'):
            return src, texts
        encoded = rep['input_ids']
    assert hashlib.sha256(json.dumps(encoded).encode()).hexdigest()==row['input_sha256']
    return src, [] if arm==H else texts


def retention(results):
    anchors = table('units.csv')
    methods = list(anchors[0])[5:]
    expected = {(r['pmid'],r['arm']) for r in results}
    observed = {(u['pmid'],a) for u in anchors for a in methods if u[a] and a!='H:leaf'}
    assert observed == expected and len(expected)==len(results)
    output = []
    for arm in methods:
        codes = [u[arm] for u in anchors if u[arm]]
        assert all(re.fullmatch(r'-|[mM][rR]?|[rR]',v) for v in codes)
        units = ''.join(codes)
        kept = sum(ch.isalpha() for ch in units)
        correct = sum(ch.isupper() for ch in units)
        output.append(dict(arm=arm,n=len(codes),source_units=2*len(codes),
                           method_in=units.lower().count('m'),result_in=units.lower().count('r'),
                           method_out=units.count('M'),result_out=units.count('R'),
                           retention=kept/(2*len(codes)),transfer=correct/kept if kept else None,
                           end_to_end=correct/(2*len(codes))))
    return output


def length_check(rows, outputs, refs, scorer):
    """Descriptive only. Prefixes can cut clauses and do not simulate new decoding."""
    scores = {(x['arm'],x['pmid']):x for x in rows}
    out = []
    for a,b in [('R0','R1'),('R1','R2'),('R3','R4'),('R1','L0'),('L0','L1')]:
        for p in refs:
            left,right = [HEADING.sub('',outputs[p+':'+m]).split() for m in (a,b)]
            n = min(len(left),len(right))
            x,y = [scorer.score(refs[p],' '.join(v[:n]))['rougeL'].fmeasure for v in (left,right)]
            out.append(dict(arm=b,baseline=a,pmid=p,words=n,
                            raw_delta=scores[b,p]['rougeL_f']-scores[a,p]['rougeL_f'],prefix_delta=y-x))
    return out


def sensitivity(results, reps, docs, tok):
    pair = {(v['pmid'],v['arm']): v for v in results}
    differences, uncapped = [], []
    counts = Counter()
    for p,doc in docs.items():
        a,b = pair[p,'R3'],pair[p,'R4']
        delta = 100*(b['rougeL_f']-a['rougeL_f'])
        differences.append(delta)
        if not (a['cap'] or b['cap']):
            uncapped.append(delta)
        else:
            print(p, 'capped pair', delta, a['repeat3'], b['repeat3'])
        rep = reps[p,'R1']
        kinds = {v['block_id']:v['kind'] for v in doc['blocks']}
        enc = tok(rep['input_text'],return_offsets_mapping=True)
        assert enc['input_ids']==rep['input_ids']
        counts['input_tokens'] += len(rep['input_ids'])
        start = len(PROMPT)
        for pid,text in zip(rep['passage_ids'],rep['source_passage_texts'],strict=True):
            end = start+len(text)
            assert rep['input_text'][start:end]==text
            size = sum(start <= j-1 < end for _,j in enc['offset_mapping'])
            value = text.strip()
            flags = {'all':True,
                     'number':bool(re.fullmatch(r'(?:\d+\.)+',value)),
                     'short':kinds[pid.split('#')[0]]=='heading' and len(value.split())<=3,
                     'citation':len(value.split())<=5 and ('et al.' in value or value in {']).','S8).','Pseudowords]).'})}
            flags['union'] = any(flags[k] for k in ('number','short','citation'))
            for k,yes in flags.items():
                if yes:
                    counts[k] += 1
                    counts[k+'_tokens'] += size
            start = end+1
    print('R1', counts)
    print('R4-R3 mean, median, uncapped n, mean', st.mean(differences), st.median(differences),
          len(uncapped), st.mean(uncapped))


def analyze():
    from transformers import AutoTokenizer
    from rouge_score.rouge_scorer import RougeScorer
    assert version('rouge-score')=='0.1.2'
    scorer = RougeScorer(METRICS,use_stemmer=True)
    config = load_json(Path('configs/plan004_representation_pilot.json'))
    run = load_json(RUN/'run.json')
    docs = {z['pmid']:z for z in records(DATA/'pilot_clean.jsonl')}
    targets = {z['pmid']:z for z in records(DATA/'pilot_targets.jsonl')}
    reps = {(z['pmid'],z['method']):z for z in records(DATA/'representations.jsonl')}
    assert len(docs)==10 and docs.keys()==targets.keys()=={v['pmid'] for v in table('units.csv')}
    assert all(docs[p]['subset_role']=='pilot' and docs[p]['raw_sha256']==targets[p]['raw_sha256'] for p in docs)
    verify_blocks(docs)
    calls = records(RUN/'predictions.jsonl')
    assert len({z['task_id'] for z in calls})==len(calls)
    assert Counter(map(kind,calls))==dict(warmup=6,debug=2,intermediate=115,final=90)
    assert load_json(RUN/'budget.json')['generation_calls']==len(calls)+1
    assert digest(DATA/'preparation.json')==run['preparation_sha256']
    prep = load_json(DATA/'preparation.json')
    for name in ('pilot_clean.jsonl','pilot_targets.jsonl','representations.jsonl'):
        assert digest(DATA/name)==prep['artifact_hashes'][name]
    assert digest(RUN/'predictions.jsonl')=='49d5e24cec060ed42039d3f94e12cc818bac152b6839b241311ef2e810456d19'
    assert digest(RUN/'run.json')=='370fe473ea20efa32a5eddf638564634639cf780dba55949e3022b422a8c4c3d'
    assert config_sha(config)==run['config_sha256']
    assert run['config_history'][-1]['rows_before_amendment']==62
    cached = {key: AutoTokenizer.from_pretrained(
        RUN.parent/'workspace/assets'/config['models'][key]['repo'].replace('/','--')/config['models'][key]['revision'],
        local_files_only=True) for key in ('flan','qwen','longt5')}
    tok = cached['flan']
    items = {p:passages(d,tok,config['max_passage_tokens']) for p,d in docs.items()}
    inter = {p:[x for x in calls if x['pmid']==p and kind(x)=='intermediate'] for p in docs}
    trio = {z['pmid'] for z in select_three(list(docs.values()))}
    assert trio==set(run['hierarchy'])
    results, selected, hierarchy, sources = [], [], [], {}
    for i,z in enumerate(calls):
        if kind(z)!='final':
            continue
        p, arm = z['task_id'].split(':',1)
        assert z['pmid']==p and not z['empty_output'] and z['revision']==config['models'][z['model']]['revision']
        src, texts = reconstruct(z,arm,items[p],reps,tok,inter[p],config)
        sources[z['task_id']] = src
        if arm in BASE:
            selected.append(selection(reps[p,arm],items[p],texts))
        ref, gen = reference_text(targets[p]), z['text']
        assert len(tok.encode(ref))==prep['pilot_reference_tokens'][p]
        tokenizer = cached.get(z['model'])
        if z['model'] in ('longt5','qwen'):
            prompt = PROMPT+src
            if z['model']=='qwen':
                instructions = ('Write a scientific abstract using only the supplied article passages. '
                                'Preserve numerical results, uncertainty and study populations. Do not invent information.')
                prompt = tokenizer.apply_chat_template([dict(role='system',content=instructions),dict(role='user',content=src)],
                                                       tokenize=False,add_generation_prompt=True)
            assert hashlib.sha256(json.dumps(tokenizer.encode(prompt)).encode()).hexdigest()==z['input_sha256']
        scores = scorer.score(ref,gen)
        assert all(abs(v.fmeasure-z['rouge_reference_F1'][m])<1e-10 for m,v in scores.items())
        scores2 = scorer.score(ref,HEADING.sub('',gen))
        mid = inter[p] if arm==H else []
        seconds = sum(v['seconds'] for v in mid)+z['seconds']
        results.append(dict(pmid=p,arm=arm,gpu='T4' if i<62 else 'L4',input_tokens=z['input_tokens'],
            output_tokens=z['output_tokens'],generated=z['generated_tokens_excluding_decoder_start'],
            ref_model_tokens=len(tokenizer.encode(ref)) if tokenizer else None,
            ref_flan_tokens=len(tok.encode(ref)),out_words=len(gen.split()),
            ref_words=len(ref.split()),ratio=len(gen.split())/len(ref.split()),eos=int(z['ended_with_eos']),
            cap=int(z['cap_reached']),forced_cap=int(arm=='BioBART' and z['cap_reached'] and z['ended_with_eos']),
            no_terminal=int(not re.search(r'[.!?][\s"”)\]]*$',gen)),
            heading=int(bool(HEADING.match(gen))),echo=int(gen.startswith(PROMPT)),repeat3=repeated(tokens(gen)),
            final_s=z['seconds'],all_s=seconds,peak_GB=max(v['peak_allocated_bytes'] for v in [z,*mid])/1e9,
            **{m+'_'+k:v for m,score in scores.items() for k,v in zip('prf',score)},
            **{m+'_no_heading_f':v.fmeasure for m,v in scores2.items()},**overlap(src,gen)))
        if mid:
            full = '\n'.join(b['text'] for b in docs[p]['blocks'])
            hierarchy.append(dict(pmid=p,intermediate=len(mid),capped=sum(v['cap_reached'] for v in mid),
                no_eos=sum(v['possible_truncation'] for v in mid),intermediate_s=seconds-z['seconds'],**overlap(full,gen)))
    assert len(selected)==50 and len(hierarchy)==3
    assert {x['pmid'] for x in results if x['arm']==H}==trio
    assert all(z['text']==next(x['text'] for x in calls if x['task_id']==z['pmid']+':R1')
               for z in calls if z['task_id'].endswith(':R1:300'))
    assert run['models']['biobart']['checkpoint_generation_defaults']['forced_eos_token_id']==2
    assert sum(row['no_eos'] for row in hierarchy)==43
    claims = table('claims.csv')
    core = {p+':'+a for p in trio for a in ('R1','L0','L1',H)}
    assert core <= {entry['task_id'] for entry in claims}
    for entry in claims:
        assert entry['task_id'] in sources and all(entry[k] in {'S','C','U','N'} for k in ('input','clean','reference'))
        for block in entry['clean_block_or_trace'].split('|'):
            assert docs[entry['task_id'].split(':')[0]]['blocks'][int(block)]['source_path']
    for p in docs:
        assert sources[p+':R1']==sources[p+':L0']
        left,right = [set(reps[p,m]['passage_ids']) for m in ['R3','R4']]
        for x in selected:
            if x['pmid']==p:
                x['encoder_jaccard'] = len(left&right)/len(left|right) if x['arm']=='R4' else None
    sensitivity(results,reps,docs,tok)
    save('pred_metrics.csv',results)
    save('selection.csv',selected)
    save('hierarchy.csv',hierarchy)
    save('retention.csv',retention(results))
    save('length.csv',length_check(results,{z['task_id']:z['text'] for z in calls if kind(z)=='final'},
                                   {p:reference_text(v) for p,v in targets.items()},scorer))
    save('paired.csv',paired(results))
    summary = (summarize(results,['arm'],[k for k in list(results[0])[3:] if k not in ('final_s','all_s','peak_GB')])+
         summarize([{**v,'arm':v['arm']+'-'+v['gpu']} for v in results],['arm'],['final_s','all_s','peak_GB'])+
         summarize(selected,['arm'],list(selected[0])[2:]))
    save('summary.csv',summary)
    for arm in BASE+['L0','L1']:
        subset = [v for v in results if v['arm']==arm]
        print(arm,'Pearson(words,RL)',round(st.correlation([v['out_words'] for v in subset],
                                                         [v['rougeL_f'] for v in subset]),3))
    for field in ('input','clean','reference'):
        print(field,Counter(x[field] for x in claims if x['task_id'] in core))
    return sources


if __name__=='__main__':
    analyze()
