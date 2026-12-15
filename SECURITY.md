# Security Policy

## Scope

This repository contains schemas, evidence ledgers, documentation, and deterministic reporting/validation tools. It does not implement or deploy the VEILPOOL or QuProtect R3 protocols.

In-scope reports include:
- Validator bypasses that allow malformed or prohibited ledger content.
- Schema weaknesses that permit unsupported domain claims.
- Incorrect evidence-boundary or provenance statements.
- Regression tests that do not detect a documented validator failure.
- Rendering defects that alter or omit claim qualifications.

## Reporting

Please use GitHub's private vulnerability reporting / security advisory feature where available. Do not publish a validator-bypass reproduction in a public issue before maintainers have had an opportunity to assess it.

Include the affected rule, a minimal reproduction, expected and actual behavior, and potential downstream impact. Do not include secrets or third-party private data.

## Response targets

The project aims to acknowledge reports within five business days and triage confirmed reports within ten business days. These are targets, not guaranteed service levels.

## Out of scope

Reports about the underlying security of VEILPOOL or QuProtect R3 protocols are not established by this repository's supplied evidence. The package does not provide compliance certification or production deployment.
