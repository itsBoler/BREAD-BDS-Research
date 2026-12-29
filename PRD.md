# BREAD Research — Product Requirements Document

**Document:** PRD v0.1  
**Date:** December 30, 2026  
**Status:** Draft for foundation and initial experiments  
**Working name:** BREAD Research / BDS Research Lab

## 1. Summary

BREAD Research is a headless research system built around GitHub Actions for collecting, testing, and documenting Minecraft Bedrock Dedicated Server (BDS) behavior. It supports three complementary evidence tracks:

1. **Data extraction:** ask BDS to emit data that is accessible through supported game mechanisms, such as Behavior Packs and logs.
2. **Behavioral reverse engineering:** provide controlled inputs to BDS and record observable state, output, and timing.
3. **Binary reverse engineering:** inspect binaries statically and, where the runtime is compatible, dynamically to understand internal algorithms.

The primary output is not a pile of decompiler files. It is a set of **repeatable behavioral specifications**, datasets with clear provenance, and test fixtures that can be used by BREAD.

## 2. Background and methodological references

Helix Bedrock illustrates that BDS reconstruction does not rely on a single source. The Helix README describes studying behavior from decompiled BDS, comparing against other servers, and checking against BDS through packets received by a player, world files written by BDS, and in-game behavior. Helix also states that decompiled code is not included in its repository; the Helix implementation is written independently. See: https://github.com/helix-bedrock/helix

`helix-data` demonstrates a separate data-oriented path: BDS is run with a dump Behavior Pack, and its console output and resulting world data are processed into data files. Its README describes obtaining data such as block states and items through BDS-generated dumps, while some other files are read from the BDS directory. See: https://github.com/helix-bedrock/helix-data

BREAD Research will learn from these **methods and evidence principles**, not copy Helix source code, assets, or implementation.

## 3. Vision and goals

### Vision

Build a technical knowledge base that can answer: *“What exactly does Bedrock do under this condition, when does it do it, and how can we prove that behavior?”*

### Primary goals

- Produce BDS behavioral specifications supported by repeatable evidence.
- Identify update ordering, scheduling, state transitions, signal propagation, and edge cases.
- Extract game metadata that can be obtained lawfully and is accessible through supported interfaces.
- Use binary analysis to help understand algorithms when black-box observation is insufficient.
- Build a test corpus that can compare BREAD against the same BDS baseline.
- Run heavy work headlessly on GitHub Actions while operating and reviewing the system from a phone.

### Non-goals

- Deliver a production-ready BDS replacement server during this research phase.
- Copy or distribute Mojang proprietary source code or binaries.
- Treat decompiler pseudocode as official source or complete proof of behavior.
- Claim 1:1 compatibility because a single test passed.
- Run every analysis in one enormous, difficult-to-repeat workflow.

## 4. User and operating context

- The primary operator accesses GitHub through an Android device/browser.
- Compute runs on GitHub-hosted Linux runners.
- No desktop GUI is required. Tools must provide CLI/headless operation or exportable output.
- Results must be downloadable as ZIP files and readable on a phone.
- A local environment (Termux/Codespaces) may be used to write scripts and inspect results, but it must not be a mandatory dependency for running the pipeline.

## 5. Design principles

1. **Observe before infer:** start with observable facts; label inferences explicitly.
2. **One version per experiment:** never merge results from different versions/builds without identifying the difference.
3. **Reproducibility:** each experiment records its inputs, environment, procedure, output, and relevant hashes.
4. **Triangulation:** where possible, cross-check binary findings against runtime observations and outputs written by BDS.
5. **Independent implementation:** BREAD code is written independently from the behavioral specifications.
6. **Least privilege:** workflows receive only the permissions they need.
7. **Small outputs:** prefer summaries, structured JSON, and reports over unfiltered large dumps.
8. **No GUI assumption:** the pipeline must run headlessly.

## 6. Functional scope

### F-01 — Version registry

The system must record each target build:

- Minecraft/BDS version string.
- Package platform/OS and architecture.
- Build ID/release identifier, when available.
- SHA-256 of the binary/package examined.
- Acquisition date and official source.
- Research script and toolchain versions.

Each experiment must reference one primary target build. Cross-version results are stored as comparisons, not merged into one fact.

### F-02 — Binary intake manifest

The pipeline must provide an input adapter that:

- accepts only verified and approved sources;
- does not accept arbitrary URLs from workflow inputs;
- verifies checksums when a trusted comparison checksum is available;
- validates file format and architecture;
- does not write the binary to Git, cache, or public artifacts;
- removes working files when the job ends.

**v0.1 note:** this adapter is not implemented. The initial smoke workflow intentionally does not acquire BDS. Acquisition may be added only after the official download path, authentication, permissions, and storage limits have been verified.

### F-03 — ELF/binary triage

