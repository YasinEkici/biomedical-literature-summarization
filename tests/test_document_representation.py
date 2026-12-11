"""Source fidelity and target-blind selection, offline fixtures plus frozen local sources."""
import copy
import hashlib
import json
import re
from pathlib import Path
import unittest

from src.jats_parser import parse_jats
from src.document_representation import clean_record,select,passages,section_type


def fixture(body,front='<abstract><p>SECRET TARGET ABSTRACT</p></abstract>',extra=''):
    raw=('<article><front><article-meta><article-id pub-id-type="pmid">1</article-id><article-id pub-id-type="pmc">1</article-id>'+front+'</article-meta></front><body>'+body+'</body>'+extra+'</article>').encode()
    p=parse_jats(raw)
    return {'metadata':{'pmid':'1','pmcid':'PMC1'},'subset_role':'pilot',
            'source':{'raw_sha256':hashlib.sha256(raw).hexdigest(),'container_article_index':1},'structured_jats':p,'qc':{},
            'future_input_exclusions':{'B_source_paths':[],'explicit_third_party_component_paths':[], 'all_isolated_targets':p['isolated_targets']}}


class WordTokenizer:
    """Tiny reversible tokenizer for budget/control tests, no checkpoint/network."""
    eos_token_id=1
    def __init__(self):self.vocab={};self.reverse={1:'</s>'}
    def encode(self,s,add_special_tokens=True):
        out=[]
        for w in s.split():
            if w not in self.vocab:
                i=len(self.vocab)+2;self.vocab[w]=i;self.reverse[i]=w
            out.append(self.vocab[w])
        return out+([1] if add_special_tokens else [])
    def decode(self,ids,skip_special_tokens=True):return ' '.join(self.reverse[i] for i in ids if i!=1)
    def __call__(self,s,add_special_tokens=False,return_offsets_mapping=False):
        return {'input_ids':self.encode(s,add_special_tokens),'offset_mapping':[(m.start(),m.end()) for m in re.finditer(r'\S+',s)]}


