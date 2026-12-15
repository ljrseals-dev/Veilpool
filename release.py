#!/usr/bin/env python3
"""Update package semantic version metadata; does not create Git tags."""
from __future__ import annotations
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SEMVER = re.compile(r"^(0|[1-9]\\d*)\\.(0|[1-9]\\d*)\\.(0|[1-9]\\d*)$")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if not SEMVER.fullmatch(args.version):
        print("FAIL: version must be semantic version x.y.z", file=sys.stderr)
        return 1
    manifest_path = ROOT / "PACKAGE-MANIFEST.json"
    changelog_path = ROOT / "CHANGELOG.md"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    old = manifest.get("version")
    if old == args.version:
        print(f"FAIL: package is already at {args.version}", file=sys.stderr)
        return 1
    manifest["version"] = args.version
    changelog = changelog_path.read_text(encoding="utf-8")
    entry = f"## [{args.version}] — release\\n\\n### Changed\\n- Package release version set to {args.version}.\\n\\n"
    if "## [Unreleased]" in changelog:
        changelog = changelog.replace("## [Unreleased]", "## [Unreleased]\\n\\n" + entry, 1)
    else:
        changelog = entry + changelog
    print(f"PACKAGE-MANIFEST.json: {old} -> {args.version}")
    print(f"CHANGELOG.md: prepend {args.version}")
    if args.dry_run:
        print("DRY RUN: no files changed")
        return 0
    tmp_manifest = manifest_path.with_suffix(".json.tmp")
    tmp_manifest.write_text(json.dumps(manifest, indent=2) + "\\n", encoding="utf-8")
    tmp_manifest.replace(manifest_path)
    tmp_changelog = changelog_path.with_suffix(".md.tmp")
    tmp_changelog.write_text(changelog, encoding="utf-8")
    tmp_changelog.replace(changelog_path)
    print("Package metadata updated. Run make all before committing or tagging.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
