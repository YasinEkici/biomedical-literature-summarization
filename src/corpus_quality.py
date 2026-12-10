"""Evidence-based source QC and release; scientific judgements stay in the manifest."""
import hashlib
import json
import math
import re
import time
import random
from difflib import SequenceMatcher
from collections import Counter,defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET
from src.corpus_acquisition import ROOT,article_rights
from src.feasibility import parse_pubmed
from src.jats_parser import parse_jats,local,normalize,candidate_text
from src.ncbi_policy import SharedPolicy


def walk(n):
    yield n
    for c in n['children']:yield from walk(c)


def node_text(n):return n['text']+''.join(node_text(c)+c['tail'] for c in n['children'])


def family_cues(text):
    return sorted(set(re.findall(r'\b(?:NCT\d{8}|ISRCTN\d{8}|ChiCTR\d{8,}|GSE\d+)\b',text,re.I)))


def strong_family_groups(pmids, edges, protected_pmids=()):
    """Connected components of evidenced edges only, including external exposure."""
    parent={i:i for i in set(pmids)|set(protected_pmids)|{e[k] for e in edges for k in ('a','b')}}
    def find(i):
        while parent[i]!=i:i=parent[i]
        return i
    for edge in edges:
        a,b=find(edge['a']),find(edge['b'])
        parent[max(a,b)]=min(a,b)
    protected_groups={find(i) for i in protected_pmids}
    return {i:{'group_id':'study-'+find(i),'exposure_family':find(i) in protected_groups} for i in pmids}


def cohort_cues(text):
    return [name for name,pattern in [('PPMI',r'\bPPMI\b|Parkinson.s Progression Markers Initiative'),('UK_Biobank',r'UK Biobank'),('NHANES',r'\bNHANES\b'),('PDBP',r'\bPDBP\b')] if re.search(pattern,text,re.I)]


def acceptance(row, audit, notice_check=None, exposed=False):
    """Evidence gates for corpus membership, independent of representation readiness.

    Unknown gates remain pending. A harmless erratum requires an explicit dated
    disposition; lexical overlap and shared database names are not exclusion gates.
    """
    notice_check=notice_check or {}
    science=audit.get('scientific_review',{})
    identity=audit.get('identity_check',{})
    target=audit.get('target_alignment',{})
    gates={
        'core_article_license':audit.get('rights',{}).get('status')=='core',
        'scientific_eligibility':science.get('status')=='eligible',
        'metadata':bool(audit.get('metadata_check')) and all(audit['metadata_check'].values()),
        'identities':identity.get('pmid_pmcid_doi_expected_checked') is True and identity.get('mismatch') is False,
        'fulltext':row.get('access')=='retrieved' and audit.get('source_integrity',{}).get('parser_status') in ('parsed','parsed_with_warnings'),
        'author_target':target.get('primary_author_abstract_present') is True and (target.get('decision')=='same' or audit.get('target_alignment_review',{}).get('resolved') is True),
        'exposure_isolation':not exposed and not audit.get('family_review',{}).get('confirmed_exposure_family') and not audit.get('family_review',{}).get('documented_overlap_evidence'),
        'current_publication_status':notice_check.get('checked_at_utc') is not None and notice_check.get('status')=='clear',
        'serious_integrity_clear':not audit.get('blocking_integrity_issues'),
        'target_blocks_locatable':not audit.get('unlocatable_target_block'),
    }
    return {'accepted':all(gates.values()),'gates':gates,'pending_or_failed':[k for k,v in gates.items() if not v],
            'task_a':all(gates.values()),'task_b_shared_core':all(gates.values()),
            'model_input_ready':False,'input_handoff':['exclude_all_structural_targets','exclude_recorded_B_paths','exclude_explicit_third_party_components','serialize_tables_math_and_sections_in_representation_plan'],
            'scope':'Evidence-backed agent QC, not specialist peer review or absolute retraction guarantee.'}