class RepresentationTests(unittest.TestCase):
    def test_nested_order_inline_unicode_list_and_math(self):
        r=fixture('<sec><title>Results</title><p>β = 2.3 µg; CI 95% <italic>not</italic> significant <sup>2</sup>.</p><sec><title>Details</title><list><list-item><p>First.</p></list-item><list-item><p>Second.</p></list-item></list></sec><disp-formula><m:math xmlns:m="http://www.w3.org/1998/Math/MathML"><m:mfrac><m:mi>α</m:mi><m:mn>2</m:mn></m:mfrac></m:math></disp-formula></sec>')
        before=copy.deepcopy(r);c=clean_record(r);texts=[b['text'] for b in c['blocks']]
        self.assertEqual(r,before)
        self.assertEqual(texts[:2],['Results','β = 2.3 µg; CI 95% not significant ^(2).'])
        self.assertLess(texts.index('- First.'),texts.index('- Second.'))
        self.assertEqual(texts[-1],'(α)/(2)')
        self.assertEqual(c['blocks'][3]['sections'],['Results','Details'])
        self.assertTrue(all(b['source_path'].startswith('/article[1]/body[1]') for b in c['blocks']))

    def test_B_targets_tail_and_natural_results_are_separate(self):
        r=fixture('<sec><title>Results</title><p>Natural result repeats author wording.</p><boxed-text><p>SECRET B BLOCK</p></boxed-text> Legitimate tail.</sec><sec><title>Author Summary</title><p>SECRET BODY TARGET</p></sec>')
        p='/article[1]/body[1]/sec[1]/boxed-text[1]';r['future_input_exclusions']['B_source_paths']=[p]
        c=clean_record(r)
        self.assertFalse(any('SECRET' in b['text'] for b in c['blocks']))
        self.assertTrue(any('Natural result' in b['text'] for b in c['blocks']))
        self.assertTrue(any('Legitimate tail.'==b['text'] for b in c['blocks']))
        self.assertFalse(any(b['source_path'].startswith(p+'/') or b['source_path']==p for b in c['blocks']))

    def test_float_table_singleton_cells_spans_caption_footnotes_third_party(self):
        table='<table-wrap id="t1"><caption><p>Measured values</p></caption><table><tr><th colspan="2">Dose µg</th></tr><tr><td>0.5</td><td>±0.2</td></tr></table><table-wrap-foot><p>n=12</p></table-wrap-foot></table-wrap>'
        r=fixture('<p>See <xref ref-type="table" rid="t1">Table 1</xref> and <xref ref-type="table" rid="t1">again</xref>.</p>',extra='<floats-group>'+table+'</floats-group>')
        c=clean_record(r);tables=[b for b in c['blocks'] if b['kind']=='table'];self.assertEqual(len(tables),1)
        self.assertIn('colspan=2',tables[0]['text']);self.assertIn('±0.2',tables[0]['text']);self.assertIn('n=12',tables[0]['text'])
        path=tables[0]['source_path'];r['future_input_exclusions']['explicit_third_party_component_paths']=[path]
        c=clean_record(r);self.assertFalse(any(b['kind']=='table' for b in c['blocks']));self.assertTrue(c['clean_source_ready']);self.assertFalse(c['model_input_ready'])

    def test_no_reintroduction_of_back_reference_or_subarticle_float(self):
        t='<table-wrap id="t"><table><tr><td>NOT MAIN SCIENCE</td></tr></table></table-wrap>'
        r=fixture('<p>Valid main science.</p>',extra='<back><ref-list><ref>'+t+'</ref></ref-list></back><sub-article><body>'+t.replace('id="t"','id="u"')+'</body></sub-article>')
        self.assertFalse(any('NOT MAIN' in b['text'] for b in clean_record(r)['blocks']))

    def test_single_math_alternative_caption_no_image_and_unknown_class(self):
        r=fixture('<p>A <alternatives><tex-math>DO NOT CONCAT</tex-math><m:math xmlns:m="http://www.w3.org/1998/Math/MathML"><m:mn>5</m:mn></m:math></alternatives> value.</p><fig><caption><p>Textual result.</p></caption><graphic href="IMAGE SECRET"/></fig>')
        c=clean_record(r);self.assertEqual(c['blocks'][0]['text'],'A 5 value.')
        self.assertEqual([b['text'] for b in c['blocks'] if b['kind']=='figure_caption'],['Textual result.'])
        self.assertFalse(c['images_used']);self.assertEqual(c['study_class'],'unknown')

    def test_float_inside_paragraph_keeps_before_table_after_order(self):
        r=fixture('<p>Before.<table-wrap><table><tr><td>Measured.</td></tr></table></table-wrap>After.</p>')
        c=clean_record(r);self.assertEqual(c['blocks'][0]['text'],'Before.');self.assertEqual(c['blocks'][1]['kind'],'table');self.assertEqual(c['blocks'][2]['text'],'After.')
        self.assertEqual(c['blocks'][0]['source_path'],'/article[1]/body[1]/p[1]')

    def test_unlocatable_exclusion_blocks_readiness_not_corpus_membership(self):
        r=fixture('<p>Evidence</p>');r['future_input_exclusions']['B_source_paths']=['/article[1]/body[1]/sec[99]']
        c=clean_record(r);self.assertFalse(c['clean_source_ready']);self.assertFalse(c['model_input_ready']);self.assertEqual(c['warnings'][-1]['code'],'unlocatable_mandatory_exclusion')

    def test_target_permutation_cannot_change_source_or_selection(self):
        tok=WordTokenizer();r=fixture('<sec><title>Results</title><p>A reliable result. Another result.</p></sec>');changed=copy.deepcopy(r)
        changed['reference_target']={'text':'INVENTED ORACLE'};changed['structured_jats']['front']['children']=[]
        a=clean_record(r);b=clean_record(changed)
        self.assertEqual(a['blocks'],b['blocks'])
        for method in ['R0','R1','R2','R3','R4']:
            ca=passages(a,tok,10);cb=passages(b,tok,10);ranked=list(range(len(ca)))
            self.assertEqual(select(ca,tok,method,35,ranked),select(cb,tok,method,35,ranked))

    def test_budget_determinism_long_sentence_and_missing_sections(self):
        tok=WordTokenizer();r=fixture('<p>'+' '.join('word'+str(i) for i in range(150))+'</p>');items=passages(clean_record(r),tok,12)
        self.assertTrue(all(p['split'] for p in items))
        for m in ['R0','R1','R2']:
            a=select(items,tok,m,40);b=select(items,tok,m,40)
            self.assertEqual(a,b);self.assertLessEqual(a['token_count'],40)
            self.assertEqual(len(a['passage_ids']),len(set(a['passage_ids'])))
        self.assertTrue(select(items,tok,'R0',40)['partial_last_passage'])

    def test_long_unicode_sentence_uses_raw_spans_never_token_decode(self):
        class LossyTokenizer(WordTokenizer):
            def decode(self,*args,**kwargs):return 'CORRUPTED DECODE'
        tok=LossyTokenizer();text='β ≤ 0.05 µg '+' '.join('marker'+str(i) for i in range(60))
        items=passages({'blocks':[{'block_id':'p','source_path':'p','kind':'paragraph','sections':[],'text':text}]},tok,12)
        self.assertEqual(''.join(p['text'] for p in items),text)
        self.assertEqual(items[0]['sentence_char_start'],0);self.assertEqual(items[-1]['sentence_char_end'],len(text))


if __name__=='__main__':unittest.main()
