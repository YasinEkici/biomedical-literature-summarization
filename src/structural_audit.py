"""Plan 001 S3: fixed 30-article development sample, JATS diagnostics only."""
import csv
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import statistics
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from src.feasibility import Client, text, write_csv
from src.ncbi_policy import SharedPolicy, PolicyStop

ROOT=Path(__file__).resolve().parents[1]
OUTPUT=ROOT/'results/feasibility'
RAW=ROOT/'data/raw/plan001/s3'
MANIFEST=OUTPUT/'s3_sample.json'
LOCKED=ROOT/'.cache/s3-locked-sample.json'
COHORTS=('parkinson_disease','type2_diabetes','endometriosis')


def words(value):
    return re.findall(r"\b[\w]+(?:[-'][\w]+)*\b",value)


def research_proxy(record):
    types=record['publication_types']
    if 'Case Reports' in types: return 'case_report'
    if any('Trial' in t for t in types):return 'interventional'
    mesh={x['term'] for x in record['mesh']}
    if 'Animals' in mesh and 'Humans' not in mesh:return 'preclinical'
    if 'Observational Study' in types:return 'observational'
    return 'other_or_unindexed'


def freeze_sample():
    cfg=json.loads((ROOT/'configs/disease_feasibility.json').read_text(encoding='utf-8'))
    settings=cfg.get('s3',{'candidate_ids':list(COHORTS),'year_quotas':dict(zip(('2023','2024','2025','2026'),(3,3,2,2)))})
    quotas=settings['year_quotas']
    if tuple(settings['candidate_ids'])!=COHORTS or quotas!=dict(zip(('2023','2024','2025','2026'),(3,3,2,2))):
        raise ValueError('S3 config outside approved cohort/size envelope')
    if MANIFEST.exists():
        result=json.loads(MANIFEST.read_text(encoding='utf-8'))
    else:
        prior=json.loads((OUTPUT/'query_runs.json').read_text(encoding='utf-8'))
        audits=list(csv.DictReader((OUTPUT/'article_audit.csv').open(encoding='utf-8')))
        result={'selection_seed':cfg['sampling']['sampling_seed'],'method':'fixed year quotas 3/3/2/2, greedy coverage of research proxy / abstract structure / abstract-length tertile / journal; SHA256 seed tie-break, no body pre-screen',
                's2_audit_sha256':hashlib.sha256((OUTPUT/'article_audit.csv').read_bytes()).hexdigest(),'articles':[]}
        for cid in COHORTS:
            core={r['pmid'] for r in audits if r['candidate_id']==cid and r['license_index']=='core'}
            records=[r for r in json.loads((ROOT/f'data/raw/plan001/{cid}.parsed.json').read_text(encoding='utf-8')) if r['pmid'] in core]
            year_of={pmid:year for year,s in prior['samples'][cid].items() for pmid in s['selected_pmids']}
            lengths=sorted(len(words(' '.join(x['text'] for x in r['abstract']))) for r in records)
            seen=set()
            for year,quota in quotas.items():
                pool=[r for r in records if year_of[r['pmid']]==year]
                for _ in range(quota):
                    def features(r):
                        n=len(words(' '.join(x['text'] for x in r['abstract'])))
                        length='short' if n<=lengths[len(lengths)//3] else 'medium' if n<=lengths[2*len(lengths)//3] else 'long'
                        structured=len({x['label'] for x in r['abstract'] if x.get('label')})>=2
                        return {('research_proxy',research_proxy(r)),('abstract_structure',str(structured)),('abstract_length',length),('journal',r['journal'])}
                    def key(r):
                        novelty=len(features(r)-seen)
                        tie=hashlib.sha256(f'{result["selection_seed"]}:{cid}:{r["pmid"]}'.encode()).hexdigest()
                        return (-novelty,tie)
                    if not pool:raise ValueError('Insufficient predeclared year stratum; no adaptive replacement')
                    chosen=min(pool,key=key);pool.remove(chosen);seen.update(features(chosen))
                    result['articles'].append(dict(candidate_id=cid,pmid=chosen['pmid'],pmcid=chosen['pmcid'],doi=chosen['doi'],
                                                   s2_year_stratum=year,research_proxy=research_proxy(chosen),selection_features=sorted(features(chosen)),
                                                   development_exposure=True,exclude_main_test=True,study_family_status='not_yet_resolved'))
        MANIFEST.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    for cid in COHORTS:
        selected=[x for x in result['articles'] if x['candidate_id']==cid]
        if len(selected)!=10 or len({x['pmcid'] for x in selected})!=10 or len({x['pmid'] for x in selected})!=10:
            raise ValueError('S3 cumulative unique article cap violated')
    if {x['candidate_id'] for x in result['articles']}!=set(COHORTS):raise ValueError('Unapproved cohort')
    past_path=OUTPUT/'s3_query_runs.json'
    if past_path.exists():
        past=json.loads(past_path.read_text(encoding='utf-8'))
        used={r['params']['id'] for attempt in past.get('previous_attempts',[])+[past] for r in attempt['requests']}
        if not used<={x['pmcid'].removeprefix('PMC') for x in result['articles']}:
            raise ValueError('Previously attempted S3 article removed; cumulative replacement forbidden')
    locked=[(x['candidate_id'],x['pmid'],x['pmcid']) for x in result['articles']]
    with SharedPolicy(ROOT/'.cache/s3-budget').state() as state:
        if 'articles' in state and state['articles']!=[list(x) for x in locked]:
            raise ValueError('Frozen cumulative S3 sample changed; no replacements allowed')
        state['articles']=[list(x) for x in locked]
    LOCKED.parent.mkdir(exist_ok=True)
    if LOCKED.exists() and json.loads(LOCKED.read_text())!=[list(x) for x in locked]:
        raise ValueError('S3 locked sample mismatch')
    LOCKED.write_text(json.dumps(locked))
    return result


class FulltextClient(Client):
    def __init__(self, sample, email):
        locked=json.loads(LOCKED.read_text())
        if locked!=[[x['candidate_id'],x['pmid'],x['pmcid']] for x in sample['articles']]:
            raise ValueError('Full-text client sample does not match cumulative lock')
        self.allowed={x['pmcid'].removeprefix('PMC') for x in sample['articles']}
        super().__init__(RAW,email)

    def validate_request(self, endpoint, params):
        if endpoint=='efetch' and params.get('db')=='pmc':
            if set(params)!={'db','id','retmode'} or params['retmode']!='xml' or params['id'] not in self.allowed:
                raise ValueError('Full text outside locked 30-article S3 manifest')
            return
        raise ValueError('S3 only retrieves the locked full-text sample; no new metadata searches')


FORBIDDEN_TYPES={'abstract','author-summary','author_summary','author summary','keywords','kwd-group','highlights','plain-language-summary','references'}


def excluded(node):
    label=text(node.find('title')).strip().lower()
    return node.tag in ('abstract','kwd-group') or node.get('sec-type','').lower() in FORBIDDEN_TYPES or label.rstrip(':') in ('author summary','author summaries','keywords','highlights','abstract','plain language summary','references')


def clean_node(node,removed):
    for child in list(node):
        if excluded(child):
            removed.append({'tag':child.tag,'type':child.get('sec-type'),'title':text(child.find('title'))})
            node.remove(child)
        else:clean_node(child,removed)


def body_text(node):
    blocks={'p','sec','title','table-wrap','caption','tr','td','th','list-item','label','fn','br'}
    def visit(n):
        content=(n.text or '')+''.join(visit(c)+(c.tail or '') for c in n)
        return '\n'+content+'\n' if n.tag in blocks else content
    return visit(node).strip()


def inspect_jats(payload, expected):
    root=ET.fromstring(payload)
    articles=[root] if root.tag=='article' else root.findall('article')
    if len(articles)!=1:raise ValueError('Expected exactly one JATS article')
    article=articles[0]
    meta=article.find('front/article-meta')
    if meta is None:raise ValueError('No article metadata')
    ids={x.get('pub-id-type'):text(x) for x in meta.findall('article-id')}
    pmc=ids.get('pmc') or ids.get('pmcid') or ''
    pmc=pmc.removeprefix('PMC')
    mapping_ok=ids.get('pmid')==expected['pmid'] and pmc==expected['pmcid'].removeprefix('PMC')
    licenses=meta.findall('permissions/license')
    uris=list(dict.fromkeys(v for l in licenses for node in l.iter() for k,v in node.attrib.items() if k.endswith('href')))
    uris=list(dict.fromkeys(uris+[text(n) for l in licenses for n in l.iter() if n.tag.rsplit('}',1)[-1]=='license_ref']))
    license_text=' '.join(text(l) for l in licenses)
    core=any(re.fullmatch(r'https?://creativecommons.org/(licenses/by|publicdomain/zero)/[0-9.]+/?',u.strip(),re.I) for u in uris)
    body=article.find('body')
    if body is None:raise ValueError('No JATS body')
    abstracts=meta.findall('abstract')
    primary=[copy.deepcopy(a) for a in abstracts if a.get('abstract-type','').lower() in ('','structured','unstructured')]
    target_removed=[]
    for a in primary:
        for parent in a.iter():
            for child in list(parent):
                if child.tag=='sec' and text(child.find('title')).lower().strip() in ('supplementary information','supplementary material'):
                    target_removed.append(text(child.find('title')));parent.remove(child)
    abstract=' '.join(body_text(a) for a in primary)
    raw_text=body_text(body)
    removed=[];clean_node(body,removed)
    clean=body_text(body)
    sections=[{'id':s.get('id'),'sec_type':s.get('sec-type'),'title':text(s.find('title')),'words':len(words(text(s)))} for s in body.iter('sec')]
    titles=[s['title'] for s in sections]
    lower=' '.join(titles).lower()
    present={name:bool(re.search(pattern,lower)) for name,pattern in [('methods',r'method|materials|experimental|patients'),('results',r'results|findings'),('discussion',r'discussion'),('introduction',r'introduction|background'),('conclusion',r'conclusion')]}
    tables=list(body.iter('table-wrap'))
    all_tables=list(article.iter('table-wrap'))
    structured_sec=any(len(list(a.iter('sec')))>=2 for a in primary)
    labels={text(n).lower().strip(' :.') for a in primary for n in a.iter() if n.tag in ('bold','italic','title','label') or n.tag=='p' and len(words(text(n)))<=5}
    roles=sum(any(role in label for label in labels) for role in ('background','method','result','conclusion'))
    structured=structured_sec or roles>=2
    # Exact contiguous target duplication is a diagnostic; paraphrases/partial leaks need review.
    norm=lambda s:' '.join(words(s.lower()))
    target_in_body=bool(abstract and len(words(abstract))>=20 and norm(abstract) in norm(clean))
    result=dict(candidate_id=expected['candidate_id'],pmid=expected['pmid'],pmcid=expected['pmcid'],mapping_ok=mapping_ok,
                article_type=article.get('article-type'),license_core_uri=core,license_uris=' | '.join(uris),
                title_present=bool(text(meta.find('title-group/article-title'))),abstract_present=bool(abstract),
                authors_present=bool(meta.findall('contrib-group/contrib')),journal_present=bool(text(article.find('front/journal-meta/journal-title-group/journal-title'))),
                date_present=bool(meta.findall('pub-date')),doi_present=bool(ids.get('doi')),
                doi_matches_pubmed=(ids.get('doi','').lower()==expected['doi'].lower() if expected.get('doi') and ids.get('doi') else None),
                body_words=len(words(clean)),raw_body_words=len(words(raw_text)),abstract_words=len(words(abstract)),
                structured_abstract=structured,sections=len(sections),section_titles=' | '.join(titles),
                structured_sec_encoding=structured_sec,non_target_abstracts=len(abstracts)-len(primary),abstract_supplement_removed=len(target_removed),
                tables=len(tables),numeric_paragraphs=sum(bool(re.search(r'\d',text(p))) for p in body.iter('p')),
                tables_total=len(all_tables),tables_outside_body=len(all_tables)-len(tables),
                table_cells=sum(1 for t in all_tables for c in t.iter() if c.tag in ('td','th')),
                external_table_words=sum(len(words(body_text(t))) for t in all_tables if t not in tables),
                body_plus_external_table_words=len(words(clean))+sum(len(words(body_text(t))) for t in all_tables if t not in tables),
                figures=len(list(article.iter('fig'))),
                table_footnotes=sum(1 for t in all_tables for c in t.iter('table-wrap-foot')),
                license_exceptions_mentioned=bool(re.search(r'third.party|unless otherwise|otherwise indicated',license_text,re.I)),
                table_refs_outside_body=sum(ref in {t.get('id') for t in all_tables if t not in tables} for x in body.iter('xref') if x.get('ref-type')=='table' for ref in x.get('rid','').split()),
                excluded_body_nodes=len(removed),forbidden_nodes_remaining=sum(excluded(n) for n in body.iter()),
                exact_target_in_clean_body=target_in_body,development_exposure=True,exclude_main_test=True,**present)
    return result,dict(clean_body=clean,abstract=abstract,sections=sections,removed=removed,license_text=license_text,
                       table_captions=[text(t.find('caption')) for t in all_tables],
                       external_table_ids=[t.get('id') for t in all_tables if t not in tables])


def analyze_cached():
    sample=freeze_sample()
    provenance=json.loads((OUTPUT/'s3_query_runs.json').read_text(encoding='utf-8'))
    requests={r['params']['id']:r for r in provenance['requests'] if r.get('response_sha256')}
    rows=[]
    for expected in sample['articles']:
        r=requests[expected['pmcid'].removeprefix('PMC')]
        payload=(RAW/(r['cache_key']+'.response')).read_bytes()
        if hashlib.sha256(payload).hexdigest()!=r['response_sha256']:raise ValueError('Raw response hash mismatch')
        row,details=inspect_jats(payload,expected)
        row.update(status='parsed',retrieved_at=r['retrieved_at'],response_sha256=r['response_sha256'])
        rows.append(row)
        (RAW/(expected['pmcid']+'.diagnostic.json')).write_text(json.dumps(details,ensure_ascii=False),encoding='utf-8')
    path=OUTPUT/'s3_structural_audit.csv'
    write_csv(path,rows)
    provenance['analysis']={'offline':True,'analyzed_at':datetime.now(timezone.utc).isoformat(),
                            'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                            'audit_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    reviews=list(csv.DictReader((OUTPUT/'s3_scientific_audit.csv').open(encoding='utf-8')))
    summaries=[]
    for cid in COHORTS:
        cohort=[r for r in rows if r['candidate_id']==cid]
        review=[r for r in reviews if r['candidate_id']==cid]
        values=[r['body_words'] for r in cohort]
        lengths=[r['body_plus_external_table_words'] for r in cohort]
        summaries.append(dict(candidate_id=cid,n=len(cohort),mapping_verified=sum(r['mapping_ok'] for r in cohort),
                              core_license_uri_verified=sum(r['license_core_uri'] for r in cohort),
                              body_words_min=min(values),body_words_median=statistics.median(values),body_words_max=max(values),
                              body_plus_tables_median=statistics.median(lengths),
                              abstract_words_min=min(r['abstract_words'] for r in cohort),abstract_words_median=statistics.median(r['abstract_words'] for r in cohort),abstract_words_max=max(r['abstract_words'] for r in cohort),
                              structured_abstracts=sum(r['structured_abstract'] for r in cohort),
                              methods_results_discussion=sum(all(r[k] for k in ('methods','results','discussion')) for r in cohort),
                              papers_with_tables=sum(r['tables_total']>0 for r in cohort),tables=sum(r['tables_total'] for r in cohort),tables_outside_body=sum(r['tables_outside_body'] for r in cohort),
                              empirical_disease_focused=sum(r['scope_assessment'].startswith('core') and r['scope_assessment']!='core_case_policy_open' for r in review),
                              case_policy_open=sum(r['scope_assessment']=='core_case_policy_open' for r in review),
                              boundary=sum(r['scope_assessment'].startswith('boundary') for r in review),
                              excluded=sum(r['scope_assessment'].startswith(('offscope','exclude')) for r in review)))
    write_csv(OUTPUT/'s3_candidate_summary.csv',summaries)
    provenance['analysis']['scientific_audit_sha256']=hashlib.sha256((OUTPUT/'s3_scientific_audit.csv').read_bytes()).hexdigest()
    provenance['analysis']['summary_sha256']=hashlib.sha256((OUTPUT/'s3_candidate_summary.csv').read_bytes()).hexdigest()
    (OUTPUT/'s3_query_runs.json').write_text(json.dumps(provenance,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Offline JATS audit completed for locked 30 articles; no network calls')


def run():
    sample=freeze_sample()
    email=os.getenv('NCBI_EMAIL')
    if not email:raise SystemExit('NCBI_EMAIL required locally')
    client=FulltextClient(sample,email)
    prior_path=OUTPUT/'s3_query_runs.json'
    prior=json.loads(prior_path.read_text(encoding='utf-8')) if prior_path.exists() else None
    provenance={'manifest_sha256':hashlib.sha256(MANIFEST.read_bytes()).hexdigest(),'started_at':datetime.now(timezone.utc).isoformat(),'requests':client.runs}
    if prior:provenance['previous_attempts']=prior.get('previous_attempts',[])+[{k:v for k,v in prior.items() if k!='previous_attempts'}]
    rows=[]
    try:
        for index,expected in enumerate(sample['articles']):
            # First article is the bounded full-text smoke, already inside the cap.
            try:
                payload=client.get('efetch',{'db':'pmc','id':expected['pmcid'].removeprefix('PMC'),'retmode':'xml'})
                row,details=inspect_jats(payload,expected)
                row['status']='parsed'
                (RAW/(expected['pmcid']+'.diagnostic.json')).write_text(json.dumps(details,ensure_ascii=False),encoding='utf-8')
            except PolicyStop:
                raise
            except (ET.ParseError,ValueError,RuntimeError) as error:
                row={k:expected[k] for k in ('candidate_id','pmid','pmcid')}
                row.update(status='download_or_parse_failed',error=type(error).__name__)
            row.update(retrieved_at=client.runs[-1]['retrieved_at'],response_sha256=client.runs[-1]['response_sha256'])
            rows.append(row)
            print(expected['candidate_id'],expected['pmid'],row['status'],flush=True)
            if index==0 and (row['status']!='parsed' or not row['mapping_ok'] or not row['license_core_uri']):
                raise RuntimeError('S3 full-text smoke failed; no replacements')
    finally:
        provenance['finished_at']=datetime.now(timezone.utc).isoformat()
        (OUTPUT/'s3_query_runs.json').write_text(json.dumps(provenance,ensure_ascii=False,indent=2),encoding='utf-8')
        if rows:
            keys=list(dict.fromkeys(k for r in rows for k in r))
            with (OUTPUT/'s3_structural_audit.csv').open('w',encoding='utf-8',newline='') as f:
                w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--offline',action='store_true')
    if parser.parse_args().offline:analyze_cached()
    else:run()
