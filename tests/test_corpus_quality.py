import unittest
from xml.etree import ElementTree as E
from src.corpus_acquisition import article_rights
from src.corpus_quality import budget_scenarios,family_cues


class CorpusQualityTests(unittest.TestCase):
    def test_ali_license_ref_text_and_prose_conflict(self):
        def xml(url,text):return E.fromstring('<article-meta xmlns:ali="http://www.niso.org/schemas/ali/1.0/"><permissions><license><ali:license_ref>'+url+'</ali:license_ref><license-p>'+text+'</license-p></license></permissions></article-meta>')
        core=article_rights(xml('https://creativecommons.org/licenses/by/4.0/','CC BY'))
        self.assertEqual(core['status'],'core');self.assertEqual(len(core['license_uris']),1)
        self.assertEqual(article_rights(xml('https://creativecommons.org/licenses/by-nc-nd/4.0/','CC BY-NC-ND'))['status'],'noncore')
        self.assertEqual(article_rights(xml('https://creativecommons.org/licenses/by-nc/4.0/','Creative Commons Attribution 4.0 International License (CC BY)'))['status'],'conflicting')
        self.assertEqual(article_rights(xml('','Available for text mining; fair use.'))['status'],'unknown')

    def test_component_terms_do_not_override_article_license(self):
        article=E.fromstring('<article xmlns:x="http://www.w3.org/1999/xlink"><front><article-meta><permissions><license x:href="https://creativecommons.org/licenses/by-nc/4.0/"/></permissions></article-meta></front><body><fig><permissions><license x:href="https://creativecommons.org/licenses/by/4.0/"/></permissions></fig></body></article>')
        rights=article_rights(article.find('./front/article-meta'))
        self.assertEqual(rights['status'],'noncore')
        self.assertIn('not_inferred',rights['third_party_grants'])

    def test_budget_targets_include_separate_pilot_and_attrition(self):
        results=budget_scenarios(29,dict(requests=65,bytes=2261810,storage_bytes=10085551))
        self.assertEqual([x['main_target'] for x in results],[200,250,300,400,500])
        for row in results:
            base,mid,high=row['scenarios']
            self.assertEqual(row['independent_pilot'],10)
            self.assertLess(base['additional_candidates'],mid['additional_candidates'])
            self.assertLess(mid['additional_candidates'],high['additional_candidates'])
            self.assertGreaterEqual(29+base['additional_candidates']*.29,row['main_target']+10)
        self.assertEqual(budget_scenarios(0,{}),[])

    def test_registration_cues_are_not_identity_decisions(self):
        self.assertEqual(family_cues('NCT01234567 plus GSE1234 and NCT01234567'),['GSE1234','NCT01234567'])
