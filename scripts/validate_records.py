#!/usr/bin/env python3
"""Validate BREAD Research evidence records against JSON schemas and semantic rules."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_FILES = {
    "experiment": ROOT / "schemas" / "experiment.schema.json",
    "finding": ROOT / "schemas" / "finding.schema.json",
    "binary-manifest": ROOT / "schemas" / "binary-manifest.schema.json",
}

BEHAVIORAL_EVIDENCE_GROUPS = {
    "runtime_observation": "runtime_observation",
    "behavior_pack": "dump",
    "bds_dump": "dump",
    "binary_analysis": "binary_analysis",
    "differential_test": "differential_test",
}

TOOL_FAMILIES = {
    "readelf": "binutils",
    "objdump": "binutils",
    "nm": "binutils",
    "radare2": "radare2",
    "r2": "radare2",
    "ghidra": "ghidra",
    "ghidra-headless": "ghidra",
    "llvm-readelf": "llvm",
    "llvm-objdump": "llvm",
}

KNOWN_TOOL_FAMILIES = frozenset(TOOL_FAMILIES.values())

DATE_TIME_RE = re.compile(
    r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
    r"(?:\.[0-9]+)?(?:Z|[+-][0-9]{2}:[0-9]{2})$"
)


@lru_cache(maxsize=None)
def load_schema(schema_name: str) -> dict[str, Any]:
    if schema_name not in SCHEMA_FILES:
        raise ValueError(f"unknown schema: {schema_name}")
    with SCHEMA_FILES[schema_name].open(encoding="utf-8") as handle:
        return json.load(handle)


def _path_string(path: Any) -> str:
    parts = ["$"]
    for part in path:
        if isinstance(part, int):
            parts.append(f"[{part}]")
        else:
            parts.append(f".{part}")
    return "".join(parts)


def _valid_datetime(value: Any) -> bool:
    if not isinstance(value, str) or not DATE_TIME_RE.match(value):
        return False
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return True


def semantic_errors(record: dict[str, Any], schema_name: str) -> list[str]:
    """Rules that standard JSON Schema cannot express cleanly."""
    if schema_name not in {"experiment", "finding"}:
        return []

    errors: list[str] = []
    domain = record.get("evidence_domain")
    confidence = record.get("confidence")
    repetitions = record.get("repetitions")
    methods = record.get("methods")
    claim_type = record.get("claim_type")

    if claim_type in {"question", "hypothesis"} and confidence != "UNVERIFIED":
        errors.append(
            "question and hypothesis claims may only use UNVERIFIED confidence"
        )

    if (
        domain == "behavioral"
        and confidence in {"REPEATED", "CROSS_VALIDATED", "VERIFIED"}
        and isinstance(repetitions, int)
        and repetitions < 3
    ):
        errors.append(
            "behavioral REPEATED/CROSS_VALIDATED/VERIFIED requires at least 3 repetitions"
        )

    for method in methods if isinstance(methods, list) else []:
        if not isinstance(method, dict):
            continue
        is_static_method = (
            domain == "static_binary"
            or method.get("evidence_type") == "binary_analysis"
        )
        if not is_static_method:
            continue
        tool_name = str(method.get("tool", "")).strip().lower()
        declared_family = method.get("tool_family")
        expected_family = TOOL_FAMILIES.get(tool_name)
        if expected_family is not None:
            if declared_family != expected_family:
                errors.append(
                    f"static method tool {tool_name!r} has declared tool_family "
                    f"{declared_family!r}, but known tool maps to {expected_family!r}"
                )
        elif declared_family != "other":
            errors.append(
                f"static method unknown tool {tool_name!r} must declare tool_family 'other'"
            )

    if confidence in {"CROSS_VALIDATED", "VERIFIED"}:
        independent_methods = [
            method
            for method in (methods if isinstance(methods, list) else [])
            if isinstance(method, dict)
            and method.get("independent") is True
            and method.get("evidence_type") != "community_reference"
        ]
        if domain == "behavioral":
            evidence_groups = {
                BEHAVIORAL_EVIDENCE_GROUPS.get(method.get("evidence_type"))
                for method in independent_methods
                if method.get("evidence_type") in BEHAVIORAL_EVIDENCE_GROUPS
            }
            evidence_groups.discard(None)
            if len(evidence_groups) < 2:
                errors.append(
                    "behavioral CROSS_VALIDATED/VERIFIED requires two independent methods "
                    "from different non-community evidence groups "
                    "(behavior_pack and bds_dump count as one)"
                )
        elif domain == "static_binary":
            qualifying_static_methods = [
                method
                for method in independent_methods
                if method.get("tool_family") in KNOWN_TOOL_FAMILIES
            ]
            tool_families = {
                method.get("tool_family")
                for method in qualifying_static_methods
            }
            if len(tool_families) < 2:
                errors.append(
                    "static_binary CROSS_VALIDATED/VERIFIED requires two independent methods "
                    "from distinct known tool_family values"
                )
            if confidence == "VERIFIED" and not any(
                method.get("decompiler") is False
                for method in qualifying_static_methods
            ):
                errors.append(
                    "static_binary VERIFIED requires at least one independent "
                    "non-decompiler method from a known tool family"
                )

    bread_comparison = record.get("bread_comparison")
    if isinstance(bread_comparison, dict):
        status = bread_comparison.get("status")
        scope = bread_comparison.get("scope")
        if status != "not_compared" and not (
            isinstance(scope, str) and scope.strip()
        ):
            errors.append(
                "bread_comparison.scope must be a non-empty string when status is not not_compared"
            )

    owner_promotion = record.get("owner_promotion")
    if isinstance(owner_promotion, dict) and "promoted_at" in owner_promotion:
        if not _valid_datetime(owner_promotion.get("promoted_at")):
            errors.append("owner_promotion.promoted_at must be an ISO-8601 date-time")

    return errors


def validate_record(record: dict[str, Any], schema_name: str) -> list[str]:
    schema = load_schema(schema_name)
    validator = Draft202012Validator(
        schema,
        format_checker=FormatChecker(),
    )
    schema_errors = sorted(
        validator.iter_errors(record),
        key=lambda error: (list(error.absolute_path), error.message),
    )
    messages = [
        f"{_path_string(error.absolute_path)}: {error.message}"
        for error in schema_errors
    ]
    messages.extend(semantic_errors(record, schema_name))
    return messages


def validate_file(path: Path, schema_name: str) -> list[str]:
    try:
        with path.open(encoding="utf-8") as handle:
            record = json.load(handle)
    except json.JSONDecodeError as error:
        return [f"invalid JSON: {error}"]
    if not isinstance(record, dict):
        return ["record must be a JSON object"]
    return validate_record(record, schema_name)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--schema",
        choices=sorted(SCHEMA_FILES),
        required=True,
        help="Schema to validate against",
    )
    parser.add_argument("records", nargs="+", type=Path, help="JSON record files")
    args = parser.parse_args(argv)

    failed = False
    for path in args.records:
        errors = validate_file(path, args.schema)
        if errors:
            failed = True
            print(f"FAIL {path}")
            for error in errors:
                print(f"  - {error}")
        else:
            print(f"OK   {path}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
