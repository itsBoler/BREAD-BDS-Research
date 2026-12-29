#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -ne 3 ]; then
    echo "usage: triage_elf.sh BINARY OUTPUT_JSON LABEL" >&2
    exit 2
fi

binary="$1"
output="$2"
label="$3"
mkdir -p "$(dirname "$output")"

python3 - "$binary" "$output" "$label" <<'PY'
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

binary = Path(sys.argv[1])
output = Path(sys.argv[2])
label = sys.argv[3]

if not binary.is_file():
    raise SystemExit(f"binary not found: {binary}")

raw = binary.read_bytes()
sha256 = hashlib.sha256(raw).hexdigest()


def run(command, cwd=None):
    return subprocess.run(command, text=True, capture_output=True, cwd=cwd)


def stdout_lines(command, cwd=None):
    proc = run(command, cwd=cwd)
    if proc.returncode != 0:
        raise SystemExit(
            f"command failed ({proc.returncode}): {' '.join(command)}\n{proc.stderr}"
        )
    return proc.stdout.splitlines()


file_proc = run(["file", "-b", str(binary)])
if file_proc.returncode != 0:
    raise SystemExit(f"file failed: {file_proc.stderr.strip()}")
file_description = file_proc.stdout.strip()

header_fields = {}
for line in stdout_lines(["readelf", "-h", str(binary)]):
    match = re.match(r"^\s*([^:]+?):\s*(.+?)\s*$", line)
    if match:
        header_fields[match.group(1).strip()] = match.group(2).strip()

data_description = header_fields.get("Data", "")
if "little endian" in data_description:
    endianness = "little"
elif "big endian" in data_description:
    endianness = "big"
else:
    endianness = data_description

machine = header_fields.get("Machine", "")
architecture = {
    "Advanced Micro Devices X86-64": "x86_64",
    "AArch64": "aarch64",
    "Intel 80386": "x86",
}.get(machine, machine.lower())

section_lines = stdout_lines(["readelf", "-S", "-W", str(binary)])
symtab_present = any(re.search(r"\.symtab\b", line) for line in section_lines)

note_lines = stdout_lines(["readelf", "-n", str(binary)])
build_id = None
for line in note_lines:
    match = re.search(r"Build ID:\s*([0-9a-fA-F]+)", line)
    if match:
        build_id = match.group(1).lower()
        break

dynamic_libraries = []
dynamic_proc = run(["readelf", "-d", "-W", str(binary)])
if dynamic_proc.returncode == 0:
    for line in dynamic_proc.stdout.splitlines():
        match = re.search(r"Shared library:\s*\[([^\]]+)\]", line)
        if match:
            dynamic_libraries.append(match.group(1))
dynamic_libraries = sorted(set(dynamic_libraries))

dynamic_imports = []
dynsym_proc = run(["readelf", "--dyn-syms", "-W", str(binary)])
if dynsym_proc.returncode == 0:
    for line in dynsym_proc.stdout.splitlines():
        parts = line.split()
        if len(parts) >= 8 and parts[6] == "UND":
            name = parts[7].split("@", 1)[0]
            if name:
                dynamic_imports.append(name)
dynamic_imports = sorted(set(dynamic_imports))

symbol_names = []
nm_proc = run(["nm", "-P", str(binary)])
if nm_proc.returncode == 0:
    for line in nm_proc.stdout.splitlines():
        parts = line.split()
        if parts:
            symbol_names.append(parts[0])
symbol_names = sorted(set(symbol_names))
symbol_limit = 50

string_lines = stdout_lines(["strings", "-n", "4", str(binary)])
string_limit = 200
string_samples = [line[:200] for line in string_lines[:string_limit]]

include_disassembly = os.environ.get("INCLUDE_FULL_DISASSEMBLY") == "1"
disassembly = {
    "included": include_disassembly,
    "command": "objdump -d --demangle",
}
if include_disassembly:
    disassembly_lines = stdout_lines(
        ["objdump", "-d", "--demangle", binary.name],
        cwd=binary.parent,
    )
    disassembly["line_count"] = len(disassembly_lines)
    disassembly["text"] = "\n".join(disassembly_lines)
    disassembly["limitation"] = (
        "Full disassembly is permitted only for the harmless synthetic fixture; "
        "do not carry this behavior into BDS triage."
    )
else:
    disassembly["reason"] = "Full disassembly disabled; synthetic-only allowance not active."

limitations = [
    "Synthetic fixture only; no BDS binary or behavioral claim.",
    "Generated ELF bytes can vary with compiler and runner image.",
]
if not symtab_present:
    limitations.append("No .symtab section is present; static symbol names are unavailable.")
if include_disassembly:
    limitations.append(
        "Full disassembly is included for the synthetic fixture only and must not be generalized to BDS."
    )

observations = {
    "format": "ELF",
    "file_description": file_description,
    "elf_class": header_fields.get("Class"),
    "endianness": endianness,
    "architecture": architecture,
    "machine": machine,
    "elf_type": header_fields.get("Type", "").split(" (", 1)[0],
    "entry_point": header_fields.get("Entry point address"),
    "build_id": build_id,
    "program_header_count": int(header_fields.get("Number of program headers", 0)),
    "section_header_count": int(header_fields.get("Number of section headers", 0)),
    "symtab_present": symtab_present,
    "symbols": {
        "count": len(symbol_names),
        "has_add_values": "add_values" in symbol_names,
        "has_main": "main" in symbol_names,
        "sample": symbol_names[:symbol_limit],
        "sample_truncated": len(symbol_names) > symbol_limit,
    },
    "dynamic_libraries": dynamic_libraries,
    "dynamic_imports": dynamic_imports,
    "string_sample": {
        "min_length": 4,
        "limit": string_limit,
        "total_before_limit": len(string_lines),
        "truncated": len(string_lines) > string_limit,
        "samples": string_samples,
    },
    "disassembly": disassembly,
}

result = {
    "schema_version": "1.0",
    "label": label,
    "binary": {
        "name": binary.name,
        "size_bytes": len(raw),
        "sha256": sha256,
    },
    "observations": observations,
    "limitations": limitations,
}

output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(f"triage {label}: {binary.name} sha256={sha256} symtab={symtab_present}")
PY
