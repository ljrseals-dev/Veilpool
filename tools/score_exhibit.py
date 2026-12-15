#!/usr/bin/env python3
"""Compute a transparent legal-exhibit triage index; never an admissibility decision."""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEIGHTS = json.loads((ROOT / "domains/legal-exhibits/weights.json").read_text(encoding="utf-8"))
FACTORS = {item["id"]: item for item in WEIGHTS["factors"]}

def score(record: dict) -> dict:
    if not isinstance(record, dict) or not isinstance(record.get("factor_scores"), dict):
        raise ValueError("record must contain factor_scores object")
    values = record["factor_scores"]
    unknown = set(values) - set(FACTORS)
    missing_keys = set(FACTORS) - set(values)
    if unknown or missing_keys:
        raise ValueError(f"factor keys mismatch; unknown={sorted(unknown)}, missing={sorted(missing_keys)}")
    observed_weight = 0
    weighted_points = 0.0
    observed, missing = {}, []
    for key, factor in FACTORS.items():
        value = values[key]
        if value is None:
            missing.append(key)
            continue
        if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 4:
            raise ValueError(f"{key} must be integer 0..4 or null")
        observed_weight += factor["weight"]
        contribution = factor["weight"] * value / 4
        weighted_points += contribution
        observed[key] = {"score": value, "weight": factor["weight"], "weighted_points": round(contribution, 4)}
    coverage = observed_weight
    index = round(100 * weighted_points / observed_weight, 2) if observed_weight else None
    return {
        "exhibit_id": record.get("exhibit_id"),
        "proposition_id": record.get("proposition_id"),
        "rubric_id": WEIGHTS["rubric_id"],
        "rubric_version": WEIGHTS["rubric_version"],
        "status": "illustrative_unvalidated",
        "triage_index": index if coverage >= WEIGHTS["aggregation"]["minimum_coverage_for_display"] else None,
        "computed_index_below_coverage_threshold": index if coverage < WEIGHTS["aggregation"]["minimum_coverage_for_display"] else None,
        "coverage_percent": coverage,
        "observed_weight": observed_weight,
        "missing_factors": missing,
        "factor_detail": observed,
        "legal_gate_status": record.get("legal_gate_status", {}),
        "interpretation": "Descriptive review-prioritization index only. Not an admissibility probability, truth probability, credibility finding, or legal conclusion."
    }

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", help="path to one JSON exhibit assessment record")
    args = parser.parse_args()
    try:
        record = json.loads(Path(args.record).read_text(encoding="utf-8"))
        print(json.dumps(score(record), indent=2, ensure_ascii=False))
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
