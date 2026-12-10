"""Loss-aware, model-independent JATS structure. No model input is produced."""
import hashlib
import re
import xml.etree.ElementTree as ET


def local(tag):
    return tag.rsplit('}', 1)[-1] if isinstance(tag, str) else '#non-element'


def normalize(value):
    return ' '.join(re.findall(r'[^\W_]+', value.casefold(), flags=re.UNICODE))


def candidate_text(node):
    """Exclude citation labels from matching while preserving source text untouched."""
    return (node.text or '') + ''.join(('' if local(c.tag) == 'xref' else candidate_text(c)) + (c.tail or '') for c in node)


def parse_jats(payload, expected=None):
    """Return structured source nodes and warnings; malformed/ambiguous input is quarantined."""
    digest = hashlib.sha256(payload).hexdigest()
    result = {'source_sha256': digest, 'status': 'quarantine', 'warnings': [], 'ids': {},
              'article_permissions': [], 'article_identifiers': [], 'auxiliary_ids': {}, 'front': None, 'body': None, 'targets': [], 'back_matter': [], 'other_article_content': [],
              'tables': [], 'figures': [], 'leakage_candidates': [], 'isolated_targets': [], 'review_required': True, 'review_reasons': ['quarantine']}
    if b'<!--' in payload or re.search(br'<\?(?!xml\s)', payload, re.I):
        result['warnings'].append({'code': 'xml_comments_or_processing_instructions', 'region':'document', 'impact':'informational',
                                   'detail': 'Not represented in tree; preserved in original bytes.'})
    # Removing NULs also catches UTF-16/32 encodings before ElementTree expands entities.
    if re.search(br'<!ENTITY\s', payload.replace(b'\x00', b''), re.I):
        result['warnings'].append({'code':'entity_declaration_blocked','region':'document','impact':'quarantine'})
        return result
    try:
        root = ET.fromstring(payload)
    except ET.ParseError as exc:
        result['warnings'].append({'code': 'malformed_xml', 'region':'document', 'impact':'quarantine', 'detail': str(exc)})
        return result
    stack=[(root,0)]
    while stack:
        node,depth=stack.pop()
        if depth>200:
            result['warnings'].append({'code':'maximum_depth_exceeded','region':'document','impact':'quarantine','depth':depth})
            return result
        stack.extend((c,depth+1) for c in node)
    articles = [n for n in root.iter() if local(n.tag) == 'article']
    if len(articles) > 1 and expected and expected.get('pmcid'):
        # Select without reserializing the immutable batch response. Paths below
        # remain article-relative; container index and whole-response hash bind it.
        wanted = str(expected['pmcid']).removeprefix('PMC')
        matches = []
        for index_, item in enumerate(articles, 1):
            meta = next((c for f in item if local(f.tag)=='front' for c in f if local(c.tag)=='article-meta'), None)
            if meta is not None and any(local(n.tag)=='article-id' and n.get('pub-id-type') in ('pmc','pmcid') and ''.join(n.itertext()).strip().removeprefix('PMC')==wanted for n in meta):
                matches.append((index_, item))
        if len(matches)==1:
            result['source_container_article_index']=matches[0][0]
            articles=[matches[0][1]]
    if len(articles) != 1:
        result['warnings'].append({'code': 'article_count', 'region':'document', 'impact':'quarantine', 'count': len(articles)})
        return result
    article = articles[0]
    paths = {}; parents={}
    def index(n, path):
        paths[id(n)] = path
        counts = {}
        for child in n:
            name = local(child.tag); counts[name] = counts.get(name, 0) + 1
            parents[id(child)]=n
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
    known.update({'role','comment','citation-alternatives','notes','elocation-id','address','city','alt-text',
                  'date-in-citation','fig-count','table-count','sc','word-count','state','ref-count','front-stub',
                  'degrees','open-access','equation-count','mspace','conf-loc','conf-date','edition','msubsup',
                  'glossary','article-version-alternatives','principal-award-recipient'})
    known.update({'event','self-uri','article-version','on-behalf-of','author-notes','corresp','related-article','counts','page-count',
                  'kwd-group','abstract','trans-abstract','sub-article','response','subj-id','funding-statement','license_ref',
                  'processing-meta','restricted-by','processing-event','processing-date','processing-instruction'})
    target_names = {'abstract','trans abstract','kwd group','keywords','author summary','highlights','plain language summary',
                    'graphical abstract','lay summary','significance statement','key points','research in context'}
    def heading(value):return ' '.join(re.findall(r'[^\W_]+',value.casefold()))
    def is_target(n):
        typ=heading(n.get('sec-type') or '')
        title=next((heading(txt(c)) for c in n if local(c.tag)=='title'),'')
        short_bold=local(n.tag)=='p' and len(txt(n).split())<=8 and any(local(c.tag) in ('bold','italic') for c in n)
        text_heading=heading(txt(n)) if short_bold else ''
        return heading(local(n.tag)) in target_names or typ in target_names or title in target_names or text_heading in target_names
    def tree(n):
        tag=local(n.tag)
        if tag not in known and heading(tag) not in target_names:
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
            if tag=='article-id':
                kind=n.get('pub-id-type','unknown');value=txt(n).strip()
                result['article_identifiers'].append({'kind':kind,'value':value,'attributes':dict(n.attrib),'path':paths[id(n)]})
                primary=kind in ('pmid','pmc','pmcid','doi')
                def canonical_id(v):return v.upper().removeprefix('PMC') if kind in ('pmc','pmcid') else v.casefold()
                if not primary:
                    result['auxiliary_ids'].setdefault(kind,[]).append(value)
                if primary and kind in result['ids'] and canonical_id(result['ids'][kind])!=canonical_id(value):
                    result['warnings'].append({'code':'conflicting_article_id','path':paths[id(n)],'field':kind})
                elif kind not in result['ids']:result['ids'][kind]=value
            if tag in ('abstract','trans-abstract','kwd-group') or is_target(n):
                result['targets'].append({'kind':tag,'abstract_type':n.get('abstract-type'),'node':tree(n)})
                result['isolated_targets'].append({'category':'A','path':paths[id(n)],'kind':tag,'action':'exclude_from_future_input'})
            if tag=='permissions':result['article_permissions'].append(tree(n))
        if not any(local(n.tag)=='abstract' and (n.get('abstract-type') or '').lower() in ('','structured','unstructured') for n in meta):
            result['warnings'].append({'code':'missing_primary_abstract','path':paths[id(meta)]})
    pmc=result['ids'].get('pmcid') or result['ids'].get('pmc')
    if result['ids'].get('pmc') and result['ids'].get('pmcid') and result['ids']['pmc'].upper().removeprefix('PMC')!=result['ids']['pmcid'].upper().removeprefix('PMC'):
        result['warnings'].append({'code':'conflicting_article_id','field':'pmc_alias'})
    result['ids']['normalized_pmcid']=('PMC'+pmc.removeprefix('PMC')) if pmc else None
    if expected:
        for k,v in expected.items():
            if v is None:continue
            actual=result['ids'].get('normalized_pmcid' if k=='pmcid' else k)
            if not actual or actual.lower()!=str(v).lower():result['warnings'].append({'code':'identifier_mismatch','field':k})
    body=child(article,'body')
    if body is None:result['warnings'].append({'code':'missing_body'})
    else:
        result['body']=tree(body)
        for n in body.iter():
            if any(local(parent.tag)=='sub-article' for parent in ancestors(n,parents)):continue
            if n is not body and is_target(n):
                tag=local(n.tag);category='C' if tag=='p' else 'B'
                result['leakage_candidates'].append({'kind':'target_named_node','path':paths[id(n)],'category':category,'review_required':category=='B'})
            elif local(n.tag)=='sec' and any(local(c.tag)=='title' and heading(txt(c))=='summary' for c in n):
                result['leakage_candidates'].append({'kind':'generic_summary_heading','path':paths[id(n)],'category':'C','review_required':False})
    back=child(article,'back')
    if back is not None:result['back_matter'].append(tree(back))
    for n in article:
        if local(n.tag) not in ('front','body','back'):
            result['other_article_content'].append(tree(n))
            if local(n.tag) not in ('floats-group','processing-meta'):
                result['warnings'].append({'code':'unclassified_article_content','path':paths[id(n)]})
    for n in article.iter():
        if any(local(parent.tag)=='sub-article' for parent in ancestors(n,parents)) and is_target(n):
            result['isolated_targets'].append({'category':'A','path':paths[id(n)],'kind':local(n.tag),'action':'exclude_from_future_input'})
    # Direct text comparison is diagnostic only; never remove legitimate repetitions.
    target_units=[];full_targets=[]
    if meta is not None:
        for abstract in meta:
            if local(abstract.tag)!='abstract':continue
            paras=[n for n in abstract.iter() if local(n.tag)=='p']
            full=normalize(' '.join(candidate_text(p) for p in paras) if paras else candidate_text(abstract))
            # A single sentence can be a natural scientific repeat; lexical equality
            # alone must not upgrade it to a full-abstract structural suspicion.
            sentences=[z for z in re.split(r'(?<=[.!?])\s+', ' '.join(candidate_text(p) for p in paras)) if z.strip()]
            if len(full.split())>=8 and len(sentences)>=2:full_targets.append(full)
            for para in paras or [abstract]:
                for sentence in re.split(r'(?<=[.!?])\s+', candidate_text(para)):
                    norm=normalize(sentence)
                    if len(norm.split())>=8:target_units.append((paths[id(para)],norm))
    if body is not None:
        # A top-level untitled block before the first section is context, not proof.
        for n in body:
            if local(n.tag)=='sec':break
            if local(n.tag) in ('p','boxed-text') and len(normalize(candidate_text(n)).split())>=8:
                result['leakage_candidates'].append({'kind':'pre_section_untitled_block','path':paths[id(n)],'category':'C','review_required':False})
        for n in body.iter():
            if local(n.tag)=='p':
                if any(local(parent.tag)=='sub-article' for parent in ancestors(n,parents)):continue
                value=normalize(candidate_text(n)); words=value.split()
                for target_path,target in target_units:
                    tw=target.split(); grams={' '.join(tw[i:i+8]) for i in range(max(0,len(tw)-7))}
                    if len(words)>=8 and any(' '.join(words[i:i+8]) in grams for i in range(len(words)-7)):
                        kind='exact_target_sentence_review' if value==target else 'partial_text_overlap_review'
                        result['leakage_candidates'].append({'kind':kind,'path':paths[id(n)],'target_path':target_path,'method':'normalized_8_token_exact','category':'D','review_required':False});break
        for n in body.iter():
            if local(n.tag) not in ('p','boxed-text','sec'):continue
            if any(local(parent.tag)=='sub-article' for parent in ancestors(n,parents)):continue
            paragraphs=[p for p in n.iter() if local(p.tag)=='p']
            value=normalize(' '.join(candidate_text(p) for p in paragraphs) if paragraphs else candidate_text(n))
            if any(target in value for target in full_targets):
                result['leakage_candidates'].append({'kind':'full_abstract_in_body','path':paths[id(n)],'category':'B','review_required':True})
            elif local(n.tag)=='boxed-text':
                ordered=target_units
                def abstract_scope(path):
                    return re.split(r'/p\[\d+\]',path,1)[0].split('/sec[',1)[0]
                if any(abstract_scope(ordered[i][0])==abstract_scope(ordered[i+1][0]) and (ordered[i][1]+' '+ordered[i+1][1]) in value for i in range(len(ordered)-1)):
                    result['leakage_candidates'].append({'kind':'contiguous_summary_block','path':paths[id(n)],'category':'B','review_required':True})
        # An ambiguous heading needs an additional local overlap signal to trigger review.
        diagnostics=[x for x in result['leakage_candidates'] if x.get('category')=='D']
        for signal in result['leakage_candidates']:
            if signal.get('category')!='C':continue
            prefix=signal['path'] if signal['kind'] in ('generic_summary_heading','pre_section_untitled_block') else signal['path'].rsplit('/',1)[0]
            if prefix != paths[id(body)] and any(x['path']==prefix or x['path'].startswith(prefix+'/') for x in diagnostics):
                signal['review_required']=True;signal['combined_signals']=['ambiguous_heading','local_overlap']
    refs={}
    if body is not None:
        for n in body.iter():
            if local(n.tag)=='xref':
                for rid in (n.get('rid') or '').split():refs.setdefault(rid,[]).append(paths[id(n)])
    all_ids={}
    for n in article.iter():
        if n.get('id'):all_ids.setdefault(n.get('id'),[]).append(n)
    for rid,items in all_ids.items():
        if len(items)>1:result['warnings'].append({'code':'duplicate_id','path':paths[id(items[1])],'id':rid,'paths':[paths[id(x)] for x in items]})
    # Only attach references whose target type and article scope are unambiguous.
    refs={}
    for x in (body.iter() if body is not None else []):
        if local(x.tag)!='xref':continue
        for rid in (x.get('rid') or '').split():
            candidates=all_ids.get(rid,[]);wanted={'table':'table-wrap','fig':'fig'}.get(x.get('ref-type'))
            if len(candidates)!=1 or not wanted:continue
            scope=lambda n:next((id(z) for z in ancestors(n,parents) if local(z.tag)=='sub-article'),None)
            target=candidates[0]
            if scope(x)!=scope(target):continue
            if local(target.tag)==wanted:refs.setdefault(rid,[]).append(paths[id(x)])
            elif typ_is_table_group(x,target):
                for member in target.iter():
                    if local(member.tag)=='table-wrap' and member.get('id'):
                        refs.setdefault(member.get('id'),[]).append(paths[id(x)])
    seen=set()
    for n in article.iter():
        tag=local(n.tag)
        if tag not in ('table-wrap','fig'):continue
        key=n.get('id') or paths[id(n)]
        if (tag,key) in seen:
            continue
        seen.add((tag,key))
        info={'id':n.get('id'),'path':paths[id(n)],'node':tree(n),'xref_paths':refs.get(n.get('id'),[]),
              'component_rights':'unverified','third_party_exceptions':'review_required',
              'image_content_extracted':False,
              'image_only':tag=='table-wrap' and not any(local(x.tag) in ('td','th') for x in n.iter()) and any(local(x.tag) in ('graphic','inline-graphic') for x in n.iter()),
              'scope':'sub_article' if any(local(x.tag)=='sub-article' for x in ancestors(n,parents)) else 'main_article',
              'table_group_path':next((paths[id(x)] for x in ancestors(n,parents) if local(x.tag)=='table-wrap-group'),None)}
        result['tables' if tag=='table-wrap' else 'figures'].append(info)
    for x in (body.iter() if body is not None else []):
        if local(x.tag)!='xref':continue
        for rid in (x.get('rid') or '').split():
            candidates=all_ids.get(rid,[]);typ=x.get('ref-type');wanted={'table':'table-wrap','fig':'fig'}.get(typ)
            if not candidates:result['warnings'].append({'code':'unresolved_xref','path':paths[id(x)],'rid':rid})
            elif wanted and not any(local(n.tag)==wanted or typ_is_table_group(x,n) for n in candidates):result['warnings'].append({'code':'xref_type_mismatch','path':paths[id(x)],'rid':rid,'expected':wanted})
            elif candidates and next((id(z) for z in ancestors(candidates[0],parents) if local(z.tag)=='sub-article'),None) != next((id(z) for z in ancestors(x,parents) if local(z.tag)=='sub-article'),None):
                result['warnings'].append({'code':'xref_scope_mismatch','path':paths[id(x)],'rid':rid})
    unique=[];seen_warnings=set()
    for w in result['warnings']:
        key=(w['code'],w.get('path'),w.get('field'))
        if key in seen_warnings:continue
        seen_warnings.add(key);path=w.get('path','');w.setdefault('region',next((x for x in ('body','front','back','floats-group') if '/'+x+'[' in path),'document'))
        w.setdefault('impact','review' if w['region'] in ('body','floats-group') or w['code'] in ('identifier_mismatch','duplicate_id','conflicting_article_id','xref_type_mismatch','xref_scope_mismatch','missing_primary_abstract') else 'informational');unique.append(w)
    result['warnings']=unique
    result['review_reasons']=[]
    if any(x.get('review_required') for x in result['leakage_candidates']):result['review_reasons'].append('target_leakage_candidates')
    if any(w['impact']=='review' for w in unique):result['review_reasons'].append('structural_warnings')
    result['review_required']=bool(result['review_reasons'])
    if meta is not None and body is not None and not any(w['code'] in ('identifier_mismatch','duplicate_id','conflicting_article_id') for w in result['warnings']):
        result['status']='parsed_with_warnings' if result['warnings'] else 'parsed'
    else:
        result['review_required']=True
        if 'quarantine' not in result['review_reasons']:result['review_reasons'].append('quarantine')
    return result


def ancestors(node, parents):
    while id(node) in parents:
        node=parents[id(node)]
        yield node


def typ_is_table_group(xref, target):
    return xref.get('ref-type')=='table' and local(target.tag)=='table-wrap-group'


def parse_jats_batch(payloads, max_consecutive_quarantine=3):
    """Isolate expected record failures; stop after a run of quarantined inputs."""
    if max_consecutive_quarantine < 1:raise ValueError('Invalid quarantine threshold')
    outputs=[];consecutive=0
    for payload in payloads:
        item=parse_jats(payload);outputs.append(item)
        consecutive=consecutive+1 if item['status']=='quarantine' else 0
        if consecutive>=max_consecutive_quarantine:
            return {'records':outputs,'stopped':True,'reason':'consecutive_quarantine_limit'}
    return {'records':outputs,'stopped':False,'reason':None}
