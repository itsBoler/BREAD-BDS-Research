# Research Roadmap and First Executable Workflow Plan

- **Roadmap ID:** `ROADMAP-2026-12-30-01`
- **Date:** 2026-12-30
- **Status:** R0–R2 complete; BDS-dependent R3–R8 on hold per `docs/ACQUISITION_DECISION.md`
- **Baseline commit:** `a7cdcbe`
- **Companion documents:** `docs/INITIAL_AUDIT.md`, `docs/TOOLCHAIN_ASSESSMENT.md`, `PRD.md`

## 1. Planning assumptions

1. The project will keep the three research tracks independent after a shared foundation: data extraction, binary analysis, and behavioral research.
2. No BDS binary is acquired until the official source, permissions, checksum trust model, and secret handling are verified.
3. The current repository is public, so the standard `ubuntu-24.04` runner is assumed to have 4 CPUs / 16 GB RAM / 14 GB disk. If visibility changes to private, assume 2 CPUs / 8 GB RAM / 14 GB disk.
4. The approved evidence model separates `claim_type` from `confidence` and records BREAD parity separately in `bread_comparison`. Confidence uses `UNVERIFIED`, `OBSERVED`, `REPEATED`, `CROSS_VALIDATED`, `VERIFIED`; `VERIFIED` requires repository-owner promotion and actual reproduction from a clean checkout.
5. No full-binary Ghidra export, no bulk pseudocode, and no BDS binary in Git or artifacts.
6. Every milestone must produce a small, reviewable report and a machine-readable manifest.

## 2. Milestone overview

The PRD milestone IDs are retained where possible. R2 is inserted as a no-BDS precursor to the PRD's binary-triage milestone; it does not replace the BDS-specific triage work. R2 is complete (see `docs/R2_RESULT.md`); R3–R8 remain on hold under the owner decision recorded in `docs/ACQUISITION_DECISION.md` (official documentation only; written permission requested; no BDS acquisition).

| Roadmap ID | PRD mapping | Milestone | Priority | Depends on | Primary output |
|---|---|---|---|---|---|
| **R0** | M0 | Repository repair and runner baseline | P0 | None | Registered, pinned smoke workflow and a successful runner report |
| **R1** | M1 | Evidence contract, schemas, registries | P0 | R0 | Canonical evidence model, JSON schemas, version/toolchain registries, CI validation |
| **R2** | M3 precursor | ELF triage dry run on synthetic fixture | P0 | R1 | First executable research workflow; bounded JSON triage report |
| **R3** | M2 | BDS data extraction proof of concept | P1 | R1 + approved acquisition path | One provenance-tagged dataset from an original dump pack |
| **R4** | M3 | BDS binary triage | P1 | R2 + approved acquisition path | Reproducible ELF metadata/triage report for one BDS build |
| **R5** | M4 | Ghidra headless pilot | P1 | R4 + resource benchmark | Bounded, hash/address/tool-version-traceable static analysis artifact |
| **R6** | M5 | Behavioral test harness | P1 | R1 + BDS runtime | One repeatable behavioral experiment with structured observations |
| **R7** | M6 | BDS ↔ BREAD differential testing | P2 | R6 + BREAD harness | Matching fixture result and a detected mismatch case |
| **R8** | M7 | Controlled coverage expansion | P2 | R6, R7 | Traceable specifications and regression fixtures for defined behavior groups |

## 3. Dependency graph

```text
R0 (repair + smoke)
  │
  ▼
R1 (evidence contract + schemas)
  │
  ├──────────────────────────────┐
  ▼                              ▼
R2 (ELF triage dry run)      R3 (BDS data extraction) ──┐
  │                              │                       │
  │                              ▼                       │
  └──────────────────────────► R4 (BDS binary triage)   │
                                 │                       │
                                 ▼                       │
                              R5 (Ghidra pilot)          │
                                                         │
R1 ─────────────────────────► R6 (behavior harness) ◄────┘
                                 │
                                 ▼
                              R7 (differential) ──► R8 (coverage)
```

Notes:

- R2 can run in parallel with R3 after R1 because it uses a harmless synthetic ELF and does not need BDS or secrets.
- R4 depends on both the triage tooling from R2 and the approved binary intake from R3's acquisition gate.
- R6 depends on BDS runtime availability, not on Ghidra; the behavioral track must remain independent of binary analysis.
- R5 is not required for R7; decompiler output may suggest hypotheses but cannot be the ground truth for differential tests.
- The critical path for BDS-dependent work is R0 → R1 → acquisition/legal gate → R3/R4 → R6 → R7 → R8.

## 4. Milestone details and acceptance criteria

### R0 — Repository repair and runner baseline

**Purpose:** Make the existing smoke workflow actually runnable and establish real runner measurements.

**Scope**

