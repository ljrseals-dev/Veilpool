# QADAPT-1 Repository Package — VEILPOOL × QuProtect R3

Package version 1.1.0 · Adapter/schema compatibility 1.1 · Scope: CROSS-DOMAIN.

## Contents

- adapter.schema.json — JSON Schema 2020-12 output contract.
- facts.json and negations.json — supplied-source fact ledger and mandatory negative assertions.
- domains/model-quantization/facts.json — illustrative extension seed, outside the original evidence base.
- domains/legal-exhibits/ — illustrative legal exhibit taxonomy, factor weights, assessment schema, and triage scorer; no case evidence or legal validation is included.
- threat-model.md and integration-architecture.md — separate domain models and proposed governance bridge.
- evidence-manifest.json and risk-register.json — provenance, verification status, derived risks, and assurance matrix.
- tools/validate.py — structural and policy validation.
- render.py and veilpool_qadapt.py — deterministic rendering and scoped reporting CLI.
- docs/ — adapter specification and documentation index.
- tests/ — standard-library regression tests.
- Makefile, CONTRIBUTING.md, and SECURITY.md — developer and governance workflow.

## Evidence boundary

The supplied source descriptions are the input dataset, not independently verified audit evidence. The VEILPOOL findings and QuProtect R3 capabilities remain attributed to supplied material. MODEL-QUANTIZATION and LEGAL-EXHIBITS are illustrative only. The legal-exhibit weights are uncalibrated review-prioritization defaults, not admissibility or truth probabilities. No case evidence, legal validation, or empirical calibration is included.

## Commands

    make all
    python tools/validate.py
    python -m unittest discover -s tests -v
    python render.py --out build
    python render.py --domain MODEL-QUANTIZATION
    python render.py --domain LEGAL-EXHIBITS
    python tools/score_exhibit.py path/to/exhibit-assessment.json
    python veilpool_qadapt.py --scope CROSS-DOMAIN

The runtime and regression tests use the Python standard library. No third-party runtime dependencies are required.

## Status

Specification and deterministic reporting tools only. No protocol implementation, software integration, deployment, independent security testing, certification, or production interoperability is claimed.