def publication_check(pubmed_node, retrieved_at_utc, source_sha256, correction_reviews=None):
    """Dated PubMed status/linked-notice evidence; absence is not a guarantee."""
    if not retrieved_at_utc or not source_sha256:raise ValueError('Publication audit requires actual fetch provenance')
    notices=[{'type':n.get('RefType'),'pmid':n.findtext('PMID')} for n in pubmed_node.findall('MedlineCitation/CommentsCorrectionsList/CommentsCorrections')]
    types=[n.text or '' for n in pubmed_node.findall('MedlineCitation/Article/PublicationTypeList/PublicationType')]
    status='clear';holds=[]
    for t in types:
        if t in ('Retracted Publication','Retraction of Publication'):status='retracted';holds.append(t)
        elif t=='Expression of Concern':status='expression_of_concern';holds.append(t)
    for n in notices:
        if n['type'] in ('RetractedIn','RetractionOf'):status='retracted';holds.append(n)
        elif n['type'] in ('ExpressionOfConcernIn','ExpressionOfConcernFor'):status='expression_of_concern';holds.append(n)
        elif n['type']=='ErratumIn':
            review=(correction_reviews or {}).get(n['pmid'],{})
            if review.get('status')!='nonmaterial':
                if status=='clear':status='material_correction' if review.get('status')=='material' else 'pending_correction'
                holds.append(n)
    return {'status':status,'checked_at_utc':retrieved_at_utc,'source_sha256':source_sha256,
            'publication_types':types,'linked_notices':notices,'holds':holds,
            'scope':'Current PubMed EFetch publication types and CommentsCorrections; local JATS also screened. No absolute guarantee or independent comprehensive retraction registry coverage.'}


def local_source_audit(metadata, raw):
    """Current single-record QC, including one article selected from an intact batch."""
    p=parse_jats(raw,{k:metadata.get(k) for k in ('pmid','pmcid','doi')})
    result={'metadata_check':{k:bool(v) for k,v in {
        'pmid':metadata.get('pmid'),'pmcid':metadata.get('pmcid'),'title':metadata.get('title'),
        'abstract':any(x['text'].strip() for x in metadata.get('abstract',[])),
        'authors':any(any(a.values()) for a in metadata.get('authors',[])),'journal':metadata.get('journal'),
        'date':metadata.get('dates',{}).get('journal') or metadata.get('dates',{}).get('article'),
        'publication_type':metadata.get('publication_types'),'source_url':metadata.get('source_url'),
        'english':'eng' in metadata.get('languages',[])}.items()},
        'identity_check':{'pmid_pmcid_doi_expected_checked':True,'mismatch':any(w['code'] in ('identifier_mismatch','conflicting_article_id') for w in p['warnings'])},
        'source_integrity':{'raw_sha256':p['source_sha256'],'parser_status':p['status'],'container_article_index':p.get('source_container_article_index',1)},
        'blocking_integrity_issues':[w['code'] for w in p['warnings'] if w.get('impact')=='quarantine'],
        'warnings':p['warnings'],'rights':{'status':'not_locally_verifiable'},'target_alignment':{'primary_author_abstract_present':False},
        'future_target_exclusion_paths':sorted(set(x['path'] for x in p['leakage_candidates'] if x.get('category')=='B')),
        'leakage_category_counts':dict(Counter(x.get('category') for x in p['leakage_candidates'])),
        'family':{'status':'screened_no_strong_link_identified','registration_or_accession_candidates':[], 'cohort_mentions':[]},
        'third_party_review_paths':[]}
    if p['body'] is None:return result,p
    root=ET.fromstring(raw);articles=[n for n in root.iter() if local(n.tag)=='article']
    article=articles[p.get('source_container_article_index',1)-1]
    meta=next((c for f in article if local(f.tag)=='front' for c in f if local(c.tag)=='article-meta'),None)
    result['rights']=article_rights(meta)
    primary=next((n for n in meta if local(n.tag)=='abstract' and (n.get('abstract-type') or '').lower() in ('','structured','unstructured')),None)
    ps=[n for n in primary.iter() if local(n.tag)=='p'] if primary is not None else []
    author=normalize(' '.join(candidate_text(n) for n in ps) if ps else candidate_text(primary) if primary is not None else '')
    pubmed=normalize(' '.join(x['text'] for x in metadata['abstract']))
    result['target_alignment']={'primary_author_abstract_present':bool(author),'normalized_equal':author==pubmed,'decision':'same' if author==pubmed else 'source_version_or_format_difference_requires_review','lexical_similarity_diagnostic':round(SequenceMatcher(None,author,pubmed,autojunk=False).ratio(),5)}
    primary_index=next((i for i,n in enumerate((n for n in meta if local(n.tag)=='abstract'),1) if n is primary),None)
    result['reference_target']={'source':'JATS primary author abstract','path':f'/article[1]/front[1]/article-meta[1]/abstract[{primary_index}]' if primary_index else None,'path_scope':'JATS counterpart; release reference uses original PubMed AbstractText','raw_response_sha256':p['source_sha256'],'container_article_index':p.get('source_container_article_index',1),'original_pubmed_abstract_preserved':True}
    body=node_text(p['body'])
    result['family'].update(registration_or_accession_candidates=family_cues(body),cohort_mentions=cohort_cues(body))
    # A retracted citation in the bibliography is not a retraction of this paper.
    result['local_publication_flags']=[local(n.tag)+':'+str(n.attrib) for n in [article]+list(meta.iter()) if local(n.tag) in ('related-article','article') and any(x in str(n.attrib).lower() for x in ('retract','concern'))]
    result['cited_publication_flags']=[str(n.attrib) for n in article.iter() if local(n.tag)=='related-article' and n not in list(meta.iter()) and any(x in str(n.attrib).lower() for x in ('retract','concern'))]
    if result['local_publication_flags']:result['blocking_integrity_issues'].append('local_publication_status_flag')
    for component in p['tables']+p['figures']:
        # Explicit component permissions are retained and excluded by default;
        # absence of a separate license never grants third-party rights.
        component_nodes=list(walk(component['node']))
        component_text=node_text(component['node'])
        if any(n['tag']=='permissions' for n in component_nodes) or re.search(r'reprinted|reproduced (?:with|from)|permission (?:of|from)|not (?:included|covered) (?:in|by).*licen[cs]e|third.party|all rights reserved',component_text,re.I):
            result['third_party_review_paths'].append(component['path'])
    result['component_input_exclusion_paths']=list(result['third_party_review_paths'])
    result['component_policy']='No image input. Explicit third-party/permission components excluded pending permission review; article license never inferred as third-party grant.'
    result['body_words']=len(body.split());result['abstract_words']=len(author.split())
    result['sections']=sum(n['tag']=='sec' for n in walk(p['body']));result['tables']=len(p['tables'])
    return result,p


