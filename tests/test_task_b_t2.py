import hashlib
import json
import re
import unittest
from pathlib import Path

from src.task_b_t2 import PRIOR, RUN, jobs
from src.task_b_final_review import ROOT, inspect_bundle


class Repair(unittest.TestCase):
    def test_notebook(self):
        nb=json.loads(Path("notebooks/006_task_b_t2.ipynb").read_bytes())
        cells=["".join(c["source"]) for c in nb["cells"]]
        for cell in cells[1:]:
            compile(cell,"t2","exec")
        ns=dict(hashlib=hashlib,re=re,json=json)
        exec(("def template_fingerprint"+cells[2].split("def template_fingerprint")[1]).split("with stage")[0],ns)
        self.assertIn(ns["template_fingerprint"](nb),cells[2])
        self.assertIn(RUN,cells[1])
        self.assertIn("src.task_b_t2",cells[5])
        self.assertIn("plan006-b0-v4-t2-share.zip",cells[6])

    @unittest.skipUnless((ROOT/"plan006-b0-v4-share.zip").exists(),"private run")
    def test_repair(self):
        d,c,st=inspect_bundle(ROOT)
        self.assertTrue(st["used_cu"]<=PRIOR<35)
        work=dict(jobs(d))
        self.assertEqual(len(work),34)
        self.assertEqual(len({t[:4] for j in work.values() for t in j["anchors"]}),44)
        for code,j in work.items():
            msg=j["messages"][-1]["content"]
            self.assertIn(code[:2]+"-T1-"+code[-1],c)
            self.assertNotIn("{A}",msg)
            for tag,span in j["anchors"].items():
                self.assertIn(span,msg)
                self.assertIn(tag[:4],d["sections"][int(code[1])]["slots"][code[-1]]["hints"])
        self.assertEqual(work,dict(jobs(d)))
