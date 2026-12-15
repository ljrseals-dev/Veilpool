#!/usr/bin/env python3
"""Render QADAPT-1 JSON ledgers and registered domain seeds to Markdown."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent


def load(name: str) -> Any:
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def cell(value: Any) -> str:
    if isinstance(value, (list, dict)):
        value = json.dumps(value, ensure_ascii=False, sort_keys=True)
    return str(value).replace("|", "\\|").replace("\n", " ")


def render_facts(doc: dict[str, Any], title: str = "QADAPT-1 Normalized Fact Ledger") -> str:
    rows = [f"# {title}", "",
            "> Confidence reflects support within supplied source material, not independent verification.",
            "", "| Domain | Subject | Predicate | Value | Source | Confidence |",
            "|---|---|---|---|---|---|"]
    rows.extend("| " + " | ".join(cell(f[k]) for k in
                 ("domain", "subject", "predicate", "value", "source", "confidence")) + " |"
                 for f in doc["facts"])
    rows.extend(["", f"_Total facts: {len(doc['facts'])}_"])
    return "\n".join(rows)


def render_negations(items: list[dict[str, Any]], title: str = "Mandatory Negative Assertions") -> str:
    rows = [f"# {title}", "", "| Domain | Subject | Must not claim |", "|---|---|---|"]
    for item in items:
        rows.extend(f"| {cell(item['domain'])} | {cell(item['subject'])} | {cell(assertion)} |"
                    for assertion in item["not"])
    return "\n".join(rows)


def render_risks(doc: dict[str, Any]) -> str:
    rows = ["# Cross-Domain Risk Register", "",
            "> Derived risks and proposed controls; not claims about existing product capabilities.",
            "", "| ID | Domain | Risk | Priority | Proposed response |", "|---|---|---|---|---|"]
    rows.extend("| " + " | ".join(cell(r[k]) for k in
                 ("id", "domain", "risk", "priority", "response")) + " |"
                 for r in doc["risks"])
    return "\n".join(rows)


def render_assurance(doc: dict[str, Any]) -> str:
    rows = ["# Security Assurance Matrix", "",
            "| Property | VEILPOOL (MPC-ZKP) | QuProtect R3 (PQC) |", "|---|---|---|"]
    rows.extend("| " + " | ".join(cell(r[k]) for k in
                 ("property", "MPC-ZKP", "PQC")) + " |" for r in doc["assurance_matrix"])
    return "\n".join(rows)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="build")
    parser.add_argument("--only", choices=["facts", "negations", "risks", "assurance", "all"], default="all")
    parser.add_argument("--domain", default=None, help="Render one domain seed by uppercase identifier or directory name")
    args = parser.parse_args()
    out = (ROOT / args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)

    targets = {
        "facts": ("fact-ledger.md", render_facts(load("facts.json"))),
        "negations": ("negations.md", render_negations(load("negations.json")["negations"])),
        "risks": ("risk-register.md", render_risks(load("risk-register.json"))),
        "assurance": ("assurance-matrix.md", render_assurance(load("risk-register.json"))),
    }
    if args.domain is None:
        selected = targets if args.only == "all" else {args.only: targets[args.only]}
        for filename, content in selected.values():
            path = out / filename
            path.write_text(content + "\n", encoding="utf-8")
            print(f"rendered: {path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}")

    for seed in sorted((ROOT / "domains").glob("*/facts.json")):
        doc = json.loads(seed.read_text(encoding="utf-8"))
        domain = doc.get("domain", seed.parent.name.upper().replace("-", "_"))
        if args.domain and args.domain not in {domain, seed.parent.name}:
            continue
        stem = seed.parent.name.lower()
        for suffix, content in (
            ("facts", render_facts(doc, f"QADAPT-1 Fact Ledger — {domain}")),
            ("negations", render_negations(doc.get("negations", []),
                                           f"Mandatory Negative Assertions — {domain}")),
        ):
            path = out / f"domain-{stem}-{suffix}.md"
            path.write_text(content + "\n", encoding="utf-8")
            print(f"rendered: {path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}")


if __name__ == "__main__":
    main()
