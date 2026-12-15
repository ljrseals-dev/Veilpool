#!/usr/bin/env python3
"""QADAPT-1 structural and policy validator; Python standard library only."""
from __future__ import annotations
import json
import re
import sys
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

ROOT = Path(__file__).resolve().parent.parent
DOMAINS = {"PQC", "MPC-ZKP", "SHARED"}
TRACKING_PREFIXES = ("utm_", "hsa_", "gad_")
TRACKING_EXACT = {"gclid", "gbraid", "matchtype", "gad_source", "gad_campaignid"}
REQUIRED_NEGATIONS = {
    ("MPC-ZKP", "VEILPOOL"): {
        "Cryptographic correctness does not imply fairness",
        "Relayers must not be described as trustless",
        "On-chain anonymity must not be claimed without qualification"
    },
    ("MPC-ZKP", "relayers"): {"Do NOT custody assets; hold VIEW access to wallet state", "Do NOT custody assets; hold VIEW access to wallet state."},
    ("PQC", "QuProtect_R3"): {"IS NOT: QKD; discovery point tool; application rewrite; data-at-rest encryption; new hardware."},
    ("PQC", "QuProtect_R3"): {
        "QKD", "quantum hardware", "data-at-rest protection", "application rewrites",
        "new hardware requirements", "discovery point tool"
    },
    ("SHARED", "cross-domain_assurance"): {
        "PQC migration does not fix MPC fairness",
        "SNARK verification does not establish post-quantum security",
        "A CBOM does not establish transaction confidentiality"
    }
}
SHARED_ALLOWED = {
    "evidence_separation", "provenance", "failure_handling",
    "policy_traceability", "component_correlation"
}
FORBIDDEN = {
    "PQC": [r"\bQKD\b", r"quantum hardware", r"data.at.rest protection", r"application rewrites?", r"new hardware requirements"],
    "MPC-ZKP": [r"trustless relayers?", r"guaranteed fairness", r"unqualified on.chain anonymity"]
}

def die(message: str) -> None:
    print(f"FAIL: {message}")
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
    for index, fact in enumerate(facts):
        if not isinstance(fact, dict):
            die(f"fact[{index}] must be an object")
        required = {"domain", "subject", "predicate", "value", "source", "confidence"}
        if set(fact) != required:
            die(f"fact[{index}] keys must be exactly {sorted(required)}")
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
            die(f"fact[{index}] non-SHARED fact cannot use derived bridge attribution")
        for candidate in walk_strings(fact):
            if "http://" in candidate or "https://" in candidate:
                for url in re.findall(r"https?://[^\s\])}>,]+", candidate):
                    bad = [key for key, _ in parse_qsl(urlsplit(url).query, keep_blank_values=True)
                           if key in TRACKING_EXACT or key.startswith(TRACKING_PREFIXES)]
                    if bad:
                        die(f"fact[{index}] URL contains tracking parameters: {bad}")
        text = " ".join(walk_strings(fact)).lower()
        for pattern in FORBIDDEN.get(fact["domain"], []):
            if re.search(pattern, text, re.I):
                die(f"fact[{index}] contains prohibited unqualified claim matching {pattern!r}")
    print(f"OK: R2/R3: {len(facts)} facts have valid domains and atomic fields")

    negations = neg_doc["negations"]
    if facts_doc.get("negations") != negations:
        die("R5 facts.json and negations.json must carry identical mandatory negations")
    if not isinstance(negations, list):
        die("negations.json: negations must be an array")
    seen = {}
    for index, item in enumerate(negations):
        if set(item) != {"domain", "subject", "not"} or item["domain"] not in DOMAINS:
            die(f"negation[{index}] has invalid structure or domain")
        if not isinstance(item["not"], list) or not item["not"] or not all(isinstance(x, str) and x for x in item["not"]):
            die(f"negation[{index}] must contain non-empty string assertions")
        key = (item["domain"], item["subject"])
        seen.setdefault(key, set()).update(item["not"])
    for key, required in REQUIRED_NEGATIONS.items():
        missing = required - seen.get(key, set())
        if missing:
            die(f"R5 missing mandatory negations for {key}: {sorted(missing)}")
    print("OK: R5: mandatory negations are present verbatim")

    for fact in facts:
        if fact["confidence"] in {"medium", "low"} and fact["domain"] == "SHARED":
            continue
        # Machine validation can require source attribution; prose hedging remains a human-review requirement.
        if fact["confidence"] in {"medium", "low"} and not fact["source"]:
            die("R6 medium/low fact lacks source attribution")
    print(f"OK: R6: {sum(f['confidence'] in {'medium','low'} for f in facts)} medium/low facts require hedging in derivative prose")

    conflicts = facts_doc["conflicts"]
    for index, conflict in enumerate(conflicts):
        if not isinstance(conflict, dict) or not {"subject", "predicate", "claims"}.issubset(conflict):
            die(f"conflict[{index}] must include subject, predicate, and claims")
        if len(conflict["claims"]) < 2:
            die(f"conflict[{index}] must preserve at least two competing claims")
    print(f"OK: R7: conflicts array valid ({len(conflicts)} recorded)")

    stripped = facts_doc["stripped_params"]
    if not isinstance(stripped, list) or not all(isinstance(x, str) for x in stripped):
        die("stripped_params must be an array of strings")
    print("OK: R1: ingested fact URLs contain no specified tracking parameters")

    if not isinstance(manifest.get("items"), list) or not isinstance(risk.get("risks"), list):
        die("evidence manifest or risk register is incomplete")
    risk_domains = {r.get("domain") for r in risk["risks"]}
    if not DOMAINS.issubset(risk_domains):
        die("risk register must cover PQC, MPC-ZKP, and SHARED")
    print("OK: evidence manifest and risk register structurally present")
    print("NOTE: prose hedging, factual truth, complete URL-ingestion coverage, and semantic attribution require human review.")
    print("PASS: QADAPT-1 structural and policy checks")

if __name__ == "__main__":
    main()
