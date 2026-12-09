"""Loss-aware, model-independent JATS structure. No model input is produced."""
import hashlib
import re
import xml.etree.ElementTree as ET


def local(tag):
    return tag.rsplit('}', 1)[-1] if isinstance(tag, str) else '#non-element'


def parse_jats(payload, expected=None):
    """Return structured source nodes and warnings; malformed/ambiguous input is quarantined."""
    digest = hashlib.sha256(payload).hexdigest()
    result = {'source_sha256': digest, 'status': 'quarantine', 'warnings': [], 'ids': {},
              'article_permissions': [], 'front': None, 'body': None, 'targets': [], 'back_matter': [], 'other_article_content': [],
              'tables': [], 'figures': [], 'leakage_candidates': []}
    if b'<!--' in payload or re.search(br'<\?(?!xml\s)', payload, re.I):
        result['warnings'].append({'code': 'xml_comments_or_processing_instructions',
                                   'detail': 'Not represented in tree; preserved in original bytes.'})
    try:
        root = ET.fromstring(payload)
    except ET.ParseError as exc:
        result['warnings'].append({'code': 'malformed_xml', 'detail': str(exc)})
        return result
    articles = [n for n in root.iter() if local(n.tag) == 'article']
    if len(articles) != 1:
        result['warnings'].append({'code': 'article_count', 'count': len(articles)})
        return result
    article = articles[0]
    paths = {}
    def index(n, path):
        paths[id(n)] = path
        counts = {}
        for child in n:
            name = local(child.tag); counts[name] = counts.get(name, 0) + 1
            index(child, f'{path}/{name}[{counts[name]}]')
    index(article, '/article[1]')
    def txt(n): return ''.join(n.itertext())
    known = {'article','front','journal-meta','article-meta','body','back','sec','title','p','list','list-item',
             'label','bold','italic','sup','sub','xref','ext-link','uri','named-content','styled-content',
             'monospace','underline','strike','break','br','inline-formula','disp-formula','tex-math',
             'math','mrow','mi','mn','mo','msup','msub','mfrac','mtext','mfenced','mtable','mtr','mtd',
             'table-wrap','table-wrap-group','table','thead','tbody','tfoot','tr','td','th','col','colgroup',
             'caption','table-wrap-foot','fn','fn-group','fig','fig-group','graphic','inline-graphic',
             'media','supplementary-material','boxed-text','quote','disp-quote','preformat','def-list',
             'def-item','term','def','statement','verse-group','verse-line','alternatives','object-id',
             'permissions','license','license-p','copyright-statement','copyright-year','copyright-holder',
             'ref-list','ref','mixed-citation','element-citation','person-group','string-name','surname',
             'given-names','pub-id','article-title','source','year','volume','issue','fpage','lpage','etal',
             'publisher-name','publisher-loc','kwd','ack','funding-group','award-group','funding-source',
             'award-id','floats-group','contrib-id','institution','collab','date','month','day','page-range'}
    known.update({'aff','addr-line','contrib','contrib-group','name','country','custom-meta','custom-meta-group',
                  'meta-name','meta-value','article-id','journal-id','journal-title-group','journal-title',
                  'issn','publisher','title-group','pub-date','pub-history','history','volume-id','issue-id',
                  'funding-statement','license_ref','app-group','app','processing-meta','restricted-by',
                  'article-categories','subj-group','subject','email','institution-wrap','institution-id'})
    target_names = {'abstract','trans-abstract','kwd-group','keywords','author-summary','author_summary',
                    'highlights','plain-language-summary','plain language summary','author summary'}
    def is_target(n):
        typ=(n.get('sec-type') or '').lower().replace('_','-')
        title=next((txt(c).strip().lower().rstrip(':') for c in n if local(c.tag)=='title'),'')
        return local(n.tag) in target_names or typ in target_names or title in target_names
    def tree(n):
        tag=local(n.tag)
        if tag not in known and tag not in target_names:
            result['warnings'].append({'code':'unknown_node','path':paths[id(n)],'tag':tag})
        attrs={k:v for k,v in n.attrib.items()}
        return {'tag':tag,'qualified_tag':n.tag,'path':paths[id(n)],'id':n.get('id'),'attributes':attrs,
                'text':n.text or '', 'tail':n.tail or '', 'children':[tree(c) for c in n]}
    def child(n, name): return next((c for c in n if local(c.tag)==name),None)
    front=child(article,'front');meta=child(front,'article-meta') if front is not None else None
    if front is not None:result['front']=tree(front)
    if meta is None:result['warnings'].append({'code':'missing_article_meta'})
    else:
        for n in meta:
            tag=local(n.tag)
            if tag=='article-id': result['ids'][n.get('pub-id-type','unknown')]=txt(n).strip()
            if tag in ('abstract','trans-abstract','kwd-group'):
                result['targets'].append({'kind':tag,'abstract_type':n.get('abstract-type'),'node':tree(n)})
            if tag=='permissions':result['article_permissions'].append(tree(n))
    pmc=result['ids'].get('pmcid') or result['ids'].get('pmc')
    result['ids']['normalized_pmcid']=('PMC'+pmc.removeprefix('PMC')) if pmc else None
    if expected:
        for k,v in expected.items():
            actual=result['ids'].get('normalized_pmcid' if k=='pmcid' else k)
            if not actual or actual.lower()!=v.lower():result['warnings'].append({'code':'identifier_mismatch','field':k})
    body=child(article,'body')
    if body is None:result['warnings'].append({'code':'missing_body'})
    else:
        result['body']=tree(body)
        for n in body.iter():
            if n is not body and is_target(n):
                result['leakage_candidates'].append({'kind':'target_named_node','path':paths[id(n)]})
    back=child(article,'back')
    if back is not None:result['back_matter'].append(tree(back))
    for n in article:
        if local(n.tag) not in ('front','body','back'):
            result['other_article_content'].append(tree(n))
            if local(n.tag) not in ('floats-group',):
                result['warnings'].append({'code':'unclassified_article_content','path':paths[id(n)]})
    # Direct text comparison is diagnostic only; never remove legitimate repetitions.
    target_texts=[' '.join(txt(n).split()) for n in meta if local(n.tag)=='abstract'] if meta is not None else []
    if body is not None:
        for n in body.iter():
            if local(n.tag)=='p':
                value=' '.join(txt(n).split())
                if len(value)>=40 and any(value in target or target in value for target in target_texts if len(target)>=40):
                    result['leakage_candidates'].append({'kind':'text_overlap_review','path':paths[id(n)]})
    refs={}
    if body is not None:
        for n in body.iter():
            if local(n.tag)=='xref':
                for rid in (n.get('rid') or '').split():refs.setdefault(rid,[]).append(paths[id(n)])
    seen=set()
    for n in article.iter():
        tag=local(n.tag)
        if tag not in ('table-wrap','fig'):continue
        key=n.get('id') or paths[id(n)]
        if (tag,key) in seen:
            result['warnings'].append({'code':'duplicate_id','path':paths[id(n)],'id':key});continue
        seen.add((tag,key))
        info={'id':n.get('id'),'path':paths[id(n)],'node':tree(n),'xref_paths':refs.get(n.get('id'),[]),
              'component_rights':'unverified','third_party_exceptions':'review_required',
              'image_content_extracted':False}
        result['tables' if tag=='table-wrap' else 'figures'].append(info)
    for rid,locs in refs.items():
        if not any(n.get('id')==rid for n in article.iter()):result['warnings'].append({'code':'unresolved_xref','rid':rid,'paths':locs})
    if meta is not None and body is not None and not any(w['code'] in ('identifier_mismatch','duplicate_id') for w in result['warnings']):
        result['status']='parsed_with_warnings' if result['warnings'] else 'parsed'
    return result
