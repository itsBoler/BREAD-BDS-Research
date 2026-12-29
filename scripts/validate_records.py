#!/usr/bin/env python3
"""Validate BREAD Research evidence records against JSON schemas and semantic rules."""

from __future__ import annotations

import argparse
import json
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
    if not isinstance(value, str):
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

    if (
        domain == "behavioral"
        and confidence in {"REPEATED", "CROSS_VALIDATED", "VERIFIED"}
        and isinstance(repetitions, int)
        and repetitions < 3
    ):
        errors.append(
            "behavioral REPEATED/CROSS_VALIDATED/VERIFIED requires at least 3 repetitions"
        )

    if confidence in {"CROSS_VALIDATED", "VERIFIED"}:
        independent_methods = [
            method
            for method in (methods if isinstance(methods, list) else [])
            if isinstance(method, dict) and method.get("independent") is True
        ]
        if domain == "behavioral":
            evidence_types = {
                method.get("evidence_type")
                for method in independent_methods
                if isinstance(method.get("evidence_type"), str)
            }
            if len(evidence_types) < 2:
                errors.append(
                    "behavioral CROSS_VALIDATED/VERIFIED requires two independent methods "
                    "with different evidence_type values"
                )
        elif domain == "static_binary":
            tools = {
                str(method.get("tool", "")).strip().lower()
                for method in independent_methods
                if str(method.get("tool", "")).strip()
            }
            if len(tools) < 2:
                errors.append(
                    "static_binary CROSS_VALIDATED/VERIFIED requires two independent methods "
                    "from distinct tools"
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
