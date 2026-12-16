import unittest
from src.task_b_assemble import AUDIT, ROOT, build, inspect_bundle, metrics, render, sha
from src.task_b_t2 import TARGETS


class AssemblyTests(unittest.TestCase):
    def test_order(self):
        self.assertEqual([x.split("|")[0] for x in AUDIT.splitlines()],
                         [f"s{i}-{k}" for i,keys in enumerate(TARGETS) for k in keys])

    @unittest.skipUnless((ROOT/"plan006-b0-v4-t2-share.zip").exists(),"private T2")
    def test_whole_sentences(self):
        rows=build()
        d,_,_=inspect_bundle(ROOT)
        kept=[r for r in rows if r["inclusion"]=="keep"]
        self.assertEqual(len(rows),34)
        self.assertEqual(metrics(rows)["words"],832)
        self.assertEqual(metrics(kept)["words"],258)
        first,second=render(d,rows),render(d,kept)
        for r in rows:
            self.assertEqual(sha(r["text"].encode()),r["raw_sha"])
            self.assertEqual((r["start"],r["end"]),(0,len(r["text"])))
            self.assertTrue(r["agent"])
            self.assertFalse(r["researcher"])
            line=r["text"]+" "+r["citation"]
            self.assertIn(line,first)
            self.assertEqual(line in second,r in kept)
        self.assertIn("peaking",first)
        self.assertNotIn("peaking",second)
        for group in (rows,kept):
            m=metrics(group)
            self.assertEqual(sum(m[x] for x in "SPUC"),m["scientific_atoms"])
