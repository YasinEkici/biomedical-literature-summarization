"""Bounded PubMed metadata feasibility; no full-text collection or training."""
import csv
import hashlib
import json
import os
from pathlib import Path
import random
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from src.ncbi_policy import SharedPolicy, PolicyStop


def text(node):
    return ''.join(node.itertext()).strip() if node is not None else ''


def parse_pubmed(payload):
    """Preserve bibliographic/abstract structure locally; export flags separately."""
    root = ET.fromstring(payload)
    records = []
    for node in root.findall('PubmedArticle'):
        article = node.find('MedlineCitation/Article')
        ids = {x.get('IdType'): text(x) for x in node.findall('PubmedData/ArticleIdList/ArticleId')}
        pmid = text(node.find('MedlineCitation/PMID'))
        authors = []
        for author in article.findall('AuthorList/Author'):
            authors.append({k: text(author.find(k)) for k in ('LastName', 'ForeName', 'Initials', 'CollectiveName')})
        abstracts = [{'label': x.get('Label'), 'category': x.get('NlmCategory'), 'text': text(x)} for x in article.findall('Abstract/AbstractText')]
        dates = {'journal': {x.tag: text(x) for x in article.findall('Journal/JournalIssue/PubDate/*')},
                 'article': [{**x.attrib, **{y.tag: text(y) for y in x}} for x in article.findall('ArticleDate')]}
        records.append(dict(record_kind='journal_article',pmid=pmid, title=text(article.find('ArticleTitle')), abstract=abstracts,
                            authors=authors, journal=text(article.find('Journal/Title')), dates=dates,
                            doi=ids.get('doi') or next((text(x) for x in article.findall('ELocationID') if x.get('EIdType')=='doi'),None),
                            pmcid=ids.get('pmc'), source_url=f'https://pubmed.ncbi.nlm.nih.gov/{pmid}/',
                            publication_types=[text(x) for x in article.findall('PublicationTypeList/PublicationType')],
                            mesh=[{'id': x.get('UI'), 'term': text(x)} for x in node.findall('MedlineCitation/MeshHeadingList/MeshHeading/DescriptorName')],
                            languages=[text(x) for x in article.findall('Language')]))
    for node in root.findall('PubmedBookArticle'):
        doc=node.find('BookDocument')
        pmid=text(doc.find('PMID'))
        ids={x.get('IdType'):text(x) for x in doc.findall('ArticleIdList/ArticleId')}
        records.append(dict(record_kind='book',pmid=pmid,title=text(doc.find('ArticleTitle')),
                            abstract=[{'label':x.get('Label'),'text':text(x)} for x in doc.findall('Abstract/AbstractText')],
                            authors=[{'CollectiveName':text(x.find('CollectiveName')),'LastName':text(x.find('LastName'))} for x in doc.findall('AuthorList/Author')],
                            journal='',dates={'journal':{},'article':[]},doi=ids.get('doi'),pmcid=ids.get('pmc'),
                            publication_types=[],mesh=[],languages=[text(x) for x in doc.findall('Language')],
                            source_url=f'https://pubmed.ncbi.nlm.nih.gov/{pmid}/'))
    return records


def sample_ids(pool, limit, seed, candidate_id, year):
    return random.Random(f'{seed}:{candidate_id}:{year}').sample(sorted(set(pool),key=int),min(limit,len(set(pool))))


