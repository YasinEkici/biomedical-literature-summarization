"""Plan 003 S4: bounded candidate acquisition; never final scientific acceptance."""
import hashlib
import csv
import json
import os
from pathlib import Path
import random
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zlib
from datetime import datetime, timezone
from collections import Counter
from src.feasibility import Client, parse_pubmed
from src.ncbi_policy import SharedPolicy, PolicyStop
from src.jats_parser import parse_jats, local

ROOT = Path(__file__).resolve().parents[1]


def oai_error_details(data, params, status, private_values=(), trusted_request=False):
    """Only authenticated-by-shape, matching OAI item errors are non-systemic."""
    safe=data.decode('utf8',errors='replace')[:4096]
    for value in private_values:
        if value:
            for variant in (value,urllib.parse.quote(value),urllib.parse.quote_plus(value)):
                safe=safe.replace(variant,'[REDACTED]')
    safe=re.sub(r'[\w.+%-]+@[\w.-]+','[REDACTED_EMAIL]',safe)
    info=dict(http_status=status,oai_error_codes=[],safe_response=safe,classification='ambiguous_service_error',stop_reason='unresolved HTTP/protocol error')
    if len(data)>4096:return info
    try: root=ET.fromstring(data)
    except ET.ParseError:return info
    ns='{http://www.openarchives.org/OAI/2.0/}'
    request=root.find(ns+'request')
    codes=[n.get('code') for n in root.findall(ns+'error')]
    info['oai_error_codes']=codes
    match=request is not None and request.get('identifier')=='oai:pubmedcentral.nih.gov:'+params.get('pmcid','')[3:] and request.get('verb')=='GetRecord' and request.get('metadataPrefix')=='pmc'
    # PMC's observed error envelope omits request attributes. Accept only when
    # tied to our allowlisted, non-redirected outbound request and official base.
    if trusted_request and request is not None and not request.attrib and (request.text or '').strip()=='https://pmc.ncbi.nlm.nih.gov/api/oai/v1/mh/' and re.fullmatch(r'PMC[0-9]+',params.get('pmcid','')):
        match=True;info['request_binding']='local allowlisted request; server omits echoed attributes'
    if status in (200,400) and root.tag==ns+'OAI-PMH' and match and codes and set(codes)<= {'cannotDisseminateFormat','idDoesNotExist'}:
        info.update(classification='record_format_unavailable',stop_reason=None)
    return info


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class AcquisitionClient(Client):
    def __init__(self, directory, email, policy=None, opener=None):
        super().__init__(directory, email, policy=policy)
        if not email:
            raise ValueError('Private local contact required')
        self.budget = SharedPolicy(Path(directory) / 'budget')
        self.opener = opener or urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())

    def persist(self, state):
        p = self.budget.directory / 'checkpoint.tmp'
        p.write_text(json.dumps(state), encoding='utf8')
        p.replace(self.budget.directory / 'state.json')

    def begin_bulk(self):
        """One authorized extension; never reset prior spending or circuit state."""
        with self.budget.state() as s:
            if s.get('stopped'): raise PolicyStop('Existing acquisition stop must be reported')
            if s.get('bulk',{}).get('completed'):raise PolicyStop('Authorized bulk job completed; no further acquisition')
            s.setdefault('bulk', dict(baseline={k:s.get(k,0) for k in ('requests','bytes','storage_bytes')},
                                     requests=0,bytes=0,storage_bytes=0,cache_hits=0,retries=0,candidate_ids=[]))
        self.bulk=True

    def admit_candidates(self, pmcids):
        if not getattr(self,'bulk',False):raise ValueError('Bulk not initialized')
        if any(not re.fullmatch(r'PMC[0-9]+',i) for i in pmcids):raise ValueError('Invalid PMCID')
        with self.budget.state() as s:
            old=set(s['bulk']['candidate_ids'])
            if len(old.union(pmcids))>800:raise PolicyStop('800 new metadata candidate limit')
            s['bulk']['candidate_ids']=sorted(old.union(pmcids))

    def begin_batch(self, ids):
        if not ids or len(ids) > 25 or len(ids) != len(set(ids)):
            raise ValueError('Batch must contain 1–25 unique candidates')
        with self.budget.state() as s:
            if s.get('stopped'):
                raise PolicyStop('Acquisition stopped; report before resuming')
            if s.get('bulk',{}).get('completed'):
                raise PolicyStop('Authorized acquisition completed; no legacy batch restart')
            batches = s.setdefault('batches', [])
            if batches and batches[-1]['ids'] == ids:
                return
            if batches and not batches[-1].get('completed'):
                raise PolicyStop('Previous batch incomplete')
            if s.get('cycle2') and len(batches)>=5 and not batches[-1].get('qc_checked'):
                raise PolicyStop('Previous acquisition batch requires S5 QC before expansion')
            old = set(s.get('candidate_ids', []))
            ceiling=200 if s.get('cycle2') else 100
            if old.intersection(ids) or len(old.union(ids)) > ceiling:
                raise PolicyStop('Cumulative unique candidate boundary')
            s['candidate_ids'] = sorted(old.union(ids))
            batches.append(dict(ids=ids, requests=0, bytes=0, storage_bytes=0, cache_hits=0, retries=0))

    def get(self, endpoint, params, diagnostic=False):
        bulk = getattr(self, 'bulk', False)
        if endpoint == 'oai':
            if set(params) != {'pmcid'} or not re.fullmatch(r'PMC[0-9]+', params['pmcid']):
                raise ValueError('Invalid OAI scope')
        elif bulk and endpoint in ('esearch', 'elink', 'efetch'):
            allowed = {'db','dbfrom','id','term','retmode','retmax','retstart','usehistory','WebEnv','query_key','cmd','linkname'}
            if not set(params) <= allowed or params.get('db') not in ('pubmed','pmc'):
                raise ValueError('Invalid bounded bulk request')
            if endpoint == 'efetch' and (not re.fullmatch(r'[0-9]+(?:,[0-9]+)*',params.get('id','')) or len(params['id'].split(',')) > 200):
                raise ValueError('Invalid batch identifiers')
        elif endpoint == 'efetch':
            self.validate_request(endpoint, params)
        else:
            raise ValueError('Only batch PubMed metadata and article OAI requests allowed')
        key = hashlib.sha256(json.dumps([endpoint, params], sort_keys=True).encode()).hexdigest()
        path = self.cache / (key + '.xml')
        with self.budget.state() as s:
            if s.get('stopped'):
                raise PolicyStop('Acquisition stopped; report before resuming')
            b = s['bulk'] if bulk else s['batches'][-1]
            if bulk and params.get('db')=='pmc' and endpoint in ('elink','efetch') and 'id' in params and not {'PMC'+i for i in params['id'].split(',')}.issubset(b['candidate_ids']):
                raise ValueError('PMC metadata/fulltext outside admitted candidate scope')
            if not bulk and endpoint == 'efetch' and not set(params['id'].split(',')).issubset(b['ids']):
                raise ValueError('Metadata outside current batch')
            if endpoint == 'oai' and params['pmcid'] not in b.get('allowed_pmcids', []):
                raise ValueError('OAI article not linked to current batch metadata')
            cache = s.setdefault('responses', {})
            if path.exists():
                data = path.read_bytes()
                if hashlib.sha256(data).hexdigest() != cache.get(key, {}).get('sha256'):
                    raise PolicyStop('Cache integrity failure')
                b['cache_hits'] += 1
                self.runs.append(dict(endpoint=endpoint, params=params, cache_hit=True, **cache[key]))
                return data
            if endpoint == 'oai':
                url = 'https://pmc.ncbi.nlm.nih.gov/api/oai/v1/mh/?' + urllib.parse.urlencode(dict(verb='GetRecord', identifier='oai:pubmedcentral.nih.gov:' + params['pmcid'][3:], metadataPrefix='pmc'))
                req = urllib.request.Request(url)
            else:
                values = dict(params, tool='biomedical_corpus_s4', email=self.email)
                req = urllib.request.Request('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/' + endpoint + '.fcgi', data=urllib.parse.urlencode(values).encode())
            req.add_header('Accept-Encoding', 'gzip, deflate')
            for attempt in range(1 if diagnostic else 2):
                base=s['bulk']['baseline'] if bulk else s.get('cycle2',{})
                wire_limit=1024**3 if bulk else 200*1024**2
                batch_limit=1024**3 if bulk else 50*1024**2
                used_requests=s.get('requests',0)-base.get('requests',0)
                used_bytes=s.get('bytes',0)-base.get('bytes',0)
                used_storage=s.get('storage_bytes',0)-base.get('storage_bytes',0)
                # Keep this daytime checkpoint below PMC's >100-request off-peak rule.
                if used_requests >= 100 or b['requests'] >= (1000 if bulk else 30) or used_bytes >= wire_limit or b['bytes'] >= batch_limit or used_storage >= wire_limit or b['storage_bytes'] >= batch_limit:
                    s['stopped'] = 'request_budget'; self.persist(s)
                    raise PolicyStop('HTTP attempt budget reached')
                self.policy.acquire()
                s['requests'] = s.get('requests', 0) + 1; b['requests'] += 1
                if attempt: b['retries'] += 1
                event=dict(endpoint=endpoint, params=params, attempt=attempt+1, started_at_utc=datetime.now(timezone.utc).isoformat(), outcome='started')
                event['base_url']='https://pmc.ncbi.nlm.nih.gov/api/oai/v1/mh/' if endpoint=='oai' else 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'+endpoint+'.fcgi'
                event['request_parameters']=dict(verb='GetRecord',identifier='oai:pubmedcentral.nih.gov:'+params['pmcid'][3:],metadataPrefix='pmc') if endpoint=='oai' else dict(params)
                if diagnostic:
                    event['purpose']='researcher_authorized_single_diagnostic'
                    b['diagnostic_requests']=b.get('diagnostic_requests',0)+1
                s.setdefault('attempts',[]).append(event)
                self.persist(s)
                try:
                    with self.opener.open(req, timeout=60) as response:
                        parts = []
                        while True:
                            remaining = min(batch_limit-b['bytes'], wire_limit-(s.get('bytes', 0)-base.get('bytes',0)))
                            if remaining <= 0:
                                raise PolicyStop('Download byte budget reached')
                            part = response.read(min(65536, remaining))
                            if not part: break
                            parts.append(part)
                            s['bytes'] = s.get('bytes', 0)+len(part); b['bytes'] += len(part)
                            self.persist(s)
                        wire = b''.join(parts)
                        encoding = response.headers.get('Content-Encoding', '').lower()
                    limit = min(batch_limit-b['storage_bytes'], wire_limit-(s.get('storage_bytes', 0)-base.get('storage_bytes',0)))
                    if encoding in ('gzip', 'deflate'):
                        dec = zlib.decompressobj(31 if encoding == 'gzip' else 15)
                        data = dec.decompress(wire, limit+1)
                        if not dec.eof: raise PolicyStop('Compressed response incomplete or storage limit')
                    elif not encoding or encoding == 'identity': data = wire
                    else: raise PolicyStop('Unexpected content encoding')
                    if len(data) > limit: raise PolicyStop('Storage budget reached')
                    if any(v and any(z.encode() in data for z in (v, urllib.parse.quote(v), urllib.parse.quote_plus(v))) for v in (self.email, os.getenv('NCBI_API_KEY'))):
                        raise PolicyStop('Private value reflected; response not saved')
                    if b'<html' in data[:1000].lower() or b'rate limit exceeded' in data[:3000].lower():
                        try: self.policy.signal(403)
                        except PolicyStop: pass
                        raise PolicyStop('Access challenge or rate warning')
                    try:
                        if bulk and params.get('retmode') == 'json':
                            decoded=json.loads(data)
                            if decoded.get('error'):raise PolicyStop('Entrez service error')
                        else:
                            decoded=ET.fromstring(data)
                            if any(local(n.tag).upper()=='ERROR' for n in decoded.iter()):raise PolicyStop('Entrez service error')
                    except (ET.ParseError,json.JSONDecodeError): raise PolicyStop('Unexpected malformed service response') from None
                    if endpoint=='oai' and any(local(n.tag)=='error' for n in ET.fromstring(data).iter()):
                        info=oai_error_details(data,params,200,(self.email,os.getenv('NCBI_API_KEY')),trusted_request=True)
                        event.update(info)
                        if info['classification']!='record_format_unavailable':raise PolicyStop('Unclassified OAI protocol error')
                    path.write_bytes(data)
                    s['storage_bytes'] = s.get('storage_bytes', 0)+len(data); b['storage_bytes'] += len(data)
                    cache[key] = dict(sha256=hashlib.sha256(data).hexdigest(), retrieved_at_utc=datetime.now(timezone.utc).isoformat(), path=str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else path.name, bytes=len(data))
                    event['outcome']='received'
                    self.runs.append(dict(endpoint=endpoint, params=params, cache_hit=False, **cache[key]))
                    self.persist(s)
                    return data
                except (urllib.error.URLError, TimeoutError) as error:
                    code = getattr(error, 'code', None)
                    event.update(outcome='http_failure',http_status=code)
                    if isinstance(error, urllib.error.HTTPError):
                        remaining=min(8192,batch_limit-b['bytes'],wire_limit-(s.get('bytes',0)-base.get('bytes',0)))
                        body=error.read(max(0,remaining)) if error.fp is not None else b''
                        s['bytes']=s.get('bytes',0)+len(body);b['bytes']+=len(body)
                        encoding=(error.headers or {}).get('Content-Encoding','').lower()
                        error.close()
                        decoded=body
                        if encoding in ('gzip','deflate'):
                            try:decoded=zlib.decompressobj(31 if encoding=='gzip' else 15).decompress(body,4097)
                            except zlib.error:decoded=b''
                        info=oai_error_details(decoded,params,code,(self.email,os.getenv('NCBI_API_KEY')),trusted_request=endpoint=='oai')
                        event.update(info)
                        if endpoint=='oai' and info['classification']=='record_format_unavailable':
                            event['outcome']='record_unavailable'
                            # Preserve a bounded, redacted protocol response, never a raw error page.
                            safe=info['safe_response'].encode()
                            if len(safe)>min(50*1024**2-b['storage_bytes'],200*1024**2-(s.get('storage_bytes',0)-base.get('storage_bytes',0))):
                                s['stopped']='error_storage_budget';self.persist(s)
                                raise PolicyStop('Error storage budget exhausted')
                            path.write_bytes(safe)
                            s['storage_bytes']=s.get('storage_bytes',0)+len(safe);b['storage_bytes']+=len(safe)
                            cache[key]=dict(sha256=hashlib.sha256(safe).hexdigest(),retrieved_at_utc=datetime.now(timezone.utc).isoformat(),path=str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else path.name,bytes=len(safe),classification='record_format_unavailable',http_status=code)
                            self.runs.append(dict(endpoint=endpoint,params=params,cache_hit=False,**cache[key]))
                            self.persist(s)
                            return safe
                    if code in (401,403,429):
                        try: self.policy.signal(code)
                        except PolicyStop: pass
                    if not diagnostic and attempt == 0 and (code in (500,502,503,504) or code is None):
                        time.sleep(1); continue
                    s['stopped'] = 'http_failure_' + str(code); self.persist(s)
                    raise PolicyStop('HTTP failure; acquisition stopped') from None
                except (PolicyStop, zlib.error) as error:
                    event['outcome']='response_or_budget_stop'
                    s['stopped'] = type(error).__name__; self.persist(s)
                    raise PolicyStop('Response/budget safety stop') from None


