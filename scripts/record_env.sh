#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -ne 1 ]; then
    echo "usage: record_env.sh OUTPUT_JSON" >&2
    exit 2
fi

output="$1"
mkdir -p "$(dirname "$output")"

python3 - "$output" <<'PY'
import json
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

output = Path(sys.argv[1])


def first_line(command):
    try:
        proc = subprocess.run(command, text=True, capture_output=True)
    except FileNotFoundError:
        return None
    text = (proc.stdout or proc.stderr).strip()
    if proc.returncode != 0 or not text:
        return None
    return text.splitlines()[0]


def commit_sha():
    value = os.environ.get("GITHUB_SHA", "").strip()
    if value:
        return value
    try:
        proc = subprocess.run(
            ["git", "rev-parse", "HEAD"], text=True, capture_output=True, check=True
        )
    except Exception:
        return ""
    return proc.stdout.strip()


commit = commit_sha()
event_name = os.environ.get("EVENT_NAME", os.environ.get("GITHUB_EVENT_NAME", "local"))
pull_request_head_sha = os.environ.get("PULL_REQUEST_HEAD_SHA", "").strip()
head_sha = (
    pull_request_head_sha
    if event_name == "pull_request" and pull_request_head_sha
    else commit
)

environment = {
    "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "repository": {
        "commit_sha": commit,
        "head_sha": head_sha,
        "event_name": event_name,
        "workflow": os.environ.get("GITHUB_WORKFLOW", "local"),
        "run_id": os.environ.get("GITHUB_RUN_ID", "local"),
        "run_attempt": max(1, int(os.environ.get("GITHUB_RUN_ATTEMPT", "1") or "1")),
    },
    "runner": {
        "label": os.environ.get("RUNNER_LABEL", "ubuntu-24.04"),
        "os": os.environ.get("RUNNER_OS", platform.system()),
        "architecture": os.environ.get("RUNNER_ARCH", platform.machine()),
        "cpu_count": os.cpu_count() or 1,
        "memory": "unknown",
        "disk": "unknown",
    },
    "toolchain": {
        "tools": {
            "gcc": first_line(["gcc", "--version"]),
            "readelf": first_line(["readelf", "--version"]),
            "objdump": first_line(["objdump", "--version"]),
            "nm": first_line(["nm", "--version"]),
            "strings": first_line(["strings", "--version"]),
            "strip": first_line(["strip", "--version"]),
            "file": first_line(["file", "--version"]),
            "sha256sum": first_line(["sha256sum", "--version"]),
            "python": first_line(["python3", "--version"]),
        },
        "actions": {
            "actions/checkout": os.environ.get("CHECKOUT_ACTION_SHA", ""),
            "actions/setup-python": os.environ.get("SETUP_PYTHON_ACTION_SHA", ""),
            "actions/upload-artifact": os.environ.get("UPLOAD_ARTIFACT_ACTION_SHA", ""),
        },
    },
}

try:
    mem_lines = subprocess.check_output(["free", "-h"], text=True).splitlines()
    mem = next(line for line in mem_lines if line.startswith("Mem:"))
    swap = next((line for line in mem_lines if line.startswith("Swap:")), None)
    mem_cols = mem.split()
    memory = f"{mem_cols[1]} total"
    if swap:
        memory += f"; swap {swap.split()[1]} total"
    environment["runner"]["memory"] = memory
except Exception:
    pass

try:
    workspace = os.environ.get("GITHUB_WORKSPACE", os.getcwd())
    disk_lines = subprocess.check_output(["df", "-Ph", workspace], text=True).splitlines()
    disk_parts = disk_lines[-1].split()
    environment["runner"]["disk"] = (
        f"{disk_parts[1]} total / {disk_parts[3]} available on {disk_parts[5]}"
    )
except Exception:
    pass

output.write_text(json.dumps(environment, indent=2) + "\n", encoding="utf-8")
print(f"recorded environment to {output}")
PY
