import hashlib
import unittest
from src.jats_parser import parse_jats, parse_jats_batch

def walk(node):
    yield node
    for c in node['children']:yield from walk(c)

def text(node):
    return node['text']+''.join(text(c)+c['tail'] for c in node['children'])

XML = '''<article xmlns:xlink="http://www.w3.org/1999/xlink"><front><article-meta>
<article-id pub-id-type="pmid">1</article-id><article-id pub-id-type="pmcid">PMC2</article-id><article-id pub-id-type="doi">10.x/y</article-id>
<abstract><sec><title>Results</title><p>Results showed a meaningful effect on patient health and disease severity.</p></sec></abstract>
<abstract abstract-type="summary"><p>Alternate summary</p></abstract><kwd-group><kwd>Parkinson</kwd></kwd-group>
<permissions><license xlink:href="https://creativecommons.org/licenses/by/4.0/"><license-p>third party content excluded</license-p></license></permissions>
</article-meta></front><body><sec id="s"><title>Methods</title><p>α-synuclein <italic>p</italic> = 0.02; 95% CI 1–3 µg/mL <xref ref-type="table" rid="t1">1</xref>.</p>
<list><list-item><p>First</p></list-item><list-item><p>Second</p></list-item></list>
<sec id="sub"><title>Results</title><p>Results showed a meaningful effect on patient health and disease severity.</p><xref ref-type="table" rid="t1"/></sec></sec>
<sec sec-type="author-summary"><title>Author summary</title><p>Target-like material</p></sec><fig id="f1"><caption><p>Figure caption</p></caption><permissions><license-p>third party</license-p></permissions><graphic xlink:href="fig.png"/></fig></body>
<floats-group><table-wrap id="t1"><caption><p>Table</p></caption><table><thead><tr><th>Group</th><th>CI</th></tr></thead><tbody><tr><td>PD</td><td>1–3</td></tr></tbody></table><table-wrap-foot><fn><p>Footnote</p></fn></table-wrap-foot></table-wrap></floats-group>
<back><ack><p>Thanks</p></ack><ref-list><ref id="r1">Reference</ref></ref-list></back></article>'''.encode()


