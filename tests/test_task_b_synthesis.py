import hashlib
import json
import re
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace

from src.task_b_cards import card, cluster, bundle, stats, verify, SECTIONS
from src.task_b_data import read, CONFIG, MANIFEST, make_document
from src.task_b_inference import snapshot, restore
from src.task_b_review import check, metrics, adjudicate, review_html
from src.task_b_synthesis import packets, prompt, subset, process, summarize, HEADINGS


def example(i):
    md=dict(pmid=str(12340000+i), title="Motor symptoms and gait",abstract=[
        dict(label="Methods",text="Mice received 10 mg."),
        dict(label="Results",text="No significant change in 5 mice.")])
    d=make_document(dict(metadata=md,subset_role="main"),
        dict(pmid=md["pmid"],corpus_role="main",year=2024,study_family=str(i)),"B0")
    c=card(d,md,read(CONFIG)["themes"],{})
    c.update(local=f"P{i:03}",section=SECTIONS[c["primary_theme"]])
    return c


class Synthesis(unittest.TestCase):
    def setUp(self):
        self.cards=[example(i) for i in range(1,11)]
        cluster(self.cards)
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.session=SimpleNamespace(key="run",path=self.root/"state.json",check=lambda:None,
                                      save=lambda:None,state={"completed":[]})

    def test_isolation(self):
        with self.assertRaises(ValueError):
            verify(self.cards)
        release=read(MANIFEST)["corpus_release"]
        self.assertFalse(set(release["main_pmids"]) & set(release["pilot_pmids"]+release["accepted_reserve_pmids"]))
        self.assertEqual(self.cards[0]["study_system"],"Animal")
        self.assertTrue(self.cards[0]["null_result_signal"])
        self.assertEqual(stats(self.cards)["sentences"],20)

    def test_order_and_budget(self):
        raw=bundle(self.cards)
        cluster(self.cards)
        self.assertEqual(raw,bundle(self.cards))
        self.assertEqual(len(subset(self.cards,5)),5)
        limit=len(prompt(self.cards[:3],True))
        groups=packets(self.cards,len,limit)
        self.assertEqual(groups,packets(list(reversed(self.cards)),len,limit))
        self.assertEqual(sorted(c["local"] for g in groups for c in g),sorted(c["local"] for c in self.cards))
        for group in groups:
            self.assertLessEqual(len(prompt(group,True)),limit)
            for c in group:
                self.assertNotIn(c["pmid"],prompt(group))
                for s in c["sentences"]:
                    self.assertIn(s["text"],prompt(group))
        with self.assertRaises(ValueError):
            packets(self.cards,len,10)

    def test_attribution(self):
        safe="No significant change in 5 mice [P001:S02]."
        rows,err=check(safe,self.cards)
        self.assertFalse(err)
        self.assertEqual(rows[0]["pmids"],["12340001"])
        for bad,reason in [("Result.","missing_citation"),("Patients [P001:S99]","bad_id"),
                           ("Result [P011:S02]","bad_id"),("PMID 12340001 [P001:S02]","free_pmid"),
                           ("6 mice [P001:S02]","number_missing"),(safe+"\n"+safe,"repeat")]:
            self.assertIn(reason,check(bad,self.cards)[1])
        flags=check("Significant increase in patients [P001:S02].",self.cards)[0][0]["flags"]
        for f in ("clinical_scope_review","significance_review","direction_review"):
            self.assertIn(f,flags)
        self.assertIn("cut",check(safe,self.cards,False)[1])

    def test_adjudication(self):
        self.assertIsNone(metrics([])["supported"]["rate"])
        lines=[(1,"No significant change in 5 mice [P001:S02].")]
        a=adjudicate(lines,self.cards,HEADINGS)
        key=a["claims"][0]["key"]
        html=review_html(a["claims"],self.cards)
        self.assertIn(b"Mice received",html)
        self.assertIn(b"12340001",html)
        reviews={key:{"supported":"yes","P001:S02":"yes","null":"a"}}
        b=adjudicate(lines,self.cards,HEADINGS,reviews,["a"])
        self.assertEqual(b["scores"]["null"]["rate"],1)
        self.assertFalse(b["mechanical_and_review_checks"])
        changed=adjudicate([(1,"Changed [P001:S02]")],self.cards,HEADINGS,reviews)
        self.assertEqual(changed["scores"]["supported_pending"],1)

    def test_retry_resume(self):
        calls=[]
        def call(t):
            calls.append(t)
            return dict(raw="Unsupported" if len(calls)==1 else "Outcome [P001:S02]",eos=True)
        run=lambda:process(self.session,self.cards,"main",call,snapshot)
        result=run()
        self.assertEqual(len(calls),2)
        self.assertEqual(result,run())
        self.assertEqual(len(calls),2)
        out=summarize(self.root,self.cards,result,{})
        self.assertEqual(out["presented"],10)
        self.assertEqual(out["proposed"],1)
        self.assertIsNone(out["final"])
        self.session.key="mismatch"
        with self.assertRaises(ValueError):
            run()

    def test_split_and_persistent_invalid(self):
        def call(t):
            if t.count("(2024)")>2:
                raise MemoryError()
            return dict(raw="Wrong [P099:S01]",eos=True)
        rows=process(self.session,self.cards,"main",call,snapshot)
        self.assertEqual(sum(len(t["ids"]) for t in rows),10)
        self.assertTrue(all(t["status"]=="invalid" and t["name"].endswith("-1") for t in rows))
        self.assertEqual(rows,process(self.session,self.cards,"main",lambda t:self.fail(),snapshot))
        self.assertEqual(restore(self.root/"batch-main-0.json")["status"],"oom")

    def test_notebook(self):
        nb=read(Path("notebooks/006_task_b_synthesis.ipynb"))
        normalized=[]
        for item in nb["cells"]:
            t="".join(item["source"])
            if item["cell_type"]=="code":
                compile(t,item["id"],"exec")
                self.assertFalse(item["outputs"])
            if item["id"]=="preflight":
                fp=re.search('BOOTSTRAP_FINGERPRINT = "(.*?)"',t)[1]
                t=t.replace(fp,"__BOOTSTRAP_FINGERPRINT__")
            normalized.append(dict(id=item["id"],cell_type=item["cell_type"],
                                   source="" if item["id"]=="settings" else t))
        self.assertEqual(fp,hashlib.sha256(json.dumps(normalized,ensure_ascii=False,sort_keys=True).encode()).hexdigest())
