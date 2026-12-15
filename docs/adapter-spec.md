# QADAPT-1 Adapter Specification

**Adapter:** QADAPT-1  
**Schema compatibility version:** 1.1  
**Status:** Normative for this repository package  
**Scope:** Provenance-preserving normalization of technical claims across separate domains

## 1. Purpose and evidence boundary

QADAPT-1 represents source material as atomic, domain-tagged facts and mandatory negative assertions. Its purpose is to reduce attribution drift and prevent downstream prose from making claims beyond the supplied evidence.

The source dataset is not independent audit evidence. A reported finding is not automatically a reproduced vulnerability; a vendor capability is not an independently demonstrated guarantee. The MODEL-QUANTIZATION domain is illustrative only and is not part of the VEILPOOL × QuProtect R3 evidence base.

## 2. Data model

A fact is the tuple (domain, subject, predicate, value, source, confidence). The schema requires all six fields. Confidence is one of high, medium, or low.

A negation block is (domain, subject, not[]). It lists statements that derivative material must not assert or imply.

A conflict is a set of competing values for the same domain, subject, and predicate. Cross-domain facts are not conflicts merely because their subjects or predicates resemble one another.

## 3. Normative rules

### R1 — Tracking-parameter hygiene

URLs in ingested fact content must not retain the configured tracking parameters: prefixes utm_, hsa_, and gad_; exact names gclid, gbraid, matchtype, gad_source, and gad_campaignid. The validator scans strings contained in facts and ledger metadata.

### R2 — Registered domain tagging

Every fact and negation must use a domain registered in both schema enums. Unknown domains fail validation. Domain seeds must declare their domain and contain facts belonging only to that domain.

### R3 — Atomic fact completeness

Each fact must contain exactly domain, subject, predicate, value, source, and confidence. Subject, predicate, and source must be non-empty strings.

### R4 — Domain separation and SHARED bridge

MPC-ZKP and PQC claims remain in their own namespaces. SHARED facts require source text beginning with derived: explicit QADAPT-1 bridge and a predicate in the validator's approved bridge allowlist. A non-SHARED fact may not claim bridge attribution. Adding a domain does not relax these constraints.

### R5 — Mandatory negations

The facts and negations files must carry identical negation arrays. Required core-domain negations are checked verbatim. Every non-SHARED domain present in a ledger must have at least one negation block. Extension-domain seeds are checked independently.

### R6 — Confidence qualification

The validator reports the number of medium- and low-confidence facts. Derivative prose must qualify those claims (for example, “reported” or “according to the supplied source”). The validator does not prove that arbitrary prose is properly hedged; human review is required.

### R7 — Conflict preservation

Conflicting values for the same domain, subject, and predicate must be represented in the conflict ledger. The validator compares the declared conflict ledger with conflicts derived from the facts and rejects silent omission or alteration. Similar claims in different domains are not merged.

### R8 — Forbidden-claim scanning

Domain-specific prohibited-claim patterns are checked against fact content. The current policy includes PQC, MPC-ZKP, and MODEL-QUANTIZATION restrictions. These patterns are guardrails, not a complete semantic proof; human review remains necessary.

## 4. Schema and domain seeds

adapter.schema.json defines the normalized adapter output envelope and registered domain enums. Files under domains/*/facts.json are domain seed ledgers and may carry seed metadata such as domain and illustrative; they are validated by the repository validator rather than being treated as complete adapter-output documents.

## 5. Illustrative domain policy

An illustrative domain demonstrates the format without adding claims to the original evidence base. It must be identified in its seed, changelog, and package manifest evidence boundary. MODEL-QUANTIZATION is the reference illustrative domain. Its example facts describe proposed validation evidence fields, not results of an actual model test.

## 6. Conformance

- Structural: schema and repository validator accept the ledgers.
- Policy: R1–R5, R7, and R8 pass automated checks; R6 counts are reported.
- Evidence-reviewed: provenance, confidence wording, illustrative-domain boundaries, and source completeness have received human review.

A passing automated validator does not itself establish factual truth, security assurance, or certification.

## 7. Versioning

The schema compatibility version (currently 1.1) is distinct from the package semantic version (currently 1.1.0). A schema/domain compatibility change updates the schema version and ledger compatibility fields. A package-only release updates PACKAGE-MANIFEST.json and CHANGELOG.md. Breaking schema or rule changes require an explicit compatibility decision.