def budget_scenarios(yield_count,used,observed_n=100):
    """Planning scenarios, not population inference; 20%/40% additional attrition."""
    result=[]
    if not yield_count:return result
    for main in (200,250,300,400,500):
        scenarios=[]
        for loss in (0,.2,.4):
            rate=yield_count/observed_n*(1-loss)
            retained_current=math.floor(yield_count*(1-loss))
            additional=math.ceil(max(0,main+10-retained_current)/rate)
            # Four metadata requests per 100 plus observed full-text/diagnostic mix.
            attempts=math.ceil(additional*used['requests']/observed_n)
            scenarios.append(dict(additional_loss_fraction=loss,assumed_yield=rate,assumed_retained_current=retained_current,additional_candidates=additional,total_candidates=observed_n+additional,additional_http_attempts=attempts,http_attempts_with_25pct_reserve=math.ceil(attempts*1.25),additional_wire_mib=round(additional*used['bytes']/observed_n/1024**2,2),additional_xml_mib=round(additional*used['storage_bytes']/observed_n/1024**2,2)))
        result.append(dict(main_target=main,independent_pilot=10,scenarios=scenarios))
    return result


def cached_sources():
    report=json.loads((ROOT/'results/feasibility/plan003_acquisition.json').read_text(encoding='utf8'));state=json.loads((ROOT/'data/raw/plan003/s4/budget/state.json').read_text(encoding='utf8'));metadata={};rawmap={}
    for response in state['responses'].values():
        raw=(ROOT/response['path']).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=response['sha256']:raise ValueError('Source hash mismatch')
        if b'<PubmedArticleSet' in raw:metadata.update({m['pmid']:m for m in parse_pubmed(raw)})
        if b'<article ' in raw or b'<article>' in raw or b'<article\n' in raw:
            for article in ET.fromstring(raw).iter():
                if local(article.tag)!='article':continue
                for f in article:
                    if local(f.tag)!='front':continue
                    for meta in f:
                        if local(meta.tag)!='article-meta':continue
                        for n in meta:
                            if local(n.tag)=='article-id' and n.get('pub-id-type') in ('pmc','pmcid'):
                                rawmap['PMC'+''.join(n.itertext()).strip().removeprefix('PMC')]=(response,raw)
    return report,state,metadata,rawmap