class JATSTests(unittest.TestCase):
    def test_auxiliary_ids_preserved_and_primary_conflicts_still_quarantined(self):
        extras=b'<article-id pub-id-type="manuscript-id-alternative">A</article-id><article-id pub-id-type="manuscript-id-alternative" assigning-authority="other">B</article-id><article-id pub-id-type="publisher-id">X</article-id><article-id pub-id-type="publisher-id">Y</article-id>'
        r=parse_jats(XML.replace(b'</article-meta>',extras+b'</article-meta>'))
        self.assertNotEqual(r['status'],'quarantine')
        self.assertEqual(r['auxiliary_ids']['manuscript-id-alternative'],['A','B'])
        self.assertEqual(r['auxiliary_ids']['publisher-id'],['X','Y'])
        self.assertEqual(len([n for n in r['article_identifiers'] if n['kind']=='publisher-id']),2)
        self.assertFalse(any(w['code']=='conflicting_article_id' for w in r['warnings']))
        alias=parse_jats(XML.replace(b'</article-meta>',b'<article-id pub-id-type="pmcid">2</article-id><article-id pub-id-type="pmc">2</article-id></article-meta>'))
        self.assertNotEqual(alias['status'],'quarantine')
        for extra in [b'<article-id pub-id-type="pmid">999</article-id>',b'<article-id pub-id-type="doi">10.other/value</article-id>',b'<article-id pub-id-type="pmc">999</article-id>']:
            q=parse_jats(XML.replace(b'</article-meta>',extra+b'</article-meta>'))
            self.assertEqual(q['status'],'quarantine')
            self.assertTrue(any(w['code']=='conflicting_article_id' for w in q['warnings']))

    def test_structure_tables_targets_figures_and_source_hash(self):
        before=hashlib.sha256(XML).hexdigest();r=parse_jats(XML,{'pmid':'1','pmcid':'PMC2','doi':'10.x/y'})
        self.assertEqual(before,r['source_sha256']);self.assertEqual(before,hashlib.sha256(XML).hexdigest())
        body=r['body'];self.assertEqual(body['children'][0]['tag'],'sec')
        self.assertEqual(body['children'][0]['children'][3]['id'],'sub')
        self.assertEqual(len(r['tables']),1);self.assertEqual(len(r['tables'][0]['xref_paths']),2)
        self.assertEqual(r['tables'][0]['component_rights'],'unverified');self.assertFalse(r['figures'][0]['image_content_extracted'])
        self.assertIn('Footnote',text(r['tables'][0]['node']));self.assertIn('thead',{x['tag'] for x in walk(r['tables'][0]['node'])})
        self.assertIn('Figure caption',text(r['figures'][0]['node']));self.assertIn('third party',text(r['figures'][0]['node']))
        self.assertEqual([x['kind'] for x in r['targets']],['abstract','abstract','kwd-group'])
        self.assertEqual(r['targets'][1]['abstract_type'],'summary')
        self.assertTrue(any(x['kind']=='target_named_node' for x in r['leakage_candidates']))
        self.assertTrue(any(x['kind']=='exact_target_sentence_review' for x in r['leakage_candidates']))
        self.assertIn('severity.',text(body));self.assertIn('α-synuclein p = 0.02; 95% CI 1–3 µg/mL 1.',text(body))
        self.assertNotIn('Alternate summary',text(body));self.assertNotIn('Parkinson',text(body))
        self.assertTrue(r['review_required']);self.assertIn('target_leakage_candidates',r['review_reasons'])
        self.assertTrue(r['tables'][0]['path'].endswith('/table-wrap[1]'));self.assertTrue(r['back_matter'])

    def test_malformed_missing_identity_and_alias(self):
        self.assertEqual(parse_jats(b'<broken>')['status'],'quarantine')
        self.assertEqual(parse_jats(b'<article/>')['status'],'quarantine')
        self.assertEqual(parse_jats(XML,{'pmid':'999'})['status'],'quarantine')
        self.assertEqual(parse_jats(XML.replace(b'pub-id-type="pmcid"',b'pub-id-type="pmc"'))['ids']['normalized_pmcid'],'PMC2')

    def test_unknown_and_duplicate_ids_warn(self):
        r=parse_jats(XML.replace(b'<body>',b'<body><mystery>kept</mystery>').replace(b'<back>',b'<table-wrap id="t1"/><back>'))
        self.assertIn('unknown_node',{x['code'] for x in r['warnings']})
        self.assertIn('duplicate_id',{x['code'] for x in r['warnings']})
        self.assertEqual(r['status'],'quarantine')
        self.assertIn('kept',text(r['body']))

    def test_partial_embedded_and_cross_paragraph_targets(self):
        target='The treatment improved motor function in patients with Parkinson disease.'
        xml=XML.replace(b'Results showed a meaningful effect on patient health and disease severity.',target.encode(),1)
        xml=xml.replace(b'First</p>',b'First. The treatment <italic>improved</italic> motor function <xref rid="r1">[1]</xref> in patients with Parkinson disease. Additional observation.</p>')
        xml=xml.replace(b'Second</p>',b'Second. The treatment improved motor function in patients with Parkinson disease.</p>')
        r=parse_jats(xml);hits=[x for x in r['leakage_candidates'] if x['kind']=='partial_text_overlap_review']
        self.assertEqual(len(hits),2);self.assertTrue(all('target_path' in x for x in hits));self.assertTrue(r['review_required'])
        self.assertIn('Additional observation.',text(r['body']))

    def test_bold_heading_and_generic_summary(self):
        xml=XML.replace(b'<body>',b'<body><p><bold>Graphical   Abstract:</bold></p><sec><title>Summary.</title><p>Scientific summary</p></sec>')
        r=parse_jats(xml);paths=[x['path'] for x in r['leakage_candidates'] if x['kind']=='target_named_node']
        self.assertTrue(any(x.endswith('/p[1]') for x in paths));self.assertFalse(any(x.endswith('/sec[1]') for x in paths))

    def test_xref_type_scope_group_and_image_table(self):
        xml=XML.replace(b'rid="t1"',b'rid="group"').replace(b'<table-wrap id="t1">',b'<table-wrap-group id="group"><table-wrap id="t1">').replace(b'</table-wrap></floats-group>',b'</table-wrap></table-wrap-group><table-wrap id="img"><graphic/></table-wrap></floats-group>')
        r=parse_jats(xml);self.assertEqual(len(r['tables'][0]['xref_paths']),2);self.assertIn('table-wrap-group',r['tables'][0]['table_group_path']);self.assertTrue(r['tables'][1]['image_only'])
        bad=parse_jats(xml.replace(b'ref-type="table" rid="group"',b'ref-type="fig" rid="group"'))
        self.assertIn('xref_type_mismatch',{w['code'] for w in bad['warnings']});self.assertEqual(bad['tables'][0]['xref_paths'],[])

    def test_subarticle_and_collisions(self):
        xml=XML.replace(b'</article>',b'<sub-article id="subart"><front-stub/><body><fig id="f2"><caption><p>Sub</p></caption></fig></body></sub-article></article>')
        r=parse_jats(xml);self.assertEqual(r['figures'][1]['scope'],'sub_article')
        collide=parse_jats(xml.replace(b'id="f2"',b'id="s"'));self.assertEqual(collide['status'],'quarantine');self.assertIn('duplicate_id',{x['code'] for x in collide['warnings']})
        duplicate=parse_jats(XML.replace(b'<article-id pub-id-type="pmid">1</article-id>',b'<article-id pub-id-type="pmid">1</article-id><article-id pub-id-type="pmid">2</article-id>'))
        self.assertEqual(duplicate['status'],'quarantine');self.assertEqual(duplicate['ids']['pmid'],'1')
        cross=xml.replace(b'rid="t1"',b'rid="f2"').replace(b'ref-type="table" rid="f2"',b'ref-type="fig" rid="f2"')
        scope=parse_jats(cross);self.assertIn('xref_scope_mismatch',{w['code'] for w in scope['warnings']});self.assertEqual(scope['figures'][1]['xref_paths'],[])

    def test_nullable_oai_namespace_articleset_and_depth(self):
        self.assertNotEqual(parse_jats(XML,{'pmid':'1','doi':None})['status'],'quarantine')
        wrapped=b'<OAI-PMH xmlns="urn:oai"><metadata>'+XML+b'</metadata></OAI-PMH>'
        self.assertEqual(parse_jats(wrapped)['ids']['normalized_pmcid'],'PMC2')
        self.assertNotEqual(parse_jats(b'<pmc-articleset>'+XML+b'</pmc-articleset>')['status'],'quarantine')
        deep=b'<article>'+b'<sec>'*202+b'</sec>'*202+b'</article>';self.assertEqual(parse_jats(deep)['warnings'][0]['code'],'maximum_depth_exceeded')

    def test_entity_security_and_batch_isolation(self):
        for payload in [b'<!DOCTYPE a [<!ENTITY x SYSTEM "file:///secret">]><article>&x;</article>',b'<!DOCTYPE a [<!ENTITY a "123"><!ENTITY b "&a;&a;">]><article>&b;</article>']:
            r=parse_jats(payload);self.assertEqual(r['status'],'quarantine');self.assertEqual(r['warnings'][0]['code'],'entity_declaration_blocked')
        utf16='<!DOCTYPE article [<!ENTITY x "expanded">]><article>&x;</article>'.encode('utf-16')
        self.assertEqual(parse_jats(utf16)['warnings'][0]['code'],'entity_declaration_blocked')
        external=b'<!DOCTYPE article SYSTEM "https://example.invalid/no.dtd">'+XML
        self.assertNotEqual(parse_jats(external)['status'],'quarantine')
        batch=parse_jats_batch([b'<bad>',XML,b'<bad>',b'<bad>',b'<bad>',XML]);self.assertTrue(batch['stopped']);self.assertEqual(len(batch['records']),5)

    def test_warning_dedup(self):
        r=parse_jats(XML.replace(b'<table-wrap id="t1">',b'<table-wrap id="t1"><mystery>z</mystery>'))
        keys=[(w['code'],w.get('path'),w.get('field')) for w in r['warnings']]
        self.assertEqual(len(keys),len(set(keys)));self.assertTrue(all('region' in w and 'impact' in w for w in r['warnings']))
        processing=parse_jats(XML.replace(b'<back>',b'<processing-meta><event/></processing-meta><back>'))
        self.assertNotIn('unclassified_article_content',{x['code'] for x in processing['warnings']})

    def test_natural_scientific_overlap_is_diagnostic_only(self):
        xml=XML.replace(b'<sec sec-type="author-summary"><title>Author summary</title><p>Target-like material</p></sec>',b'')
        r=parse_jats(xml)
        self.assertTrue(any(c['category']=='D' for c in r['leakage_candidates']))
        self.assertFalse(any(c['review_required'] for c in r['leakage_candidates']))
        self.assertNotIn('target_leakage_candidates',r['review_reasons'])

    def test_full_abstract_structural_and_ambiguous_combined_triage(self):
        one=b'The treatment improved motor function in patients with Parkinson disease.'
        two=b'This study found meaningful effects across the observed clinical groups.'
        xml=XML.replace(b'Results showed a meaningful effect on patient health and disease severity.',one+b' '+two,1)
        xml=xml.replace(b'<body>',b'<body><boxed-text><p>'+one+b' '+two+b'</p></boxed-text>')
        r=parse_jats(xml);self.assertTrue(any(c['kind']=='full_abstract_in_body' and c['category']=='B' and c['review_required'] for c in r['leakage_candidates']))
        self.assertTrue(any(c['category']=='A' for c in r['isolated_targets']))
        xml2=XML.replace(b'<body>',b'<body><sec><title>Summary</title><p>Results showed a meaningful effect on patient health and disease severity.</p></sec>')
        r2=parse_jats(xml2);self.assertTrue(any(c['kind']=='generic_summary_heading' and c['review_required'] for c in r2['leakage_candidates']))


    def test_multiparagraph_abstract_copy_and_isolated_alternates(self):
        first=b'Patients with Parkinson disease were studied over a substantial follow up period.'
        second=b'The measured outcomes showed significant differences across multiple clinical subgroups.'
        xml=XML.replace(b'Results showed a meaningful effect on patient health and disease severity.',first+b'</p><p>'+second,1)
        xml=xml.replace(b'<body>',b'<body><sec><title>Copied</title><p>'+first+b'</p><p>'+second+b'</p></sec>')
        r=parse_jats(xml)
        self.assertTrue(any(c['kind']=='full_abstract_in_body' and c['category']=='B' for c in r['leakage_candidates']))
        self.assertTrue(any(c['kind']=='abstract' and c['category']=='A' for c in r['isolated_targets']))
        self.assertTrue(r['review_required'])


if __name__=='__main__':unittest.main()
