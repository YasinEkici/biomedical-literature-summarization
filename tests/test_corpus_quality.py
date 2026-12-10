import unittest
from xml.etree import ElementTree as E
from src.corpus_acquisition import article_rights
from src.corpus_quality import budget_scenarios,family_cues
from src.corpus_quality import acceptance,local_source_audit,publication_check,strong_family_groups
from src.jats_parser import parse_jats
import hashlib


class CorpusQualityTests(unittest.TestCase):
    def test_strong_family_transitive_external_exposure_and_no_weak_inference(self):
        groups=strong_family_groups(['1','2','3','4'],[{'a':'1','b':'2'},{'a':'2','b':'9'}],['9'])
        self.assertTrue(groups['1']['exposure_family']);self.assertTrue(groups['2']['exposure_family'])
        self.assertFalse(groups['3']['exposure_family'])
        self.assertNotEqual(groups['3']['group_id'],groups['4']['group_id'])

    def test_cited_retraction_is_not_retraction_of_main_article(self):
        meta={'pmid':'1','pmcid':'PMC1','doi':None,'title':'PD','abstract':[{'text':'Author target'}],'authors':[{'LastName':'Author'}],'journal':'Journal','dates':{'journal':{'Year':'2026'}},'publication_types':['Journal Article'],'source_url':'https://pubmed.ncbi.nlm.nih.gov/1/','languages':['eng']}
        xml=b'<article><front><article-meta><article-id pub-id-type="pmc">1</article-id><article-id pub-id-type="pmid">1</article-id><abstract><p>Author target</p></abstract></article-meta></front><body><p>Scientific result.</p><fig><caption><p>Reproduced with permission from another author.</p></caption></fig></body><back><ref-list><ref><related-article related-article-type="retraction-forward"/></ref></ref-list></back></article>'
        a,p=local_source_audit(meta,xml)
        self.assertEqual(a['local_publication_flags'],[])
        self.assertEqual(len(a['cited_publication_flags']),1)
        self.assertNotIn('local_publication_status_flag',a['blocking_integrity_issues'])
        self.assertEqual(a['component_input_exclusion_paths'],['/article[1]/body[1]/fig[1]'])
        direct=xml.replace(b'<abstract>',b'<related-article related-article-type="expression-of-concern"/><abstract>')
        self.assertIn('local_publication_status_flag',local_source_audit(meta,direct)[0]['blocking_integrity_issues'])
        graphical_first=xml.replace(b'<abstract>',b'<abstract abstract-type="graphical"><p>Graphical target</p></abstract><abstract>')
        a,p=local_source_audit(meta,graphical_first)
        self.assertEqual(a['reference_target']['path'],'/article[1]/front[1]/article-meta[1]/abstract[2]')
        self.assertTrue(a['target_alignment']['normalized_equal'])

    def test_publication_status_is_dated_and_erratum_needs_materiality_evidence(self):
        xml=E.fromstring('<PubmedArticle><MedlineCitation><CommentsCorrectionsList><CommentsCorrections RefType="ErratumIn"><PMID>8</PMID></CommentsCorrections></CommentsCorrectionsList></MedlineCitation></PubmedArticle>')
        self.assertEqual(publication_check(xml,'actual-time','hash')['status'],'pending_correction')
        self.assertEqual(publication_check(xml,'actual-time','hash',{'8':{'status':'nonmaterial'}})['status'],'clear')
        self.assertEqual(publication_check(xml,'actual-time','hash',{'8':{'status':'material'}})['status'],'material_correction')
        with self.assertRaises(ValueError):publication_check(xml,None,'hash')
        for relationship,status in [('RetractedIn','retracted'),('ExpressionOfConcernIn','expression_of_concern')]:
            xml.find('.//CommentsCorrections').set('RefType',relationship)
            self.assertEqual(publication_check(xml,'actual-time','hash')['status'],status)

    def test_acceptance_requires_evidence_not_input_serialization_or_weak_family(self):
        a={'rights':{'status':'core'},'scientific_review':{'status':'eligible'},'metadata_check':{'all':True},
           'identity_check':{'pmid_pmcid_doi_expected_checked':True,'mismatch':False},
           'source_integrity':{'parser_status':'parsed_with_warnings'},
           'target_alignment':{'primary_author_abstract_present':True,'decision':'same'},
           'family':{'status':'pending_family_resolution','cohort_mentions':['UK_Biobank']},
           'leakage_category_counts':{'C':3,'D':20},'future_target_exclusion_paths':['/article[1]/body[1]/sec[1]']}
        row={'access':'retrieved'}
        self.assertFalse(acceptance(row,a)['accepted'])
        clear={'checked_at_utc':'2026-12-10T19:00:00Z','status':'clear'}
        result=acceptance(row,a,clear)
        self.assertTrue(result['accepted']);self.assertFalse(result['model_input_ready'])
        self.assertFalse(acceptance(row,a,clear,exposed=True)['accepted'])
        a['family_review']={'confirmed_exposure_family':True}
        self.assertFalse(acceptance(row,a,clear)['accepted'])
        del a['family_review']
        for field,value in [('blocking_integrity_issues',['mismatch']),('unlocatable_target_block',True)]:
            a[field]=value;self.assertFalse(acceptance(row,a,clear)['accepted']);del a[field]
        for status in ('retracted','expression_of_concern','material_correction','pending'):
            self.assertFalse(acceptance(row,a,dict(clear,status=status))['accepted'])

    def test_batch_selection_keeps_raw_hash_and_is_unambiguous(self):
        def article(i):return '<article><front><article-meta><article-id pub-id-type="pmc">'+i+'</article-id><abstract><p>Target '+i+'</p></abstract></article-meta></front><body><sec><title>Results</title><p>Body '+i+'</p></sec></body></article>'
        raw=('<pmc-articleset>'+article('1')+article('2')+'</pmc-articleset>').encode()
        from src.corpus_quality import node_text
        p=parse_jats(raw,{'pmcid':'PMC2'})
        self.assertNotEqual(p['status'],'quarantine');self.assertEqual(p['source_container_article_index'],2)
        self.assertEqual(p['source_sha256'],hashlib.sha256(raw).hexdigest())
        self.assertIn('Body 2',node_text(p['body']));self.assertNotIn('Body 1',node_text(p['body']))
        self.assertEqual(p['body']['path'],'/article[1]/body[1]')
        self.assertEqual(parse_jats(raw)['status'],'quarantine')
        self.assertEqual(parse_jats(raw,{'pmcid':'PMC3'})['status'],'quarantine')
        duplicate=('<pmc-articleset>'+article('2')+article('2')+'</pmc-articleset>').encode()
        self.assertEqual(parse_jats(duplicate,{'pmcid':'PMC2'})['status'],'quarantine')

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
