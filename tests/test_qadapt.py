"""Unit tests for the QADAPT-1 runner; standard library only."""
import importlib.util
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "veilpool_qadapt.py"
spec = importlib.util.spec_from_file_location("veilpool_qadapt", MODULE_PATH)
qadapt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qadapt)

class QadaptTests(unittest.TestCase):
    def test_strip_tracking_preserves_other_query_parameters(self):
        clean, removed = qadapt.strip_tracking("https://example.test/p?a=1&utm_source=x&gclid=z&b=two")
        self.assertEqual(clean, "https://example.test/p?a=1&b=two")
        self.assertEqual(removed, ["gclid", "utm_source"])

    def test_scope_filters_domains(self):
        doc = qadapt.build("PQC")
        self.assertTrue(doc["facts"])
        self.assertEqual({f["domain"] for f in doc["facts"]}, {"PQC"})
        self.assertEqual({n["domain"] for n in doc["negations"]}, {"PQC"})

    def test_cross_scope_keeps_all_domains_separate(self):
        doc = qadapt.build("CROSS-DOMAIN")
        self.assertEqual({f["domain"] for f in doc["facts"]}, {"PQC", "MPC-ZKP", "SHARED"})
        self.assertEqual(doc["conflicts"], [])

    def test_conflicts_do_not_merge_domains(self):
        records = [
            {"domain":"PQC","subject":"same","predicate":"p","value":1,"source":"A","confidence":"high"},
            {"domain":"MPC-ZKP","subject":"same","predicate":"p","value":2,"source":"B","confidence":"high"},
        ]
        self.assertEqual(qadapt.conflicts_for(records), [])

    def test_conflicts_preserve_competing_values_within_domain(self):
        records = [
            {"domain":"PQC","subject":"same","predicate":"p","value":1,"source":"A","confidence":"high"},
            {"domain":"PQC","subject":"same","predicate":"p","value":2,"source":"B","confidence":"low"},
        ]
        result = qadapt.conflicts_for(records)
        self.assertEqual(len(result), 1)
        self.assertEqual(len(result[0]["claims"]), 2)

if __name__ == "__main__":
    unittest.main()
