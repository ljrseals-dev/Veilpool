# Contributing to QADAPT-1

## Development setup

Python 3.11 or newer is recommended. The core validator and renderer use only the Python standard library.

```sh
git clone https://github.com/ljrseals-dev/Veilpool.git
cd Veilpool
make all
```

## Workflow

1. Branch from the current `main`.
2. Keep MPC-ZKP, PQC, and SHARED claim namespaces distinct.
3. Preserve source attribution and confidence on every fact.
4. Add mandatory negations and regression tests with each domain extension.
5. Run `make all` and include exact results in the pull request.
6. Do not describe tests as passing unless they were run in the proposed commit's environment.

## Evidence and writing conventions

- Never add an unsupported fact or source.
- Medium- and low-confidence facts must be qualified in derivative prose.
- SHARED facts must use the explicit QADAPT-1 bridge and an approved predicate.
- Conflicts must remain visible; do not silently select a preferred claim.
- Illustrative domains must remain explicitly outside the original evidence base.
- Do not claim protocol implementation, deployment, independent security testing, or certification unless separately evidenced.

## Review checklist

- [ ] Schema and validator agree on registered domains.
- [ ] Fact and negation ledgers remain synchronized.
- [ ] SHARED bridge constraints are unchanged.
- [ ] Forbidden-claim and tracking-parameter checks are covered.
- [ ] Tests include valid and invalid cases.
- [ ] Manifest and changelog reflect the actual package state.