def candidate_order(limit=100):
    """Reuse complete, hash-verified year pools; no first-N sampling."""
    requests = json.loads((ROOT/'results/feasibility/query_runs.json').read_text())['requests']
    exclusions = json.loads((ROOT/'results/feasibility/s3_sample.json').read_text())['articles']
    extra = json.loads((ROOT/'results/feasibility/plan003_development_exposure.json').read_text())
    excluded = {x['pmid'] for x in exclusions + extra['records']} | {extra['unverified_example']['pmid']}
    pools = {}; provenance = []; seen = set()
    for q in requests:
        p = q['params']
        if q['endpoint'] != 'esearch' or p.get('retmax') != 9999 or '"Parkinson Disease"' not in p.get('term',''): continue
        path = ROOT/'data/raw/plan001'/ (q['cache_key']+'.response')
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != q['response_sha256']: raise PolicyStop('Year pool hash mismatch')
        r = json.loads(data)['esearchresult']
        if len(r['idlist']) != int(r['count']) or r.get('errorlist'): raise PolicyStop('Incomplete year pool')
        year = re.search(r'AND (202[3-6])\[dp\]$', p['term']).group(1)
        pools[year] = sorted(set(r['idlist'])-excluded-seen, key=int); seen.update(r['idlist'])
        random.Random('1729:plan003:'+year).shuffle(pools[year])
        provenance.append(dict(year=year, query=p['term'], count=r['count'], query_translation=r.get('querytranslation'), warnings=r.get('warninglist'), source_hash=q['response_sha256'], retrieved_at=q['retrieved_at']))
    if set(pools) != {'2023','2024','2025','2026'}: raise PolicyStop('Missing year pool')
    sizes = {y:len(v) for y,v in pools.items()}; used = Counter(); order = []
    if limit not in (100,200):raise ValueError('Only approved candidate ceilings supported')
    for index in range(limit):
        # Largest proportional deficit: each prefix approximates year proportions.
        y = max(sorted(pools), key=lambda y: (index+1)*sizes[y]/sum(sizes.values())-used[y])
        order.append(dict(pmid=pools[y][used[y]], year=y)); used[y] += 1
    return dict(seed=1729, method='proportional year deficit schedule; independently shuffled complete year pools', provenance=provenance, excluded_pmids=sorted(excluded), candidates=order, study_family_status='unresolved; S5 must resolve before any final acceptance')


