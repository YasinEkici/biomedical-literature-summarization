"""Derive explicitly provisional metadata projections from audited strata."""
import csv
import hashlib
import json
from pathlib import Path


def derive(rows, audits, samples, scenarios, pilot, loss_rates):
    derived=[]
    for row in rows:
        cid=row['candidate_id']
        records={x['pmid']:x for x in audits if x['candidate_id']==cid}
        required=('title','abstract','authors','journal','date','publication_type')
        complete_records=[x for x in records.values() if x['record_kind']=='journal_article' and all(x[k+'_present']=='True' for k in required)]
        row['metadata_b_complete_candidates']=len(complete_records)
        row['metadata_a_core_complete_candidates']=sum(x['license_index']=='core' for x in complete_records)
        estimate=0.0
        frame=0
        complete=True
        for stratum in samples[cid].values():
            ids=stratum['selected_pmids']
            frame+=stratum['unique_frame_n']
            if not ids or not set(ids)<=records.keys():
                complete=False
                continue
            core=sum(records[x]['license_index']=='core' and records[x]['record_kind']=='journal_article' for x in ids)
            estimate+=stratum['unique_frame_n']*core/len(ids)
        complete=complete and frame==int(row['research_potential'])
        row['estimated_core_metadata_pool']=round(estimate,1) if complete else None
        row['estimate_evidence']='stratum_weighted_metadata_only_not_final_eligibility'
        for n in scenarios:
            # Observed license-index surplus is not an eligible training reserve.
            row[f'observed_index_surplus_N{n}']=int(row['metadata_core_index'])-n-pilot
            row[f'estimated_index_surplus_N{n}']=round(estimate-n-pilot,1) if complete else None
        stress={str(loss):{str(n):round(estimate*(1-loss)-n-pilot,1) if complete else None for n in scenarios} for loss in loss_rates}
        derived.append(dict(candidate_id=cid,frame_unique_n=frame,estimate_available=complete,
                            hypothetical_qc_loss_surplus=stress,
                            caveat='Hypothetical losses; not measured QC yield. Full-text, scope and study-family eligibility unverified.'))
    return rows,derived


def main():
    root=Path('results/feasibility')
    cfg=json.loads(Path('configs/disease_feasibility.json').read_text(encoding='utf-8'))
    rows=list(csv.DictReader((root/'candidate_summary.csv').open(encoding='utf-8',newline='')))
    audits=list(csv.DictReader((root/'article_audit.csv').open(encoding='utf-8',newline='')))
    provenance=json.loads((root/'query_runs.json').read_text(encoding='utf-8'))
    if len(rows)!=8 or any(x['status']!='metadata_complete_fulltext_unverified' for x in rows):
        raise SystemExit('Cannot summarize an incomplete eight-candidate run')
    rows,analysis=derive(rows,audits,provenance['samples'],cfg['corpus_scenarios']['feasibility_main_sizes'],
                         cfg['corpus_scenarios']['independent_pilot_target'],cfg['s2']['hypothetical_qc_loss_rates'])
    with (root/'candidate_summary.csv').open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]))
        writer.writeheader();writer.writerows(rows)
    provenance['scenario_analysis']=analysis
    provenance['scenario_config_sha256']=hashlib.sha256(Path('configs/disease_feasibility.json').read_bytes()).hexdigest()
    collection_config=json.loads(json.dumps(cfg))
    collection_config['s2'].pop('hypothetical_qc_loss_rates',None)
    encoded=(json.dumps(collection_config,ensure_ascii=False,indent=2)+'\n').encode()
    if provenance['config_sha256']==provenance['scenario_config_sha256']:
        provenance['collection_config']=cfg
    elif provenance['config_sha256'] in (hashlib.sha256(encoded).hexdigest(),hashlib.sha256(encoded.replace(b'\n',b'\r\n')).hexdigest()):
        provenance['collection_config']=collection_config
    else:
        raise SystemExit('Collection config snapshot does not match recorded hash')
    provenance['article_audit_sha256']=hashlib.sha256((root/'article_audit.csv').read_bytes()).hexdigest()
    provenance['candidate_summary_sha256']=hashlib.sha256((root/'candidate_summary.csv').read_bytes()).hexdigest()
    provenance['source_sha256']={name:hashlib.sha256(Path(name).read_bytes()).hexdigest() for name in ('src/feasibility.py','src/ncbi_policy.py','scripts/summarize_feasibility.py')}
    (root/'query_runs.json').write_text(json.dumps(provenance,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Derived metadata-only scenarios; no final eligible corpus size inferred')


if __name__=='__main__':
    main()
