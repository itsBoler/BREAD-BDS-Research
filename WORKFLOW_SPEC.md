# BREAD Research — Workflow Specification

**Version:** 0.1  
**Status:** Pipeline design; only the runner smoke workflow is currently active.

## 1. Pipeline philosophy

BDS research must not become one monolithic workflow. Separate tasks by evidence source and resource requirements. Each job should answer one question, use fixed inputs/version information, and produce small outputs that are easy to inspect.

## 2. Planned workflows

| Workflow | Trigger | Purpose | Status |
|---|---|---|---|
| `runner-smoke.yml` | Manual dispatch | Validate runner and basic ELF tools | Included and ready to run |
| `bds-data-dump.yml` | Manual dispatch | Run a dump pack in BDS and convert its output | Planned for M2 |
| `bds-binary-triage.yml` | Manual dispatch | Hash, format, architecture, and ELF metadata | Planned for M3 |
| `bds-static-analysis.yml` | Manual dispatch | Run Ghidra headless on an approved binary/module | Planned for M4 |
| `behavior-differential.yml` | Manual dispatch / workflow_call | Run BDS and BREAD fixtures and compare results | Planned for M6 |

## 3. Pipeline graph

```text
runner-smoke
    │ pass
    ▼
research-manifest + schema validation
    │
    ├───────────────┐
    ▼               ▼
BDS data dump    BDS binary triage
    │               │
    ▼               ▼
normalize data   selected static analysis
    │               │
    └───────┬───────┘
            ▼
      evidence report
            │
            ▼
      behavior fixture
            │
            ▼
   BDS ↔ BREAD differential
            │
            ▼
     regression corpus
```

## 4. Job design and responsibilities

### 4.1 `preflight`

- Validate workflow inputs.
- Require an explicit target BDS version/build.
- Check permissions, input source, and manifest.
- Check available disk space.
- Do not download anything if required input is missing.

### 4.2 `acquire-bds`

- Use a verified official adapter.
- Do not accept arbitrary URLs from workflow inputs.
- Download into `$RUNNER_TEMP`, not a permanent repository workspace location.
- Verify checksum, format, and architecture.
- Write a manifest without uploading the binary.
- Fail closed if the source/checksum cannot be verified.

**Not active yet:** BDS acquisition has not been decided. GitHub `workflow_dispatch` does not provide a direct local-file upload control; a lawful and secure ingest path is required. Do not solve this by accepting arbitrary user-supplied download URLs.

### 4.3 `data-dump`

- Prepare a temporary world fixture.
- Prepare an original BREAD Research Behavior Pack.
- Run BDS headlessly at the target version.
- Collect logs/data that the pack actually exposes.
- Verify that a final dump sentinel appears and that the world is closed cleanly so data is saved.
- Convert output into JSON/NBT/internal formats.
- Delete temporary data that is not permitted to be retained.

Method reference: `helix-data` describes using official BDS, a Behavior Pack dump, `content-log-console-output-enabled`, console logs, and output conversion. This is a methodological reference; do not copy its pack/code without reviewing its license and permissions.

### 4.4 `binary-triage`

- Calculate SHA-256.
- Run `file`, `readelf`, `objdump`, and filtered/bounded `strings` inspection.
- Detect format and architecture.
- Record build ID, sections, imports, and symbols when available.
- Save metadata reports, not the binary itself.

### 4.5 `static-analysis`

- Import the verified binary into a temporary headless Ghidra project.
- Analyze selected modules/regions.
- Extract function lists, call references, string references, and selected summaries.
- Do not export pseudocode in bulk by default.
- Tie every finding to the binary hash, address, Ghidra version, and research question.

### 4.6 `normalize-report`

- Convert tool output into a consistent JSON schema.
- Record run ID, commit SHA, timestamps, toolchain, target version, and hash.
- Generate `REPORT.md`.
- Apply an allowlist to files eligible for upload.

### 4.7 `differential-test`

- Run fixtures against the selected BDS and BREAD versions.
- Order observations using the same keys.
- Compare state, event sequence, tick/timing, and measurable outputs.
- Produce mismatch reports and regression fixtures.

## 5. Triggers and concurrency

- Heavy workflows use `workflow_dispatch` so the operator deliberately starts them.
- Lightweight CI (schema/lint/docs) may run on `push` and `pull_request`.
- Binary decompilation must not run automatically on every commit.
- Use a concurrency group per target/branch to avoid multiple heavy jobs consuming quota simultaneously.
- Set `timeout-minutes` for each job; jobs must be restartable from the failed stage.

## 6. Runner policy

- Baseline: `ubuntu-24.04` x64.
- Record `uname -a`, `lscpu`, `free -h`, `df -h`, and tool versions.
- Never assume runner RAM/disk is unlimited.
- Do not execute ARM64 binaries on an x64 runner; static inspection may still be possible if the tools support the format.
- Apply memory/parallelism limits to Ghidra when needed and run a pilot before scaling up.

## 7. Artifact policy

Default artifacts may contain only:

- `REPORT.md`
- `manifest.json`
- `metadata/*.json`
- reviewed, independently authored `tests/*.json`
- sanitized error logs

**Named exception (temporary):** `runner-smoke.yml` may upload exactly `reports/runner-report.txt` and `reports/elf-probe-report.txt`. This exception remains only until `runner-smoke.yml` is converted to artifact-policy-compliant outputs; no other `.txt` artifact is permitted by default.

Do not upload:

- BDS binaries/packages
- Full Ghidra projects
- Bulk disassembly/pseudocode
- Secrets or tokenized URLs
- Unreviewed world data

Use short `retention-days` for temporary reports. Reviewed long-term results should be stored as original specifications or fixtures in the repository.

## 8. Initial runnable workflow

The active file `/.github/workflows/runner-smoke.yml` only validates the runner. After uploading the repository:

1. Open **Actions**.
2. Select **BREAD Research — Runner Smoke**.
3. Click **Run workflow** on the correct branch.
4. Inspect the job and download the artifact.

The workflow pins `actions/checkout` to v7.0.1 (`3d3c42e5aac5ba805825da76410c181273ba90b1`) and `actions/upload-artifact` to v7.0.2 (`cf430e030ddbb5b0abf93d22962f4752f3646cd9`). Update pins deliberately after verifying the new SHAs against the official repositories.

## 9. Definition of done for a research run

A run is complete when:

- the target BDS version/build and binary fingerprint are known, where applicable;
- every experiment input has a manifest;
- all tool versions are recorded;
- temporary raw results and normalized outputs are separated;
- errors and limitations are documented;
- a confidence label is assigned;
- artifact files pass an explicit allowlist;
- the result can be reproduced using the same procedure.

## 10. References

- Helix: https://github.com/helix-bedrock/helix
- Helix Data: https://github.com/helix-bedrock/helix-data
- Actions workflow syntax: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- Runner selection: https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job
- Artifact concepts: https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts
