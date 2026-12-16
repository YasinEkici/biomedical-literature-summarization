"""Plan 005 post-hoc failure review: agent-assisted pre-review, researcher-verified decisions.

Nothing here changes a locked result. The frozen samples (failure_review.csv: 22 primary + reserves;
failure_review_qwen.csv: 12 primary + reserves) are read as they are; their identities are fingerprinted
so that a later decision file can be checked against them.

Three outputs, kept apart on purpose:
- dossiers (text: generated/reference/model input/clean source, number chain, evidence pointers), local only;
- the agent draft (suggestions only; never written into researcher fields);
- the researcher's decisions, exported from the local HTML screen and summarised by `summarize`.

A summary counts once towards the >=20 failed-summary requirement however many errors it has.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import html
import json
from pathlib import Path
import re

from src.pilot_analysis import tokens
from src.task_a_data import split_sentences

SAMPLES = ('failure_review.csv', 'failure_review_qwen.csv')
SAMPLE_NAMES = {'failure_review.csv': 'flan', 'failure_review_qwen.csv': 'qwen'}
CRITERIA_VERSION = 'p005-failure-criteria-v1'
# Written and fixed before any researcher decision is recorded (Plan 005 S6). Changing it needs a new version.
CRITERIA = """A reviewed summary is a FAILED SUMMARY when the researcher confirms at least one error of severity
"critical" or "major" after checking the claim against the cleaned full text (not only the author abstract).
- critical: changes or invents a main result, number, population/system, effect direction or significance, or states
  a causal/clinical conclusion the article does not support.
- major: loses a key finding the abstract and article present as central, misattributes a relation, erases stated
  uncertainty/contradiction, or the text is so repetitive/truncated that scientific content is lost or unreadable.
