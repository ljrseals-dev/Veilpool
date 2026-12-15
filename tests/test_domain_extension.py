"""Regression tests for the illustrative domain extension; standard library only."""
from __future__ import annotations
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class DomainExtensionTests(unittest.TestCase):
    def test_seed_is_explicitly_illustrative(self):
        seed = json.loads((ROOT / "domains/model-quantization/facts.json").read_text())
        self.assertIs(seed["illustrative"], True)
        self.assertEqual(seed["domain"], "MODEL-QUANTIZATION")
        self.assertEqual(len(seed["facts"]), 10)
        self.assertTrue(seed["negations"][0]["not"])

    def test_schema_registers_domain_in_both_places(self):
        schema = json.loads((ROOT / "adapter.schema.json").read_text())
        fact_domains = schema["$defs"]["fact"]["properties"]["domain"]["enum"]
        neg_domains = schema["$defs"]["negation"]["properties"]["domain"]["enum"]
        self.assertIn("MODEL-QUANTIZATION", fact_domains)
        self.assertEqual(fact_domains, neg_domains)

    def test_validator_accepts_core_and_domain_seed(self):
        result = subprocess.run([sys.executable, str(ROOT / "tools/validate.py")],
                                cwd=ROOT, capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("domain seed domains/model-quantization/facts.json", result.stdout)
        self.assertIn("PASS:", result.stdout)

    def test_renderer_emits_domain_outputs(self):
        result = subprocess.run([sys.executable, str(ROOT / "render.py"),
                                 "--out", "build-test"],
                                cwd=ROOT, capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((ROOT / "build-test/domain-model-quantization-facts.md").is_file())
        self.assertTrue((ROOT / "build-test/domain-model-quantization-negations.md").is_file())


if __name__ == "__main__":
    unittest.main()
