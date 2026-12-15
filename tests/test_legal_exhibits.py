"""Regression tests for legal exhibit weighting and evidence boundaries."""
from __future__ import annotations
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import score_exhibit

class LegalExhibitTests(unittest.TestCase):
    def test_weights_sum_to_100_and_are_unique(self):
        weights = score_exhibit.WEIGHTS["factors"]
        self.assertEqual(sum(item["weight"] for item in weights), 100)
        self.assertEqual(len({item["id"] for item in weights}), len(weights))

    def test_full_record_computes_index_and_coverage(self):
        record = {"exhibit_id":"E-001","proposition_id":"P-01",
                  "factor_scores":{key:4 for key in score_exhibit.FACTORS},
                  "legal_gate_status":{"authentication":"requires_counsel_review"}}
        result = score_exhibit.score(record)
        self.assertEqual(result["triage_index"], 100.0)
        self.assertEqual(result["coverage_percent"], 100)
        self.assertIn("not an admissibility probability", result["interpretation"])

    def test_unknown_factors_reduce_coverage_not_score(self):
        record = {"factor_scores":{key:(4 if i < 3 else None)
                  for i,key in enumerate(score_exhibit.FACTORS)}}
        result = score_exhibit.score(record)
        self.assertLess(result["coverage_percent"], 50)
        self.assertIsNone(result["triage_index"])
        self.assertIsNotNone(result["computed_index_below_coverage_threshold"])

    def test_invalid_factor_score_rejected(self):
        record = {"factor_scores":{key:4 for key in score_exhibit.FACTORS}}
        record["factor_scores"]["relevance_to_proposition"] = 5
        with self.assertRaises(ValueError):
            score_exhibit.score(record)

    def test_boolean_is_not_accepted_as_integer_score(self):
        record = {"factor_scores":{key:4 for key in score_exhibit.FACTORS}}
        record["factor_scores"]["relevance_to_proposition"] = True
        with self.assertRaises(ValueError):
            score_exhibit.score(record)

if __name__ == "__main__":
    unittest.main()
