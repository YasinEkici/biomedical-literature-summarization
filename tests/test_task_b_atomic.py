import unittest
from pathlib import Path
from unittest.mock import patch

from src import task_b_atomic as a
from src.task_b_atomic_review import verify, record


class Atomic(unittest.TestCase):
    def test_queue(self):
        jobs={"x":{}, "y":{}}
        seen=[]
        def invoke(code,*args):
            seen.append(code)
            return dict(eos=True,raw="ABSTAIN" if code.startswith("x") else "Two. Sentences.")
        with patch.object(a,"plan",return_value=jobs):
            a.queue({},invoke)
        self.assertEqual(seen,["x-first","y-first","y-retry"])

    def test_whole(self):
        b=dict(raw=" One complete sentence. ",eos=True,call="test",tier="first",chat_sha="test")
        r=record(b,dict(group="1A",kind="RELATION",reserve=False,ids=["p","q"],anchors=[]),
                 a.read(a.CONFIG),"test")
        self.assertEqual(b["raw"][r["start"]:r["end"]],r["text"])
        d=dict(cards={k:dict(sentences=[dict(sid="S01")],pmid=k) for k in r["ids"]})
        dec=dict(support="full",correct=True,complete=True,independent=True,note="test",
                 refs=["p:S01"],genuine=True)
        with self.assertRaises(ValueError):
            verify(r,dec,d)
        dec["refs"].append("q:S01")
        self.assertEqual(verify(r,dec,d)["text"],r["text"])
        self.assertTrue(a.problems(dict(b,eos=False)))

    @unittest.skipUnless((Path("runs/plan006/atomic")/a.BUNDLE).exists(),"private input")
    def test_real_queue(self):
        cfg=a.read(a.CONFIG)
        d=a.inputs(Path("runs/plan006/atomic")/a.BUNDLE,cfg)
        jobs=a.plan(d)
        self.assertEqual(len(jobs),54)
        self.assertEqual(sum(j["reserve"] for j in jobs.values()),8)
        self.assertEqual(sum(j["kind"]=="RELATION" for j in jobs.values()),8)
        self.assertEqual(sum(j["kind"]=="NULL" for j in jobs.values()),5)
        for j in jobs.values():
            for p in j["ids"]:
                self.assertTrue(all(s["text"] in j["user"] for s in d["cards"][p]["sentences"]))
        self.assertIn("2025, 7, 75, 9.33",a.statistics(d))
        self.assertEqual(cfg["output"],128)

    def test_notebook(self):
        import hashlib, json, re
        doc=a.read(Path("notebooks/006_task_b_atomic.ipynb"))
        ns=dict(hashlib=hashlib,json=json,re=re)
        for cell in doc["cells"][1:]:
            source="".join(cell["source"])
            compile(source,"notebook","exec")
            if cell["id"]=="preflight":
                exec(source[source.index("def template_fingerprint"):source.index('with stage("preflight")')],ns)
                self.assertIn(ns["template_fingerprint"](doc),source)

    @unittest.skipUnless((Path("runs/plan006/atomic")/a.BUNDLE).exists(),"private input")
    def test_private_roundtrip(self):
        import tempfile, zipfile
        from src import task_b_atomic_review as review
        from src.task_b_inference import snapshot
        from shutil import copyfile
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for f in (a.BUNDLE,"v4_hashes.json"):
                copyfile(review.DIR/f,root/f)
            cfg=a.read(a.CONFIG)
            d=a.inputs(root/a.BUNDLE,cfg)
            cfg["assets_hash"]=a.sha(a.encode({}))
            identity=a.sha(a.encode(["mock",cfg,a.RULE,a.plan(d)]))
            completed=[]
            def mock(code,j,tier,error):
                chat="".join("<|im_start|>"+m["role"]+"\n"+m["content"]+"<|im_end|>\n"
                             for m in a.messages(j,error))+"<|im_start|>assistant\n"
                meta=dict(call=code,identity=identity,chat=chat,chat_sha=a.sha(chat.encode()),tier=tier)
                p=root/("batch-"+code+".json")
                out=a.attempt(p,meta,lambda:dict(raw="ABSTAIN",eos=True))
                self.assertEqual(a.attempt(p,meta,lambda:self.fail()),out)
                completed.append(code)
                return out
            a.queue(d,mock)
            snapshot(root/"state.json",dict(completed=completed,identity=identity,config=cfg,
                     run=a.RUN,commit="mock",assets={}))
            path=root/"mock.zip"
            with zipfile.ZipFile(path,"w") as z:
                payload={f.name:f.read_bytes() for f in root.glob("*.json") if f.name!="v4_hashes.json"}
                for k,v in payload.items():
                    z.writestr(k,v)
                z.writestr("checksums.json",a.encode({k:a.sha(v) for k,v in payload.items()}))
            with patch.object(review,"DIR",root),patch.object(review,"read",side_effect=lambda p:cfg if p==a.CONFIG else a.read(p)):
                folder=review.export(path)
                self.assertEqual(len(a.read(folder/"A_raw.json")),54)
                import csv
                with (review.OLD/"sentence_audit.csv").open(encoding="utf-8-sig") as f:
                    names=completed+[r["id"] for r in csv.DictReader(f)]
                (folder/"decisions.json").write_bytes(a.encode({k:dict(note="test",include=False) for k in names}))
                review.export(path)
                self.assertEqual((folder/"D_integrated.md").read_text().strip(),"")