def qc(metadata, raw):
    r = parse_jats(raw, {k: metadata.get(k) for k in ('pmid','pmcid','doi')})
    root = ET.fromstring(raw)
    meta = next((n for n in root.iter() if local(n.tag)=='article-meta'), None)
    rights=article_rights(meta) if meta is not None else {'status':'unknown','license_uris':[]}
    licenses=rights['license_uris'];core=rights['status']=='core'
    sets = [n.text for n in root.iter() if local(n.tag)=='setSpec']
    def body_text(n): return n['text'] + ''.join(body_text(c)+c['tail'] for c in n['children'])
    return dict(parser_status=r['status'], review_required=r['review_required'], review_reasons=r['review_reasons'], warnings=r['warnings'], risk_categories=dict(Counter(x['category'] for x in r['leakage_candidates'])), isolated_targets=len(r['isolated_targets']), license_uris=licenses, core_license=core, pmc_open='pmc-open' in sets, component_rights='unverified; S5 review', body_words=len(body_text(r['body']).split()) if r['body'] else None, abstract_words=sum(len(x['text'].split()) for x in metadata['abstract']), raw_sha256=r['source_sha256'])


def article_rights(meta):
    """Read article permissions, including ALI text license_ref; never component grants."""
    permissions=[n for n in meta if local(n.tag)=='permissions']
    uris=[];evidence=[];prose=[]
    for p in permissions:
        for n in p.iter():
            values=[v for k,v in n.attrib.items() if k.endswith('href')]
            if local(n.tag)=='license_ref':values.append(''.join(n.itertext()).strip())
            if local(n.tag)=='license-p':
                t=' '.join(''.join(n.itertext()).split());prose.append(t)
                values.extend(re.findall(r'https?://creativecommons\.org/[^\s<>)]+',t))
            for v in values:
                if re.fullmatch(r'https?://creativecommons.org/(?:licenses/[a-z-]+|publicdomain/zero)/[0-9.]+/?',v,re.I):
                    uris.append(v);evidence.append({'node':local(n.tag),'uri':v})
    uris=list(dict.fromkeys(uris))
    families={'core' if re.fullmatch(r'https?://creativecommons.org/(licenses/by|publicdomain/zero)/[0-9.]+/?',v,re.I) else 'noncore' for v in uris}
    plain_core=any(re.search(r'Attribution (?:[0-9.]+ )?International License \(CC BY\)|under (?:the |a )?CC[- ]BY (?:license|[0-9])',t,re.I) and not re.search(r'CC[- ]BY[- ](?:NC|ND|SA)',t,re.I) for t in prose)
    conflict=len(families)>1 or ('noncore' in families and plain_core)
    status='conflicting' if conflict else next(iter(families)) if families else 'unknown'
    return dict(status=status,license_uris=uris,evidence=evidence,permissions_present=bool(permissions),prose_sha256=hashlib.sha256('\n'.join(prose).encode()).hexdigest(),third_party_grants='not_inferred; component-level terms require separate assessment')