For a valid Linux binary, the pipeline must produce initial metadata such as:

- file format, architecture, endianness, and ELF class;
- ELF header, program headers, and section headers;
- dynamic dependencies/imports, where available;
- symbol table, if the binary is not stripped;
- build ID and hash;
- filtered/limited string reports.

Triage must clearly indicate when symbols are absent or information is unavailable.

### F-04 — Static analysis

Later pipeline stages may use a headless disassembler/decompiler such as Ghidra after the toolchain and runner capacity have been tested. Output must be scoped to selected modules/functions/questions. Every function reference must be recorded with the binary hash, address, tool version, and analyst notes.

Ghidra must not be treated as an oracle: generated pseudocode is a tool reconstruction, may be incorrect, and requires verification.

### F-05 — BDS data extraction

The system must provide a way to obtain data that BDS itself can expose through Behavior Packs, console logs, world saves, or supported data files. One reference pattern is `helix-data`, which uses a BDS Behavior Pack to dump block states and converts the output.

Every dataset must identify its provenance:

- `bds_dump` — emitted directly by BDS;
- `behavior_pack` — sourced from a pack loaded by BDS;
- `runtime_observation` — observed while the server is running;
- `binary_analysis` — inferred from static/dynamic analysis;
- `community_reference` — a community-project reference not yet independently verified.

### F-06 — Behavioral experiment runner

The system must support experiments with:

- unique experiment IDs;
- target BDS version;
- known world fixture/input;
- recorded initial conditions;
- trigger steps;
- observed state/output;
- tick/frame/time observations where measurable;
- repeated runs and consistency results;
- notes about measurement limitations.

### F-07 — Differential testing

When BREAD has a corresponding component, the same input and conditions are run against BDS and BREAD. The system compares:

- initial and final states;
- state-transition sequence, where recordable;
- ticks/timing;
- relevant world/packet/log outputs;
- mismatches and confidence level.

Matching final states alone does not prove identical update ordering.

### F-08 — Research report

Every run must produce a human-readable report and a JSON manifest. At minimum, the report includes target version, script commit, toolchain, hashes, run date, results, limitations, and artifact list.

## 7. Pipeline architecture

```text
                ┌─────────────────────────┐
                │ Operator / Phone Browser│
                └────────────┬────────────┘
                             │ manual dispatch
                             ▼
                ┌─────────────────────────┐
                │ GitHub Actions Control  │
                └────────────┬────────────┘
                             ▼
       ┌────────────────────────────────────────┐
       │ Input gate + version/build manifest    │
       └──────┬─────────────────┬───────────────┘
              │                 │
              ▼                 ▼
    ┌────────────────┐  ┌────────────────────┐
    │ Data extraction│  │ Binary analysis    │
    │ BDS + own pack  │  │ ELF → disasm → decomp│
    └──────┬─────────┘  └──────────┬─────────┘
           │                       │
           └──────────┬────────────┘
                      ▼
          ┌───────────────────────────┐
          │ Evidence normalization   │
          │ JSON / fixtures / report │
          └────────────┬──────────────┘
                       ▼
          ┌───────────────────────────┐
          │ BREAD differential tests │
          └────────────┬──────────────┘
                       ▼
          ┌───────────────────────────┐
          │ Reviewed research outputs│
          └───────────────────────────┘
```

Each branch must be independently runnable. Data extraction must not depend on a decompiler; binary triage must not require starting the server; differential tests must not treat decompiler pseudocode as ground truth.

## 8. Target repository structure

```text
bread-bds-research/
├── README.md
├── PRD.md
├── GITHUB_ACTIONS_GUIDE.md
├── WORKFLOW_SPEC.md
├── .github/
│   └── workflows/
│       ├── runner-smoke.yml
│       ├── bds-data-dump.yml          # next milestone
│       ├── bds-binary-triage.yml      # next milestone
│       ├── bds-static-analysis.yml   # next milestone
│       └── behavior-differential.yml # when BREAD harness is ready
├── config/
│   ├── versions.json
│   └── toolchain.json
├── schemas/
│   ├── experiment.schema.json
│   ├── binary-manifest.schema.json
│   └── finding.schema.json
├── packs/
│   └── bds-dump/                     # original research pack
├── scripts/
│   ├── acquire_bds.sh                # not implemented; official-source adapter
│   ├── validate_binary.sh
│   ├── triage_elf.sh
│   ├── run_ghidra_headless.sh
│   ├── normalize_report.py
│   └── compare_observations.py
├── experiments/
│   ├── redstone/
│   ├── blocks/
│   ├── ticks-updates/
│   └── mechanics/
├── specs/
│   ├── redstone/
│   └── engine-behavior/
└── reports/                           # generated by local/Actions runs; not committed by default
```