class Client:
    def __init__(self, cache, email, rate=2, policy=None):
        self.cache = Path(cache)
        self.cache.mkdir(parents=True, exist_ok=True)
        self.email = email
        self.runs = []
        self.policy = policy or SharedPolicy(rate=rate)
        # Do not inherit proxy settings or change network identity on failures.
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def validate_request(self, endpoint, params):
        if endpoint not in ('esearch','efetch') or params.get('db') not in ('pubmed','pmc'):
            raise ValueError('Endpoint/database outside approved feasibility scope')
        if any(k in params for k in ('email','api_key','tool')):
            raise ValueError('Contact/auth parameters must not enter shared provenance')
        if endpoint=='efetch' and (params.get('db')!='pubmed' or len(params.get('id','').split(','))>200):
            raise ValueError('Only bounded PubMed metadata batches allowed in S2')

    def get(self, endpoint, params):
        self.validate_request(endpoint,params)
        # Secrets/contact never enter cache keys, shared provenance or exception text.
        key = hashlib.sha256(json.dumps([endpoint, params], sort_keys=True).encode()).hexdigest()
        path = self.cache / (key + '.response')
        stamp = self.cache / (key + '.time')
        entry = dict(endpoint=endpoint, params=params, response_sha256=None, retrieved_at=None, cache_key=key)
        self.runs.append(entry)
        if path.exists() and stamp.exists():
            data = path.read_bytes()
            entry['retrieved_at'] = stamp.read_text()
            entry['cache_hit'] = True
        else:
            request_params = dict(params, tool='biomedical_feasibility', email=self.email)
            if os.getenv('NCBI_API_KEY'):
                request_params['api_key'] = os.environ['NCBI_API_KEY']
            req = urllib.request.Request('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/' + endpoint + '.fcgi',
                                         data=urllib.parse.urlencode(request_params).encode())
            for attempt in range(4):
                self.policy.acquire()
                try:
                    with self.opener.open(req, timeout=60) as response:
                        data = response.read()
                    # Some API denials/rate errors arrive with HTTP 200.
                    lower=data[:2000].lower()
                    if b'api rate limit exceeded' in lower or b'blocked' in lower and b'error' in lower:
                        self.policy.signal(429 if b'rate limit' in lower else 403)
                        raise PolicyStop('NCBI response warning; halted before caching')
                    break
                except (urllib.error.URLError, TimeoutError) as error:
                    code = getattr(error, 'code', None)
                    if isinstance(error,urllib.error.HTTPError):
                        error.close()
                    entry['last_error'] = {'type': type(error).__name__, 'http_status': code}
                    if code in (401,403,429):
                        entry['status']='stopped_or_retrying'
                        try:
                            self.policy.signal(code)
                        except PolicyStop:
                            entry['status']='stopped'
                            raise
                    if attempt == 3 or (code and code not in (429, 500, 502, 503, 504)):
                        entry['status'] = 'failed'
                        raise RuntimeError('NCBI request failed; see sanitized provenance') from None
                    retry = (getattr(error, 'headers', None) or {}).get('Retry-After', '0')
                    time.sleep(max(2**attempt, float(retry) if retry.isdigit() else 0))
            # Protect artifacts even if a service reflects contact parameters.
            for value in (self.email,os.getenv('NCBI_API_KEY')):
                if value:
                    for variant in (value,urllib.parse.quote(value),urllib.parse.quote_plus(value)):
                        data=data.replace(variant.encode(),b'[REDACTED]')
            entry['retrieved_at'] = datetime.now(timezone.utc).isoformat()
            path.write_bytes(data)
            stamp.write_text(entry['retrieved_at'])
        entry['response_sha256'] = hashlib.sha256(data).hexdigest()
        entry['status'] = 'received'
        return data

    def search(self, db, query, maximum=0):
        data = json.loads(self.get('esearch', dict(db=db, term=query, retmode='json', retmax=maximum)))
        result = data.get('esearchresult', {})
        self.runs[-1].update(query_translation=result.get('querytranslation'), warnings=result.get('warninglist'), errors=result.get('errorlist'))
        if 'count' not in result or data.get('error') or result.get('ERROR') or result.get('errorlist') or (result.get('warninglist') or {}).get('quotedphrasesnotfound'):
            self.runs[-1]['status'] = 'invalid_search'
            raise RuntimeError('Invalid ESearch response; no zero imputation')
        return int(result['count']), result.get('idlist', [])


