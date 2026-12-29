# R0 Runner Smoke Result

- **Result ID:** `R0-RESULT-2026-12-29-01`
- **Status:** Accepted — R0 complete
- **BDS target:** N/A — synthetic ELF fixture only; no BDS binary downloaded or analyzed

## Run metadata

| Field | Value |
|---|---|
| Workflow | `BREAD Research - Runner Smoke` |
| Run URL | https://github.com/itsBoler/BREAD-BDS-Research/actions/runs/52580673734 |
| Run ID | `52580673734` |
| Commit SHA | `44e5a431605cc88ece69a66f85435890ffd6d4cd` |
| Trigger | `workflow_dispatch`, `profile=minimal` |
| Conclusion | `success` |
| Run created | `2026-12-29T17:59:50Z` |
| Run completed | `2026-12-29T18:00:33Z` |
| Report UTC timestamp | `2026-12-29T18:00:28Z` |

## Observed runner

| Resource | Observation |
|---|---|
| Runner | `ubuntu-24.04`, x64, Linux |
| Kernel | `7.0.0-1020-azure` (`x86_64`) |
| CPUs | 4 (Intel Xeon Platinum 8573C) |
| RAM | 15 GiB total reported by `free -h` (16 GB nominal); 3.0 GiB swap |
| Disk | 145 GB total / 85 GB available in the workspace filesystem at report time |

**Disk planning rule:** treat `145 GB total / 85 GB available` as a single run observation, not a guaranteed allocation. Continue to plan against the documented 14 GB budget until runner capacity is re-verified across runs.

## Tool versions observed

| Tool | Version |
|---|---|
| GCC | `13.3.0` |
| GNU readelf (binutils) | `2.42` |
| GNU objdump (binutils) | `2.42` |
| `file` | `5.45` |

The workflow's pinned actions were `actions/checkout` v7.0.1 (`3d3c42e5aac5ba805825da76410c181273ba90b1`) and `actions/upload-artifact` v7.0.2 (`cf430e030ddbb5b0abf93d22962f4752f3646cd9`).

## Fixture observation

- **Format:** ELF 64-bit LSB PIE executable, x86-64, dynamically linked, interpreter `/lib64/ld-linux-x86-64.so.2`
- **Build ID:** `5d3072c0f9c5944c34afefd84afdd81cce8cf1b9`
- **Debug/symbol state:** with debug info, not stripped
- **Selected symbols:** `add_values` (LOCAL FUNC at `0x1149`), `main` (GLOBAL FUNC at `0x1161`)
- **SHA-256:** `3417b51159b67dbeb4328aa1768aeb1344fdb062de725a30b261af7449255426`

## Artifact

- **Name:** `bread-runner-smoke-52580673734`
- **Files (exactly two, both ASCII text):**
  - `runner-report.txt` — 4,266 bytes
  - `elf-probe-report.txt` — 13,716 bytes
- **Retention:** 7 days; download before approximately `2027-01-05`. The artifact is not long-term evidence storage.

## Limitations

- The fixture is a harmless synthetic x64 ELF; this run does not validate BDS format, runtime compatibility, data extraction, or behavioral behavior.
- The observed disk is larger than the documented 14 GB planning budget; keep 14 GB as the budget and do not treat the extra space as guaranteed.
- Tool and runner-image versions can drift; record exact versions for every later run.
- The report does not benchmark Ghidra, radare2, memory pressure, or decompilation time.
- The artifact expires after 7 days; this document and the committed workflow are the durable record.

## Acceptance

The smoke workflow succeeded, both expected reports were downloadable, the artifact contained only the allowlisted `runner-report.txt` and `elf-probe-report.txt`, and both required symbols were present. R0 is complete.