Do not create every directory before it is needed. Build incrementally according to milestones.

## 9. Evidence format and confidence

Every claim or finding records two separate dimensions:

- **`claim_type`**: `question`, `hypothesis`, `observation`, or `conclusion`.
- **`confidence`**: `UNVERIFIED`, `OBSERVED`, `REPEATED`, `CROSS_VALIDATED`, or `VERIFIED`.

BREAD parity is recorded independently in `bread_comparison`. It describes comparison with the BREAD implementation, not certainty about BDS behavior.

### 9.1 Claim type

| `claim_type` | Meaning |
|---|---|
| `question` | An open research question with no proposed answer yet |
| `hypothesis` | A testable proposal with a prediction and rationale |
| `observation` | A recorded result from an experiment, dump, or analysis |
| `conclusion` | An interpretation supported by recorded observations |

### 9.2 Confidence

| Label | Meaning | Minimum evidence |
|---|---|---|
| `UNVERIFIED` | Not confirmed by evidence | Question, note, or hypothesis only |
| `OBSERVED` | Seen once | One recorded observation or one static derivation, with inputs/outputs |
| `REPEATED` | Consistent across independent repeats | Behavioral: at least 3 consistent repetitions, each starting from a fresh fixture copy and a fresh server process. Static facts: repeated derivations where meaningful. |
| `CROSS_VALIDATED` | Confirmed by independent evidence | Behavioral: `REPEATED` first, then a second method of a **different evidence type** agrees; two methods of the same evidence type do not count. Static binary facts: two independent tools (e.g., `readelf` and `radare2`) count as independent derivations. |
| `VERIFIED` | Fully closed finding promoted by the repository owner | Meets all criteria in §9.3 |

Additional enforcement rules:

- `question` and `hypothesis` claims may only use `UNVERIFIED`.
- For behavioral cross-validation, `behavior_pack` and `bds_dump` count as one evidence type, and `community_reference` never counts.
- Static binary methods declare a controlled `tool_family` and whether a `decompiler` was used. The validator maintains an explicit tool-name-to-family table (case-insensitive); known tools must match their listed family, unknown tools must use `other`, and `other` never counts toward distinct families. Two tools in the same family (for example `ghidra` and `ghidra-headless`) are not independent families. `VERIFIED` static claims require at least one independent non-decompiler method.
- `VERIFIED` requires all reproducibility flags true, plus `script_commit`, fixture/input hashes, tool versions, and both raw and normalized observations.
- Owner promotion requires `owner: "itsBoler"` and a `promoted_at` date-time that includes a time and timezone.

### 9.3 VERIFIED criteria

A finding may be promoted to `VERIFIED` only when **all** of the following hold:

1. **Pinned scope:** exact BDS version/build, platform/architecture, binary SHA-256 where applicable, experiment ID, fixture/input hashes, and script commit are recorded.
2. **Complete record:** methodology, input conditions, raw and normalized observations, tool versions, and limitations are recorded.
3. **Confidence prerequisite:** behavioral claims must already satisfy both `REPEATED` and `CROSS_VALIDATED`; static binary facts must have independent derivations from two independent tools (e.g., `readelf` and `radare2`) and satisfy cross-validation.
4. **Actual reproduction:** the result must be reproduced at least once from a clean checkout in a separate run, not merely be reproducible in principle. For behavioral claims, that reproduction uses a fresh fixture copy and a fresh server process.
5. **No unresolved contradiction:** anomalies are documented and resolved; otherwise the finding remains below `VERIFIED`.
6. **Binary-analysis corroboration:** decompiler output alone cannot reach `VERIFIED`; a non-decompiler method must corroborate it, with binary hash, address/function, and tool version recorded.
7. **Reproducibility record:** a reviewer or automated check can follow the recorded inputs and procedure to obtain the result.
8. **Owner promotion:** only the repository owner may promote a finding to `VERIFIED`, after reviewing the evidence and reproduction record.

### 9.4 BREAD comparison

`bread_comparison` records parity with BREAD separately from confidence. It includes a status and the fixture/version scope; a match applies only to that recorded test case and does not imply system-wide compatibility.

| `status` | Meaning |
|---|---|
| `not_compared` | No BREAD comparison has been performed |
| `match` | BREAD and BDS agree on the recorded outputs/timing for this fixture |
| `partial` | Some compared fields match; others differ or were not measurable |
| `mismatch` | A recorded output, state, or timing differs |
| `inconclusive` | Comparison was attempted but could not be completed |

### Required experiment record fields

