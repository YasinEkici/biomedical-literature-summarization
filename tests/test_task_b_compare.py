import json
import random
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from src import task_b_compare as m
from src import task_b_compare_review as review
from src.task_b_lock import ROOT
from src.task_b_delivery import load
from src.task_b_inference import Session


class ComparisonTests(unittest.TestCase):
    def test_review(self):
        c=dict(local="P001",sentences=[dict(sid="X:S01",text="a")])
        self.assertTrue(review.analyse("ABSTAIN",[c])["abstain"])
        row=review.analyse("(P001:S01) [P002:S01]",[c])
        self.assertEqual((row["syntax_loss"],row["sources"],len(row["invalid"])),(1,0,1))
        self.assertEqual(len(review.sentences("A [P001:S01] vs B [P002:S01]. C. [P003:S01] D.")),3)
        sample=review.human_sample([dict(id=str(i),agent="Contradicted") for i in range(24)])
        self.assertEqual(len(sample),24)

    def test_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"b.json"
            for field in ("prompt_hash","config_hash","ids"):
                path=p.with_name(field)
                m.attempt(path,{field:"a"},lambda:dict(raw="ok"))
                self.assertEqual(m.attempt(path,{field:"a"},self.fail)["raw"],"ok")
                with self.assertRaises(ValueError):
                    m.attempt(path,{field:"b"},self.fail)

    def test_budget(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                Session(Path(tmp),dict(budget_cu=35),"key",2.73,34.99,m.time.time(),lambda:None)

    def test_notebook(self):
        nb=json.loads(Path("notebooks/006_task_b_compare.ipynb").read_bytes())
        for i,c in enumerate(nb["cells"][1:]):
            compile("".join(c["source"]),str(i),"exec")


@unittest.skipUnless((ROOT/m.BUNDLE).exists(),"private comparison bundle")
class PrivateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg=m.read(m.CONFIG)
        with zipfile.ZipFile(ROOT/m.BUNDLE) as archive:
            cls.data=json.loads(archive.read("input.json"))
        cls.idx,cls.old,cls.st,_=load()

    def test_order(self):
        self.assertEqual(m.sha((ROOT/m.BUNDLE).read_bytes()),self.cfg["bundle_sha256"])
        packets=list(m.packets(self.data,"v2"))
        self.assertEqual([p+"-0" for p,g in packets],
            [k for k in self.st["completed"] if k.startswith("main") and k.endswith("-0")])
        self.assertEqual(len({c["pmid"] for p,g in packets for c in g}),300)
        for p,g in packets:
            b=next(b for b in self.old if b["name"]==p+"-0")
            self.assertEqual(b["ids"],[c["local"] for c in g])
            self.assertEqual(m.prompt(g,True).split(m.RETRY)[1],"\n\n"+m.sources(g)+"\n\nReturn only cited English prose.")
        self.assertEqual(m.sha((ROOT.parent/"b0-delivery/b0_synthesis_verified_draft.md").read_bytes()),
            "397e7b8af702b66e8e54f996e61bed2361761870bf4efaf4b709bde2bfa6591a")

    def test_controls(self):
        groups=dict(m.packets(self.data,"v3"))
        self.assertEqual(len(groups),32)
        self.assertEqual(len({c["family_id"] for g in groups.values() for c in g}),64)
        for key,g in groups.items():
            self.assertEqual(len(g),2)
            other=groups["R"+key[1:]]
            self.assertEqual(len({(x["study_system"],x["primary_theme"]) for x in g+other}),1)
            msg=m.messages(self.cfg,g)
            self.assertNotIn("comparability",str(msg))
            self.assertEqual(msg[-1]["content"].split("\n\n",1)[1],m.sources(g)+"\n\nReturn only cited English prose.")
        self.assertEqual(self.data["sample"],sorted(random.Random(6006).sample(
            sorted(x["key"] for x in self.data["v2"]),10)))

    def test_queue(self):
        data=dict(self.data,v3=self.data["v3"][:1])
        tok=SimpleNamespace(apply_chat_template=lambda *a,**kw:"chat",encode=lambda *a,**kw:[1]*19)
        self.assertFalse(any(r["fits"] for r in m.preflight(tok,self.cfg,data,"v3",530).values()))
        sizes=m.preflight(tok,self.cfg,data,"v3",531)
        sess=SimpleNamespace(check=lambda:None)
        with tempfile.TemporaryDirectory() as tmp, patch.dict(sys.modules,{"torch":SimpleNamespace()}):
            with patch.object(m,"generate",side_effect=[dict(raw=s,eos=True,input_tokens=19,seconds=1)
                    for s in ("missing","ABSTAIN")]) as gen:
                for _ in range(2):
                    m.queue(Path(tmp),sess,self.cfg,data,"v3",None,tok,sizes,{})
                self.assertEqual(gen.call_count,2)
                self.assertEqual(len(list(Path(tmp).glob("batch-*.json"))),2)

    def test_export(self):
        from src.task_b_inference import snapshot
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            for name in (m.BUNDLE,"shared.csv"):
                shutil.copyfile(ROOT/name,folder/name)
            payload={}
            def add(name,row):
                payload[name]=m.encode(dict(data=row,sha256=m.sha(m.encode(row))))
            add("state.json",dict(identity="test",config=self.cfg,assets=self.st["assets"]))
            for arm in ("v2","v3"):
                k,g=next(m.packets(self.data,arm))
                key=k+"-0"
                run=self.cfg["runs"][arm]
                add(run+"/batch-"+key+".json",dict(identity="test",run_id=run,ids=[c["local"] for c in g],
                    manifest_hash=self.cfg["manifests"][arm],raw="Example ["+g[0]["local"]+":S01].",
                    status="review",seconds=1,generated_tokens=6,errors=[]))
            with zipfile.ZipFile(folder/"plan006-compare-share.zip","w") as z:
                for k,v in payload.items():
                    z.writestr(k,v)
                z.writestr("checksums.json",m.encode({k:m.sha(v) for k,v in payload.items()}))
            with patch.object(review,"ROOT",folder),patch("src.task_b_lock.ROOT",folder):
                review.export()
            html=(folder/"compare_review.html").read_text(encoding="utf8")
            self.assertNotIn("main00",html)
            self.assertNotIn("v3-comparable",html)
            self.assertIn("Example",html)
            self.assertTrue((folder/"b0v3_shared_pairs.csv").exists())
