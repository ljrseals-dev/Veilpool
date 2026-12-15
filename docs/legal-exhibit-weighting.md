# Legal Exhibit Weighting Domain — VEILPOOL

Status: **illustrative research specification, uncalibrated, not legal advice**.

## Purpose

This domain adds a provenance-first exhibit assessment layer for an attorney-supervised language model. It organizes the record, makes the basis for an analyst's assessment inspectable, and helps prioritize human review. It does not decide admissibility, truth, credibility, liability, damages, or case outcome.

The repository currently contains no client matter, actual exhibit corpus, jurisdiction-specific legal opinions, or empirically validated labels. The weights below are transparent design defaults only.

## What “exhaustive” means here

The package enumerates common exhibit classes (documents, business/public records, communications, digital files/logs, audio/video, photographs, physical items, testimony, expert material, demonstratives); eleven evidence-quality dimensions; separate legal-foundation gates that are not numerically scored; provenance, preservation, source citation, contrary evidence, uncertainty, and reviewer metadata; and explicit prohibited inferences and required limitations.

It does **not** enumerate every possible combination of legal rules and evidence facts. That space is jurisdiction-, court-, case-, and procedural-posture-dependent and must be resolved by counsel against current authority.

## Weight table

Weights sum to 100. Scores are 0–4; `null` means unknown/not assessed and is never silently converted to zero.

| Factor | Weight |
|---|---:|
| Relevance to identified proposition | 15 |
| Authenticity support | 14 |
| Provenance and custody history | 12 |
| Integrity and technical preservation | 10 |
| Completeness and surrounding context | 8 |
| Temporal specificity | 8 |
| Directness of support | 8 |
| Independent corroboration | 10 |
| Source reliability basis | 7 |
| Reproducibility and reviewability | 4 |
| Contrary evidence and alternative explanations accounted for | 4 |
| **Total** | **100** |

Each factor has a definition and anchor descriptions in `domains/legal-exhibits/weights.json`. The anchors describe the quality of the documented basis, not the ultimate truth of the proposition.

## Index calculation

For observed factors only:

`index = 100 × Σ(weightᵢ × scoreᵢ / 4) / Σ(observed weightᵢ)`

`coverage = 100 × Σ(observed weightᵢ) / 100`

The index is not displayed as decision-grade when coverage is below 50%. Missing factors remain unknown; no imputation is performed. The score output includes coverage, observed/missing factors, rubric version, and factor-level contributions.

## Non-scored legal gates

Authentication, hearsay, original/duplicate rules, chain of custody, relevance, unfair prejudice/confusion, privilege/work product, expert foundation, privacy/sealing, disclosure/preservation, and jurisdiction-specific rules are tracked separately. These are not reducible to generic weights. The applicable law and facts must be identified by counsel for the specific jurisdiction and procedural posture.

A `foundation_documented` gate status means only that a reviewer recorded supporting material; it is not a judicial ruling or guarantee of admission.

## Required evidence record

Use `domains/legal-exhibits/exhibit.schema.json`. Every assessment identifies exhibit and proposition IDs; jurisdiction and procedural posture; a stable reference to the original exhibit; source hash where appropriate; provenance and transformations; factor-level scores or explicit unknowns; attorney-entered legal gate status; reviewer identity, timestamp, notes reference, and rubric version; and contrary-material references.

Never train the model on an exhibit summary in place of the source exhibit. Preserve originals and distinguish quoted source text, extracted text, analyst inference, and advocacy.

## Model-training contract

Training examples should teach the model to retrieve and quote the exact exhibit passage with a stable citation; connect it only to a clearly stated proposition; distinguish direct evidence from inference and argument; surface provenance gaps, contradictions, missing context, and alternative explanations; state which legal gate is unresolved and why; and abstain when the source, jurisdiction, rule, or record is missing.

Do not use this rubric's index as a ground-truth label for admissibility, credibility, truth, or case merit. Do not synthesize exhibits, invent citations, or treat repeated derivative copies as independent corroboration. Keep privileged, confidential, sealed, and personal information out of training corpora unless the matter owner and counsel authorize a lawful, controlled use.

## Limits and release gate

Before production use, counsel must select jurisdiction(s), approve the gate taxonomy and rubric, review source handling and privacy controls, and validate outputs against a properly authorized and independently reviewed corpus. Calibration requires documented expert labels, inter-rater agreement, held-out matters, bias/error analysis, and versioned change control. Until then this remains an illustrative research scaffold.
