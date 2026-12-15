#!/usr/bin/env python3
"""Scoped QADAPT-1 renderer for normalized repository data; no source crawling."""
from __future__ import annotations
import argparse, json
from collections import defaultdict
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parent
DOMAINS = ("PQC", "MPC-ZKP", "SHARED")
PREFIXES = ("utm_", "hsa_", "gad_")
EXACT = {"gclid", "gbraid", "matchtype", "gad_source", "gad_campaignid"}

def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))

def strip_tracking(url):
    parts = urlsplit(url)
    kept, removed = [], []
    for key, value in parse_qsl(parts.query, keep_blank_values=True):
        if key in EXACT or key.startswith(PREFIXES):
            removed.append(key)
        else:
            kept.append((key, value))
    return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(kept), parts.fragment)), sorted(set(removed))

def conflicts_for(facts):
    groups = defaultdict(list)
    for fact in facts:
        groups[(fact["domain"], fact["subject"], fact["predicate"])].append(fact)
    conflicts = []
    for (domain, subject, predicate), records in sorted(groups.items()):
        unique = {}
        for fact in records:
            unique.setdefault(json.dumps(fact["value"], sort_keys=True, ensure_ascii=False), fact)
        if len(unique) > 1:
            conflicts.append({"domain": domain, "subject": subject, "predicate": predicate,
                "claims": [{k: f[k] for k in ("domain", "value", "source", "confidence")} for f in unique.values()]})
    return conflicts

def build(scope, source_url=None):
    facts_doc, neg_doc = load("facts.json"), load("negations.json")
    allowed = set(DOMAINS if scope == "CROSS-DOMAIN" else [scope])
    facts = [f for f in facts_doc["facts"] if f["domain"] in allowed]
    negations = [n for n in neg_doc["negations"] if n["domain"] in allowed]
    canonical_url, removed = strip_tracking(source_url) if source_url else (None, [])
    return {"adapter": "QADAPT-1", "version": "1.0", "scope": scope, "facts": facts,
        "negations": negations, "conflicts": conflicts_for(facts), "stripped_params": removed,
        "canonical_source_url": canonical_url,
        "evidence_boundary": "Supplied source descriptions are not independently verified evidence."}

def markdown(doc):
    labels = {"PQC": "Post-Quantum Posture — QuProtect R3", "MPC-ZKP": "Dark-Pool Privacy — VEILPOOL", "SHARED": "Explicit Cross-Domain Bridge"}
    lines = ["# QADAPT-1 Program Brief", f"_Scope: {doc['scope']}. Supplied source descriptions are not independent verification._", ""]
    for domain in DOMAINS:
        if not any(f["domain"] == domain for f in doc["facts"]) and not any(n["domain"] == domain for n in doc["negations"]):
            continue
        lines.extend([f"## {labels[domain]}", ""])
        for fact in doc["facts"]:
            if fact["domain"] != domain:
                continue
            value = "; ".join(map(str, fact["value"])) if isinstance(fact["value"], list) else str(fact["value"])
            hedge = " _(reported; source description not independently verified)_" if fact["confidence"] in {"medium", "low"} else ""
            lines.append(f"- **{fact['subject']} — {fact['predicate']}:** {value}{hedge}")
        for neg in doc["negations"]:
            if neg["domain"] == domain:
                lines.append(f"- **{neg['subject']} — mandatory exclusions:** " + "; ".join(neg["not"]))
        lines.append("")
    if doc["scope"] == "CROSS-DOMAIN":
        lines.extend(["## Threat-model seam", "",
            "- **PQC:** network cryptographic inventory, policy distribution, algorithm negotiation, migration continuity, and orchestration risks.",
            "- **MPC-ZKP:** order-intent leakage, selective-abort behavior, input consistency, relayer concentration, wallet-state visibility, and proof/circuit assurance.",
            "- These models remain orthogonal; neither domain's controls establish the other's security properties.", ""])
    lines.extend(["## Conflicts", ""])
    lines.append("None detected in this scoped ledger." if not doc["conflicts"] else "Competing claims are preserved; no automatic resolution is applied.")
    if doc["conflicts"]:
        lines.extend(["", "~~~json", json.dumps(doc["conflicts"], indent=2, ensure_ascii=False), "~~~"])
    if doc["canonical_source_url"]:
        lines.extend(["", f"Canonical source URL: {doc['canonical_source_url']}", f"Stripped parameters: {', '.join(doc['stripped_params']) or 'none'}"])
    return "\n".join(lines).rstrip() + "\n"

def main():
    parser = argparse.ArgumentParser(description="VEILPOOL × QuProtect R3 QADAPT-1 runner")
    parser.add_argument("--scope", choices=["CROSS-DOMAIN", "PQC", "MPC-ZKP"], default="CROSS-DOMAIN")
    parser.add_argument("--json", action="store_true", help="emit machine-readable adapter JSON")
    parser.add_argument("--audit", action="store_true", help="show URL scrubbing and conflict audit")
    parser.add_argument("--source-url", help="optional URL to canonicalize and scrub")
    args = parser.parse_args()
    doc = build(args.scope, args.source_url)
    if args.audit:
        print(json.dumps({k: doc[k] for k in ("adapter", "scope", "canonical_source_url", "stripped_params", "conflicts")}, indent=2))
    elif args.json:
        payload = {key: doc[key] for key in ("adapter", "version", "facts", "negations", "conflicts", "stripped_params")}
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print(markdown(doc), end="")

if __name__ == "__main__":
    main()