def metadata_row(sel, m):
    row = dict(**sel,pmcid=m['pmcid'],doi=m['doi'], metadata_missing=[k for k in ('title','abstract','authors','journal','publication_types','source_url') if not m.get(k)], date_missing=not(m['dates']['journal'] or m['dates']['article']), publication_types=m['publication_types'], scientific_eligibility='pending_S5', retraction_status='publication_types checked; linked notices pending S5', study_family='unresolved', exposure='routine_fixed_QC; no method calibration or target-directed manual inspection', potential_exclusion=[], access='not_requested_after_checkpoint_stop', abstract_words=sum(len(x['text'].split()) for x in m['abstract']))
    types=' '.join(m['publication_types']).lower()
    if any(t in types for t in ('review','meta-analysis','case reports','editorial','comment','protocol','retracted')): row['potential_exclusion'].append('publication_type')
    protected=json.loads((ROOT/'results/feasibility/s3_sample.json').read_text())['articles'] + json.loads((ROOT/'results/feasibility/plan003_development_exposure.json').read_text())['records']
    if any(m.get(k) and str(m[k]).lower()==str(p.get(k,'')).lower() for p in protected for k in ('pmid','pmcid','doi')):
        row['potential_exclusion'].append('development_exposure_identity')
        row['access']='protected_development_exposure'
    return row


