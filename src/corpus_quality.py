"""Offline S5 pilot checks; agent judgements remain in the acquisition manifest."""
import hashlib
import json
import math
import re
import time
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


def cohort_cues(text):
    return [name for name,pattern in [('PPMI',r'\bPPMI\b|Parkinson.s Progression Markers Initiative'),('UK_Biobank',r'UK Biobank'),('NHANES',r'\bNHANES\b'),('PDBP',r'\bPDBP\b')] if re.search(pattern,text,re.I)]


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


def run():
    start=time.perf_counter()
    out=ROOT/'results/feasibility/plan003_acquisition.json';report=json.loads(out.read_text())
    state=json.loads((ROOT/'data/raw/plan003/s4/budget/state.json').read_text())
    metadata={};articles={};pubmed_notices={}
    for value in state['responses'].values():
        raw=(ROOT/value['path']).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=value['sha256']:raise ValueError('Raw response hash mismatch')
        if b'<PubmedArticleSet' in raw:
            metadata.update({m['pmid']:m for m in parse_pubmed(raw)})
            for node in ET.fromstring(raw).findall('PubmedArticle'):
                pmid=node.findtext('MedlineCitation/PMID')
                pubmed_notices[pmid]=[{'type':n.get('RefType'),'pmid':n.findtext('PMID')} for n in node.findall('MedlineCitation/CommentsCorrectionsList/CommentsCorrections')]
        else:
            p=parse_jats(raw)
            if p['body'] is not None:articles[p['ids']['normalized_pmcid']]=(value,raw,p)
    # Existing exposure/family evidence; no network or new target calibration.
    exposure_files=list((ROOT/'data/raw/plan001/s3').glob('*.response'))
    exposure_text={}
    for path in exposure_files:
        p=parse_jats(path.read_bytes())
        if p['body']:exposure_text[p['ids']['normalized_pmcid']]=node_text(p['body'])
    exposure_cues={pmc:family_cues(t) for pmc,t in exposure_text.items()}
    exposure_cohorts={pmc:cohort_cues(t) for pmc,t in exposure_text.items() if cohort_cues(t)}
    same_ids=defaultdict(list);same_titles=defaultdict(list);all_cues={};all_cohorts={}
    for row in report['records']:
        m=metadata[row['pmid']];audit=row.setdefault('s5_pilot',{})
        audit['metadata_check']={k:bool(v) for k,v in {'pmid':m['pmid'],'title':m['title'],'abstract':any(x['text'].strip() for x in m['abstract']),'authors':any(any(a.values()) for a in m['authors']),'journal':m['journal'],'publication_date':m['dates']['journal'] or m['dates']['article'],'publication_type':m['publication_types'],'source_url':m['source_url'],'english':'eng' in m['languages']}.items()}
        audit['doi_optional_present']=bool(m['doi'])
        audit['cached_linked_notices']=pubmed_notices.get(row['pmid'],[])
        audit['known_version_family_edges']=[{'source_pmid':row['pmid'],'target_pmid':n['pmid'],'relationship':n['type']} for n in audit['cached_linked_notices'] if n['type'] in ('UpdateOf','UpdateIn','RepublishedFrom','RepublishedIn')]
        audit['retraction_verification']='cached PubMed publication types/linked notices and local JATS only; no live retraction registry check'
        same_titles[re.sub(r'\W+','',m['title'].casefold())].append(row['pmid'])
        for k in ('pmcid','doi'):
            if m.get(k):same_ids[(k,m[k].casefold())].append(row['pmid'])
        text=m['title']+' '+' '.join(x['text'] for x in m['abstract'])
        audit['retraction_local_flags']=[]
        if row['pmcid'] in articles:
            value,raw,p=articles[row['pmcid']];root=ET.fromstring(raw)
            identity=parse_jats(raw,{k:m.get(k) for k in ('pmid','pmcid','doi')})
            audit['identity_check']={'pmid_pmcid_doi_expected_checked':True,'mismatch':any(w['code'] in ('identifier_mismatch','conflicting_article_id') for w in identity['warnings'])}
            if audit['identity_check']['mismatch']:raise ValueError('Identity mismatch in S5')
            article=next(n for n in root.iter() if local(n.tag)=='article')
            meta=next(n for n in article.iter() if local(n.tag)=='article-meta')
            audit['rights']=article_rights(meta)
            primary=next((n for n in meta if local(n.tag)=='abstract' and (n.get('abstract-type') or '').lower() in ('','structured','unstructured')),None)
            ps=[n for n in primary.iter() if local(n.tag)=='p'] if primary is not None else []
            author=normalize(' '.join(candidate_text(n) for n in ps) if ps else candidate_text(primary) if primary is not None else '')
            pubmed=normalize(' '.join(x['text'] for x in m['abstract']))
            audit['target_alignment']={'primary_author_abstract_present':bool(author),'normalized_equal':author==pubmed,'lexical_similarity_diagnostic':round(SequenceMatcher(None,author,pubmed,autojunk=False).ratio(),5),'decision':'same' if author==pubmed else 'source_version_or_format_difference_requires_review','threshold_policy':'No acceptance threshold inferred from this diagnostic.'}
            text+=' '+node_text(p['body'])
            paths={n['path']:n for n in walk(p['body'])}
            audit['leakage_review']=[dict(signal=x,disposition=audit.get('signal_dispositions',{}).get(x['path'],'natural_scientific_overlap_preserve' if x['category']=='D' else 'pending_context_review' if x.get('review_required') else 'diagnostic_context_preserve'),content_deleted=False) for x in p['leakage_candidates']]
            audit['table_audit']=[]
            for table in p['tables']:
                n=table['node'];tags=Counter(x['tag'] for x in walk(n))
                spans=[{'path':x['path'],'attributes':{k:v for k,v in x['attributes'].items() if k in ('rowspan','colspan')}} for x in walk(n) if any(k in ('rowspan','colspan') and v.isdigit() and int(v)>1 for k,v in x['attributes'].items())]
                audit['table_audit'].append(dict(path=table['path'],body_external=not table['path'].startswith('/article[1]/body['),scope=table.get('scope'),xref_paths=table.get('xref_paths'),rows=tags['tr'],cells=tags['td']+tags['th'],caption_present=bool(tags['caption']),footnotes_present=bool(tags['fn'] or tags['table-wrap-foot']),span_cell_count=len(spans),span_examples=spans[:3],image_only=table.get('image_only',False),component_rights='unverified_not_inferred_from_article'))
            component_notes=[]
            for component in p['tables']+p['figures']:
                if re.search(r'reproduced|reprinted|adapted|permission|courtesy|copyright',node_text(component['node']),re.I):component_notes.append(component['path'])
            audit['third_party_review_paths']=component_notes
            source_body=next((n for n in article if local(n.tag)=='body'),None)
            same_text=node_text(p['body'])==''.join(source_body.itertext())
            source_tables=[n for n in article.iter() if local(n.tag)=='table-wrap']
            if not same_text or len(source_tables)!=len(p['tables']):raise ValueError('Source structure mismatch')
            audit['source_integrity']={'raw_sha256':value['sha256'],'tree_text_preserved':same_text,'table_count_matches_source':True,'parser_status':p['status']}
            audit['warnings']={code:sum(w['code']==code for w in p['warnings']) for code in {w['code'] for w in p['warnings']}}
            audit['section_titles']=[' '.join(node_text(n).split()) for n in walk(p['body']) if n['tag']=='title']
            for node in root.iter():
                if local(node.tag)=='related-article' and re.search('retract|withdraw',str(node.attrib),re.I):audit['retraction_local_flags'].append(dict(node.attrib))
        else:audit['rights']={'status':'not_locally_verifiable','third_party_grants':'not_inferred'}
        all_cues[row['pmid']]=family_cues(text)
        all_cohorts[row['pmid']]=cohort_cues(text)
        audit['family']={'registration_or_accession_candidates':all_cues[row['pmid']],'cohort_mentions':all_cohorts[row['pmid']],'exposure_cue_matches':[pmc for pmc,cues in exposure_cues.items() if set(cues)&set(all_cues[row['pmid']])],'status':'pending_family_resolution','caveat':'Body mentions can cite other studies; shared public cohort is not proof of identical subjects.'}
        audit['qc_role']='prespecified_agent_QC_not_method_calibration; no split assignment'
    duplicate_groups=[v for v in list(same_ids.values())+list(same_titles.values()) if len(v)>1]
    summary=Counter();unresolved=0
    for row in report['records']:
        a=row['s5_pilot'];science=a.get('scientific_review',{'status':'unresolved'})
        a['task_b_scientific_suitability']='provisional' if science['status']=='eligible' else science['status']
        reasons=[]
        if science['status']=='excluded':reasons.append(science['reason_code'])
        elif science['status']!='eligible':reasons.append('scientific_scope_unresolved')
        if row['access']!='retrieved':reasons.append('fulltext_unavailable_or_deferred')
        if a['rights']['status']!='core':reasons.append('license_'+a['rights']['status'])
        if not all(a['metadata_check'].values()):reasons.append('metadata_incomplete')
        if a.get('family_review',{}).get('confirmed_exposure_family'):reasons.append('confirmed_exposure_family')
        if a.get('family_review',{}).get('documented_overlap_evidence'):reasons.append('documented_exposure_cohort_overlap')
        if a.get('target_alignment',{}).get('decision')!='same' and row['access']=='retrieved' and not a.get('target_alignment_review',{}).get('resolved'):reasons.append('target_alignment_unresolved')
        if any(n['type'] in ('ErratumIn','RetractedIn','RetractionOf') for n in a['cached_linked_notices']):reasons.append('linked_notice_requires_review')
        if any(x['disposition']=='pending_context_review' for x in a.get('leakage_review',[])) and not a.get('leakage_context_review',{}).get('resolved'):reasons.append('leakage_context_unresolved')
        a['task_a_status']='provisional_candidate' if not reasons else 'not_provisional'
        a['task_a_reasons']=reasons
        a['task_b_shared_core_status']=a['task_a_status']
        a['final_acceptance']=False
        a['pilot_disposition']='provisional_candidate' if not reasons else 'scientific_exclusion' if science['status']=='excluded' else 'outside_core_license' if a['rights']['status']=='noncore' else 'unresolved_or_unavailable'
        a['future_input_constraints']=['isolate_structural_targets','respect_recorded_target_block_paths','resolve_component_rights','math_and_table_aware_serialization','family_and_retraction_clearance_before_final_acceptance']
        summary['scientific_'+science['status']]+=1;summary['license_'+a['rights']['status']]+=1
        summary['task_a_provisional']+=not reasons
        summary['task_b_abstract_scientifically_suitable']+=science['status']=='eligible'
        summary['task_b_shared_core_provisional']+=not reasons
        if science['status']=='unresolved' or a['rights']['status'] in ('conflicting','unknown','not_locally_verifiable') or any('unresolved' in x or 'overlap' in x for x in reasons) or a['family']['exposure_cue_matches']:unresolved+=1
    report['s5_current']={'status':'iterative_QC_pending_researcher_review; S5_not_completed','reviewer':'agent_not_domain_expert','summary':dict(summary),'unresolved_records_union':unresolved,'duplicate_groups':duplicate_groups,'exposure_family_cues':exposure_cues,'exposure_cohort_mentions':exposure_cohorts,'exclusion_reason_counts_overlapping':dict(Counter(reason for x in report['records'] for reason in x['s5_pilot']['task_a_reasons'])),'budget_scenarios':budget_scenarios(summary['task_a_provisional'],state,len(report['records'])),'automated_elapsed_seconds':round(time.perf_counter()-start,3),'network_requests':0,'scientific_review_caveat':'Agent screening and targeted local source QC, not final expert validation. Family/retraction verification and component permissions remain acceptance gates.'}
    report['s5_current']['dispositions_nonoverlapping']=dict(Counter(x['s5_pilot']['pilot_disposition'] for x in report['records']))
    report['cycle_comparison']={}
    for label,rows in [('first100',report['records'][:100]),('second100',report['records'][100:]),('cumulative',report['records'])]:
        report['cycle_comparison'][label]=dict(candidates=len(rows),fulltexts=sum(x['access']=='retrieved' for x in rows),science=dict(Counter(x['s5_pilot'].get('scientific_review',{}).get('status','unresolved') for x in rows)),rights=dict(Counter(x['s5_pilot']['rights']['status'] for x in rows)),provisional=sum(x['s5_pilot']['task_a_status']=='provisional_candidate' for x in rows),final=sum(x['s5_pilot']['final_acceptance'] for x in rows),access=dict(Counter(x['access'] for x in rows)),exclusion_reasons=dict(Counter(z for x in rows for z in x['s5_pilot']['task_a_reasons'])))
    if state.get('cycle2'):
        reviewed={x['pmid'] for x in report['records'] if x['s5_pilot'].get('scientific_review') and x['access']!='not_requested_after_checkpoint_stop'}
        with SharedPolicy(ROOT/'data/raw/plan003/s4/budget').state() as latest:
            for index,batch in enumerate(latest['batches'][4:],5):
                if batch.get('completed') and set(batch['ids'])<=reviewed:
                    batch['qc_checked']=True
                    report.setdefault('cycle2_qc_checkpoints',{}).setdefault(str(index),{'completed_batch':index,'new_group_so_far':report['cycle_comparison']['second100'],'systematic_issue_observed':False})
    out.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report['s5_current']['summary']));print('Unresolved union',unresolved)


if __name__=='__main__':run()
