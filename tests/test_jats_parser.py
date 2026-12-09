import hashlib
import unittest
from src.jats_parser import parse_jats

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
    def test_structure_tables_targets_figures_and_source_hash(self):
        before=hashlib.sha256(XML).hexdigest();r=parse_jats(XML,{'pmid':'1','pmcid':'PMC2','doi':'10.x/y'})
        self.assertEqual(before,r['source_sha256']);self.assertEqual(before,hashlib.sha256(XML).hexdigest())
        body=r['body'];self.assertEqual(body['children'][0]['tag'],'sec')
        self.assertEqual(body['children'][0]['children'][3]['id'],'sub')
        self.assertEqual(len(r['tables']),1);self.assertEqual(len(r['tables'][0]['xref_paths']),2)
        self.assertEqual(r['tables'][0]['component_rights'],'unverified');self.assertFalse(r['figures'][0]['image_content_extracted'])
        self.assertIn('Footnote',str(r['tables'][0]['node']));self.assertIn('thead',str(r['tables'][0]['node']))
        self.assertIn('Figure caption',str(r['figures'][0]['node']));self.assertIn('third party',str(r['figures'][0]['node']))
        self.assertEqual([x['kind'] for x in r['targets']],['abstract','abstract','kwd-group'])
        self.assertEqual(r['targets'][1]['abstract_type'],'summary')
        self.assertTrue(any(x['kind']=='target_named_node' for x in r['leakage_candidates']))
        self.assertTrue(any(x['kind']=='text_overlap_review' for x in r['leakage_candidates']))
        self.assertIn('severity.',str(body));self.assertIn('µg/mL',str(body));self.assertIn('α-synuclein',str(body))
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
        self.assertIn('kept',str(r['body']))


if __name__=='__main__':unittest.main()
