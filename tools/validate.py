#!/usr/bin/env python3
"""QADAPT-1 v1.1 structural and policy validator; Python standard library only."""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

ROOT = Path(__file__).resolve().parent.parent
TRACKING_PREFIXES = ("utm_", "hsa_", "gad_")
TRACKING_EXACT = {"gclid", "gbraid", "matchtype", "gad_source", "gad_campaignid"}
REQUIRED_NEGATIONS = [
    ("MPC-ZKP", "VEILPOOL", {
        "Cryptographic correctness does not imply fairness",
        "Relayers must not be described as trustless",
        "On-chain anonymity must not be claimed without qualification",
        "Commitment privacy must not be equated with complete operational privacy",
    }),
    ("MPC-ZKP", "relayers", {
        "Do NOT custody assets; hold VIEW access to wallet state",
        "Relayers reportedly possess plaintext wallet state in practice",
    }),
    ("PQC", "QuProtect_R3", {
        "QKD", "quantum hardware", "data-at-rest protection", "application rewrites",
        "new hardware requirements", "discovery point tool", "endpoint detection", "storage encryption",
    }),
    ("SHARED", "cross-domain_assurance", {
        "PQC migration does not fix MPC fairness",
        "SNARK verification does not establish post-quantum security",
        "A CBOM does not establish transaction confidentiality",
        "MPC privacy does not establish network transport security",
        "Network-layer encryption does not eliminate relayer plaintext exposure",
        "Algorithm negotiation does not establish cryptographic correctness of application-level proofs",
    }),
    ("MODEL-QUANTIZATION", "quantization_validation", {
        "Low numerical error does not prove functional equivalence",
        "Successful calibration does not prove robustness",
        "A matching model name does not establish identical provenance",
        "Successful model loading does not establish acceptance",
        "Outputs within a predefined numerical tolerance do not establish functional correctness",
    }),
    ("LEGAL-EXHIBITS", "exhibit_weighting", {
        "A numerical triage index is not a probability that an exhibit is admissible",
        "A high rubric score does not prove that a factual assertion is true",
        "A low or missing score does not establish that evidence is irrelevant or inadmissible",
        "The rubric does not determine hearsay exceptions, authentication, privilege, or any jurisdiction-specific rule",
        "A document hash establishes byte identity only, not authorship, accuracy, completeness, or truth",
        "A machine-generated summary is not a substitute for the underlying exhibit",
        "A citation to an exhibit does not establish that the cited passage supports the proposition",
        "Absence of a record in the supplied corpus does not prove that the event did not occur",
        "Weights are design defaults and are not empirically calibrated or legally validated",
        "Training on rubric outputs must not convert analyst judgments into ground-truth legal labels",
    }),
]
SHARED_ALLOWED = {"evidence_separation", "provenance", "failure_handling",
                  "policy_traceability", "component_correlation"}
FORBIDDEN = {
    "PQC": [r"\bQKD\b", r"quantum hardware", r"data.at.rest protection",
            r"application rewrites?", r"new hardware requirements",
            r"discovery point tool", r"endpoint detection", r"storage encryption"],
    "MPC-ZKP": [r"trustless relayers?", r"guaranteed fairness",
                r"unqualified on.chain anonymity"],
    "MODEL-QUANTIZATION": [
        r"numerical error proves functional equivalence",
        r"calibration proves robustness",
        r"matching name proves provenance",
        r"loads successfully proves acceptance",
    ],
}


def die(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)


def read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        die(f"cannot read {path.relative_to(ROOT)}: {exc}")