def license_prescreen(pmcid):
    matches=[r for r in csv.DictReader((ROOT/'results/feasibility/article_audit.csv').open(encoding='utf8')) if r['pmcid']==pmcid]
    labels={r['license_index'] for r in matches}
    return dict(label=next(iter(labels)) if len(labels)==1 else 'unknown',source='results/feasibility/article_audit.csv',status='historical_index_not_final_license',observed_at=sorted({r['retrieved_at'] for r in matches}))


def acquisition_summary(records):
    return dict(metadata_candidates=len(records),pmcid_present=sum(bool(r['pmcid']) for r in records),access=dict(Counter(r['access'] for r in records)),potential_publication_type_exclusions=sum('publication_type' in r['potential_exclusion'] for r in records),missing_metadata=dict(Counter(k for r in records for k in r['metadata_missing'])),missing_dates=sum(r['date_missing'] for r in records),missing_doi=sum(not r['doi'] for r in records),year_distribution=dict(Counter(r['year'] for r in records)),parser_status=dict(Counter(r['parser_status'] for r in records if 'parser_status' in r)),warnings=dict(Counter(w['code'] for r in records for w in r.get('warnings',[]))),risk_categories=dict(sum((Counter(r.get('risk_categories',{})) for r in records),Counter())),core_license_observed=sum(r.get('core_license',False) for r in records),license_uris=dict(Counter(u for r in records for u in r.get('license_uris',[]))),review_required=sum(r.get('review_required',False) for r in records))


def definite_type_exclusion(m):
    types={x.casefold() for x in m['publication_types']}
    excluded={'review','systematic review','meta-analysis','editorial','comment','published erratum','retraction notice','retracted publication','clinical trial protocol','preprint'}
    if types & excluded:return 'definite_publication_type'
    # Case series with systematic results remain conditional under D-015.
    if 'case reports' in types and re.search(r'\b(?:a|one|single) (?:unique )?(?:case|patient)\b',m['abstract'][0]['text'] if m['abstract'] else '',re.I) and not re.search(r'case series',m['title'],re.I):return 'single_case_report'
    return None