- minor: imprecision, style, harmless omission or formatting; minor errors alone do not make a failed summary.
Information absent from the author abstract is NOT an error if the full text supports it.
Reaching the generation cap is NOT a failure by itself: only real mid-sentence cut-off with content loss, heavy
repetition or lost scientific content counts. Verbatim copying is not an error unless it carries a wrong or
non-abstract statement. Each summary counts once, whatever the number of errors. Primary items are reviewed first;
reserve items are opened in their fixed order only until 20 distinct failed summaries are confirmed."""
CATEGORIES = {
    'key_result_omitted': 'Key result omitted',
    'unsupported_claim': 'Unsupported by full text (hallucination)',
    'contradicts_source': 'Contradicts the source',
    'numeric_error': 'Number / unit / denominator / CI error',
    'population_method_system_confusion': 'Population, method or study system confusion',
    'direction_or_significance_error': 'Effect direction or significance error',
    'wrong_relation': 'Wrong relation / misattribution',
    'causal_overstatement': 'Causal overstatement',
    'uncertainty_or_contradiction_lost': 'Uncertainty, limitation or contradiction lost',
    'overgeneralization': 'Overgeneralization',
    'repetition': 'Repetition',
    'incomplete_or_truncated': 'Incomplete / truncated generation',
    'copying_or_non_abstract_form': 'Copying / non-abstract form (e.g. intro copy, citation markers)',
    'symbol_tokenization_loss': 'Symbol / tokenizer loss (TD-011)',
    'readability_other': 'Other readability problem',
}
SOURCES = ('parse', 'cleaning', 'representation', 'generation', 'tokenization', 'evaluation', 'uncertain')
SEVERITY = ('critical', 'major', 'minor')
CONFIDENCE = ('high', 'medium', 'low')
NUMBER_CLASSES = ('fabricated', 'format_difference', 'tokenizer', 'table_derived', 'computed_or_converted', 'other')
SCORES = {
    'faithfulness': ('serious scientific error or unsupported core claim', 'partial problems', 'reviewed claims agree with the source'),
    'key_findings_coverage': ('main result lost', 'partly kept', 'main result adequately kept'),
    'readability': ('severe repetition, breakage or unreadable', 'understandable with clear problems', 'fluent and coherent'),
}
_NUM = re.compile(r'(?<![\w.])\d+(?:[.,]\d+)*')


def sample_id(name, order):
    return f"{SAMPLE_NAMES[name]}-{int(order):02d}"


def load_samples(results_dir):
    """All rows of both frozen samples, in file order, with a stable sample_id."""
    rows = []
    for name in SAMPLES:
        with (Path(results_dir) / name).open(encoding='utf8') as f:
            for r in csv.DictReader(f):
                rows.append(dict(r, sample=SAMPLE_NAMES[name], sample_id=sample_id(name, r['review_order'])))
    return rows


def fingerprint(rows):
    """Identity of the frozen samples: ids, systems, seeds, PMIDs, priorities and order."""
    key = [(r['sample_id'], r['system'], str(r['seed']), r['pmid'], r['priority']) for r in rows]
    return hashlib.sha256(json.dumps(key).encode()).hexdigest()


def criteria_sha():
    return hashlib.sha256(CRITERIA.encode()).hexdigest()


def norm(text):
    return ' '.join(tokens(text))


def number_mentions(text):
    """Same normalization as task_a_eval.numbers, but keeps where each value occurs."""
    out = []
    for m in _NUM.finditer(text or ''):
        s = m.group(0)
        n = s.replace(',', '') if re.fullmatch(r'\d{1,3}(,\d{3})+', s) else s.replace(',', '.')
        if len(n) > 1: out.append(n)
    return out


def source_sentences(clean):
    """Cleaned full-text sentences with their block id, section and block kind."""
    out = []
    for b in clean['blocks']:
        if b['kind'] == 'heading': continue
        for i, s in enumerate(split_sentences(b['text']) or [b['text']]):
            out.append({'sid': f"{b['block_id']}#s{i}", 'block_id': b['block_id'], 'section': ' > '.join(b.get('sections') or []),
                        'kind': b['kind'], 'text': s})
    return out


def _grams(t, n):
    return set(zip(*(t[i:] for i in range(n))))


def align(sentence, src, k=2):
    """Best-overlapping source sentences (unigram + bigram recall of the generated sentence). A pointer only."""
    g = [w for w in tokens(sentence)]
    if not g: return []
    g1, g2 = set(g), _grams(g, 2)
    scored = []
    for s in src:
        t = s['_tok']
        u = len(g1 & t['u']) / len(g1); b = len(g2 & t['b']) / len(g2) if g2 else u
        scored.append(((u + b) / 2, s))
    scored.sort(key=lambda x: -x[0])
    return [dict(sid=s['sid'], score=round(v, 3)) for v, s in scored[:k]]


def in_text(sentence, haystack_norm):
    n = norm(sentence)
    return bool(n) and n in haystack_norm


def build_dossier(row, output, reference, model_text, clean, input_scope):
    src = source_sentences(clean)
    for s in src:
        t = tokens(s['text']); s['_tok'] = {'u': set(t), 'b': _grams(t, 2)}
    input_norm = norm(model_text)
    gen = []
    for i, s in enumerate(split_sentences(output) or [output]):
        gen.append({'i': i, 'text': s, 'evidence': align(s, src)})
    used = {e['sid'] for g in gen for e in g['evidence']}
    nums_out, nums_in, nums_ref = number_mentions(output), set(number_mentions(model_text)), set(number_mentions(reference))
    src_nums = defaultdict(list)
    for s in src:
        for n in set(number_mentions(s['text'])): src_nums[n].append(s['sid'])
    out_detail = []
    for n in dict.fromkeys(nums_out):
        sids = src_nums.get(n, [])[:3]; used.update(sids)
        out_detail.append({'value': n, 'in_input': n in nums_in, 'in_source': n in src_nums, 'in_reference': n in nums_ref, 'source_sids': sids})
    ref_detail = []
    for n in dict.fromkeys(number_mentions(reference)):
        sids = src_nums.get(n, [])[:2]
        ref_detail.append({'value': n, 'in_source': n in src_nums, 'in_input': n in nums_in, 'in_output': n in set(nums_out), 'source_sids': sids})
    sentences = {s['sid']: {k: s[k] for k in ('block_id', 'section', 'kind', 'text')} for s in src if s['sid'] in used}
    for sid, s in sentences.items(): s['in_model_input'] = in_text(s['text'], input_norm)
    keep = ('system', 'seed', 'pmid', 'fold', 'study_class', 'stratum', 'rougeL_f', 'words', 'ratio_to_reference', 'repeated_trigram',
            'cap_reached', 'out_numbers', 'out_not_in_input', 'out_not_in_source', 'ref_numbers', 'ref_in_source', 'ref_in_input',
            'ref_in_output', 'review_order', 'priority', 'sample', 'sample_id')
    return {**{k: row[k] for k in keep}, 'input_scope': input_scope, 'generated': output, 'reference': reference,
            'generated_sentences': gen, 'evidence_sentences': sentences, 'output_numbers': out_detail, 'reference_numbers': ref_detail,
            'model_input': model_text, 'fulltext_blocks': [{'block_id': b['block_id'], 'section': ' > '.join(b.get('sections') or []),
                                                            'kind': b['kind'], 'text': b['text']} for b in clean['blocks']]}


def build_dossiers(data_dir, durable_dir, clean_dir, results_dir):
    from src.task_a_eval import collect, model_input
    from src.task_a_train import load_bundle, records
    rows = load_samples(results_dir)
    b = load_bundle(data_dir); keys = collect(b, durable_dir, data_dir)
    by_key = {}
    for (system, seed), rs in keys.items():
        for r in rs: by_key[(system, '' if seed is None else str(seed), r['pmid'])] = r
    clean = {}
    for name in ('main_clean.jsonl', 'pilot_clean.jsonl'):
        for c in records(Path(clean_dir) / name): clean[c['pmid']] = c
    out = []
    for row in rows:
        r = by_key[(row['system'], row['seed'], row['pmid'])]
        text = model_input(b, r, row['system'])
        scope = 'Qwen chat text (system instruction + article passages)' if r['representation'] == 'qwen' else f"FLAN {r['representation']} source lines (no prompt)"
        out.append(build_dossier(row, r['text'], b['targets'][row['pmid']]['text'], text, clean[row['pmid']], scope))
    return rows, out


# ------------------------------------------------------------------ agent draft
def validate_draft(draft, dossiers):
    """Agent draft must point at frozen items, use the fixed vocabularies and quote real output spans."""
    problems = []
    known = {d['sample_id']: d for d in dossiers}
    for sid, item in draft.get('items', {}).items():
        d = known.get(sid)
        if not d: problems.append(f'{sid}: not in frozen sample'); continue
        if any(k.startswith('researcher') for k in item): problems.append(f'{sid}: researcher field in agent draft')
        for f in item.get('findings', []):
            if f.get('generated_span') and f['generated_span'] not in d['generated']: problems.append(f"{sid}/{f.get('id')}: span not in output")
            if not set(f.get('categories', [])) <= set(CATEGORIES): problems.append(f"{sid}/{f.get('id')}: unknown category")
            if f.get('source') not in SOURCES: problems.append(f"{sid}/{f.get('id')}: unknown source")
            if f.get('severity') not in SEVERITY: problems.append(f"{sid}/{f.get('id')}: unknown severity")
            if f.get('confidence') not in CONFIDENCE: problems.append(f"{sid}/{f.get('id')}: unknown confidence")
        for nf in item.get('number_flags', []):
            if nf.get('class') not in NUMBER_CLASSES: problems.append(f"{sid}: unknown number class {nf.get('class')}")
    return problems


def draft_rows(draft):
    """Label-only view of the agent draft (no quoted text) for the git-tracked table."""
    rows = []
    for sid, item in sorted(draft.get('items', {}).items()):
        fs = item.get('findings', [])
        rows.append({'sample_id': sid, 'label_source': 'agent_draft_not_researcher_verified',
                     'agent_failed_suggestion': item.get('agent_failed_suggestion'),
                     'n_findings': len(fs), 'n_critical_or_major': sum(f['severity'] in ('critical', 'major') for f in fs),
                     'categories': ';'.join(sorted({c for f in fs for c in f['categories']})),
                     'sources': ';'.join(sorted({f['source'] for f in fs})),
                     'number_flag_classes': ';'.join(f"{n['value']}={n['class']}" for n in item.get('number_flags', []))})
    return rows


# ------------------------------------------------------------------ HTML screen
def write_app(path, dossiers, draft, fp):
    payload = {'fingerprint': fp, 'criteria_version': CRITERIA_VERSION, 'criteria_sha256': criteria_sha(), 'criteria': CRITERIA,
               'categories': CATEGORIES, 'sources': SOURCES, 'severity': SEVERITY, 'scores': SCORES,
               'draft_sha256': hashlib.sha256(json.dumps(draft, sort_keys=True).encode()).hexdigest(),
               'items': dossiers, 'draft': draft.get('items', {})}
    data = json.dumps(payload, ensure_ascii=False).replace('</', '<\\/')
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(APP_HTML.replace('__DATA__', data), encoding='utf8')


APP_HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Plan 005 · Task A failure review (researcher screen)</title>
<style>
:root{--bg:#fbfbf9;--fg:#1d1d1b;--mute:#6b6b66;--line:#ddd9d0;--card:#fff;--acc:#1f5f8b;--bad:#a2382b;--ok:#2d6a3e;--warn:#8a6100;--hl:#ffe8a3}
*{box-sizing:border-box}body{margin:0;font:14px/1.5 system-ui,-apple-system,Segoe UI,sans-serif;background:var(--bg);color:var(--fg)}
header{position:sticky;top:0;z-index:5;background:#fff;border-bottom:1px solid var(--line);padding:8px 16px;display:flex;gap:16px;align-items:center;flex-wrap:wrap}
header b{font-size:15px}.pill{border:1px solid var(--line);border-radius:12px;padding:2px 10px;background:#f4f2ec}
.pill.goal{background:#eaf3ec;border-color:#b7d3bf}button{font:inherit;padding:4px 10px;border:1px solid var(--line);border-radius:6px;background:#fff;cursor:pointer}
button:hover{border-color:var(--acc)}button.pri{background:var(--acc);color:#fff;border-color:var(--acc)}
main{display:grid;grid-template-columns:250px 1fr;gap:0}nav{border-right:1px solid var(--line);height:calc(100vh - 50px);overflow:auto;position:sticky;top:50px;padding:8px}
nav .it{padding:4px 6px;border-radius:5px;cursor:pointer;display:flex;justify-content:space-between;gap:6px;font-size:13px}nav .it.cur{background:#e6eef5}
nav .it .st{font-size:11px;color:var(--mute)}nav .it.fail .st{color:var(--bad);font-weight:600}nav .it.pass .st{color:var(--ok)}
nav h4{margin:10px 0 4px;font-size:12px;text-transform:uppercase;color:var(--mute)}
section.view{padding:12px 20px 80px;max-width:1500px}.meta{color:var(--mute);font-size:13px}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:14px}.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 12px;margin:10px 0}
.card h3{margin:0 0 6px;font-size:14px}.txt{white-space:pre-wrap}mark{background:var(--hl);padding:0 1px}mark.sel{outline:2px solid var(--warn)}
details>summary{cursor:pointer;font-weight:600}pre{white-space:pre-wrap;font:12.5px/1.45 ui-monospace,Consolas,monospace;margin:4px 0;max-height:520px;overflow:auto;background:#f7f6f2;padding:8px;border-radius:6px}
table{border-collapse:collapse;width:100%;font-size:13px}td,th{border-bottom:1px solid var(--line);padding:3px 6px;text-align:left;vertical-align:top}
.f{border-left:4px solid var(--line);padding:6px 10px;margin:8px 0;background:#fcfcfa}.f.critical{border-color:var(--bad)}.f.major{border-color:var(--warn)}.f.minor{border-color:#9aa}
.tag{display:inline-block;font-size:11px;border:1px solid var(--line);border-radius:10px;padding:0 7px;margin:1px 3px 1px 0;background:#f4f2ec}
.agent{background:#f3f6fa;border:1px dashed #9bb3c9}.res{background:#fffdf6;border:1px solid #e3d6a8}
.cats label{display:inline-block;width:49%;font-size:12.5px}.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:4px 0}
textarea{width:100%;min-height:56px;font:inherit}select{font:inherit}.warn{color:var(--bad);font-weight:600}.blk{padding:2px 0;border-bottom:1px dotted #e5e2da}
.blk .id{color:var(--mute);font-size:11px}.blk.ev{background:var(--hl)}.small{font-size:12px;color:var(--mute)}
</style></head><body>
<header><b>Task A · failure review</b><span class="pill" id="cnt"></span><span class="pill goal" id="goal"></span>
<button id="prev">◀ Prev</button><button id="next">Next ▶</button><label class="small"><input type="checkbox" id="showres"> show reserves</label>
<button class="pri" id="exp">Export JSON</button><button id="expcsv">Export CSV</button><label class="small">Import <input type="file" id="imp" accept=".json"></label>
<button id="crit">Failure criteria</button><span class="small" id="saved"></span></header>
<main><nav id="nav"></nav><section class="view" id="view"></section></main>
<script type="application/json" id="data">__DATA__</script>
<script>
const D=JSON.parse(document.getElementById('data').textContent);
const KEY='p005-review-'+D.fingerprint.slice(0,16);
let S=JSON.parse(localStorage.getItem(KEY)||'{}');S.items=S.items||{};
let cur=S.cur||D.items.find(x=>x.priority==='primary').sample_id;
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function st(id){return S.items[id]||(S.items[id]={findings:{},own:[],failed:'',scores:{},note:'',reviewed:false})}
function save(){S.cur=cur;S.saved_at=new Date().toISOString();localStorage.setItem(KEY,JSON.stringify(S));document.getElementById('saved').textContent='saved '+S.saved_at.slice(11,19)}
function visible(){return D.items.filter(x=>x.priority==='primary'||document.getElementById('showres').checked)}
function counts(){const it=D.items;const rev=it.filter(x=>st(x.sample_id).reviewed);const fail=it.filter(x=>st(x.sample_id).reviewed&&st(x.sample_id).failed==='yes');
const prim=it.filter(x=>x.priority==='primary');
document.getElementById('cnt').textContent=`reviewed ${rev.length} · primary left ${prim.filter(x=>!st(x.sample_id).reviewed).length}/${prim.length}`;
document.getElementById('goal').textContent=`verified failed summaries ${fail.length} / 20`+(fail.length>=20?' ✓':'');}
function nav(){const n=document.getElementById('nav');let h='';let last='';for(const x of visible()){const g=x.sample+' · '+x.priority;if(g!==last){h+=`<h4>${esc(g)}</h4>`;last=g}
const s=st(x.sample_id);const cls=(x.sample_id===cur?'cur ':'')+(s.reviewed?(s.failed==='yes'?'fail':'pass'):'');
h+=`<div class="it ${cls}" data-id="${x.sample_id}"><span>${x.sample_id} ${esc(x.system)}</span><span class="st">${s.reviewed?(s.failed==='yes'?'FAILED':s.failed==='no'?'not failed':'unsure'):''}</span></div>`}
n.innerHTML=h;n.querySelectorAll('.it').forEach(e=>e.onclick=()=>{cur=e.dataset.id;render()})}
function highlight(text,spans,sel){let marks=[];spans.forEach((sp,i)=>{if(!sp)return;let p=text.indexOf(sp);if(p>=0)marks.push([p,p+sp.length,i])});marks.sort((a,b)=>a[0]-b[0]);
let o='',k=0;for(const[a,b,i]of marks){if(a<k)continue;o+=esc(text.slice(k,a))+`<mark class="${i===sel?'sel':''}" title="finding ${i+1}">`+esc(text.slice(a,b))+'</mark>';k=b}return o+esc(text.slice(k))}
function opts(list,v){return '<option value=""></option>'+list.map(x=>`<option ${x===v?'selected':''}>${x}</option>`).join('')}
function catsBox(name,sel){return '<div class="cats">'+Object.entries(D.categories).map(([k,l])=>`<label><input type="checkbox" data-cat="${name}" value="${k}" ${sel.includes(k)?'checked':''}> ${esc(l)}</label>`).join('')+'</div>'}
function ev(x,sid){const e=x.evidence_sentences[sid];if(!e)return '';return `<div class="small">${esc(sid.split('#')[0])} · ${esc(e.section)} · ${e.kind} · ${e.in_model_input?'<b>in model input</b>':'<span class="warn">not in model input</span>'}</div><div>${esc(e.text)}</div>`}
function render(){const x=D.items.find(i=>i.sample_id===cur);const s=st(cur);const a=D.draft[cur]||{findings:[],number_flags:[]};
const spans=(a.findings||[]).map(f=>f.generated_span);
let h=`<h2 style="margin:4px 0">${x.sample_id} · ${esc(x.system)} ${x.seed?'seed '+esc(x.seed):''} · PMID ${x.pmid} · fold ${x.fold} · ${esc(x.study_class)} · stratum ${esc(x.stratum)} · ${x.priority}</h2>
<div class="meta">ROUGE-L ${(+x.rougeL_f).toFixed(3)} · ${x.words} words (×${(+x.ratio_to_reference).toFixed(2)} of reference) · repeated trigram ${(+x.repeated_trigram).toFixed(2)} · cap reached ${x.cap_reached} · output numbers absent from input/source ${x.out_not_in_input}/${x.out_not_in_source} · reference numbers in source→input→output ${x.ref_in_source}→${x.ref_in_input}→${x.ref_in_output} of ${x.ref_numbers}<br>Model input: ${esc(x.input_scope)}</div>
<div class="cols"><div class="card"><h3>Generated abstract</h3><div class="txt">${highlight(x.generated,spans,-1)}</div></div><div class="card"><h3>Author abstract (reference)</h3><div class="txt">${esc(x.reference)}</div></div></div>`;
h+=`<div class="card res"><h3>Researcher decision (only you fill this)</h3>
<div class="row"><b>Failed summary?</b> ${['yes','no','unsure'].map(v=>`<label><input type="radio" name="failed" value="${v}" ${s.failed===v?'checked':''}> ${v}</label>`).join(' ')}
<span class="small">(criteria ${D.criteria_version}; one summary counts once)</span></div>
${Object.entries(D.scores).map(([k,l])=>`<div class="row"><b style="width:190px">${k}</b>${[1,2,3].map(v=>`<label title="${esc(l[v-1])}"><input type="radio" name="sc_${k}" value="${v}" ${String(s.scores[k])===String(v)?'checked':''}> ${v} <span class="small">${esc(l[v-1])}</span></label>`).join(' ')}</div>`).join('')}
<b>Researcher note</b><textarea id="note">${esc(s.note)}</textarea>
<div class="row"><label><input type="checkbox" id="reviewed" ${s.reviewed?'checked':''}> <b>Reviewed</b> (counts in progress)</label></div></div>`;
h+=`<details class="card agent" ${S.showAgent?'open':''} id="agentbox"><summary>Agent pre-review (suggestions, not researcher-verified) — ${(a.findings||[]).length} findings${a.agent_failed_suggestion===true?' · agent suggests FAILED':a.agent_failed_suggestion===false?' · agent suggests not failed':''}</summary>
<p>${esc(a.summary_tr||'No agent draft for this item.')}</p>`;
(a.findings||[]).forEach((f,i)=>{const r=s.findings[f.id]||{};h+=`<div class="f ${f.severity}"><div><b>${i+1}. ${f.id}</b> <span class="tag">${f.severity}</span> <span class="tag">source: ${f.source}</span> <span class="tag">agent confidence: ${f.confidence}</span> ${(f.categories||[]).map(c=>`<span class="tag">${esc(D.categories[c]||c)}</span>`).join('')}</div>
${f.generated_span?`<div><b>Generated:</b> “${esc(f.generated_span)}”</div>`:''}
${f.evidence?`<div><b>Evidence:</b> “${esc(f.evidence)}” <span class="small">${esc(f.evidence_location||'')}</span></div>`:''}
${f.chain?`<div class="small">full text: ${f.chain.in_fulltext} · clean source: ${f.chain.in_clean} · model input: ${f.chain.in_input} · output correct: ${f.chain.correct_in_output}</div>`:''}
<div>${esc(f.note_tr)}</div>
<div class="row res" style="padding:4px"><b>Your verdict:</b> ${['accept','correct','reject'].map(v=>`<label><input type="radio" name="fd_${f.id}" data-fid="${f.id}" value="${v}" ${r.verdict===v?'checked':''}> ${v}</label>`).join(' ')}
${r.verdict==='correct'?`<div style="width:100%">severity <select data-fid="${f.id}" data-k="severity">${opts(D.severity,r.severity)}</select> source <select data-fid="${f.id}" data-k="source">${opts(D.sources,r.source)}</select>${catsBox('fd_'+f.id,r.categories||[])}</div>`:''}
<input data-fid="${f.id}" data-k="note" placeholder="note" value="${esc(r.note||'')}" style="flex:1"></div></div>`});
if((a.number_flags||[]).length)h+=`<h4>Number flags (output values absent from the clean source)</h4><table><tr><th>value</th><th>agent class</th><th>note</th></tr>${a.number_flags.map(n=>`<tr><td>${esc(n.value)}</td><td>${esc(n.class)}</td><td>${esc(n.note_tr)}</td></tr>`).join('')}</table>`;
h+='</details>';
h+=`<div class="card res"><h3>Your own findings (not in the agent draft)</h3>${s.own.map((o,j)=>`<div class="f ${o.severity||''}"><div class="row">severity <select data-own="${j}" data-k="severity">${opts(D.severity,o.severity)}</select> source <select data-own="${j}" data-k="source">${opts(D.sources,o.source)}</select> <button data-del="${j}">remove</button></div>
<input data-own="${j}" data-k="span" placeholder="generated phrase" value="${esc(o.span||'')}" style="width:100%"><input data-own="${j}" data-k="evidence" placeholder="evidence / location" value="${esc(o.evidence||'')}" style="width:100%">${catsBox('own_'+j,o.categories||[])}<input data-own="${j}" data-k="note" placeholder="note" value="${esc(o.note||'')}" style="width:100%"></div>`).join('')}<button id="addown">+ add finding</button></div>`;
h+=`<div class="card"><h3>Number chain (automatic)</h3><table><tr><th>output value</th><th>in input</th><th>in clean source</th><th>in reference</th></tr>${x.output_numbers.map(n=>`<tr><td>${esc(n.value)}</td><td>${n.in_input?'yes':'<span class=warn>no</span>'}</td><td>${n.in_source?'yes':'<span class=warn>no</span>'}</td><td>${n.in_reference?'yes':'no'}</td></tr>`).join('')}</table>
<details><summary>Reference numbers (${x.reference_numbers.length})</summary><table><tr><th>value</th><th>source</th><th>input</th><th>output</th></tr>${x.reference_numbers.map(n=>`<tr><td>${esc(n.value)}</td><td>${n.in_source}</td><td>${n.in_input}</td><td>${n.in_output}</td></tr>`).join('')}</table></details></div>`;
h+=`<details class="card"><summary>Sentence-level evidence pointers (lexical overlap, not a judgement)</summary>${x.generated_sentences.map(g=>`<div class="f"><div><b>${g.i+1}.</b> ${esc(g.text)}</div>${g.evidence.slice(0,1).map(e=>`<div style="margin-left:14px">score ${e.score} · ${ev(x,e.sid)}</div>`).join('')}</div>`).join('')}</details>
<details class="card"><summary>Actual model input (${x.model_input.split(/\s+/).length} words)</summary><pre>${esc(x.model_input)}</pre></details>
<details class="card"><summary>Clean full text (${x.fulltext_blocks.length} blocks; highlighted = evidence pointers)</summary>${x.fulltext_blocks.map(bk=>{const evs=Object.values(x.evidence_sentences).some(e=>e.block_id===bk.block_id);return `<div class="blk ${evs?'ev':''}"><span class="id">${esc(bk.block_id)} · ${esc(bk.section)} · ${bk.kind}</span><br>${esc(bk.text)}</div>`}).join('')}</details>`;
const v=document.getElementById('view');v.innerHTML=h;bind();nav();counts();save()}
function bind(){const s=st(cur);const v=document.getElementById('view');
v.querySelectorAll('input[name=failed]').forEach(e=>e.onchange=()=>{s.failed=e.value;save();nav();counts()});
v.querySelectorAll('input[name^=sc_]').forEach(e=>e.onchange=()=>{s.scores[e.name.slice(3)]=+e.value;save()});
v.querySelector('#note').oninput=e=>{s.note=e.target.value;save()};
v.querySelector('#reviewed').onchange=e=>{s.reviewed=e.target.checked;save();nav();counts()};
v.querySelector('#agentbox').ontoggle=e=>{S.showAgent=e.target.open;save()};
v.querySelectorAll('input[name^=fd_]').forEach(e=>e.onchange=()=>{const r=s.findings[e.dataset.fid]=s.findings[e.dataset.fid]||{};r.verdict=e.value;save();render()});
v.querySelectorAll('[data-fid][data-k]').forEach(e=>e.oninput=e.onchange=()=>{const r=s.findings[e.dataset.fid]=s.findings[e.dataset.fid]||{};r[e.dataset.k]=e.value;save()});
v.querySelectorAll('input[data-cat]').forEach(e=>e.onchange=()=>{const n=e.dataset.cat;const vals=[...v.querySelectorAll(`input[data-cat="${n}"]:checked`)].map(x=>x.value);
if(n.startsWith('fd_')){const r=s.findings[n.slice(3)]=s.findings[n.slice(3)]||{};r.categories=vals}else{s.own[+n.slice(4)].categories=vals}save()});
v.querySelectorAll('[data-own]').forEach(e=>e.oninput=e.onchange=()=>{s.own[+e.dataset.own][e.dataset.k]=e.value;save()});
v.querySelectorAll('[data-del]').forEach(e=>e.onclick=()=>{s.own.splice(+e.dataset.del,1);save();render()});
v.querySelector('#addown').onclick=()=>{s.own.push({categories:[]});save();render()}}
function exportObj(){return {format:'p005-researcher-review-v1',fingerprint:D.fingerprint,criteria_version:D.criteria_version,criteria_sha256:D.criteria_sha256,draft_sha256:D.draft_sha256,exported_at:new Date().toISOString(),
label_source:'researcher_verified (agent-assisted)',items:Object.fromEntries(D.items.map(x=>[x.sample_id,{system:x.system,seed:x.seed,pmid:x.pmid,priority:x.priority,researcher:st(x.sample_id)}]))}}
function dl(name,text,type){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([text],{type}));a.download=name;a.click()}
document.getElementById('exp').onclick=()=>dl('p005_researcher_review.json',JSON.stringify(exportObj(),null,1),'application/json');
document.getElementById('expcsv').onclick=()=>{const cols=['sample_id','system','seed','pmid','priority','reviewed','failed','faithfulness','key_findings_coverage','readability','agent_findings_accepted','agent_findings_corrected','agent_findings_rejected','own_findings','note'];
const q=v=>'"'+String(v??'').replace(/"/g,'""')+'"';let o=cols.join(',')+'\n';for(const x of D.items){const s=st(x.sample_id);const vs=Object.values(s.findings).map(r=>r.verdict);
o+=[x.sample_id,x.system,x.seed,x.pmid,x.priority,s.reviewed,s.failed,s.scores.faithfulness,s.scores.key_findings_coverage,s.scores.readability,vs.filter(v=>v==='accept').length,vs.filter(v=>v==='correct').length,vs.filter(v=>v==='reject').length,s.own.length,s.note].map(q).join(',')+'\n'}dl('p005_researcher_review.csv',o,'text/csv')};
function importObj(o){if(!o||o.fingerprint!==D.fingerprint)return false;S.items=Object.fromEntries(Object.entries(o.items).map(([k,v])=>[k,v.researcher]));save();render();return true}
document.getElementById('imp').onchange=e=>{const f=e.target.files[0];if(!f)return;f.text().then(t=>{if(!importObj(JSON.parse(t)))alert('Refused: this file belongs to a different sample (fingerprint mismatch).')})};
document.getElementById('crit').onclick=()=>alert(D.criteria);
document.getElementById('prev').onclick=()=>{const v=visible();const i=v.findIndex(x=>x.sample_id===cur);if(i>0){cur=v[i-1].sample_id;render();scrollTo(0,0)}};
document.getElementById('next').onclick=()=>{const v=visible();const i=v.findIndex(x=>x.sample_id===cur);if(i<v.length-1){cur=v[i+1].sample_id;render();scrollTo(0,0)}};
document.getElementById('showres').onchange=()=>{S.showRes=document.getElementById('showres').checked;save();nav()};
document.getElementById('showres').checked=!!S.showRes;render();
</script></body></html>"""