- Relocate the documentation package and `.github/workflows/runner-smoke.yml` to canonical repository paths (recommended `docs/` and repository-root `.github/`).
- Update internal links and the root README.
- Pin third-party actions to verified full commit SHAs; add `persist-credentials: false`.
- Add `.gitignore` for generated reports/build outputs.
- Record runner CPU, memory, disk, OS, architecture, and exact tool versions.
- Run the smoke workflow manually from the phone/browser.

**Acceptance criteria**

- GitHub API lists the workflow, and the workflow appears in the Actions tab.
- A manual dispatch succeeds.
- The artifact contains both expected report files and no binary or secret material.
- The report records actual runner capacity, not only the documentation claim.
- The workflow remains `contents: read`, manual-only, and bounded by `timeout-minutes`.

**Evidence / confidence:** `OBSERVED` — run `52580673734` succeeded; see `docs/R0_RESULT.md`. No BDS involved.

### R1 — Evidence contract, schemas, and registries

**Purpose:** Make every later result structurally valid, versioned, and reviewable before collecting data.

**Scope**

- Implement the approved evidence model: separate `claim_type` from `confidence`, retain provenance methods as a separate field, and add `bread_comparison` for BREAD parity.
- Add JSON schemas for experiment records, binary manifests, and findings.
- Add `config/versions.json` (target BDS builds; no binary payloads) and `config/toolchain.json`.
- Add validation tests covering valid and invalid records (missing version, missing hash, unknown confidence, missing scope, etc.).
- Add lightweight CI on documentation/schema changes.

**Acceptance criteria**

- Invalid/incomplete records fail validation with a useful error.
- Valid sample records pass.
- Every finding/experiment schema requires the target version/build, identifier, methodology, input conditions, observed result, interpretation, confidence, and reproducibility fields where applicable.
- A version entry can exist without a binary and clearly records provenance/acquisition status.
- CI runs without secrets and has least-privilege permissions.

### R2 — ELF triage dry run on a synthetic fixture (first executable research workflow)

**Purpose:** Exercise the full research-output pipeline without acquiring BDS, validating runner setup, triage logic, bounded output, manifest generation, and artifact allowlisting.

**Scope**

- Compile a small original C fixture in the job, or use an independently authored fixture source committed under `tests/fixtures/`.
- Produce both an unstripped and a stripped copy to test symbol-availability reporting.
- Run `file`/hash/`readelf`/`nm`/`objdump`/`strings` triage. Full disassembly is acceptable for this harmless synthetic fixture only; that allowance must not carry over to BDS triage.
- Emit a human-readable report and a JSON manifest with runner/tool/commit/fixture hashes.
- Upload only allowlisted report files.

**Acceptance criteria**

- Manual dispatch succeeds on `ubuntu-24.04` within the job timeout.
- The stripped fixture is explicitly reported as lacking a symbol table; the unstripped fixture reports the expected symbols.
- The manifest includes run ID, commit SHA, timestamp, runner capacity, tool versions, fixture SHA-256, and limitations.
- Re-running on the same commit and runner image produces stable semantic JSON fields (ignoring timestamps/run IDs).
- The artifact contains no ELF binaries and only allowlisted files.
- The job records wall time, disk use, and an output-size budget.

Detailed implementation plan: §5.

**Result:** `docs/R2_RESULT.md` — main runs `52589525268` and `52589689435` passed; synthetic fixture only, no BDS binary.

### R3 — BDS data extraction proof of concept

**Purpose:** Obtain one small dataset emitted by BDS through supported mechanisms, with provenance and repeatability.

**Scope**

- Complete the legal/acquisition decision and implement a fail-closed official adapter (no arbitrary URL input; checksum verification; temporary storage; no binary artifact).
- Verify BDS starts headlessly on the runner and shuts down cleanly.
- Author an original minimal Behavior Pack for one bounded dump (candidate: block-state metadata).
- Capture logs/output, verify a completion sentinel, normalize into a small dataset, and record provenance.
- Repeat extraction at least three times under identical conditions before claiming `REPEATED`.

**Acceptance criteria**

- Dataset includes BDS version/build, binary SHA-256, extraction method, script commit, tool versions, and provenance tags.
- No proprietary binary, credentials, or unreviewed world data is uploaded.
- The extraction procedure is documented and repeatable.
- Temporary data is cleaned up or explicitly reviewed for retention.

### R4 — BDS binary triage

**Purpose:** Produce the first reproducible static metadata report for a specific BDS build.

**Scope**

- Use the same approved input gate as R3; do not accept arbitrary URLs.
- Run bounded triage: hash, format, architecture, endianness, ELF class, headers, sections, dynamic dependencies/imports, build ID, symbol availability, and filtered/limited strings.
- Flag absent symbols/metadata explicitly.
- Produce a compact JSON manifest and human-readable report; do not upload the binary.

