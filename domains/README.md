# Domain Registration Procedure — QADAPT-1

A domain is a separately named claim and threat-model namespace. Registration is not evidence that claims in that domain are true.

## Procedure

1. Create `domains/<lowercase-hyphenated-name>/facts.json`. Include the QADAPT-1 envelope, the uppercase domain identifier, facts, negations, conflicts, and stripped-parameter fields. Mark non-evidence examples with `"illustrative": true`.
2. Add the uppercase identifier to both fact and negation domain enums in `adapter.schema.json`. Keep the schema version and package version aligned with the documented release policy.
3. Add domain-specific forbidden-claim patterns and mandatory negations to `tools/validate.py` when justified by the domain's scope. Add tests for each new rule.

## Ledger requirements

Each fact carries exactly: `domain`, `subject`, `predicate`, `value`, `source`, and `confidence`. Confidence is `high`, `medium`, or `low`. Every non-SHARED domain represented by facts must have a negation block. SHARED facts require the existing explicit bridge provenance and approved bridge predicates; adding a domain does not relax that policy.

## Illustrative domains

An illustrative domain demonstrates the data model only. It must be marked in its seed, changelog, and package manifest evidence boundary. It must not be used to imply verification of another program. MODEL-QUANTIZATION is illustrative and is not part of the VEILPOOL × QuProtect R3 evidence base.

## Before proposing a domain

- [ ] Define its independent threat model and vocabulary.
- [ ] Identify source material and provenance for each fact.
- [ ] Draft mandatory negations.
- [ ] Add schema enum entries for facts and negations.
- [ ] Add forbidden-claim patterns where appropriate.
- [ ] Add positive and negative regression tests.
- [ ] Update manifest, changelog, and documentation.
- [ ] Run `make all`; report exact output and environment.
