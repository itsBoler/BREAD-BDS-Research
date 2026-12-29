#!/usr/bin/env python3
"""Check same-run determinism for R2 synthetic ELF triage outputs."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def differences(first: Any, second: Any, path: str = "") -> list[str]:
    found: list[str] = []
    if type(first) is not type(second):
        return [f"{path}: type {type(first).__name__} != {type(second).__name__}"]
    if isinstance(first, dict):
        for key in sorted(set(first) | set(second)):
            child = f"{path}.{key}" if path else key
            if key not in first:
                found.append(f"{child}: missing from first run")
            elif key not in second:
                found.append(f"{child}: missing from second run")
            else:
                found.extend(differences(first[key], second[key], child))
        return found
    if isinstance(first, list):
        if len(first) != len(second):
            found.append(f"{path}: length {len(first)} != {len(second)}")
        for index, (left, right) in enumerate(zip(first, second)):
            found.extend(differences(left, right, f"{path}[{index}]"))
        return found
    if first != second:
        found.append(f"{path}: {first!r} != {second!r}")
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--first", type=Path, required=True)
    parser.add_argument("--second", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)

    fixtures = {
        "unstripped": "triage-unstripped.json",
        "stripped": "triage-stripped.json",
    }
    report: dict[str, Any] = {
        "checked": True,
        "passed": True,
        "fixtures": {},
    }

    for label, filename in fixtures.items():
        first = json.loads((args.first / filename).read_text(encoding="utf-8"))
        second = json.loads((args.second / filename).read_text(encoding="utf-8"))
        sha_equal = first["binary"]["sha256"] == second["binary"]["sha256"]
        semantic_diffs = differences(
            {
                "binary": {
                    "size_bytes": first["binary"]["size_bytes"],
                    "sha256": first["binary"]["sha256"],
                },
                "observations": first["observations"],
                "limitations": first["limitations"],
            },
            {
                "binary": {
                    "size_bytes": second["binary"]["size_bytes"],
                    "sha256": second["binary"]["sha256"],
                },
                "observations": second["observations"],
                "limitations": second["limitations"],
            },
        )
        fixture_report = {
            "sha256_equal": sha_equal,
            "semantic_fields_equal": not semantic_diffs,
            "differences": semantic_diffs,
        }
        report["fixtures"][label] = fixture_report
        if not sha_equal or semantic_diffs:
            report["passed"] = False

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    if report["passed"]:
        print("OK: same-run triage hashes and semantic fields are identical")
        return 0
    print("FAIL: same-run triage determinism check failed")
    for label, fixture in report["fixtures"].items():
        if not fixture["sha256_equal"]:
            print(f"  - {label}: SHA-256 differs")
        for difference in fixture["differences"]:
            print(f"  - {label}: {difference}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
