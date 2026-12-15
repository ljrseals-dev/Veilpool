# QADAPT-1 Repository Package — VEILPOOL × QuProtect R3

Version 1.0 · Scope: CROSS-DOMAIN · Specification package

## Contents

- `adapter.schema.json` — JSON Schema contract.
- `facts.json` — domain-tagged atomic fact ledger and adapter envelope.
- `negations.json` — mandatory domain-specific negative assertions.
- `threat-model.md` — separate MPC-ZKP and PQC threat models.
- `integration-architecture.md` — proposed governance bridge; not an existing integration.
- `evidence-manifest.json` — source provenance and verification status.
- `risk-register.json` — derived risks and proposed controls.
- `render.py` — renders JSON ledgers into Markdown.
- `tools/validate.py` — standard-library validator for structure and QADAPT-1 invariants.
- `.github/workflows/ci.yml` — validates and renders on pushes and pull requests to `main`.

## Evidence boundary

The supplied source descriptions are the input dataset, not independently verified audit evidence. The September 2026 VEILPOOL findings are attributed to the supplied description of arXiv research; the circuit findings to the supplied description of the 2024 zkSecurity audit. QuProtect R3 capabilities and migration estimates are supplied product claims, not independently demonstrated guarantees.

## Rules

R1 strip specified tracking parameters from ingested URLs; R2 domain-tag every fact; R3 require atomic subject/predicate/value/source/confidence records; R4 permit SHARED facts only when explicitly derived through the bridge and never cross-attribute domain facts; R5 preserve mandatory negations; R6 hedge medium/low-confidence claims in prose; R7 record conflicts rather than silently selecting a side.

The validator checks machine-testable portions of these rules. It cannot prove that arbitrary prose is hedged correctly or that source claims are true; human review remains required.

## Commands

```sh
python tools/validate.py
python render.py
python render.py --only facts
python render.py --out docs/generated
```

No third-party Python packages are required. The JSON Schema is supplied as a formal contract; the validator independently checks its required structural invariants using the Python standard library.

## Status

Specification only. No software integration, deployment, independent security testing, certification, or production interoperability is claimed.