# ------------------------------------------------------------------ researcher decisions → tables
def summarize(decisions, draft, rows):
    """Tables from the researcher export. Only researcher fields decide; the agent draft is used for agreement only."""
    fp = fingerprint(rows)
    if decisions.get('fingerprint') != fp: raise ValueError('Decision file does not match the frozen sample fingerprint')
    if decisions.get('criteria_sha256') != criteria_sha(): raise ValueError('Decision file was made under different failure criteria')
    by_id = {r['sample_id']: r for r in rows}
    items = decisions['items']
    per_item, errors, agree = [], [], Counter()
    for sid, r in by_id.items():
        res = (items.get(sid) or {}).get('researcher') or {}
        if not res.get('reviewed'): continue
        sc = res.get('scores', {})
        a = (draft.get('items') or {}).get(sid, {})
        afind = {f['id']: f for f in a.get('findings', [])}
        confirmed = []
        for fid, f in afind.items():
            v = (res.get('findings') or {}).get(fid, {})
            verdict = v.get('verdict') or 'unreviewed'; agree[verdict] += 1
            if verdict == 'accept': confirmed.append((f['categories'], f['source'], f['severity'], 'agent_accepted'))
            elif verdict == 'correct': confirmed.append((v.get('categories') or f['categories'], v.get('source') or f['source'], v.get('severity') or f['severity'], 'agent_corrected'))
        for o in res.get('own') or []:
            confirmed.append((o.get('categories') or [], o.get('source') or 'uncertain', o.get('severity') or 'minor', 'researcher_added')); agree['researcher_added'] += 1
        for cats, src, sev, origin in confirmed:
            for c in cats or ['uncategorized']:
                errors.append({'sample_id': sid, 'system': r['system'], 'category': c, 'source': src, 'severity': sev, 'origin': origin})
        per_item.append({'sample_id': sid, 'system': r['system'], 'pmid': r['pmid'], 'priority': r['priority'], 'failed': res.get('failed'),
                         'agent_failed_suggestion': a.get('agent_failed_suggestion'), 'faithfulness': sc.get('faithfulness'),
                         'key_findings_coverage': sc.get('key_findings_coverage'), 'readability': sc.get('readability'),
                         'n_confirmed_errors': len(confirmed), 'n_major_or_critical': sum(c[2] in ('critical', 'major') for c in confirmed),
                         'label_source': 'researcher_verified (agent-assisted)'})
    failed = [p for p in per_item if p['failed'] == 'yes']
    by_sys = defaultdict(Counter)
    for p in per_item: by_sys[p['system']][p['failed'] or 'blank'] += 1
    cat = Counter((e['category'], e['severity']) for e in errors)
    src = Counter((e['system'], e['source']) for e in errors)
    both = [p for p in per_item if p['agent_failed_suggestion'] in (True, False) and p['failed'] in ('yes', 'no')]
    summary = {'fingerprint': fp, 'criteria_version': CRITERIA_VERSION, 'reviewed': len(per_item), 'failed_distinct_summaries': len(failed),
               'requirement_20_met': len(failed) >= 20, 'reserves_used': sum(p['priority'] == 'reserve' for p in per_item),
               'failed_by_system': {k: dict(v) for k, v in by_sys.items()},
               'agent_finding_verdicts': dict(agree),
               'failed_decision_agreement': {'n': len(both), 'agree': sum((p['agent_failed_suggestion'] is True) == (p['failed'] == 'yes') for p in both)},
               'note': 'Targeted sample: counts describe the reviewed items, not error prevalence.'}
    tables = {'review_items.csv': per_item, 'review_errors.csv': errors,
              'review_error_categories.csv': [{'category': c, 'severity': s, 'n': n} for (c, s), n in sorted(cat.items())],
              'review_error_sources.csv': [{'system': a, 'source': s, 'n': n} for (a, s), n in sorted(src.items())]}
    return summary, tables


