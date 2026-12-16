import unittest
from src.task_b_v6 import inspect_output, queue, messages, fit

JOB = dict(ids=["P001","P002"],refs={"P001:S01":"1","P002:S02":"2"},user="source")
PAR = "Alpha. [P001:S01]\nBeta. [P002:S02]\nBoth studies differ. [P001:S01] [P002:S02]"


class ComparativeTests(unittest.TestCase):
    def check(self, text=PAR, eos=True):
        return inspect_output(dict(raw=text,eos=eos),JOB)

    def test_verbatim(self):
        r = self.check()
        self.assertFalse(r["issue"])
        self.assertEqual(r["sentences"][-1]["pmids"],["1","2"])
        for s in r["sentences"]:
            self.assertEqual(PAR[s["start"]:s["end"]],s["text"])

    def test_opening(self):
        self.assertTrue(self.check(PAR.replace("Alpha","Both studies"))["issue"])
        self.assertTrue(self.check(PAR.replace("Beta","Both studies"))["issue"])

    def test_source(self):
        for v in ["PMID 39111111", "P003:S01","P001:S02","STAT"]:
            self.assertTrue(self.check(PAR.replace("P001:S01",v))["issue"])

    def test_limits(self):
        self.assertTrue(self.check(eos=False)["issue"])
        with self.assertRaises(ValueError):
            fit(10241,32000,dict(input=10240,output=256))
        with self.assertRaises(ValueError):
            fit(10240,10300,dict(input=10240,output=256))

    def test_retry(self):
        seen = []
        def fake(k,j,t,e):
            seen.append((k,t))
            return dict(raw="ABSTAIN" if k=="b" else "Incomplete",eos=True)
        queue(dict(a=JOB,b=JOB),fake)
        self.assertEqual(seen,[("a","first"),("b","first"),("a","retry")])
        self.assertTrue(self.check("ABSTAIN")["abstain"])
        self.assertIn("missing EOS",messages(JOB,"missing EOS")[1]["content"])
