import unittest
from src.task_b_delivery import LOCAL, SHARE, evidence, rate, units, load


class DeliveryTest(unittest.TestCase):
    def test_format_not_support(self):
        row = next(units(1, {"ids":["P001"], "raw":"[P001:S02]"},
                         "1 C wrong direction", {}))
        self.assertTrue(row["strict"])
        self.assertFalse(row["contributing"])
        self.assertEqual(row["agent"], "Contradicted")

    def test_mapping(self):
        self.assertEqual(list(evidence("1.3.4 172.10")), ["P001:S03","P001:S04","P172:S10"])
        self.assertEqual(rate(0, 0), "N/A")

    def test_missing_citation(self):
        with self.assertRaises(ValueError):
            list(units(1, {"ids":["P001"], "raw":"[P001:S02]"}, "1 F9 wrong link", {}))

    @unittest.skipUnless((LOCAL/SHARE).exists(), "Private B0 archive")
    def test_run(self):
        idx, batches, _, _ = load()
        self.assertEqual((len(idx),len(batches)),(300,37))
        self.assertEqual(batches[18]["ids"], batches[-1]["ids"][::-1])
        self.assertEqual(len({p for b in batches if b["status"]=="review" for p in b["ids"]}),119)