def run():
    """Re-evaluate recorded evidence; never invent manual scientific decisions."""
    report,state,metadata,rawmap=cached_sources()
    protected=json.loads((ROOT/'results/feasibility/s3_sample.json').read_text(encoding='utf8'))['articles']+json.loads((ROOT/'results/feasibility/plan003_development_exposure.json').read_text(encoding='utf8'))['records']
    protected.append({'pmid':'42157002'})
    identities={(k,str(x[k]).casefold()) for x in protected for k in ('pmid','pmcid','doi') if x.get(k)}
    groups=strong_family_groups([x['pmid'] for x in report['records']],report.get('family_evidence',{}).get('strong_edges',[]),[x['pmid'] for x in protected])
    for row in report['records']:
        audit=row.get('acceptance_audit',{})
        if not audit:raise ValueError('Source/scientific evidence audit missing; do not silently accept')
        if row['access']=='retrieved':
            response,raw=rawmap[row['pmcid']]
            if response['sha256']!=row['raw_sha256']:raise ValueError('Source evidence hash mismatch')
        exposed=any((k,str(row.get(k)).casefold()) in identities for k in ('pmid','pmcid','doi') if row.get(k))
        exposed=exposed or groups[row['pmid']]['exposure_family']
        audit.setdefault('family_screen',{}).update(group_id=groups[row['pmid']]['group_id'],direct_or_strong_family_exposure=exposed)
        row['corpus_acceptance']=acceptance(row,audit,row.get('publication_check'),exposed)
        row['s5_pilot']['final_acceptance']=row['corpus_acceptance']['accepted']
        row.setdefault('historical_screening_state',{k:row[k] for k in ('scientific_eligibility','study_family','retraction_status') if k in row})
        row['scientific_eligibility']=audit.get('scientific_review',{}).get('status','unresolved')
        row['study_family']=groups[row['pmid']]['group_id']
        row['retraction_status']=row.get('publication_check',{}).get('status','not_checked_for_final_acceptance')
    selected=report.get('corpus_release',{})
    selected_ids=set(selected.get('main_pmids',[])+selected.get('pilot_pmids',[]))
    if any(x['pmid'] in selected_ids and not x['corpus_acceptance']['accepted'] for x in report['records']):raise ValueError('Release member no longer passes evidence gates')
    report.setdefault('acceptance_summary',{}).update(accepted=sum(x['corpus_acceptance']['accepted'] for x in report['records']),not_accepted=sum(not x['corpus_acceptance']['accepted'] for x in report['records']))
    (ROOT/'results/feasibility/plan003_acquisition.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    return report

def prepare_release():
    report,state,metadata,rawmap=cached_sources()
    good=[x for x in report['records'] if x.get('corpus_acceptance',{}).get('accepted')]
    if len(good)<310:raise ValueError('Insufficient accepted records')
    # First 310 in documented mixed-frame deterministic acquisition order; no length,
    # target outcome, model score or ease-of-parsing ranking. Seven remain reserve.
    selected=good[:310];groups=defaultdict(list)
    for row in selected:groups[row['acceptance_audit']['family_screen']['group_id']].append(row)
    group_ids=sorted(groups);random.Random('1729:plan003:independent-pilot-groups').shuffle(group_ids)
    pilot=[]
    for gid in group_ids:
        if len(pilot)+len(groups[gid])<=10:pilot+=groups[gid]
        if len(pilot)==10:break
    if len(pilot)!=10:raise ValueError('Cannot select ten intact-family pilot records')
    pilot_ids={r['pmid'] for r in pilot};main=[r for r in selected if r['pmid'] not in pilot_ids]
    assert len(main)==300
    assert {x['acceptance_audit']['family_screen']['group_id'] for x in main}.isdisjoint({x['acceptance_audit']['family_screen']['group_id'] for x in pilot})
    directory=ROOT/'data/processed/plan003';directory.mkdir(parents=True,exist_ok=True)
    artifacts={};subset_stats={}
    for name,rows in [('main',main),('pilot',pilot)]:
        output=directory/(name+'.jsonl');lines=[]
        for row in rows:
            a=row['acceptance_audit'];response,raw=rawmap[row['pmcid']]
            p=parse_jats(raw,{k:row.get(k) for k in ('pmid','pmcid','doi')})
            if p['status']=='quarantine' or p['source_sha256']!=row['raw_sha256']:raise ValueError('Final source integrity/identity gate')
            paths={n['path'] for root in [p['front'],p['body']]+p['back_matter']+p['other_article_content'] if root for n in walk(root)}
            for path in a.get('future_target_exclusion_paths',[]):
                if path not in paths:raise ValueError('Mandatory target exclusion path does not exist')
            # Recompute explicit component exclusions on current source structures.
            import re
            exclusions=[]
            for component in p['tables']+p['figures']:
                text=node_text(component['node'])
                if any(n['tag']=='permissions' for n in walk(component['node'])) or re.search(r'reprinted|reproduced (?:with|from)|permission (?:of|from)|not (?:included|covered) (?:in|by).*licen[cs]e|third.party|all rights reserved',text,re.I):exclusions.append(component['path'])
            a['component_input_exclusion_paths']=exclusions
            a['component_policy']='Explicit exceptions excluded from future input pending permission review; images excluded, separate grants never inferred.'
            m=metadata[row['pmid']]
            record={'schema_version':'plan003-source-v1','subset_role':name,'metadata':m,
                    'source':{'raw_path':response['path'],'raw_sha256':p['source_sha256'],'retrieved_at_utc':response['retrieved_at_utc'],'container_article_index':p.get('source_container_article_index',1),'query_frame':row.get('selection_frame','original_PubMed_frame'),'publication_year_stratum':row['year']},
                    'structured_jats':p,'corpus_acceptance':row['corpus_acceptance'],'publication_check':row['publication_check'],
                    'qc':a,'reference_target':{'source':'Original PubMed author abstract fields','structured_abstract':m['abstract'],'alignment_evidence':a.get('target_alignment_review') or a['target_alignment'],'jats_targets_preserved_separately':True},
                    'future_input_exclusions':{'B_source_paths':a.get('future_target_exclusion_paths',[]),'explicit_third_party_component_paths':exclusions,'all_isolated_targets':p['isolated_targets'],'images':True},
                    'model_input_produced':False}
            lines.append(json.dumps(record,ensure_ascii=False))
            row['corpus_role']=name
        temporary=output.with_suffix('.tmp')
        temporary.write_text('\n'.join(lines)+'\n',encoding='utf8')
        temporary.replace(output)
        artifacts[name]={'path':str(output.relative_to(ROOT)),'sha256':hashlib.sha256(output.read_bytes()).hexdigest(),'bytes':output.stat().st_size,'records':len(rows)}
        subset_stats[name]={'years':dict(Counter(x['year'] for x in rows)),'license_uris':dict(Counter(u for x in rows for u in x['acceptance_audit']['rights']['license_uris'])),'sampling_frames':dict(Counter(x.get('selection_frame','original_PubMed_frame') for x in rows)),'B_records':sum(bool(x['acceptance_audit'].get('future_target_exclusion_paths')) for x in rows),'component_exclusion_records':sum(bool(x['acceptance_audit'].get('component_input_exclusion_paths')) for x in rows)}
    for row in good[310:]:row['corpus_role']='accepted_reserve'
    for row in report['records']:
        if not row['corpus_acceptance']['accepted']:row['corpus_role']='scientific_exclusion' if row['acceptance_audit'].get('scientific_review',{}).get('status')=='excluded' else 'not_accepted_reserve_or_unavailable'
    report['corpus_release']={'status':'freeze_ready_pending_researcher_closure_and_D006','main_pmids':[x['pmid'] for x in main],'pilot_pmids':[x['pmid'] for x in pilot],'accepted_reserve_pmids':[x['pmid'] for x in good[310:]],'artifacts':artifacts,'subset_stats':subset_stats,
        'selection':'First 310 evidence-accepted records in documented deterministic acquisition order. Pilot: seeded shuffle of strong-family groups, whole groups until exactly10; main=remaining300. No training, fold or test assignment.',
        'pilot_seed':'1729:plan003:independent-pilot-groups','strong_family_overlap_main_pilot':[],'direct_exposure_overlap':[],
        'D006_recommendation':'300 main +10 independent pilot; D006 remains open pending researcher and measured Colab representation cost.',
        'sampling_caveat':'Original PubMed-frame 200 plus current core-OA-filtered frame are not statistically equivalent; final corpus is a mixed-frame licensed research sample, not representative prevalence or unbiased estimate of all PD literature.',
        'transfer':'Use immutable raw cache and source JSONL under data/ in existing Drive artifact layout; copy selected artifacts once by hash to Colab local disk. No Drive transfer or Colab run observed.',
        'model_input_readiness':False,'handoff':['Target/alternate-summary isolation and mandatory B-path exclusions in every representation','Explicit third-party component exclusions; no image content','MathML/table/figure-caption source-aware serialization and compact representation trials','Grouped CV using strong-family graph; weak source hints remain inspectable; no fold/test here','D004, D006 and D011 teacher approval remain open']}
    report['status']='S4_S5_S6_freeze_ready_pending_researcher_closure'
    report['s4_status']='bounded acquisition stopped at sufficient accepted pool; no further network authorized by this status'
    report['budget']={k:v for k,v in state.items() if k not in ('responses','candidate_ids')}
    report['cache_responses']=state['responses']
    (ROOT/'results/feasibility/plan003_acquisition.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print(json.dumps({'main':len(main),'pilot':len(pilot),'accepted_reserve':len(good)-310,'artifacts':artifacts,'stats':subset_stats}))

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--prepare-release',action='store_true');args=parser.parse_args()
    report=run()
    if args.prepare_release:prepare_release()
    else:print(json.dumps(report['acceptance_summary']))