def run(cycle2=False, metadata_only=False, one_batch=False):
    directory = ROOT/'data/raw/plan003/s4'
    client = AcquisitionClient(directory, (ROOT/'.cache/ncbi-contact').read_text().strip())
    order = candidate_order(200 if cycle2 else 100)
    directory.mkdir(parents=True, exist_ok=True)
    lock = directory/('candidate_order_cycle2.json' if cycle2 else 'candidate_order.json')
    if lock.exists() and json.loads(lock.read_text()) != order: raise PolicyStop('Candidate order changed')
    lock.write_text(json.dumps(order,indent=2),encoding='utf8')
    output = ROOT/'results/feasibility/plan003_acquisition.json'
    report = json.loads(output.read_text()) if output.exists() else dict(status='in_progress', final_accepted_count=None, batches=[], records=[], source_order_sha256=hashlib.sha256(lock.read_bytes()).hexdigest())
    if cycle2:
        if order['candidates'][:100]!=report['candidate_order'][:100]:raise PolicyStop('Original candidate prefix changed')
        with client.budget.state() as s:
            if not s.get('cycle2'):
                if len(s['candidate_ids'])!=100 or s['requests']!=65 or not all(b.get('completed') for b in s['batches']):raise PolicyStop('Unexpected cycle1 boundary')
                s['cycle2']={k:s.get(k,0) for k in ('requests','bytes','storage_bytes')}
        report['candidate_order']=order['candidates']
    try:
        for offset in range(100 if cycle2 else 0,200 if cycle2 else 100,25):
            if len(report['batches']) > offset//25 and report['batches'][offset//25].get('completed'): continue
            selected = order['candidates'][offset:offset+25]; ids=[x['pmid'] for x in selected]
            client.begin_batch(ids)
            payload = client.get('efetch',dict(db='pubmed',id=','.join(ids),retmode='xml'))
            metadata = {r['pmid']:r for r in parse_pubmed(payload)}
            if set(metadata)!=set(ids): raise PolicyStop('Batch metadata missing or unexpected IDs')
            with client.budget.state() as s:
                s['batches'][-1]['allowed_pmcids']=[m['pmcid'] for m in metadata.values() if m['pmcid']]
            known={x['pmid'] for x in report['records']}
            report['records'].extend(metadata_row(sel,metadata[sel['pmid']]) for sel in selected if sel['pmid'] not in known)
            output.write_text(json.dumps(report,indent=2),encoding='utf8')
            if metadata_only:
                report['status']='awaiting_local_prescreen';break
            for sel in selected:
                row=next(x for x in report['records'] if x['pmid']==sel['pmid'])
                if row['access']!='not_requested_after_checkpoint_stop': continue
                m = metadata[sel['pmid']]
                row['license_prescreen']=license_prescreen(m['pmcid']) if m['pmcid'] else None
                pre=definite_type_exclusion(m) if cycle2 else None
                agent=row.get('s5_pilot',{}).get('scientific_review',{})
                if cycle2 and (pre or agent.get('status')=='excluded'):
                    row.update(access='prescreen_scientific_exclusion',prescreen_reason=pre or agent['reason_code'])
                elif not m['pmcid']: row['access']='no_pmcid_in_pubmed'
                elif row['license_prescreen']['label']=='conditional_cc':row['access']='deferred_noncore_historical_index'
                else:
                    raw=client.get('oai',dict(pmcid=m['pmcid']))
                    e=ET.fromstring(raw)
                    errors=[n.get('code') for n in e.iter() if local(n.tag)=='error']
                    if errors: row.update(access='oai_record_unavailable',oai_errors=errors)
                    else:
                        row.update(access='retrieved',**qc(m,raw))
                        if row['parser_status']=='quarantine' and any(w['code']=='identifier_mismatch' for w in row['warnings']):
                            raise PolicyStop('Primary identity mismatch')
                output.write_text(json.dumps(report,indent=2),encoding='utf8')
                acquired=[x for x in report['records'] if x.get('parser_status')]
                if len(acquired)>=3 and all(x['parser_status']=='quarantine' for x in acquired[-3:]):
                    raise PolicyStop('Three consecutive parser quarantines')
            with client.budget.state() as s:
                s['batches'][-1]['completed']=True
                report['batches']=[dict(b) for b in s['batches']]
            print(json.dumps(dict(batch=len(report['batches']),candidates=len(report['records']),requests=report['batches'][-1]['requests'],bytes=report['batches'][-1]['bytes'])),flush=True)
            if one_batch:
                report['status']='batch_complete_pending_QC';break
        else:report['status']='S4_checkpoint_complete'
        report.pop('stop_reason',None)
    except PolicyStop as error:
        report['status']='stopped'; report['stop_reason']=str(error)
        with client.budget.state() as s:
            s['stopped']=s.get('stopped') or 'checkpoint_quality_stop'
    finally:
        with client.budget.state() as s:
            report['budget']={k:v for k,v in s.items() if k not in ('responses','candidate_ids')}
            report['batches']=[dict(b) for b in s.get('batches',[])]
            report['cache_responses']=s.get('responses',{})
        report['summary']=acquisition_summary(report['records'])
        report['s4_status']=report['status']+'; no final eligibility or split assignment'
        report.setdefault('provenance_history',[]).extend(client.runs)
        report['provenance']=client.runs
        output.write_text(json.dumps(report,indent=2),encoding='utf8')
    print(json.dumps(dict(status=report['status'],candidates=len(report['records']),stop_reason=report.get('stop_reason'))))