def write_csv(path, rows):
    if not rows:
        return
    with Path(path).open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def run(config_path):
    cfg = json.loads(Path(config_path).read_text(encoding='utf-8'))
    if len(cfg['candidates'])!=8 or not 0<cfg['sampling']['metadata_limit_per_candidate']<=1000:
        raise ValueError('Outside approved S2 candidate/metadata limits')
    exclusion = ' NOT (' + ' OR '.join('"'+x+'"[pt]' for x in cfg['s2']['publication_type_exclusions']) + ')'
    email = os.getenv('NCBI_EMAIL')
    if not email:
        raise SystemExit('Set NCBI_EMAIL locally; do not commit contact details')
    client = Client(cfg['api']['raw_cache_directory'], email,cfg['api']['max_requests_per_second'])
    output = Path('results/feasibility')
    summary, audits = [], []
    provenance = dict(config_sha256=hashlib.sha256(Path(config_path).read_bytes()).hexdigest(),
                      started_at=datetime.now(timezone.utc).isoformat(), requests=client.runs,
                      exclusion_query=exclusion, sampling_seed=cfg['sampling']['sampling_seed'], samples={})
    previous_path=output/'query_runs.json'
    if previous_path.exists():
        previous=json.loads(previous_path.read_text(encoding='utf-8'))
        history=previous.pop('previous_attempts',[])
        provenance['previous_attempts']=history+[previous]
    try:
        # Always run a bounded metadata smoke before any candidate enumeration.
        _, smoke_ids=client.search('pubmed','asthma[tiab] AND 2023[dp] AND hasabstract',1)
        if not smoke_ids:
            raise RuntimeError('Smoke search returned no metadata record')
        smoke=parse_pubmed(client.get('efetch',dict(db='pubmed',id=smoke_ids[0],retmode='xml')))
        if len(smoke)!=1 or smoke[0]['pmid']!=smoke_ids[0]:
            raise RuntimeError('Smoke metadata parse failed')
        provenance['smoke_status']='passed'
        for candidate in cfg['candidates']:
            cid = candidate['id']
            print(cid, 'starting', flush=True)
            start, end = (cfg['publication_window'][x].replace('-','/') for x in ('start','end'))
            base = candidate['disease_query'] + f' AND ("{start}"[dp] : "{end}"[dp])'
            eligible = base + ' AND english[la] AND hasabstract' + exclusion
            row = dict(candidate_id=cid, pubmed_total=None, abstract_english_candidates=None,
                       research_potential=None, pmc_linked_potential=None, oa_potential=None,
                       metadata_n=None, metadata_core_index=None, metadata_conditional_cc_index=None,
                       metadata_oa_license_unknown=None, fulltext_verified=None, status='incomplete')
            summary.append(row)
            for field, query in [('pubmed_total', base), ('abstract_english_candidates', base+' AND english[la] AND hasabstract'),
                                 ('research_potential', eligible), ('pmc_linked_potential', eligible+' AND pubmed pmc[filter]'),
                                 ('oa_potential', eligible+' AND pubmed pmc open access[filter]')]:
                row[field] = client.search('pubmed', query)[0]
            # Enumerate each year, split oversized years by month (ESearch PubMed 10k limit).
            seen, selected, strata = set(), [], {}
            for year in range(int(start[:4]), int(end[:4])+1):
                q = eligible + f' AND {year}[dp]'
                count, ids = client.search('pubmed', q, 9999)
                if count > 9999:
                    pool = set()
                    for month in range(1, 13):
                        n, part = client.search('pubmed', q+f' AND {year}/{month:02d}[dp]', 9999)
                        if n > 9999 or len(part) != n:
                            raise RuntimeError('ESearch partition incomplete')
                        pool.update(part)
                    ids = sorted(pool)
                    if len(ids) != count:
                        raise RuntimeError('Year union count mismatch')
                elif len(ids) != count:
                    raise RuntimeError('Year identifiers incomplete')
                pool = sorted(set(ids) - seen, key=int)
                seen.update(ids)
                limit = cfg['sampling']['metadata_limit_per_candidate'] // (int(end[:4])-int(start[:4])+1)
                chosen = sample_ids(pool,limit,cfg['sampling']['sampling_seed'],cid,year)
                strata[str(year)] = dict(query_count=count, unique_frame_n=len(pool), selected_pmids=chosen)
                selected.extend(chosen)
            provenance['samples'][cid] = strata
            records = []
            for offset in range(0, len(selected), 200):
                payload = client.get('efetch', dict(db='pubmed', id=','.join(selected[offset:offset+200]), retmode='xml'))
                batch = parse_pubmed(payload)
                for record in batch:
                    record['retrieved_at'] = client.runs[-1]['retrieved_at']
                    record['efetch_response_sha256'] = client.runs[-1]['response_sha256']
                records.extend(batch)
            actual = {x['pmid'] for x in records}
            if actual != set(selected) or len(records) != len(actual):
                raise RuntimeError('EFetch missing/duplicate records')
            # No full-text retrieval: license index membership is metadata evidence only.
            pmcs = sorted({x['pmcid'].removeprefix('PMC') for x in records if x['pmcid']})
            sets = {k:set() for k in ('oa','core','cc')}
            for offset in range(0,len(pmcs),150):
                group='('+' OR '.join(x+'[uid]' for x in pmcs[offset:offset+150])+')'
                for key, suffix in [('oa','"open access"[filter]'),('core','("cc by license"[filter] OR "cc0 license"[filter])'),('cc','"cc license"[filter]')]:
                    n, ids = client.search('pmc', group+' AND '+suffix, 1000)
                    if n != len(ids): raise RuntimeError('PMC index result incomplete')
                    sets[key].update(ids)
            core = sets['core'] & sets['oa']
            conditional = (sets['cc'] & sets['oa']) - core
            for record in records:
                pmc = (record['pmcid'] or '').removeprefix('PMC')
                audit = dict(candidate_id=cid, pmid=record['pmid'], pmcid=record['pmcid'],
                             record_kind=record['record_kind'],exclusion_reason=('book_not_original_article' if record['record_kind']=='book' else ''),
                             retrieved_at=record['retrieved_at'], efetch_response_sha256=record['efetch_response_sha256'],
                             title_present=bool(record['title']), abstract_present=any(x['text'] for x in record['abstract']),
                             authors_present=any(any(x.values()) for x in record['authors']), journal_present=bool(record['journal']),
                             date_present=bool(record['dates']['journal'] or record['dates']['article']), doi_present=bool(record['doi']),
                             publication_type_present=bool(record['publication_types']), mesh_present=bool(record['mesh']),
                             source_url=record['source_url'], license_index=('core' if pmc in core else 'conditional_cc' if pmc in conditional else 'oa_unknown' if pmc in sets['oa'] else 'not_oa_or_unmapped'),
                             article_license_uri_checked=False, fulltext_sections_checked=False)
                audits.append(audit)
            (client.cache/(cid+'.parsed.json')).write_text(json.dumps(records,ensure_ascii=False),encoding='utf-8')
            row.update(metadata_n=len(records), metadata_core_index=len(core), metadata_conditional_cc_index=len(conditional),
                       metadata_book_exclusions=sum(x['record_kind']=='book' for x in records),
                       metadata_oa_license_unknown=len(sets['oa']-core-conditional), status='metadata_complete_fulltext_unverified')
            for field in ('title','abstract','authors','journal','date','doi','publication_type','mesh'):
                row['missing_'+field] = sum(not x[field+'_present'] for x in audits if x['candidate_id']==cid)
            write_csv(output/'candidate_summary.csv',summary)
            write_csv(output/'article_audit.csv',audits)
            print(cid, row, flush=True)
    finally:
        provenance['finished_at']=datetime.now(timezone.utc).isoformat()
        (output/'query_runs.json').write_text(json.dumps(provenance,ensure_ascii=False,indent=2),encoding='utf-8')
        write_csv(output/'candidate_summary.csv',summary)
        write_csv(output/'article_audit.csv',audits)


if __name__ == '__main__':
    run('configs/disease_feasibility.json')
