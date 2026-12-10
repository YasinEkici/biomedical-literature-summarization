"""One-article, fail-closed Plan 003 metadata/OAI smoke; not a corpus collector."""
import hashlib
import json
import os
from pathlib import Path
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from src.ncbi_policy import SharedPolicy, PolicyStop
from src.feasibility import parse_pubmed

MAX_REQUESTS, MAX_BYTES, MAX_RETRIES = 6, 10 * 1024 * 1024, 1
PMID, PMCID = '39074992', 'PMC11292896'  # Existing Plan 001 development exposure.
ROOT = Path(__file__).resolve().parents[1]


class SmokeClient:
    def __init__(self, directory, email, policy=None, opener=None):
        if not email:
            raise ValueError('NCBI contact required in local environment')
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.email = email
        self.rate = policy or SharedPolicy()
        self.budget = SharedPolicy(self.directory / 'budget')
        self.opener = opener or urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def _persist_budget(self, budget):
        # The budget lock is held; persist before each request and after each read,
        # so a killed process cannot silently replenish the cumulative budget.
        temp = self.budget.directory / 'checkpoint.tmp'
        temp.write_text(json.dumps(budget), encoding='utf-8')
        temp.replace(self.budget.directory / 'state.json')

    def fetch(self, kind, pmid=PMID, pmcid=PMCID):
        if (pmid, pmcid) != (PMID, PMCID) or kind not in ('pubmed', 'oai'):
            raise ValueError('Outside the one-article approved smoke')
        path = self.directory / (kind + '.xml')
        with self.budget.state() as budget:
            if budget.get('stopped'):
                raise PolicyStop('Smoke budget stopped; report before resuming')
            if path.exists():
                data = path.read_bytes()
                if hashlib.sha256(data).hexdigest() != budget.get(kind + '_sha256'):
                    raise PolicyStop('Cached smoke response hash mismatch')
                return data, True
            if kind == 'pubmed':
                url = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi'
                params = {'db': 'pubmed', 'id': pmid, 'retmode': 'xml', 'tool': 'biomedical_corpus_smoke', 'email': self.email}
                request = urllib.request.Request(url, data=urllib.parse.urlencode(params).encode())
            else:
                params = {'verb': 'GetRecord', 'identifier': 'oai:pubmedcentral.nih.gov:' + pmcid[3:], 'metadataPrefix': 'pmc'}
                request = urllib.request.Request('https://pmc.ncbi.nlm.nih.gov/api/oai/v1/mh/?' + urllib.parse.urlencode(params))
            request.add_header('Accept-Encoding', 'identity')  # Avoid compressed/decompressed budget ambiguity.
            failure = None
            data = b''
            for attempt in range(MAX_RETRIES + 1):
                if budget.get('requests', 0) >= MAX_REQUESTS:
                    failure = 'request budget exhausted'; break
                self.rate.acquire()
                budget['requests'] = budget.get('requests', 0) + 1
                self._persist_budget(budget)
                try:
                    with self.opener.open(request, timeout=30) as response:
                        remaining = MAX_BYTES - budget.get('bytes', 0)
                        chunks = []
                        while remaining:
                            chunk = response.read(min(65536, remaining))
                            if not chunk:
                                break
                            chunks.append(chunk)
                            budget['bytes'] = budget.get('bytes', 0) + len(chunk)
                            self._persist_budget(budget)
                            remaining -= len(chunk)
                        if remaining == 0:
                            failure = 'byte budget exhausted'; break
                        data = b''.join(chunks)
                    if any(v and v.encode() in data for v in (self.email, os.getenv('NCBI_API_KEY'))):
                        failure = 'private value reflected in response'; break
                    if b'api rate limit exceeded' in data[:3000].lower() or b'<html' in data[:500].lower():
                        try: self.rate.signal(403 if b'<html' in data[:500].lower() else 429)
                        except PolicyStop: pass
                        budget['stopped'] = 'response warning or access challenge'
                        failure = 'service warning or access challenge'; break
                    try:
                        ET.fromstring(data)
                    except ET.ParseError:
                        failure = 'invalid XML response'; break
                    break
                except (urllib.error.URLError, TimeoutError) as e:
                    code = getattr(e, 'code', None)
                    if isinstance(e, urllib.error.HTTPError): e.close()
                    if code in (401, 403, 429):
                        try: self.rate.signal(code)
                        except PolicyStop: pass
                        budget['stopped'] = 'access_denied_or_rate_limit'
                        failure = 'access denied or rate limited'; break
                    if attempt == MAX_RETRIES or (code and code not in (500, 502, 503, 504)):
                        failure = 'request failed'; break
                    time.sleep(2 ** attempt)
            if failure:
                budget['last_failure'] = failure
            else:
                path.write_bytes(data)
                budget[kind + '_sha256'] = hashlib.sha256(data).hexdigest()
                budget[kind + '_retrieved_at_utc'] = datetime.now(timezone.utc).isoformat()
        if failure:
            raise PolicyStop(failure)
        return data, False


def inspect(pubmed, oai):
    records = parse_pubmed(pubmed)
    if len(records) != 1 or records[0]['pmid'] != PMID or records[0]['pmcid'] != PMCID:
        raise ValueError('PubMed identifier mismatch')
    root = ET.fromstring(oai)
    if any(node.tag.rsplit('}', 1)[-1] == 'error' for node in root.iter()):
        raise ValueError('OAI returned error, not article')
    sets = {node.text for node in root.iter() if node.tag.rsplit('}', 1)[-1] == 'setSpec'}
    if 'pmc-open' not in sets: raise ValueError('PMC open subset membership not verified')
    article = next((node for node in root.iter() if node.tag.rsplit('}', 1)[-1] == 'article'), None)
    if article is None: raise ValueError('OAI JATS article missing')
    # Normalize namespaces only in memory, retaining original cached bytes.
    for node in article.iter(): node.tag = node.tag.rsplit('}', 1)[-1]
    meta = article.find('./front/article-meta')
    ids = {n.get('pub-id-type'): ''.join(n.itertext()).strip() for n in meta.findall('article-id')}
    pmc_id = ids.get('pmcid') or ids.get('pmc', '')
    if ids.get('pmid') != PMID or pmc_id.removeprefix('PMC') != PMCID[3:]:
        raise ValueError('OAI identifier mismatch')
    doi = records[0].get('doi')
    if not doi or ids.get('doi', '').lower() != doi.lower(): raise ValueError('DOI mismatch')
    permissions = meta.find('permissions')
    if permissions is None: raise ValueError('Article permissions absent')
    license_text = ' '.join(permissions.itertext())
    urls = [v for e in permissions.iter() for k, v in e.attrib.items() if k.endswith('href')]
    core = [u for u in urls if re.fullmatch(r'https?://creativecommons.org/(licenses/by|publicdomain/zero)/[0-9.]+/?', u, re.I)]
    if not core: raise ValueError('Core article license not verified')
    r = records[0]
    fields = {'title': bool(r['title']), 'abstract': bool(r['abstract']), 'authors': bool(r['authors']),
              'journal': bool(r['journal']), 'date': bool(r['dates']['journal'] or r['dates']['article']),
              'publication_type': bool(r['publication_types']), 'doi': bool(doi), 'pmcid': True}
    return {'pmid': PMID, 'pmcid': PMCID, 'doi': doi, 'pmc_open_set': True, 'metadata_fields': fields,
            'license_uris': core, 'third_party_exception_mentioned': bool(re.search(r'third.party|unless otherwise|otherwise indicated', license_text, re.I)),
            'jats_body_present': article.find('body') is not None}