def write_csv(path, rows):
    rows = list(rows); Path(path).parent.mkdir(parents=True, exist_ok=True)
    cols = []
    for r in rows:
        for k in r:
            if k not in cols: cols.append(k)
    with Path(path).open('w', encoding='utf8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols or ['empty'], lineterminator='\n'); w.writeheader()
        for r in rows: w.writerow(r)


def main():
    p = argparse.ArgumentParser(); sub = p.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build', help='dossiers + researcher HTML screen (local, git-ignored)')
    b.add_argument('--data-dir', default='data/processed/plan005'); b.add_argument('--durable-dir', default='runs/plan005-main/plan005-share-qwen')
    b.add_argument('--clean-dir', default='data/processed/plan004'); b.add_argument('--results', default='results/plan005')
    b.add_argument('--out', default='runs/plan005-main/eval/review'); b.add_argument('--draft', help='agent draft JSON (optional)')
    s = sub.add_parser('summarize', help='researcher export -> error tables')
    s.add_argument('--decisions', required=True); s.add_argument('--draft', required=True)
    s.add_argument('--results', default='results/plan005'); s.add_argument('--out', default='results/plan005/review')
    a = p.parse_args()
    if a.cmd == 'build':
        rows, dossiers = build_dossiers(a.data_dir, a.durable_dir, a.clean_dir, a.results)
        out = Path(a.out); out.mkdir(parents=True, exist_ok=True); fp = fingerprint(rows)
        (out / 'dossiers.json').write_text(json.dumps({'fingerprint': fp, 'items': dossiers}, ensure_ascii=False), encoding='utf8')
        draft = json.loads(Path(a.draft).read_text(encoding='utf8')) if a.draft else {'items': {}}
        problems = validate_draft(draft, dossiers) if a.draft else []
        if problems: raise SystemExit('Agent draft invalid:\n' + '\n'.join(problems))
        write_app(out / 'task_a_failure_review.html', dossiers, draft, fp)
        print(json.dumps({'items': len(dossiers), 'primary': sum(d['priority'] == 'primary' for d in dossiers), 'fingerprint': fp,
                          'criteria_sha256': criteria_sha(), 'html': str(out / 'task_a_failure_review.html')}, indent=1))
    else:
        rows = load_samples(a.results)
        summary, tables = summarize(json.loads(Path(a.decisions).read_text(encoding='utf8')),
                                    json.loads(Path(a.draft).read_text(encoding='utf8')), rows)
        out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
        for name, t in tables.items(): write_csv(out / name, t)
        (out / 'review_summary.json').write_text(json.dumps(summary, indent=1), encoding='utf8')
        print(json.dumps(summary, indent=1))


if __name__ == '__main__':
    main()
