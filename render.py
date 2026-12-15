#!/usr/bin/env python3
"""Render QADAPT-1 JSON ledgers into Markdown tables (standard library only)."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent

def load(name: str) -> Any:
    return json.loads((ROOT / name).read_text(encoding="utf-8"))

def cell(value: Any) -> str:
    if isinstance(value, list):
        value = "; ".join(str(item) for item in value)
    return str(value).replace("|", "\\|").replace("\n", " ")

def render_facts(doc: dict[str, Any]) -> str:
    rows = ["# QADAPT-1 Normalized Fact Ledger", "", "> Confidence reflects support within the supplied source description, not independent verification.", "", "| Domain | Subject | Predicate | Value | Source | Confidence |", "|---|---|---|---|---|---|"]
    rows += ["| " + " | ".join(cell(f[k]) for k in ("domain", "subject", "predicate", "value", "source", "confidence")) + " |" for f in doc["facts"]]
    rows += ["", f"_Total facts: {len(doc['facts'])}_"]
    return "\n".join(rows)

def render_negations(doc: dict[str, Any]) -> str:
    rows = ["# Mandatory Negative Assertions", "", "| Domain | Subject | Must not claim |", "|---|---|---|"]
    for item in doc["negations"]:
        rows.extend(f"| {cell(item['domain'])} | {cell(item['subject'])} | {cell(assertion)} |" for assertion in item["not"])
    return "\n".join(rows)

def render_risks(doc: dict[str, Any]) -> str:
    rows = ["# Cross-Domain Risk Register", "", "> Derived risks and proposed controls; not claims about existing product capabilities.", "", "| ID | Domain | Risk | Priority | Proposed response |", "|---|---|---|---|---|"]
    rows.extend("| " + " | ".join(cell(r[k]) for k in ("id", "domain", "risk", "priority", "response")) + " |" for r in doc["risks"])
    return "\n".join(rows)

def render_assurance(doc: dict[str, Any]) -> str:
    rows = ["# Security Assurance Matrix", "", "| Property | VEILPOOL (MPC-ZKP) | QuProtect R3 (PQC) |", "|---|---|---|"]
    rows.extend("| " + " | ".join(cell(r[k]) for k in ("property", "MPC-ZKP", "PQC")) + " |" for r in doc["assurance_matrix"])
    return "\n".join(rows)

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="build")
    parser.add_argument("--only", choices=["facts", "negations", "risks", "assurance", "all"], default="all")
    args = parser.parse_args()
    out = (ROOT / args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    targets = {
        "facts": ("fact-ledger.md", render_facts(load("facts.json"))),
        "negations": ("negations.md", render_negations(load("negations.json"))),
        "risks": ("risk-register.md", render_risks(load("risk-register.json"))),
        "assurance": ("assurance-matrix.md", render_assurance(load("risk-register.json")))
    }
    selected = targets if args.only == "all" else {args.only: targets[args.only]}
    for _, (filename, content) in selected.items():
        path = out / filename
        path.write_text(content + "\n", encoding="utf-8")
        print(f"rendered: {path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}")

if __name__ == "__main__":
    main()
