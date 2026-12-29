#!/usr/bin/env python3
"""Check R2 section 5.4 manifest fields and fixture assertions."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

EXPECTED_ARTIFACTS = {
    "REPORT.md",
    "manifest.json",
    "metadata/triage-unstripped.json",
    "metadata/triage-stripped.json",
}
REQUIRED_TOOLS = {"gcc", "readelf", "objdump", "nm", "strings", "file", "sha256sum", "python"}
REQUIRED_OBSERVATION_FIELDS = {
    "format",
    "elf_class",
    "endianness",
    "architecture",
    "build_id",
    "program_header_count",
    "section_header_count",
    "dynamic_imports",
    "symtab_present",
    "string_sample",
}


def check_manifest_fields(manifest: dict[str, Any], reports_dir: Path) -> list[str]:
    errors: list[str] = []

    repository = manifest.get("repository")
    if not isinstance(repository, dict):
        errors.append("manifest.repository is required by R2 section 5.4")
    else:
        for field in (
            "commit_sha",
            "head_sha",
            "event_name",
            "workflow",
            "run_id",
            "run_attempt",
        ):
            if field not in repository:
                errors.append(f"manifest.repository.{field} is required")
        for field in ("commit_sha", "head_sha"):
            if not re.fullmatch(r"[0-9a-f]{7,40}", str(repository.get(field, ""))):
                errors.append(
                    f"manifest.repository.{field} must be 7-40 lowercase hex characters"
                )
        for field in ("event_name", "workflow", "run_id"):
            if not isinstance(repository.get(field), str) or not repository.get(field):
                errors.append(f"manifest.repository.{field} must be a non-empty string")
        if not isinstance(repository.get("run_attempt"), int) or repository.get("run_attempt", 0) < 1:
            errors.append("manifest.repository.run_attempt must be an integer >= 1")

    runner = manifest.get("runner")
    if not isinstance(runner, dict):
        errors.append("manifest.runner is required by R2 section 5.4")
    else:
        for field in ("label", "os", "architecture", "cpu_count", "memory", "disk"):
            if field not in runner:
                errors.append(f"manifest.runner.{field} is required")
        for field in ("label", "os", "architecture", "memory", "disk"):
            if not isinstance(runner.get(field), str) or not runner.get(field):
                errors.append(f"manifest.runner.{field} must be a non-empty string")
            elif field in {"memory", "disk"} and runner.get(field, "").strip().lower().startswith("unknown"):
                errors.append(f"manifest.runner.{field} must not be unknown")
        if not isinstance(runner.get("cpu_count"), int) or runner.get("cpu_count", 0) < 1:
            errors.append("manifest.runner.cpu_count must be an integer >= 1")

    target = manifest.get("target")
    if not isinstance(target, dict):
        errors.append("manifest.target is required")
    else:
        for field in ("binary_sha256", "stripped_binary_sha256"):
            if not re.fullmatch(r"[0-9a-f]{64}", str(target.get(field, ""))):
                errors.append(f"manifest.target.{field} must be 64 lowercase hex characters")

    toolchain = manifest.get("toolchain")
    if not isinstance(toolchain, dict):
        errors.append("manifest.toolchain is required")
    else:
        tools = toolchain.get("tools")
        if not isinstance(tools, dict):
            errors.append("manifest.toolchain.tools is required")
        else:
            for tool in sorted(REQUIRED_TOOLS):
                if not isinstance(tools.get(tool), str) or not tools.get(tool):
                    errors.append(f"manifest.toolchain.tools.{tool} must record a version")
        actions = toolchain.get("actions")
        if not isinstance(actions, dict):
            errors.append("manifest.toolchain.actions is required")
        else:
            for action in (
                "actions/checkout",
                "actions/setup-python",
                "actions/upload-artifact",
            ):
                if not re.fullmatch(r"[0-9a-f]{40}", str(actions.get(action, ""))):
                    errors.append(f"manifest.toolchain.actions.{action} must be a 40-hex SHA")

    artifacts = manifest.get("artifacts")
    if not isinstance(artifacts, list):
        errors.append("manifest.artifacts is required by R2 section 5.4")
    else:
        names = [entry.get("name") for entry in artifacts if isinstance(entry, dict)]
        if len(names) != len(artifacts):
            errors.append("manifest.artifacts entries must all be objects")
        if sorted(names) != sorted(EXPECTED_ARTIFACTS):
            errors.append(
                "manifest.artifacts must list exactly: "
                + ", ".join(sorted(EXPECTED_ARTIFACTS))
            )
        for entry in artifacts:
            if not isinstance(entry, dict):
                continue
            name = entry.get("name")
            path = reports_dir / name if isinstance(name, str) else None
            if path is None or not path.is_file():
                errors.append(f"manifest artifact missing on disk: {name}")
                continue
            if entry.get("size_bytes") != path.stat().st_size:
                errors.append(f"manifest artifact size mismatch: {name}")
            if name != "manifest.json":
                expected_sha = hashlib.sha256(path.read_bytes()).hexdigest()
                if entry.get("sha256") != expected_sha:
                    errors.append(f"manifest artifact sha256 mismatch: {name}")

    observations = manifest.get("observations")
    if not isinstance(observations, dict):
        errors.append("manifest.observations is required")
    else:
        if observations.get("synthetic_fixture_only") is not True:
            errors.append("manifest.observations.synthetic_fixture_only must be true")
        determinism = observations.get("determinism")
        if not isinstance(determinism, dict):
            errors.append("manifest.observations.determinism is required")
        else:
            if determinism.get("checked") is not True or determinism.get("passed") is not True:
                errors.append("same-run determinism check must be checked and passed")
            fixtures = determinism.get("fixtures")
            if not isinstance(fixtures, dict):
                errors.append("manifest.observations.determinism.fixtures is required")
            else:
                for label in ("unstripped", "stripped"):
                    result = fixtures.get(label)
                    if not isinstance(result, dict) or not (
                        result.get("sha256_equal") is True
                        and result.get("semantic_fields_equal") is True
                    ):
                        errors.append(f"determinism check did not pass for {label}")

        resources = observations.get("resources")
        if not isinstance(resources, dict):
            errors.append("manifest.observations.resources is required")
        else:
            for field in ("job_wall_time_seconds", "working_disk_bytes", "output_size_bytes"):
                if not isinstance(resources.get(field), int) or resources.get(field, -1) < 0:
                    errors.append(f"manifest.observations.resources.{field} must be an integer >= 0")
            for field in ("job_started_at", "job_measured_at"):
                if not isinstance(resources.get(field), str) or not resources.get(field):
                    errors.append(f"manifest.observations.resources.{field} must be a non-empty string")
            if resources.get("working_disk_bytes", 0) <= 0:
                errors.append("manifest.observations.resources.working_disk_bytes must be positive")
            if resources.get("output_size_bytes", 0) <= 0:
                errors.append("manifest.observations.resources.output_size_bytes must be positive")

        for label in ("unstripped", "stripped"):
            fixture = observations.get(label)
            if not isinstance(fixture, dict):
                errors.append(f"manifest.observations.{label} is required")
                continue
            missing = sorted(REQUIRED_OBSERVATION_FIELDS - set(fixture))
            if missing:
                errors.append(
                    f"manifest.observations.{label} missing fields: {', '.join(missing)}"
                )

    return errors


def check_artifacts(reports_dir: Path) -> list[str]:
    errors: list[str] = []
    actual_files = {
        path.relative_to(reports_dir).as_posix()
        for path in reports_dir.rglob("*")
        if path.is_file()
    }
    if actual_files != EXPECTED_ARTIFACTS:
        errors.append(
            "reports directory must contain exactly the four allowlisted files; found: "
            + ", ".join(sorted(actual_files))
        )

    total_size = 0
    for path in sorted(reports_dir.rglob("*")):
        if not path.is_file():
            continue
        data = path.read_bytes()
        total_size += len(data)
        if data.startswith(b"\x7fELF"):
            errors.append(f"artifact contains ELF magic: {path.relative_to(reports_dir)}")
    if total_size > 1_048_576:
        errors.append(f"artifact output exceeds 1 MiB budget: {total_size} bytes")
    return errors


def check_fixture_assertions(reports_dir: Path, manifest: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    triage_records: dict[str, dict[str, Any]] = {}
    for label, expected_symtab in (("unstripped", True), ("stripped", False)):
        path = reports_dir / "metadata" / f"triage-{label}.json"
        if not path.is_file():
            errors.append(f"missing triage output: {path}")
            continue
        triage = json.loads(path.read_text(encoding="utf-8"))
        triage_records[label] = triage
        observations = triage.get("observations", {})
        if observations.get("symtab_present") is not expected_symtab:
            errors.append(
                f"{label} fixture symtab_present must be {expected_symtab}"
            )
        symbols = observations.get("symbols", {})
        expected_symbols = expected_symtab
        for symbol in ("has_add_values", "has_main"):
            if symbols.get(symbol) is not expected_symbols:
                errors.append(
                    f"{label} fixture {symbol} must be {expected_symbols}"
                )
        if expected_symtab:
            if symbols.get("has_add_values") is not True or symbols.get("has_main") is not True:
                errors.append("unstripped fixture must report add_values and main")

    target = manifest.get("target", {})
    if "unstripped" in triage_records:
        if target.get("binary_sha256") != triage_records["unstripped"]["binary"]["sha256"]:
            errors.append("manifest.target.binary_sha256 must match unstripped fixture")
    if "stripped" in triage_records:
        if target.get("stripped_binary_sha256") != triage_records["stripped"]["binary"]["sha256"]:
            errors.append("manifest.target.stripped_binary_sha256 must match stripped fixture")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports-dir", type=Path, default=Path("reports"))
    args = parser.parse_args(argv)

    manifest_path = args.reports_dir / "manifest.json"
    if not manifest_path.is_file():
        print(f"FAIL: missing {manifest_path}", file=sys.stderr)
        return 1

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        print(f"FAIL: invalid manifest JSON: {error}", file=sys.stderr)
        return 1

    errors = []
    errors.extend(check_manifest_fields(manifest, args.reports_dir))
    errors.extend(check_artifacts(args.reports_dir))
    errors.extend(check_fixture_assertions(args.reports_dir, manifest))

    if errors:
        print("FAIL: R2 output checks failed")
        for error in errors:
            print(f"  - {error}")
        return 1
    print("OK: R2 manifest fields, allowlisted artifacts, and fixture assertions pass")
    return 0


if __name__ == "__main__":
    sys.exit(main())