```json
{
  "schema_version": "1.0",
  "id": "example-experiment-observed-001",
  "target": {
    "bds_version": "N/A",
    "bds_build": "N/A",
    "platform": "linux",
    "architecture": "x86_64",
    "binary_sha256": "3417b51159b67dbeb4328aa1768aeb1344fdb062de725a30b261af7449255426"
  },
  "question": "Did the synthetic ELF fixture expose the expected symbols?",
  "methodology": "Compiled the harmless fixture and inspected its symbol table with readelf.",
  "input_conditions": {
    "fixture": "tests/fixtures/elf_probe.c"
  },
  "procedure": [
    "Compile with -O0 -g -fno-inline.",
    "Run readelf -Ws on the fixture."
  ],
  "observations": [
    {
      "description": "readelf reported the expected symbols."
    }
  ],
  "claim_type": "observation",
  "confidence": "OBSERVED",
  "evidence_domain": "static_binary",
  "repetitions": 1,
  "reproducibility": {
    "inputs_recorded": true,
    "procedure_recorded": true,
    "environment_recorded": true
  },
  "bread_comparison": {
    "status": "not_compared",
    "scope": null
  },
  "limitations": [
    "Synthetic fixture only; no BDS binary or behavioral claim."
  ],
  "provenance": [
    "binary_analysis"
  ],
  "methods": [
    {
      "method_id": "readelf-symbols",
      "evidence_type": "binary_analysis",
      "tool": "readelf",
      "tool_family": "binutils",
      "decompiler": false,
      "independent": true
    }
  ],
  "interpretation": "Both expected fixture symbols are present in the unstripped binary."
}
```

## 10. Milestones

### M0 — Runner validation

- Upload the package and run `runner-smoke.yml`.
- Confirm the runner, compiler, ELF tools, and artifact download work from the phone.
- Record runner capacity and any quota constraints.

**Acceptance:** smoke workflow succeeds and both report files can be downloaded and read.

### M1 — Research schemas and version registry

- Add JSON schemas for experiment, binary manifest, and finding.
- Add a version registry with explicit build and hash fields.
- Add schema validation to lightweight CI.

**Acceptance:** invalid/incomplete records fail validation; valid sample records pass.

### M2 — BDS data extraction proof of concept

- Verify an official BDS acquisition path and runtime compatibility.
- Build an original minimal Behavior Pack for one safe, well-scoped dump.
- Capture and normalize one dataset (initial candidate: block-state metadata).

**Acceptance:** dataset includes provenance, target build, and repeatable extraction steps. No proprietary binary is uploaded as an artifact.

### M3 — Binary triage

- Add a controlled, verified binary input mechanism.
- Run hash, format, architecture, ELF header, sections, dependencies, symbols, and filtered strings analysis.
- Produce a compact report.

**Acceptance:** report is reproducible for the same binary hash and clearly flags missing symbols/metadata.

### M4 — Headless static analysis pilot

- Install/pin Ghidra in a controlled runner environment.
- Import a small approved test binary first, then a BDS binary only after input and handling rules are approved.
- Export selected function metadata and narrowly scoped pseudocode only when appropriate.

**Acceptance:** analysis completes within resource limits and output can be traced to exact binary hash, address, and tool version.

### M5 — Behavioral test harness

- Define world fixtures and repeatable trigger procedures.
- Capture logs/world outputs/observable transitions.
- Add repeat-run consistency checks.

**Acceptance:** one component experiment can be rerun and produces a structured report.

### M6 — BDS ↔ BREAD differential tests

- Connect the BREAD test harness.
- Run identical fixtures and compare state/timing/events.
- Save mismatches as regression cases.

**Acceptance:** a known matching case passes; an intentionally different case is detected.

### M7 — Research coverage expansion

Expand in controlled groups: basic power sources and dust; torches and signal processing; repeaters/comparators/observers; pistons and movable blocks; update ordering and edge cases. Record version boundaries and confidence for every claim.

**Acceptance:** each supported behavior has a traceable specification and regression fixture.

## 11. Risks and mitigations

| Risk | Mitigation |
|---|---|
| BDS download or redistribution restrictions | Verify official terms and permitted handling before acquisition; do not publish binary payloads |
| Runner disk/RAM limits | Split jobs, bound output, avoid full-project exports, record resource usage |
| Decompiler inaccuracies | Treat output as a hypothesis source; verify against runtime behavior |
| Version drift | Pin every experiment to a build and SHA-256 |
| Incomplete observability | Record measurement limits and use multiple evidence sources |
| Accidental secret exposure | Least-privilege permissions, no secrets in logs, sanitized artifacts |
| Overclaiming compatibility | Confidence labels and per-fixture differential results |

## 12. Definition of done for a research run

A run is complete when:

- the BDS target version/build and binary fingerprint are known, where applicable;
- each experiment input has a manifest;
- all tool versions are recorded;
- temporary raw results and normalized outputs are separated;
- errors and limitations are documented;
- a confidence label is assigned;
- artifact files pass an explicit allowlist;
- the result can be reproduced using the same procedure.