**Acceptance criteria**

- Two runs on the same binary SHA-256 produce matching metadata (apart from timestamps/run IDs).
- Output is bounded by explicit limits (string count/length, section/dynamic tables, disassembly only if scoped).
- Report clearly states when the binary is stripped or when fields are unavailable.
- Every finding references the binary hash, tool version, and analysis ID.

### R5 — Ghidra headless pilot

**Purpose:** Determine whether Ghidra headless is practical on the runner before relying on it for any BDS question.

**Scope**

- Pin a Ghidra release and verify its SHA-256.
- Use Java 25 explicitly (runner default Java may be older).
- Run a small synthetic/approved ELF first, then a small approved real binary; only then attempt a narrowly scoped BDS pilot if the legal gate allows it.
- Configure bounded heap/CPU/time and a temporary project under `$RUNNER_TEMP`.
- Export only allowlisted structured metadata (function list, addresses, selected xrefs, and selected pseudocode only when specifically approved).
- Delete the project and binary working files at job end.

**Acceptance criteria**

- Pilot records wall time, peak memory, temporary disk use, output size, exit status, and failure mode if any.
- Analysis completes within an explicit budget (for example, under 60 minutes, peak RSS below 75% of runner RAM, at least 2 GB disk remaining) or the result is recorded as infeasible for that scope.
- Every exported item is tied to binary SHA-256, address, Ghidra version, and analyst notes.
- No full project, bulk disassembly/pseudocode, or binary is uploaded.
- Decompiler output is labeled as tool reconstruction, not verified fact.

### R6 — Behavioral test harness

**Purpose:** Run a controlled BDS experiment with recorded initial conditions, triggers, observations, timing, and repeats.

**Scope**

- Define one small world fixture and a repeatable trigger procedure.
- Capture logs/world outputs/observable state transitions and any measurable tick/time information.
- Add a structured experiment manifest and limitations section.
- Run at least three repetitions before assigning `REPEATED`.

**Acceptance criteria**

- One component experiment can be rerun from the documented fixture and produces a structured report.
- Inputs, initial conditions, procedure, observations, repetitions, and limitations are recorded.
- Timing/ordering measurement limits are stated explicitly.
- The harness does not depend on a decompiler.

### R7 — BDS ↔ BREAD differential tests

**Purpose:** Compare the same fixture and conditions against BDS and the independently written BREAD implementation.

**Scope**

- Run identical inputs/fixtures against both.
- Compare initial/final state, transition sequence where recordable, ticks/timing, and relevant outputs.
- Record mismatches as regression cases.

**Acceptance criteria**

- A known matching case passes.
- An intentionally different case is detected as a mismatch.
- Final-state equality alone is not reported as proof of identical update ordering.
- Results are scoped to the fixture and version/build; no global compatibility claim is made.

### R8 — Controlled coverage expansion

**Purpose:** Expand behavior coverage in reviewable groups: basic power sources/dust, torches/signal processing, repeaters/comparators/observers, pistons/movable blocks, then update ordering and edge cases.

**Acceptance criteria**

- Each supported behavior has a traceable specification and regression fixture.
- Version boundaries and confidence are recorded per claim.
- Cross-version comparisons are stored as comparisons, not merged facts.

## 5. Minimal implementation plan for the first executable research workflow (R2)

### 5.1 Why R2 is first

R3 (BDS data extraction) is blocked by legal/acquisition and runtime unknowns. R2 is executable immediately after R0/R1, uses only a harmless synthetic ELF, tests the real research-output contract, and produces useful toolchain evidence. It is deliberately not a BDS analysis.

### 5.2 Preconditions

- R0 complete: workflow is registered and smoke has passed.
- R1 complete: at least `binary-manifest` schema, canonical confidence/provenance fields, and `config/toolchain.json` exist.
- Action versions pinned to full commit SHAs.
- No BDS binary, secrets, or arbitrary URL input involved.

### 5.3 Workflow design

**File:** `.github/workflows/elf-triage-dry-run.yml`

| Setting | Proposed value |
|---|---|
| Trigger | `workflow_dispatch` with one `profile: minimal` choice input; no URL or path inputs |
| Permissions | `contents: read` |
| Runner | `ubuntu-24.04` |
| Timeout | `timeout-minutes: 10` |
| Concurrency | group keyed to workflow/ref; `cancel-in-progress: false` (deliberate run) |
| Checkout | Pinned action SHA, `persist-credentials: false` |
| Secrets | None |
| Artifacts | Explicit allowlist, retention 7 days, `if-no-files-found: error` |

**Steps**

