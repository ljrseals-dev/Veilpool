# QADAPT-1 Repository Package — VEILPOOL × QuProtect R3

Version 1.0 · Scope: CROSS-DOMAIN · Specification and research-governance package

## Contents
- adapter.schema.json — JSON Schema contract.
- facts.json — domain-tagged atomic fact ledger and adapter envelope.
- negations.json — mandatory domain-specific negative assertions.
- threat-model.md — separate MPC-ZKP and PQC threat models.
- integration-architecture.md — proposed governance bridge; not an existing integration.
- evidence-manifest.json — source provenance and verification status.
- risk-register.json — derived risks and proposed controls.
- render.py — renders JSON ledgers into Markdown.
- veilpool_qadapt.py — scoped CLI for Markdown, adapter JSON, URL audit, and conflict reporting.
- docs/MASTER-PROMPT.md — reusable constrained-generation prompt.
- tools/validate.py — standard-library validator for structure and QADAPT-1 invariants.
- tests/test_qadapt.py — standard-library regression tests.
- .github/workflows/ci.yml — validation, tests, rendering, and artifact upload.

## Evidence boundary
The supplied source descriptions are the input dataset, not independently verified audit evidence. The September 2026 VEILPOOL findings are attributed to the supplied description of arXiv research; the circuit findings to the supplied description of the 2024 zkSecurity audit. QuProtect R3 capabilities and migration estimates are supplied product claims, not independently demonstrated guarantees.

## Rules
R1 strip specified tracking parameters from ingested URLs; R2 domain-tag every fact; R3 require atomic subject/predicate/value/source/confidence records; R4 permit SHARED facts only when explicitly derived through the bridge and never cross-attribute domain facts; R5 preserve mandatory negations; R6 hedge medium/low-confidence claims in prose; R7 record conflicts rather than silently selecting a side.

The validator checks machine-testable portions of these rules. It cannot prove factual truth, completeness of source ingestion, or semantic hedging in arbitrary prose; human review remains required.

## Commands
```sh
python tools/validate.py
python -m unittest discover -s tests -v
python render.py
python render.py --only facts
python render.py --out docs/generated
python veilpool_qadapt.py --scope CROSS-DOMAIN
python veilpool_qadapt.py --scope PQC --json
python veilpool_qadapt.py --scope MPC-ZKP
python veilpool_qadapt.py --audit --source-url 'https://example.test/?utm_source=demo&id=1'
```

No third-party Python packages are required.

## Status
Specification and deterministic reporting tools only. No protocol implementation, software integration, deployment, independent security testing, certification, or production interoperability is claimed.
