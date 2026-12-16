import contextlib
import io
import json
import shutil
import tempfile
import unittest
import zipfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from src import task_b_final as f, task_b_final_review as review
from src.task_b_inference import snapshot


class Final(unittest.TestCase):
    def test_limits(self):
        cfg=f.read(f.CONFIG)
        self.assertEqual(cfg["budget_cu"],35)
        self.assertGreaterEqual(cfg["prior"],5.29848879)
        f.fit(10240,10752,cfg)
        for size,cap in [(10241,30000),(10240,10751)]:
            with self.assertRaises(ValueError):
                f.fit(size,cap,cfg)

    def test_notebook(self):
        nb=json.loads(Path("notebooks/006_task_b_final.ipynb").read_bytes())
        for c in nb["cells"][1:]:
            compile("".join(c["source"]),"nb","exec")
        code="".join(nb["cells"][2]["source"])
        ns={}
        import hashlib, re
        ns.update(hashlib=hashlib,re=re,json=json)
        exec(("def template_fingerprint"+code.split("def template_fingerprint")[1]).split("with stage(")[0],ns)
        self.assertIn(ns["template_fingerprint"](nb),code)

    def test_corpus_tags(self):
        s=dict(key="s5")
        slot=dict(kind="STAT",hints={})
        d=dict(stats={"2023-epidemiology":dict(value="1/75 (1.33%)"),
                      "2024-epidemiology":dict(value="2/71 (2.82%)")})
        ok="In 2023 and 2024 the shares were 1.33% and 2.82% [STAT]."
        self.assertFalse(f.validate(ok,slot,d,s)[0])
        self.assertTrue(f.validate(ok.replace("STAT","LIMIT"),slot,d,s)[0])
        self.assertTrue(f.validate(ok.replace("1.33","9.33"),slot,d,s)[0])


@unittest.skipUnless((review.ROOT/f.BUNDLE).exists(),"Private Task B package")
class Package(unittest.TestCase):
    def setUp(self):
        self.cfg=f.read(f.CONFIG)
        self.d=f.inputs(review.ROOT/f.BUNDLE,self.cfg)

    def test_partition(self):
        from src.task_b_final_lock import load, upstream
        idx=load()[0]
        self.assertEqual(self.d["cards"],idx)
        self.assertEqual(upstream(idx)["ledger"],self.d["compare"]["ledger"])
        self.assertCountEqual([p for g in self.d["assessment"] for p in g["ids"]],idx.keys())
        self.assertEqual(len({c["pmid"] for c in idx.values()}),300)
        self.assertEqual(len({idx[p]["family_id"] for p,c in self.d["coverage"].items() if c["planned"]}),45)
        for s in self.d["sections"]:
            msg=f.messages(self.d,s)[1]["content"]
            for slot in s["slots"].values():
                for p,hints in slot["hints"].items():
                    self.assertIn(f.render(idx[p]),msg)
                    for sid in hints:
                        self.assertIn(p+":"+sid,f.sources(self.d,slot))

    def test_slot(self):
        s=self.d["sections"][1]
        self.assertTrue(f.validate("Example [P011:S05].",s["slots"]["A"],self.d,s)[0])
        self.assertTrue(f.validate("Example [P136:S04].",s["slots"]["E"],self.d,s)[0])
        for t in ["[P136:S99]","[P136:S04][P136:S04]",""]:
            self.assertFalse(f.assess(t,self.d,["P136"])["P136"]["sid"])
        self.assertTrue(f.validate("Further study [P254:S99].",
            self.d["sections"][2]["slots"]["F"],self.d,s)[0])

    def test_private_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            root=Path(tmp)
            shutil.copy(review.ROOT/f.BUNDLE,root)
            tok=SimpleNamespace(apply_chat_template=lambda m,**kw:"".join(
                "<|im_start|>"+x["role"]+"\n"+x["content"]+"<|im_end|>\n" for x in m)+"<|im_start|>assistant\n",
                                encode=lambda text,**kw:[1])
            model=SimpleNamespace(config=SimpleNamespace(max_position_embeddings=12000))
            session=Mock(key="id",state=dict(completed=[],config=self.cfg,assets={},identity="id",
                                            used_cu=6,commit="mock"))
            def fake(model,tok,text,cap):
                raw=" ".join("["+p+":S02]" for p in f.re.findall(r"(?m)^(P\d{3}) \(",text))
                if f.RULES in text:
                    raw="{A} Example [P011:S05] [P295:S04]."
                return dict(raw=raw,eos=True,seconds=1,generated_tokens=1,input_tokens=1,allocated=1,reserved=1)
            def run(feedback):
                d=f.inputs(root/f.BUNDLE,self.cfg)
                f.queue(d,self.cfg,root,session,tok,model,feedback)
            with patch.object(f,"generate",side_effect=fake) as gen:
                run({})
                n=gen.call_count
                self.assertGreater(n,27)
                run({})
                self.assertEqual(n,gen.call_count)
                run({"s1-A":["direction"]})
                self.assertEqual(gen.call_count,n+1)
                with self.assertRaises(ValueError):
                    run({"s1-A":["rewritten sentence"]})
            snapshot(root/"state.json",session.state)
            with zipfile.ZipFile(root/"plan006-b0-v4-share.zip","w") as z:
                checks={}
                for path in root.glob("*.json"):
                    checks[path.name]=f.sha(path.read_bytes())
                    z.write(path,path.name)
                z.writestr("checksums.json",json.dumps(checks))
            with patch.object(review,"sha",side_effect=lambda b:self.cfg["assets_hash"] if b==b"{}" else f.sha(b)):
                d,calls,state=review.inspect_bundle(root)
                review.export(root)
            rec,_,issues=review.assembly(d,calls)
            self.assertTrue(issues)
            self.assertEqual(next(r for r in rec if r["tier"]=="T2")["pmids"]["P011:S05"],"36752535")
            calls["s1-T0"]["raw"]+="!"
            with self.assertRaises(ValueError):
                review.assembly(d,calls)