def walk_strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from walk_strings(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from walk_strings(item)


def check_tracking_urls(value, label: str) -> None:
    for candidate in walk_strings(value):
        for url in re.findall(r"https?://[^\s\])}>,]+", candidate):
            bad = [key for key, _ in parse_qsl(urlsplit(url).query, keep_blank_values=True)
                   if key in TRACKING_EXACT or key.startswith(TRACKING_PREFIXES)]
            if bad:
                die(f"{label}: URL contains tracking parameters: {sorted(set(bad))}")


def check_fact(fact, index: int, label: str, domains: set[str]) -> None:
    required = {"domain", "subject", "predicate", "value", "source", "confidence"}
    if not isinstance(fact, dict) or set(fact) != required:
        die(f"{label} fact[{index}] keys must be exactly {sorted(required)}")
    if fact["domain"] not in domains:
        die(f"{label} fact[{index}] invalid domain: {fact['domain']!r}")
    for key in ("subject", "predicate", "source"):
        if not isinstance(fact[key], str) or not fact[key].strip():
            die(f"{label} fact[{index}] {key} must be a non-empty string")
    if fact["confidence"] not in {"high", "medium", "low"}:
        die(f"{label} fact[{index}] invalid confidence")
    if fact["domain"] == "SHARED":
        if not fact["source"].startswith("derived: explicit QADAPT-1 bridge"):
            die(f"{label} fact[{index}] SHARED fact lacks explicit bridge provenance")
        if fact["predicate"] not in SHARED_ALLOWED:
            die(f"{label} fact[{index}] SHARED predicate is not approved by bridge policy")
    elif fact["source"].startswith("derived:"):
        die(f"{label} fact[{index}] non-SHARED fact cannot use bridge attribution")
    check_tracking_urls(fact, f"{label} fact[{index}]")
    searchable = " ".join(walk_strings(fact)).lower()
    for pattern in FORBIDDEN.get(fact["domain"], []):
        if re.search(pattern, searchable, re.I):
            die(f"{label} fact[{index}] contains prohibited claim matching {pattern!r}")


def check_negations(negations, label: str, domains: set[str]):
    if not isinstance(negations, list):
        die(f"{label}: negations must be an array")
    seen = defaultdict(set)
    for index, item in enumerate(negations):
        if not isinstance(item, dict) or set(item) != {"domain", "subject", "not"}:
            die(f"{label} negation[{index}] has invalid structure")
        if (item["domain"] not in domains or not isinstance(item["subject"], str)
                or not item["subject"].strip()):
            die(f"{label} negation[{index}] has invalid domain/subject")
        if not isinstance(item["not"], list) or not item["not"] or not all(
            isinstance(x, str) and x.strip() for x in item["not"]
        ):
            die(f"{label} negation[{index}] must contain non-empty string assertions")
        seen[(item["domain"], item["subject"])].update(item["not"])
    return seen


def validate_seed(path: Path, domains: set[str]) -> tuple[int, set[str]]:
    doc = read_json(path)
    label = str(path.relative_to(ROOT))
    if not isinstance(doc, dict) or doc.get("adapter") != "QADAPT-1" or doc.get("version") != "1.1":
        die(f"{label}: wrong adapter/version")
    declared = doc.get("domain")
    if declared not in domains or declared in {"PQC", "MPC-ZKP", "SHARED"}:
        die(f"{label}: seed must declare one registered extension domain")
    if path.parent.name != declared.lower().replace("_", "-"):
        die(f"{label}: directory name does not match declared domain")
    if declared in {"MODEL-QUANTIZATION", "LEGAL-EXHIBITS"} and doc.get("illustrative") is not True:
        die(f"{label}: {declared} seed must declare illustrative: true")
    if doc.get("illustrative") is True and declared != "MODEL-QUANTIZATION":
        print(f"NOTE: {label} is an illustrative domain")
    facts = doc.get("facts")
    if not isinstance(facts, list) or not facts:
        die(f"{label}: facts must be a non-empty array")
    for index, fact in enumerate(facts):
        check_fact(fact, index, label, domains)
        if fact["domain"] != declared:
            die(f"{label}: seed fact[{index}] crosses its declared domain")
    seen = check_negations(doc.get("negations"), label, domains)
    if not any(domain == declared for domain, _ in seen):
        die(f"{label}: no negations for domain {declared}")
    for required_domain, subject, required_assertions in REQUIRED_NEGATIONS:
        if required_domain == declared:
            missing = required_assertions - seen[(declared, subject)]
            if missing:
                die(f"{label}: missing mandatory negations for {subject}: {sorted(missing)}")
    if not isinstance(doc.get("conflicts", []), list) or not isinstance(doc.get("stripped_params", []), list):
        die(f"{label}: conflicts and stripped_params must be arrays")
    check_tracking_urls(doc, label)
    return len(facts), {declared}



def derive_conflicts(facts: list[dict]) -> list[dict]:
    grouped = defaultdict(list)
    for fact in facts:
        grouped[(fact["domain"], fact["subject"], fact["predicate"])].append(fact)
    conflicts = []
    for (domain, subject, predicate), records in sorted(grouped.items()):
        unique = {}
        for fact in records:
            key = json.dumps(fact["value"], sort_keys=True, separators=(",", ":"), ensure_ascii=False)
            unique.setdefault(key, fact)
        if len(unique) > 1:
            conflicts.append({
                "domain": domain,
                "subject": subject,
                "predicate": predicate,
                "claims": [
                    {"domain": item["domain"], "value": item["value"],
                     "source": item["source"], "confidence": item["confidence"]}
                    for item in unique.values()
                ],
            })
    return conflicts

def main() -> None:
    schema = read_json(ROOT / "adapter.schema.json")
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        die("schema: unexpected JSON Schema draft")
    try:
        fact_domains = set(schema["$defs"]["fact"]["properties"]["domain"]["enum"])
        neg_domains = set(schema["$defs"]["negation"]["properties"]["domain"]["enum"])
    except (KeyError, TypeError):
        die("schema: missing fact/negation domain enums")
    if fact_domains != neg_domains:
        die("schema: fact and negation domain enums differ")
    domains = fact_domains

    facts_doc = read_json(ROOT / "facts.json")
    neg_doc = read_json(ROOT / "negations.json")
    manifest = read_json(ROOT / "evidence-manifest.json")
    risk = read_json(ROOT / "risk-register.json")
    for label, doc, required in (
        ("facts.json", facts_doc, {"facts", "negations", "conflicts", "stripped_params"}),
        ("negations.json", neg_doc, {"negations"}),
    ):
        if not isinstance(doc, dict) or doc.get("adapter") != "QADAPT-1" or doc.get("version") != "1.1":
            die(f"{label}: wrong adapter/version")
        if required - set(doc):
            die(f"{label}: missing keys {sorted(required - set(doc))}")

    facts = facts_doc["facts"]
    if not isinstance(facts, list) or not isinstance(facts_doc["conflicts"], list):
        die("facts.json: facts and conflicts must be arrays")
    for index, fact in enumerate(facts):
        check_fact(fact, index, "facts.json", domains)
    if facts_doc["conflicts"] != derive_conflicts(facts):
        die("R7 conflicts do not match detected same-domain subject/predicate disagreements")
    core_domains = {fact["domain"] for fact in facts}
    core_negations = check_negations(neg_doc["negations"], "negations.json", domains)
    if facts_doc.get("negations") != neg_doc["negations"]:
        die("R5 facts.json and negations.json must carry identical negations")
    for domain, subject, required in REQUIRED_NEGATIONS:
        if domain not in core_domains:
            continue
        missing = required - core_negations[(domain, subject)]
        if missing:
            die(f"R5 missing mandatory negations for {(domain, subject)}: {sorted(missing)}")
    for domain in core_domains - {"SHARED"}:
        if not any(d == domain for d, _ in core_negations):
            die(f"R5 no negations for domain {domain}")

    medium_low = sum(f["confidence"] in {"medium", "low"} for f in facts)
    print(f"OK: core ledger: {len(facts)} facts, {medium_low} medium/low, domains={sorted(core_domains)}")

    expected_seeds = sorted((ROOT / "domains").glob("*/facts.json"))
    discovered = set()
    for seed in expected_seeds:
        count, seed_domains = validate_seed(seed, domains)
        discovered |= seed_domains
        print(f"OK: domain seed {seed.relative_to(ROOT)}: {count} facts, domains={sorted(seed_domains)}")

    if not isinstance(facts_doc["stripped_params"], list) or not all(
        isinstance(item, str) for item in facts_doc["stripped_params"]
    ):
        die("stripped_params must be an array of strings")
    check_tracking_urls(facts_doc, "facts.json")
    if not isinstance(manifest.get("items"), list) or not isinstance(risk.get("risks"), list):
        die("evidence manifest or risk register is incomplete")
    risk_domains = {item.get("domain") for item in risk["risks"] if isinstance(item, dict)}
    if not {"PQC", "MPC-ZKP", "SHARED"}.issubset(risk_domains):
        die("risk register must retain coverage for the original domains")
    if not isinstance(risk.get("assurance_matrix"), list):
        die("risk register must include an assurance matrix")
    legal_weights = read_json(ROOT / "domains/legal-exhibits/weights.json")
    legal_factors = legal_weights.get("factors", [])
    if not isinstance(legal_factors, list) or len(legal_factors) != 11:
        die("LEGAL-EXHIBITS weights must define exactly 11 factors")
    if any(not isinstance(item, dict) or isinstance(item.get("weight"), bool)
           or not isinstance(item.get("weight"), int) or item["weight"] <= 0
           for item in legal_factors):
        die("LEGAL-EXHIBITS factor weights must be positive integers")
    if sum(item["weight"] for item in legal_factors) != 100:
        die("LEGAL-EXHIBITS factor weights must total 100")
    factor_ids = [item.get("id") for item in legal_factors]
    if len(set(factor_ids)) != len(factor_ids) or any(not isinstance(x, str) or not x for x in factor_ids):
        die("LEGAL-EXHIBITS factor IDs must be unique non-empty strings")
    if legal_weights.get("status") != "illustrative_unvalidated":
        die("LEGAL-EXHIBITS weights must remain marked illustrative_unvalidated")
    boundary = manifest.get("evidence_boundary", "")
    for domain in {"MODEL-QUANTIZATION", "LEGAL-EXHIBITS"} & discovered:
        if domain not in boundary or "illustrative" not in boundary.lower():
            die(f"evidence manifest must identify {domain} as illustrative")
    print(f"OK: evidence manifest and risk register present")
    print(f"OK: R6: {medium_low} medium/low core facts require hedging in derivative prose")
    print("NOTE: factual truth, prose hedging, source-ingestion completeness, and semantic attribution require human review.")
    print("PASS: QADAPT-1 v1.1 structural and policy checks")


if __name__ == "__main__":
    main()
