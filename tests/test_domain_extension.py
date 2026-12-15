"""Regression tests for the illustrative domain extension and validator policy."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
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

    def run_mutated_validator(self, mutate_facts=None, mutate_seed=None):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            for name in ("adapter.schema.json", "facts.json", "negations.json",
                         "evidence-manifest.json", "risk-register.json"):
                shutil.copy(ROOT / name, ws / name)
            shutil.copytree(ROOT / "tools", ws / "tools")
            shutil.copytree(ROOT / "domains", ws / "domains")
            facts_path = ws / "facts.json"
            facts = json.loads(facts_path.read_text())
            if mutate_facts:
                mutate_facts(facts)
                facts_path.write_text(json.dumps(facts))
            if mutate_seed:
                seed_path = ws / "domains/model-quantization/facts.json"
                seed = json.loads(seed_path.read_text())
                mutate_seed(seed)
                seed_path.write_text(json.dumps(seed))
            return subprocess.run([sys.executable, str(ws / "tools/validate.py")],
                                  cwd=ws, capture_output=True, text=True, check=False)

    def test_unknown_domain_is_rejected(self):
        result = self.run_mutated_validator(
            lambda doc: doc["facts"][0].update(domain="UNKNOWN"))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invalid domain", result.stderr)

    def test_tracking_parameter_is_rejected(self):
        result = self.run_mutated_validator(
            lambda doc: doc["facts"][0].update(source="https://example.test/?utm_source=demo"))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("tracking parameters", result.stderr)

    def test_shared_fact_without_bridge_is_rejected(self):
        def mutate(doc):
            next(f for f in doc["facts"] if f["domain"] == "SHARED")["source"] = "Source A"
        result = self.run_mutated_validator(mutate)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("SHARED fact lacks explicit bridge", result.stderr)

    def test_forbidden_quantization_claim_is_rejected(self):
        def mutate(doc):
            next(f for f in doc["facts"] if f["domain"] == "PQC")["value"] = "Uses QKD and quantum hardware"
        result = self.run_mutated_validator(mutate)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("prohibited claim", result.stderr)

    def test_conflicting_values_must_be_emitted(self):
        def mutate(doc):
            original = next(f for f in doc["facts"] if f["domain"] == "PQC")
            duplicate = dict(original)
            duplicate["value"] = "conflicting value"
            doc["facts"].append(duplicate)
        result = self.run_mutated_validator(mutate)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("R7 conflicts", result.stderr)

    def test_domain_seed_requires_negations(self):
        result = self.run_mutated_validator(
            mutate_seed=lambda seed: seed.update(negations=[]))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no negations for domain", result.stderr)

    def test_model_quantization_seed_must_be_marked_illustrative(self):
        def remove_marker(seed):
            seed.pop("illustrative", None)
        result = self.run_mutated_validator(mutate_seed=remove_marker)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("must declare illustrative: true", result.stderr)

    def test_negation_subject_must_be_non_empty(self):
        def empty_subject(seed):
            seed["negations"][0]["subject"] = "  "
        result = self.run_mutated_validator(mutate_seed=empty_subject)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invalid domain/subject", result.stderr)


if __name__ == "__main__":
    unittest.main()