def bulk_client():
    report=json.loads((ROOT/'results/feasibility/plan003_acquisition.json').read_text(encoding='utf8'))
    if report.get('corpus_release'):raise PolicyStop('Corpus release prepared; new acquisition needs researcher scope')
    c=AcquisitionClient(ROOT/'data/raw/plan003/s4',(ROOT/'.cache/ncbi-contact').read_text(encoding='utf8').strip(),policy=SharedPolicy(ROOT/'.cache/ncbi-policy'))
    c.begin_bulk()
    return c

def search(c,**params):
    r=json.loads(c.get('esearch',dict(params,retmode='json')))['esearchresult']
    if r.get('errorlist') or r.get('warninglist'):raise PolicyStop('Search warning/error; inspect cached response')
    return r

def build_core_frame():
    c=bulk_client()
    cfg=json.loads((ROOT/'configs/disease_feasibility.json').read_text(encoding='utf8'))
    q=next(x['disease_query'] for x in cfg['candidates'] if x['id']=='parkinson_disease')
    term=cfg['candidate_query_template'].format(disease_query=q)
    report=json.loads((ROOT/'results/feasibility/plan003_acquisition.json').read_text(encoding='utf8'))
    frame=report.setdefault('core_frame',{'method':'exact PubMed query linked to PMC; current OA and exact CC BY/CC0 index prefilter; JATS rights remain decisive','years':{}})
    for year in ('2023','2024','2025','2026'):
        if year in frame['years']:continue
        r=search(c,db='pubmed',term=term+' AND '+year+'[dp]',retmax=0,usehistory='y')
        link=ET.fromstring(c.get('elink',dict(dbfrom='pubmed',db='pmc',cmd='neighbor_history',query_key=r['querykey'],WebEnv=r['webenv'],linkname='pubmed_pmc')))
        h=link.find('.//LinkSetDbHistory')
        if h is None:raise PolicyStop('Missing PMC history linkage')
        env=link.findtext('.//WebEnv');key=h.findtext('QueryKey')
        f=search(c,db='pmc',term='"open access"[filter] AND ("cc by license"[filter] OR "cc0 license"[filter])',query_key=key,WebEnv=env,usehistory='y',retmax=9999)
        if len(set(f['idlist']))!=int(f['count']):raise PolicyStop('Incomplete filtered year pool')
        frame['years'][year]={'pubmed_count':int(r['count']),'query_translation':r.get('querytranslation'),'core_index_count':int(f['count']),'core_index_translation':f.get('querytranslation'),'pmcids':['PMC'+i for i in f['idlist']]}
        (ROOT/'results/feasibility/plan003_acquisition.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
        print(year, r['count'],f['count'],flush=True)
    print('Frame complete',flush=True)

def core_candidate_order(report):
    excluded={x.get('pmcid') for x in report['records'][:200]}
    for file in ('s3_sample.json','plan003_development_exposure.json'):
        text=(ROOT/'results/feasibility'/file).read_text(encoding='utf8')
        import re
        excluded.update(re.findall(r'PMC\d+',text))
    pools={y:sorted(set(x['pmcids'])-excluded,key=lambda v:int(v[3:])) for y,x in report['core_frame']['years'].items()}
    seen=set()
    for y,pool in pools.items():
        pools[y]=[i for i in pool if i not in seen];seen.update(pool)
        random.Random('1729:plan003:core:'+y).shuffle(pools[y])
    sizes={y:len(p) for y,p in pools.items()};total=sum(sizes.values());used={y:0 for y in pools};result=[]
    for k in range(total):
        y=max((y for y in pools if used[y]<sizes[y]),key=lambda y:((k+1)*sizes[y]/total-used[y],y))
        result.append((y,pools[y][used[y]]));used[y]+=1
    return result

def bulk_metadata_batch(n=100):
    c=bulk_client();path=ROOT/'results/feasibility/plan003_acquisition.json';report=json.loads(path.read_text(encoding='utf8'))
    order=core_candidate_order(report)
    with c.budget.state() as state:already=set(state['bulk']['candidate_ids'])
    selected=[(y,p) for y,p in order if p not in already][:n]
    if len(already)+len(selected)>800:raise PolicyStop('Metadata cap')
    c.admit_candidates([p for y,p in selected])
    linked=ET.fromstring(c.get('elink',dict(dbfrom='pmc',db='pubmed',linkname='pmc_pubmed',cmd='neighbor',id=','.join(p[3:] for y,p in selected))))
    pmids=sorted({x.text for x in linked.findall('.//LinkSetDb/Link/Id')},key=int)
    if not pmids:raise PolicyStop('No mapped PubMed records')
    data=c.get('efetch',dict(db='pubmed',id=','.join(pmids),retmode='xml'))
    records=parse_pubmed(data)
    old={r['pmid'] for r in report['records']}; bypmc={r['pmcid']:r for r in records}
    cards=[]
    for y,pmc in selected:
        if pmc not in bypmc:
            report.setdefault('bulk_unmapped',[]).append({'pmcid':pmc,'year':y,'status':'mapping_or_metadata_missing'});continue
        m=bypmc[pmc]
        if m['pmid'] in old:raise PolicyStop('Previously acquired PMID in filtered frame')
        row=dict(pmid=m['pmid'],pmcid=pmc,doi=m.get('doi'),year=y,access='metadata_only',publication_types=m['publication_types'],exposure='prespecified_fixed_QC_not_method_calibration',selection_frame='core_OA_index',s5_pilot={})
        exclusion=definite_type_exclusion(m)
        if exclusion:
            row['s5_pilot']['scientific_review']={'status':'excluded','reason_code':exclusion,'reviewer':'deterministic_publication_type_prescreen','evidence':m['publication_types']}
            row['access']='not_requested_scientific_exclusion'
        report['records'].append(row);old.add(m['pmid'])
        cards.append({'pmid':m['pmid'],'title':m['title'],'type':m['publication_types'],'abstract':' '.join(x['text'] for x in m['abstract'])})
    report.setdefault('bulk_metadata_rounds',[]).append({'selected_pmcids':[p for y,p in selected],'metadata_pmids':[r['pmid'] for r in records],'metadata_sha256':hashlib.sha256(data).hexdigest()})
    path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    (ROOT/'.cache/bulk_cards.json').write_text(json.dumps(cards,indent=2),encoding='utf8')
    print('new metadata',len(cards),'excluded by type',sum(bool(definite_type_exclusion(m)) for m in records),flush=True)

def bulk_fulltext():
    c=bulk_client();path=ROOT/'results/feasibility/plan003_acquisition.json';report=json.loads(path.read_text(encoding='utf8'))
    selected=[x for x in report['records'][200:] if x['access']=='metadata_only' and x['s5_pilot'].get('scientific_review',{}).get('status')=='eligible']
    for k in range(0,len(selected),20):
        batch=selected[k:k+20]
        data=c.get('efetch',dict(db='pmc',id=','.join(x['pmcid'][3:] for x in batch),retmode='xml'))
        available=set()
        for node in ET.fromstring(data).findall('./article/front/article-meta/article-id'):
            if node.get('pub-id-type') in ('pmc','pmcid'):available.add('PMC'+''.join(node.itertext()).strip().removeprefix('PMC'))
        cache=c.runs[-1]
        for row in batch:
            row.update(access='retrieved' if row['pmcid'] in available else 'official_batch_fulltext_unavailable',raw_sha256=hashlib.sha256(data).hexdigest(),raw_path=cache['path'],raw_retrieved_at_utc=cache['retrieved_at_utc'])
        path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
        print('Fulltext batch',len(batch),'returned',len(available),flush=True)

def bulk_publication_checks():
    from src.corpus_quality import publication_check
    c=bulk_client();path=ROOT/'results/feasibility/plan003_acquisition.json';report=json.loads(path.read_text(encoding='utf8'))
    selected=[x for x in report['records'] if x['access']=='retrieved' and x.get('acceptance_audit',{}).get('rights',{}).get('status')=='core' and x['s5_pilot'].get('scientific_review',{}).get('status')=='eligible' and not x.get('publication_check')]
    for k in range(0,len(selected),200):
        batch=selected[k:k+200]
        data=c.get('efetch',dict(db='pubmed',id=','.join(x['pmid'] for x in batch),retmode='xml'))
        nodes={n.findtext('MedlineCitation/PMID'):n for n in ET.fromstring(data).findall('PubmedArticle')}
        cache=c.runs[-1]
        if set(nodes)!={x['pmid'] for x in batch}:raise PolicyStop('Incomplete publication-status audit')
        for row in batch:row['publication_check']=publication_check(nodes[row['pmid']],cache['retrieved_at_utc'],cache['sha256'],report.get('correction_reviews'))
        path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
        print('Current publication status checked',len(batch),flush=True)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--bulk',choices=('frame','metadata','fulltext','publication-checks'))
    parser.add_argument('--metadata-count',type=int,default=100)
    parser.add_argument('--cycle2',action='store_true');parser.add_argument('--metadata-only',action='store_true');parser.add_argument('--one-batch',action='store_true')
    args=parser.parse_args()
    if args.bulk:
        if args.metadata_count<1 or args.metadata_count>100:parser.error('Metadata batch must contain 1–100 candidates')
        if args.bulk=='metadata':bulk_metadata_batch(args.metadata_count)
        else:{'frame':build_core_frame,'fulltext':bulk_fulltext,'publication-checks':bulk_publication_checks}[args.bulk]()
    else:run(args.cycle2,args.metadata_only,args.one_batch)