1. **Record environment.** Capture UTC time, repository, commit SHA, run ID, runner OS/arch, `nproc`, `lscpu`, `free -h`, `df -h`, and exact versions of `file`, `readelf`, `objdump`, `nm`, `strings`, `gcc`, and `sha256sum`. Write `reports/environment.json` (or a text report plus manifest field).
2. **Build fixture.** Compile `tests/fixtures/elf_probe.c` with a documented command into `$RUNNER_TEMP`; create a stripped copy. Record compiler version and both SHA-256 hashes. The fixture source is original and harmless.
3. **Run triage.** Execute `scripts/triage_elf.sh` on both copies. The script must:
   - use bounded metadata/string output; full disassembly is permitted only for the synthetic fixture in this workflow, never as a BDS triage default;
   - capture `file`, ELF header, program/section headers, build ID, dynamic dependencies/imports, symbol availability, and a limited string sample;
   - report symbol absence as data, not as an error;
   - emit JSON conforming to the binary-manifest schema and a short `REPORT.md`.
4. **Validate output.** Run `scripts/validate_records.py` against the schema and an artifact allowlist. Fail the job if required fields are missing, JSON is invalid, or a forbidden file type is present.
5. **Upload allowlisted reports only.** Upload exactly:
   - `reports/REPORT.md`
   - `reports/manifest.json`
   - `reports/metadata/triage-unstripped.json`
   - `reports/metadata/triage-stripped.json`

   Never upload `build/`, `$RUNNER_TEMP`, the compiled ELF, or a directory glob such as `path: .`.

### 5.4 Manifest fields (minimum)

- `schema_version`, `analysis_id`, `experiment_id`
- `target`: `bds_version: "N/A"`, `binary_sha256` (fixture hash), `platform`, `architecture`
- `repository`: commit SHA, workflow name, run ID, run attempt
- `runner`: label, OS, architecture, CPU count, RAM, disk
- `toolchain`: exact tool names/versions and action SHAs
- `methodology`: commands/scripts and limits used
- `observations`: format, ELF class, endianness, architecture, build ID, section/program header counts, dynamic imports, symbol-table present/absent, bounded string sample metadata
- `limitations`: fixture-only scope; generated ELF varies with compiler/runner image; no BDS claims
- `artifacts`: allowlisted filenames and sizes

### 5.5 Reproducibility and validation rules

- **Same-run determinism:** running the triage twice on the same fixture in one job should produce identical hashes and semantic metadata.
- **Cross-run stability:** fixture SHA-256 may change when the runner image/compiler changes; record compiler version and do not claim cross-image binary identity. Compare semantic fields, not timestamps/run IDs.
- **Negative test:** the stripped fixture must report no symbol table; if it still reports the probe symbols, the triage logic or fixture build is wrong.
- **Artifact test:** verify the ZIP contains only the four allowlisted report files and no ELF magic (`\x7fELF`) in uploaded artifacts.
- **Resource test:** record wall time, peak disk use, and output sizes; keep the job under 10 minutes and output under a small explicit budget (for example, 1 MB total for the dry run).

### 5.6 Files to add or change in R2

| Path | Purpose |
|---|---|
| `.github/workflows/elf-triage-dry-run.yml` | First executable research workflow |
| `scripts/record_env.sh` | Deterministic environment capture |
| `scripts/triage_elf.sh` | Bounded ELF triage |
| `scripts/validate_records.py` | JSON/schema/allowlist validation |
| `tests/fixtures/elf_probe.c` | Harmless original fixture source |
| `schemas/binary-manifest.schema.json` | Manifest schema (from R1) |
| `config/toolchain.json` | Tool version expectations/record (from R1) |
| `.gitignore` | Already added in R0; excludes `reports/`, `build/`, temp outputs |

### 5.7 Acceptance checklist for R2

- [ ] Workflow is registered at repository-root `.github/workflows/` and appears in Actions.
- [ ] Manual dispatch from the phone succeeds.
- [ ] Runner environment and exact tool versions are captured.
- [ ] Unstripped fixture reports expected symbols; stripped fixture reports symbol absence.
- [ ] JSON manifest validates against the schema.
- [ ] Artifact contains only allowlisted report files; no binary payload.
- [ ] Job completes within timeout and output-size budget.
- [ ] Report clearly states that no BDS binary was analyzed and no BDS behavior is claimed.

## 6. Prioritization rationale and explicit non-goals

**Done:** R0, R1, and R2 are complete. R2 established the first executable synthetic-ELF research workflow and validated the evidence contract end to end.

**Next:** R3 (data extraction) and R4 (BDS triage) are not started and require the approved acquisition/runtime gate; R5 only after R4 and a benchmark; R6 in parallel with binary work once BDS runs.

**Do not start yet:**

- Full-binary Ghidra decompilation or bulk pseudocode export.
- Downloading BDS without a documented lawful source and handling decision.
- A dashboard, database, or web UI.
- Automated differential testing before a behavioral harness and BREAD component exist.
- A monolithic workflow combining acquisition, dump, Ghidra, and behavior tests.
