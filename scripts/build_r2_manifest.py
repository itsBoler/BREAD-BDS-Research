#!/usr/bin/env python3
"""Build the R2 REPORT.md and manifest.json from environment and triage JSON."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
from pathlib import Path
from typing import Any

EXPECTED_ARTIFACTS = [
    "REPORT.md",
    "manifest.json",
    "metadata/triage-unstripped.json",
    "metadata/triage-stripped.json",
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def observation_summary(triage: dict[str, Any]) -> dict[str, Any]:
    observations = copy.deepcopy(triage["observations"])
    disassembly = observations.get("disassembly")
    if isinstance(disassembly, dict) and "text" in disassembly:
        disassembly.pop("text")
        disassembly["text_omitted_from_manifest"] = True
    return observations


def build_report(environment: dict[str, Any], unstripped: dict[str, Any], stripped: dict[str, Any]) -> str:
    runner = environment["runner"]
    tools = environment["toolchain"]["tools"]
    actions = environment["toolchain"]["actions"]
    repo = environment["repository"]

    def fixture_rows(triage: dict[str, Any]) -> list[str]:
        obs = triage["observations"]
        symbols = obs["symbols"]
        return [
            f"- Label: `{triage['label']}`",
            f"- SHA-256: `{triage['binary']['sha256']}`",
            f"- Size: `{triage['binary']['size_bytes']}` bytes",
            f"- File: `{obs['file_description']}`",
            f"- ELF class / endianness / architecture: `{obs['elf_class']}` / `{obs['endianness']}` / `{obs['architecture']}`",
            f"- Build ID: `{obs['build_id']}`",
            f"- Program / section headers: `{obs['program_header_count']}` / `{obs['section_header_count']}`",
            f"- `.symtab` present: `{obs['symtab_present']}`",
            f"- Symbols `add_values` / `main`: `{symbols['has_add_values']}` / `{symbols['has_main']}`",
            f"- Dynamic imports: `{', '.join(obs['dynamic_imports']) or '(none)'}`",
            f"- String sample: `{len(obs['string_sample']['samples'])}` of `{obs['string_sample']['total_before_limit']}` lines (limit `{obs['string_sample']['limit']}`)",
            f"- Full disassembly included: `{obs['disassembly']['included']}`",
        ]

    lines = [
        "# R2 ELF Triage Dry Run",
        "",
        "**Synthetic fixture only — no BDS binary was downloaded or analyzed.**",
        "",
        f"- Analysis ID: `elf-triage-dry-run-{repo['run_id']}`",
        f"- Commit SHA: `{repo['commit_sha']}`",
        f"- Workflow: `{repo['workflow']}`",
        f"- Run ID / attempt: `{repo['run_id']}` / `{repo['run_attempt']}`",
        f"- Timestamp: `{environment['timestamp']}`",
        "",
        "## Runner",
        "",
        f"- Label: `{runner['label']}`",
        f"- OS / architecture: `{runner['os']}` / `{runner['architecture']}`",
        f"- CPUs: `{runner['cpu_count']}`",
        f"- Memory: `{runner['memory']}`",
        f"- Disk: `{runner['disk']}`",
        "",
        "## Toolchain",
        "",
    ]
    for name, version in tools.items():
        lines.append(f"- `{name}`: `{version}`")
    for name, action_sha in actions.items():
        lines.append(f"- `{name}`: `{action_sha}`")
    lines += [
        "",
        "## Fixture observations",
        "",
        "### Unstripped",
        "",
        *fixture_rows(unstripped),
        "",
        "### Stripped",
        "",
        *fixture_rows(stripped),
        "",
        "## Limitations",
        "",
        "- Synthetic fixture only; no BDS binary or behavioral claim.",
        "- Generated ELF bytes can vary with compiler and runner image.",
        "- Full disassembly is included only for this harmless synthetic fixture and must not be carried over to BDS triage.",
        "- Artifact retention is 7 days; this report and the manifest are the review artifacts.",
        "",
        "## Artifact allowlist",
        "",
        "- `REPORT.md`",
        "- `manifest.json`",
        "- `metadata/triage-unstripped.json`",
        "- `metadata/triage-stripped.json`",
        "",
    ]
    return "\n".join(lines)


def build_manifest(
    environment: dict[str, Any],
    unstripped: dict[str, Any],
    stripped: dict[str, Any],
) -> dict[str, Any]:
    repo = environment["repository"]
    return {
        "schema_version": "1.0",
        "analysis_id": f"elf-triage-dry-run-{repo['run_id']}",
        "experiment_id": "elf-triage-dry-run",
        "target": {
            "bds_version": "N/A",
            "bds_build": "N/A",
            "platform": "linux",
            "architecture": unstripped["observations"]["architecture"],
            "binary_sha256": unstripped["binary"]["sha256"],
            "binary_size_bytes": unstripped["binary"]["size_bytes"],
        },
        "repository": {
            "commit_sha": repo["commit_sha"],
            "workflow": repo["workflow"],
            "run_id": repo["run_id"],
            "run_attempt": repo["run_attempt"],
        },
        "runner": {
            "label": environment["runner"]["label"],
            "os": environment["runner"]["os"],
            "architecture": environment["runner"]["architecture"],
            "cpu_count": environment["runner"]["cpu_count"],
            "memory": environment["runner"]["memory"],
            "disk": environment["runner"]["disk"],
        },
        "toolchain": environment["toolchain"],
        "methodology": (
            "Compile tests/fixtures/elf_probe.c with gcc -O0 -g -fno-inline; "
            "create a stripped copy with strip; run file/readelf/nm/strings/sha256sum "
            "triage on both copies; run full objdump disassembly only for the synthetic "
            "fixture in this workflow."
        ),
        "observations": {
            "synthetic_fixture_only": True,
            "unstripped": observation_summary(unstripped),
            "stripped": observation_summary(stripped),
        },
        "limitations": [
            "Synthetic ELF fixture only; no BDS binary was downloaded or analyzed.",
            "Generated ELF bytes vary with compiler and runner image; compare semantic fields, not cross-image binary identity.",
            "Full disassembly is permitted only for the synthetic fixture and must not be carried over to BDS triage.",
            "No BDS behavior, binary format, or compatibility claim is made.",
        ],
        "provenance": ["binary_analysis"],
        "artifacts": [],
    }


def artifact_entries(reports_dir: Path) -> list[dict[str, Any]]:
    entries = []
    for name in EXPECTED_ARTIFACTS:
        path = reports_dir / name
        if name == "manifest.json":
            entries.append(
                {
                    "name": name,
                    "size_bytes": path.stat().st_size if path.is_file() else 0,
                }
            )
            continue
        if not path.is_file():
            raise SystemExit(f"missing artifact before manifest build: {path}")
        entries.append(
            {
                "name": name,
                "size_bytes": path.stat().st_size,
                "sha256": sha256_file(path),
            }
        )
    return entries


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--environment", type=Path, required=True)
    parser.add_argument("--reports-dir", type=Path, required=True)
    args = parser.parse_args()

    environment = json.loads(args.environment.read_text(encoding="utf-8"))
    reports_dir = args.reports_dir
    unstripped_path = reports_dir / "metadata" / "triage-unstripped.json"
    stripped_path = reports_dir / "metadata" / "triage-stripped.json"
    unstripped = json.loads(unstripped_path.read_text(encoding="utf-8"))
    stripped = json.loads(stripped_path.read_text(encoding="utf-8"))

    report_path = reports_dir / "REPORT.md"
    report_path.write_text(
        build_report(environment, unstripped, stripped),
        encoding="utf-8",
    )

    manifest = build_manifest(environment, unstripped, stripped)
    entries = artifact_entries(reports_dir)
    manifest_entry = next(entry for entry in entries if entry["name"] == "manifest.json")
    manifest_entry["size_bytes"] = 0
    manifest["artifacts"] = entries
    manifest_path = reports_dir / "manifest.json"

    for _ in range(10):
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        actual_size = manifest_path.stat().st_size
        if manifest_entry["size_bytes"] == actual_size:
            break
        manifest_entry["size_bytes"] = actual_size
    else:
        raise SystemExit("manifest self-size did not converge")

    print(f"wrote {report_path} and {manifest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
