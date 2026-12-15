#!/usr/bin/env python3
"""QADAPT-1 structural and policy validator; Python standard library only."""
from __future__ import annotations
import json, re, sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

ROOT = Path(__file__).resolve().parent.parent
DOMAINS = {"PQC", "MPC-ZKP", "SHARED"}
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
]
SHARED_ALLOWED = {"evidence_separation", "provenance", "failure_handling", "policy_traceability", "component_correlation"}
FORBIDDEN = {
    "PQC": [r"\bQKD\b", r"quantum hardware", r"data.at.rest protection", r"application rewrites?", r"new hardware requirements", r"discovery point tool", r"endpoint detection", r"storage encryption"],
    "MPC-ZKP": [r"trustless relayers?", r"guaranteed fairness", r"unqualified on.chain anonymity"],
}

def die(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)

def read_json(name: str):
    path = ROOT / name
    if not path.is_file():
        die(f"missing file: {name}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        die(f"cannot parse {name}: {exc}")

def check_envelope(doc: dict, label: str, required: set[str]) -> None:
    if not isinstance(doc, dict):
        die(f"{label}: root must be an object")
    if doc.get("adapter") != "QADAPT-1" or doc.get("version") != "1.0":
        die(f"{label}: wrong adapter/version")
    missing = required - set(doc)
    if missing:
        die(f"{label}: missing keys {sorted(missing)}")

def walk_strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from walk_strings(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from walk_strings(item)

def check_tracking_urls(value, location: str) -> None:
    for candidate in walk_strings(value):
        for url in re.findall(r"https?://[^\s\])}>,]+", candidate):
            bad = [key for key, _ in parse_qsl(urlsplit(url).query, keep_blank_values=True)
                   if key in TRACKING_EXACT or key.startswith(TRACKING_PREFIXES)]
            if bad:
                die(f"{location}: URL contains tracking parameters: {sorted(set(bad))}")

def canonical(value) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

def derive_conflicts(facts: list[dict]) -> list[dict]:
    grouped = defaultdict(list)
    for fact in facts:
        grouped[(fact["domain"], fact["subject"], fact["predicate"])].append(fact)
    conflicts = []
    for (domain, subject, predicate), records in sorted(grouped.items()):
        unique = {}
        for fact in records:
            unique.setdefault(canonical(fact["value"]), fact)
        if len(unique) > 1:
            conflicts.append({"domain": domain, "subject": subject, "predicate": predicate,
                "claims": [{"domain": f["domain"], "value": f["value"], "source": f["source"], "confidence": f["confidence"]} for f in unique.values()]})
    return conflicts

def main() -> None:
    facts_doc = read_json("facts.json")
    neg_doc = read_json("negations.json")
    manifest = read_json("evidence-manifest.json")
    risk = read_json("risk-register.json")
    schema = read_json("adapter.schema.json")
    check_envelope(facts_doc, "facts.json", {"facts", "negations", "conflicts", "stripped_params"})
    check_envelope(neg_doc, "negations.json", {"negations"})
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        die("schema: unexpected JSON Schema draft")
    if not isinstance(facts_doc["facts"], list) or not isinstance(facts_doc["conflicts"], list):
        die("facts.json: facts and conflicts must be arrays")
    facts = facts_doc["facts"]
    required_keys = {"domain", "subject", "predicate", "value", "source", "confidence"}
    for index, fact in enumerate(facts):
        if not isinstance(fact, dict) or set(fact) != required_keys:
            die(f"fact[{index}] keys must be exactly {sorted(required_keys)}")
        if fact["domain"] not in DOMAINS:
            die(f"fact[{index}] invalid domain")
        for key in ("subject", "predicate", "source"):
            if not isinstance(fact[key], str) or not fact[key].strip():
                die(f"fact[{index}] {key} must be a non-empty string")
        if fact["confidence"] not in {"high", "medium", "low"}:
            die(f"fact[{index}] invalid confidence")
        if fact["domain"] == "SHARED":
            if not fact["source"].startswith("derived: explicit QADAPT-1 bridge"):
                die(f"fact[{index}] SHARED fact lacks explicit bridge provenance")
            if fact["predicate"] not in SHARED_ALLOWED:
                die(f"fact[{index}] SHARED predicate is not approved by bridge policy")
        elif fact["source"].startswith("derived:"):
            die(f"fact[{index}] non-SHARED fact cannot use bridge attribution")
        check_tracking_urls(fact, f"fact[{index}]")
        text = " ".join(walk_strings(fact)).lower()
        for pattern in FORBIDDEN.get(fact["domain"], []):
            if re.search(pattern, text, re.I):
                die(f"fact[{index}] contains prohibited claim matching {pattern!r}")
    print(f"OK: R2/R3: {len(facts)} facts have valid domains and atomic fields")
    negations = neg_doc["negations"]
    if not isinstance(negations, list) or facts_doc["negations"] != negations:
        die("R5 facts.json and negations.json must carry identical negations")
    seen = defaultdict(set)
    for index, item in enumerate(negations):
        if not isinstance(item, dict) or set(item) != {"domain", "subject", "not"}:
            die(f"negation[{index}] has invalid structure")
        if item["domain"] not in DOMAINS or not isinstance(item["subject"], str):
            die(f"negation[{index}] has invalid domain/subject")
        if not isinstance(item["not"], list) or not item["not"] or not all(isinstance(x, str) and x.strip() for x in item["not"]):
            die(f"negation[{index}] must contain non-empty string assertions")
        seen[(item["domain"], item["subject"])].update(item["not"])
    for domain, subject, required in REQUIRED_NEGATIONS:
        missing = required - seen[(domain, subject)]
        if missing:
            die(f"R5 missing mandatory negations for {(domain, subject)}: {sorted(missing)}")
    print("OK: R5: mandatory negations present verbatim for all domains")
    medium_low = sum(f["confidence"] in {"medium", "low"} for f in facts)
    print(f"OK: R6: {medium_low} medium/low facts require hedging in derivative prose")
    expected = derive_conflicts(facts)
    if facts_doc["conflicts"] != expected:
        die("R7 conflicts do not match detected same-domain subject/predicate disagreements")
    print(f"OK: R7: conflict ledger matches facts ({len(expected)} conflicts)")
    stripped = facts_doc["stripped_params"]
    if not isinstance(stripped, list) or not all(isinstance(x, str) for x in stripped):
        die("stripped_params must be an array of strings")
    check_tracking_urls(facts_doc, "facts.json")
    print("OK: R1: no specified tracking parameters in fact URLs")
    if not isinstance(manifest.get("items"), list) or not isinstance(risk.get("risks"), list):
        die("evidence manifest or risk register is incomplete")
    risk_domains = {r.get("domain") for r in risk["risks"] if isinstance(r, dict)}
    if not DOMAINS.issubset(risk_domains) or not isinstance(risk.get("assurance_matrix"), list):
        die("risk register must cover all domains and include an assurance matrix")
    print("OK: evidence manifest and risk register structurally present")
    print("NOTE: factual truth, prose hedging, complete source-ingestion coverage, and semantic attribution require human review.")
    print("PASS: QADAPT-1 structural and policy checks")

if __name__ == "__main__":
    main()
