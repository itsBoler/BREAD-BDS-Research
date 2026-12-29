# R2 ELF Triage Dry Run Result

- **Result ID:** `R2-RESULT-2026-12-29-01`
- **Status:** Complete — synthetic fixture only
- **BDS target:** N/A — no BDS binary was downloaded, opened, or analyzed
- **PR:** https://github.com/itsBoler/BREAD-BDS-Research/pull/2
- **Merge commit SHA:** `2d16190513ccd64aab4788faa10063b1482d6f47`
- **Merged at:** `2026-12-29T18:47:32Z`

## Main-branch workflow runs

Both runs were dispatched from `main` at merge commit `2d16190513ccd64aab4788faa10063b1482d6f47`.

| Field | Run 1 | Run 2 |
|---|---|---|
| Run ID | `52589525268` | `52589689435` |
| URL | https://github.com/itsBoler/BREAD-BDS-Research/actions/runs/52589525268 | https://github.com/itsBoler/BREAD-BDS-Research/actions/runs/52589689435 |
| Event | `workflow_dispatch` | `workflow_dispatch` |
| Commit SHA | `2d16190513ccd64aab4788faa10063b1482d6f47` | `2d16190513ccd64aab4788faa10063b1482d6f47` |
| Head SHA | `2d16190513ccd64aab4788faa10063b1482d6f47` | `2d16190513ccd64aab4788faa10063b1482d6f47` |
| Conclusion | `success` | `success` |

Main validation CI after the merge also passed: run `52589371977`.

## Artifact

Both runs produced exactly the four allowlisted files:

```text
REPORT.md                         3807 bytes
manifest.json                    11655 bytes
metadata/triage-unstripped.json  12364 bytes
metadata/triage-stripped.json     9762 bytes
```

No ELF binary was uploaded. The R2 checks confirmed `manifest.json` validates with `validate_records.py --schema binary-manifest`, section 5.4 repository/runner/artifacts fields are present, memory/disk are not `unknown`, and the artifact stays under the 1 MiB budget.

## Fixture results

Run 1 and run 2 produced the same fixture bytes and semantic observations.

| Fixture | SHA-256 | `.symtab` | `add_values` | `main` |
|---|---|---|---|---|
| Unstripped | `27d5757f621a20d073a0a5093227fe45b15ce5426acc223e1bd630e40c1fe78d` | present | present | present |
| Stripped | `a383b7f21d9990c14b1a8c642cdd2bc4bc0d824fcb5623e3484918f8aef43ca8` | absent | absent | absent |

The stripped SHA-256 is recorded in `manifest.json` as `target.stripped_binary_sha256`.

## Same-run determinism

Each run triaged both fixtures twice in the same job and compared hashes and semantic fields. Both runs reported:

- `determinism.checked = true`
- `determinism.passed = true`
- unstripped: `sha256_equal = true`, `semantic_fields_equal = true`, no differences
- stripped: `sha256_equal = true`, `semantic_fields_equal = true`, no differences

## Cross-run comparison

Identical semantic fields across both runs included:

- target fixture SHA-256 and size for unstripped and stripped binaries
- ELF class, endianness, architecture, build ID, header counts, dynamic libraries/imports
- symbol-table presence and symbol checks, string samples, disassembly
- toolchain versions and pinned action SHAs
- runner CPU count (`4`), memory (`15Gi total; swap 3.0Gi total`), and total disk (`145G total`)
- determinism results, `working_disk_bytes` (`93167`), and `output_size_bytes` (`37588`)

Expected per-run/volatile fields that differed:

| Field | Run 1 | Run 2 |
|---|---|---|
| `analysis_id` | `elf-triage-dry-run-52589525268` | `elf-triage-dry-run-52589689435` |
| `repository.run_id` | `52589525268` | `52589689435` |
| `observations.resources.job_started_at` | `2026-12-29T18:48:33Z` | `2026-12-29T18:49:28Z` |
| `observations.resources.job_measured_at` | `2026-12-29T18:48:57Z` | `2026-12-29T18:49:44Z` |
| `observations.resources.job_wall_time_seconds` | `24` | `16` |
| `runner.disk` available portion | `88G available` | `85G available` |
| `artifacts[0].sha256` (`REPORT.md`) | `9a2d28e15629d94e500db968137571a6847019b07e65aac515a8cb0805ca750f` | `e417ce7247d432865543517161631575f29f39aaadf1914a582fd5f590f1d698` |

No fixture semantic field differed between the two main-branch runs. The report hash differs because `REPORT.md` includes run-specific IDs/timestamps.

## Limitations and remaining unverified work

- R2 is a synthetic x64 ELF dry run only; no BDS binary format, runtime, or behavioral claim was tested.
- The full disassembly allowance is limited to the harmless synthetic fixture and must not carry over to BDS triage.
- Cross-run stability was observed for two runs on the same runner image; compiler or image changes can change fixture bytes.
- Artifact retention is 7 days.
- R3 (BDS data extraction) and R4 (BDS binary triage) have not started and remain gated by the acquisition/runtime decisions. Ghidra has not been installed.
