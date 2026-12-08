import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from src.structural_audit import inspect_jats, FulltextClient, body_text, freeze_sample, COHORTS
from src.ncbi_policy import SharedPolicy


class StructuralTests(unittest.TestCase):
    def test_cumulative_cap_and_replacement_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);(root/'configs').mkdir();(root/'configs/disease_feasibility.json').write_text('{}')
            manifest=root/'sample.json';lock=root/'locked.json'
            articles=[dict(candidate_id=cid,pmid=str(i),pmcid='PMC'+str(i)) for cid in COHORTS for i in range(1,11)]
            manifest.write_text(json.dumps({'articles':articles}))
            with patch('src.structural_audit.ROOT',root),patch('src.structural_audit.OUTPUT',root),patch('src.structural_audit.MANIFEST',manifest),patch('src.structural_audit.LOCKED',lock):
                freeze_sample()
                articles[0]['pmid']='99';articles[0]['pmcid']='PMC99'
                manifest.write_text(json.dumps({'articles':articles}))
                with self.assertRaises(ValueError):freeze_sample()
                articles.append(dict(candidate_id=COHORTS[0],pmid='100',pmcid='PMC100'))
                manifest.write_text(json.dumps({'articles':articles}))
                with self.assertRaises(ValueError):freeze_sample()

    def test_license_ref_external_tables_and_non_target_abstracts(self):
        xml=b'''<article><front><article-meta><article-id pub-id-type="pmid">1</article-id><article-id pub-id-type="pmcid">PMC2</article-id>
        <permissions><license><license_ref>https://creativecommons.org/licenses/by/4.0/</license_ref></license></permissions>
        <abstract><p>Introduction</p><p>Primary target.</p><p>Methods</p><p>Study methods.</p><p>Results</p><p>Finding.</p></abstract>
        <abstract abstract-type="web-summary">WEB_TARGET</abstract></article-meta></front>
        <body><sec><title>Results</title><p>See table <xref ref-type="table" rid="T1">1</xref>.</p></sec></body>
        <floats-group><table-wrap id="T1"><table><tr><th>Unit</th><td>5 mg</td></tr></table></table-wrap></floats-group></article>'''
        row,d=inspect_jats(xml,dict(candidate_id='c',pmid='1',pmcid='PMC2'))
        self.assertTrue(row['license_core_uri']);self.assertTrue(row['structured_abstract'])
        self.assertEqual(row['tables_outside_body'],1);self.assertEqual(row['table_refs_outside_body'],1)
        self.assertEqual(row['non_target_abstracts'],1);self.assertNotIn('WEB_TARGET',d['abstract'])

    def test_target_summary_keywords_removed_and_tables_retained(self):
        xml=b'''<article article-type="research-article"><front><journal-meta><journal-title-group><journal-title>J</journal-title></journal-title-group></journal-meta><article-meta>
        <article-id pub-id-type="pmid">1</article-id><article-id pub-id-type="pmc">2</article-id>
        <title-group><article-title>Study</article-title></title-group><contrib-group><contrib/></contrib-group><pub-date/>
        <permissions><license xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="https://creativecommons.org/licenses/by/4.0/">License</license></permissions>
        <abstract><sec><title>Objective</title><p>Target one.</p></sec><sec><title>Results</title><p>Target two.</p></sec></abstract>
        <kwd-group><kwd>KEYWORD</kwd></kwd-group></article-meta></front><body><sec><title>Methods</title><p>Clean <b>inline</b> words.</p>
        <sec sec-type="other"><title>Author Summary</title><p>LEAK</p></sec><abstract>LEAK</abstract><kwd-group>LEAK</kwd-group>
        <table-wrap><caption>Count</caption><table><tr><th>Unit</th><td>5 mg</td></tr></table></table-wrap></sec></body></article>'''
        row,detail=inspect_jats(xml,{'candidate_id':'c','pmid':'1','pmcid':'PMC2'})
        self.assertTrue(row['mapping_ok']);self.assertTrue(row['license_core_uri'])
        self.assertEqual(row['tables'],1);self.assertEqual(row['excluded_body_nodes'],3)
        self.assertNotIn('LEAK',detail['clean_body']);self.assertNotIn('KEYWORD',detail['clean_body'])
        self.assertIn('Clean inline words.',detail['clean_body']);self.assertIn('5 mg',detail['clean_body'])
        self.assertTrue(row['structured_abstract'])

    def test_unapproved_fulltext_request_rejected(self):
        sample={'articles':[{'candidate_id':'c','pmid':'1','pmcid':'PMC2'}]}
        with tempfile.TemporaryDirectory() as directory,patch('src.structural_audit.RAW',Path(directory)):
            lock=Path(directory)/'locked.json';lock.write_text(json.dumps([['c','1','PMC2']]))
            with patch('src.structural_audit.LOCKED',lock):
                client=FulltextClient(sample,'unused@example.invalid')
                with self.assertRaises(ValueError):client.get('efetch',{'db':'pmc','id':'3','retmode':'xml'})
                with self.assertRaises(ValueError):client.get('esearch',{'db':'pubmed','term':'anything'})
                self.assertEqual(client.runs,[])


if __name__=='__main__':unittest.main()
