# Initial Repository and Environment Audit

- **Audit ID:** `AUDIT-2026-12-30-01`
- **Date:** 2026-12-30
- **Repository:** `itsBoler/BREAD-BDS-Research`
- **Commit audited:** `a7cdcbe` (`main`, `origin/main`)
- **BDS target:** N/A — no BDS binary was downloaded, executed, or examined for this audit
- **Audit environment:** Alpine Linux 3.21.7, aarch64, 8 visible CPUs, 3.6 GiB RAM, 10.2 GiB free disk (not a GitHub-hosted runner)
- **Confidence vocabulary used:** `UNVERIFIED`, `OBSERVED`, `REPEATED`, `CROSS_VALIDATED`, `VERIFIED` (mission scale; see the vocabulary conflict in §4)

> Research-integrity note: this document contains repository and environment findings, not BDS behavioral claims. Interpretations are explicitly separated from observations. No decompiler output or unverified assumption is treated as a BDS implementation fact.

## 1. Executive summary

The project has a coherent research direction and sensible evidence-first principles, but the repository is not yet in a runnable state.

**Blocking findings**

1. **The documentation package is nested and untracked.** The repository root contains only a one-line `README.md`. All design documents and `.github/workflows/runner-smoke.yml` are under the untracked directory `bread-bds-research-docs/`. GitHub therefore does not see the workflow; the GitHub API reports `total_count: 0` for repository workflows. The smoke workflow cannot be dispatched from the phone until the package is placed at the repository root and committed.
2. **The evidence vocabulary conflicts between the mission and the PRD.** The mission requires `UNVERIFIED` / `OBSERVED` / `REPEATED` / `CROSS_VALIDATED` / `VERIFIED`. The PRD uses `UNTESTED` / `HYPOTHESIS` / `OBSERVED` / `REPEATED` / `CROSS_CHECKED` / `DIFFERENTIAL_VERIFIED`. This must be resolved before JSON schemas and findings are written.
3. **Runner capacity is stated without the public/private distinction.** The guide states 4 CPUs / 16 GB RAM / 14 GB SSD. That is correct for a public repository's standard `ubuntu-24.04` runner. A private repository gets 2 CPUs / 8 GB RAM / 14 GB SSD. The current repository is public, but the guide recommends making it private, so the capacity statement is misleading for the recommended configuration.
4. **No BDS acquisition path, schemas, scripts, data-dump pack, or behavioral fixture exists yet.** This is acknowledged in the PRD, but it means the first executable work should validate the runner and evidence pipeline with harmless synthetic fixtures rather than starting with BDS.

**Toolchain conclusion**

GNU binutils is already present on the runner image and is the correct low-risk first tier; its basic ELF triage behavior was validated locally on a synthetic fixture. Radare2 is a feasible optional second opinion. Ghidra 12.2 is a plausible later tier, but it requires Java 25, a ~570 MB download, at least 1 GB of installed storage and 4 GB RAM, and its ability to analyze a large stripped BDS binary on a GitHub-hosted runner is **UNVERIFIED**. A bounded pilot is required before promising full-binary analysis.

## 2. Method and evidence register

The audit inspected the full working tree, git state, every existing document and workflow, the GitHub repository metadata, official GitHub Actions/runner documentation, and a local synthetic-ELF tool probe. It did not run GitHub Actions, download BDS, install Ghidra/radare2, or modify existing files.

| Evidence ID | Method | Observation | Interpretation | Confidence |
|---|---|---|---|---|
| E-01 | `git log`, `git ls-tree`, `git status` | `HEAD` is `a7cdcbe`; tracked tree contains only `README.md`; `bread-bds-research-docs/` is untracked. | The package has not been integrated into the repository. | `OBSERVED` |
| E-02 | GitHub REST API for the repository | Repository is public; default branch `main`; license is `null`; workflows endpoint returns `total_count: 0`. | GitHub cannot currently run the smoke workflow; a public repository currently uses the 4 CPU / 16 GB runner tier. | `OBSERVED` |
| E-03 | Review of `README.md`, `PRD.md`, `WORKFLOW_SPEC.md`, `GITHUB_ACTIONS_GUIDE.md`, and `runner-smoke.yml` | Package documents are internally consistent on principles but contain the gaps listed in §4. | Documentation needs reconciliation before implementation. | `OBSERVED` |
| E-04 | Official GitHub docs and runner-image README, checked 2026-12-30 | `ubuntu-24.04` is x64; public standard runner is 4 CPU / 16 GB / 14 GB; private standard runner is 2 CPU / 8 GB / 14 GB; job limit 6 hours; image has Java 25 and default Java 17. | Resource plans must be conditional on repository visibility. | `OBSERVED` |
| E-05 | Local synthetic-ELF probe (Alpine aarch64, GNU binutils 2.43.1) | `file`, `readelf`, `objdump`, and `sha256sum` worked; after `strip`, symbol matches went from 2 to 0 while disassembly still produced 173 lines. | Basic triage is feasible and must explicitly report missing symbols; local aarch64 results do not validate x64 BDS behavior. | `OBSERVED` |
| E-06 | Official Ghidra/radare2 release metadata, checked 2026-12-30 | Ghidra 12.2 release asset is 569,712,708 bytes; docs require Java 25 and state 4 GB RAM / 1 GB storage minimum. radare2 latest is 6.2.6; Linux amd64 `.deb` is about 8.9 MB. | Installation is feasible; performance on a large BDS binary is unmeasured. | `OBSERVED` (metadata), `UNVERIFIED` (BDS performance) |

## 3. Repository assessment

### 3.1 Actual working tree

```text
BREAD-BDS-Research/
├── README.md                              # one line: "# BREAD-BDS-Research"
├── bread-bds-research-docs/               # untracked
│   ├── .github/
│   │   └── workflows/
│   │       └── runner-smoke.yml
│   ├── GITHUB_ACTIONS_GUIDE.md
│   ├── PRD.md
│   ├── README.md
│   └── WORKFLOW_SPEC.md
└── .git/                                  # only commit a7cdcbe
```

The package README tells the operator to “upload the entire package to the repository root, preserving `.github/workflows/`” (`bread-bds-research-docs/README.md:18-19`). That has not happened. Because `.github/workflows/` is currently under `bread-bds-research-docs/.github/workflows/`, it is not a repository workflow directory.

### 3.2 Implementation status

| Area | Actual status | Evidence |
|---|---|---|
| Design documentation | Draft v0.1 exists, but is nested and untracked | E-01, E-03 |
| Runner smoke workflow | File exists, but is not registered with GitHub and has never been shown to run | E-01, E-02 |
| Root entry point | One-line placeholder | `README.md` |
| BDS acquisition adapter | Not implemented; no lawful input path decided | `PRD.md:83-94`, `WORKFLOW_SPEC.md:59-68` |
| BDS data-dump pack | Not implemented | `PRD.md:115-125`, `WORKFLOW_SPEC.md:70-80` |
| Binary triage scripts | Not implemented; smoke only probes a generated ELF | `runner-smoke.yml:71-104` |
| Ghidra headless pipeline | Design only; no installation, script, or benchmark | `PRD.md:109-113`, `WORKFLOW_SPEC.md:90-96` |
| Behavior test harness | Not implemented | `PRD.md:127-139` |
| BDS ↔ BREAD differential tests | Not implemented | `PRD.md:141-151` |
| Schemas/version registry/toolchain manifest | Not implemented | `PRD.md:212-236` target tree |
| CI for schemas/lint | Not implemented | No workflow other than smoke |
| License | None declared | E-02 |

## 4. Documentation consistency and requirements gaps

| ID | Severity | Issue | Evidence | Recommended resolution |
|---|---|---|---|---|
| D-01 | **Critical** | Documentation package and workflow are nested in an untracked directory; GitHub sees no workflow. | E-01, E-02; package README:18-19 | Move package contents to canonical root paths, preserve the package README as the root or `docs/README.md`, and commit. Verify with the GitHub workflows API and an Actions run. |
| D-02 | **High** | Two incompatible confidence vocabularies. Mission: `UNVERIFIED`, `OBSERVED`, `REPEATED`, `CROSS_VALIDATED`, `VERIFIED`. PRD: `UNTESTED`, `HYPOTHESIS`, `OBSERVED`, `REPEATED`, `CROSS_CHECKED`, `DIFFERENTIAL_VERIFIED`. | Mission §4; `PRD.md:245-252` | Adopt one canonical model before writing schemas. Recommended two-axis model in §9. |
| D-03 | **High** | Runner capacity is stated only for public repositories, while the guide recommends a private repository. | `GITHUB_ACTIONS_GUIDE.md:93`; E-04 | State both tiers explicitly. Current repository is public (4 CPU / 16 GB); private would be 2 CPU / 8 GB. Re-baseline Ghidra budgets if visibility changes. |
| D-04 | Medium | Smoke workflow uses mutable major tags (`actions/checkout@v7`, `actions/upload-artifact@v7`) despite the guide's pinning recommendation. Tags exist as of the audit date, but they are mutable. | `runner-smoke.yml:29,107`; `GITHUB_ACTIONS_GUIDE.md:128` | Pin full commit SHAs after verification; keep version comments. Audit-date examples: checkout `3d3c42e5aac5ba805825da76410c181273ba90b1` (v7.0.1), upload-artifact `cf430e030ddbb5b0abf93d22962f4752f3646cd9` (v7.0.2). |
| D-05 | Medium | README marks the smoke workflow “Ready to test”, but there is no registered workflow. | Package README:41; E-02 | Treat registration as part of M0 acceptance, not as already complete. |
| D-06 | Medium | Smoke output is only human-readable text and does not exercise the full F-03 triage surface (build ID, dynamic imports, `strings`, symbol-absence reporting, JSON manifest). | `runner-smoke.yml:71-104`; `PRD.md:96-107`; `WORKFLOW_SPEC.md:82-88` | Keep smoke minimal for M0; add a bounded, machine-readable ELF triage dry run as the first research workflow. |
| D-07 | Medium | No secure BDS acquisition path exists. `workflow_dispatch` has no direct local-file upload, and arbitrary URLs are explicitly forbidden. | `PRD.md:83-94`; `WORKFLOW_SPEC.md:59-68`; E-02 | Decide the official source, legal terms, checksum trust model, and secret handling before M2. Do not use an arbitrary URL input. |
| D-08 | Medium | Artifact policy is prose only; there is no manifest/schema or automated allowlist check. | `WORKFLOW_SPEC.md:128-146`; `GITHUB_ACTIONS_GUIDE.md:140-148` | Make the allowlist an explicit file list in each workflow and add a validation step that rejects unexpected files. Current smoke uploads only `reports/`, which is narrow but not yet schema-checked. |
| D-09 | Low | Smoke concurrency uses `cancel-in-progress: true`; this is acceptable for smoke but wrong for deliberate heavy research jobs. | `runner-smoke.yml:17-19`; `WORKFLOW_SPEC.md:112-118` | Keep true for smoke if desired; use `false`/queued behavior for long-running research workflows. |
| D-10 | Low | Checkout persists credentials by default. | `runner-smoke.yml:29` | Add `persist-credentials: false` to checkout steps. |
| D-11 | Medium | No license is declared for original code/docs. | E-02 | Choose a license for original BREAD Research materials; keep it separate from BDS/Mojang terms. Do not assume a license grants rights to third-party binaries. |
| D-12 | Low | Track naming and target paths are inconsistent: PRD calls track 2 “behavioral reverse engineering” while the mission calls it “behavioral research”; PRD puts docs at root while deliverables request `docs/`. | `PRD.md:10-14,197-237`; mission §3 | Make the canonical documentation layout explicit (recommended `docs/`) and use “behavioral research” for the observation track. |
| D-13 | Low | `runner-smoke` records tool versions only as first lines and does not record `nproc`, full disk state, or artifact size. | `runner-smoke.yml:38-69` | Extend the environment report in M0/R2; do not treat it as a full benchmark. |
| D-14 | Low | The smoke workflow installs packages with `apt-get` on every run, so package versions can drift with the runner image. | `runner-smoke.yml:31-36` | Record installed versions and checksums in the manifest; pin tool versions where practical in later workflows. |

### 4.1 Requirements that are clear and should be preserved

- Separate data-extraction, binary-analysis, and behavioral tracks (`PRD.md:10-16`, `PRD.md:195`).
- Never commit or artifact-upload BDS binaries, full Ghidra projects, bulk pseudocode, credentials, or unreviewed world data (`PRD.md:83-94`, `WORKFLOW_SPEC.md:128-146`).
- Every experiment/finding must be tied to a BDS version/build and binary SHA-256 where applicable (`PRD.md:70-81`).
- Decompiler output is a hypothesis source, not an oracle (`PRD.md:109-113`).
- Heavy work is manually dispatched, bounded, and split into stages (`WORKFLOW_SPEC.md:112-126`).
- Matching final states alone does not prove identical update ordering (`PRD.md:141-151`).

## 5. Environment assessment

### 5.1 Local audit environment

| Property | Value |
|---|---|
| OS | Alpine Linux 3.21.7 |
| Architecture | aarch64 |
| CPUs visible | 8 |
| RAM | 3.6 GiB total, ~0.5 GiB available at check time |
| Disk | 10.2 GiB free on `/` |
| Tools | GNU binutils 2.43.1, `file` 5.46, GCC 14.2.0, Python 3.12.13, OpenJDK 17.0.18 |
| Missing locally | Ghidra, radare2, BDS, x64 runtime |

This environment is suitable for editing, documentation, and small synthetic ELF probes. It is **not** suitable for validating x64 BDS execution, GitHub runner capacity, or Ghidra 12.2 (which requires Java 25).

### 5.2 GitHub Actions environment

Checked against official GitHub documentation and the `ubuntu-24.04` runner image README on 2026-12-30:

| Property | Public repository | Private repository |
|---|---|---|
| Runner label | `ubuntu-24.04` | `ubuntu-24.04` |
| Architecture | x64 | x64 |
| CPUs | 4 | 2 |
| RAM | 16 GB | 8 GB |
| SSD | 14 GB | 14 GB |
| Max job duration | 6 hours | 6 hours |
| Filesystem | Fresh VM per job | Fresh VM per job |
| Privileges | Passwordless `sudo` | Passwordless `sudo` |

Additional observations from the runner image documentation:

- The image is Ubuntu 24.04.5 LTS (image version `20261129.29.1` at audit time) and includes GNU binutils 2.42, `file` 5.45, GCC, Python 3.12, and Java versions including Java 25. **Java 17 is the default**; Ghidra 12.2 requires Java 25, so a Ghidra job must select `JAVA_HOME_25_X64` explicitly.
- GitHub-hosted jobs have a 6-hour execution limit. Artifact storage is plan-limited (for example, GitHub Free includes 500 MB of artifact storage), and retention is set per upload. The smoke workflow's 7-day retention is appropriate.
- The current repository is public (E-02), so its current standard runner is the 4 CPU / 16 GB tier. If it is made private, the 2 CPU / 8 GB tier must be assumed.
- A workflow file must be under the repository-root `.github/workflows/` directory to be registered. The current nested file is not.
- No secrets are needed for M0 or the proposed ELF dry run.

### 5.3 Feasibility summary

| Capability | Assessment |
|---|---|
| `file`/hash/`readelf` metadata | **Feasible now.** Low resource, already available; validated locally. |
| Bounded binutils triage | **Feasible now.** Low resource; output must be bounded to avoid huge dumps. |
| Radare2 headless | **Feasible to trial.** Small install; not yet tested on a BDS binary. |
| Ghidra headless on small ELF | **Likely feasible.** Java 25 available on runner; requires controlled install and test. |
| Ghidra headless on full BDS binary | **UNVERIFIED.** Potential RAM, disk, time, and output-size pressure; must be benchmarked on a small approved binary first. |
| Running BDS headlessly | **UNVERIFIED.** Requires the lawful acquisition gate, runtime dependencies, EULA/startup handling, and a clean shutdown path. |
| Behavioral timing/update-order capture | **UNVERIFIED.** Depends on available logs/pack mechanisms and measurement design. |

## 6. Missing foundational components

| Component | Priority | Needed for | Notes |
|---|---|---|---|
| Package relocation to repository root | P0 | Everything | Move workflow to `.github/workflows/`; move docs to canonical location; commit. |
| Canonical confidence/evidence model | P0 | Schemas, findings | Resolve D-02 first. |
| JSON schemas: experiment, binary manifest, finding | P0 | M1, all research outputs | Must reject incomplete records. |
| Version registry and toolchain manifest | P0 | Reproducibility | Include BDS version/build, binary SHA-256, tool versions, runner image, commit. |
| Lightweight CI for schemas/docs | P0 | Trustworthy records | Validate sample valid/invalid records. |
| `.gitignore` for `reports/`, `build/`, temp outputs | P0 | Prevent accidental commits | Do not ignore tracked source fixtures. |
| ELF triage script with JSON output | P1 | First executable research workflow | Bounded output, symbol-absence flags, build ID, imports, filtered strings. |
| Artifact allowlist validator | P1 | Safe uploads | Reject unexpected files and binary payloads. |
| Legal/approved BDS acquisition adapter | P1 | Data extraction, BDS triage | No arbitrary URLs; checksum verification; no binary artifact. |
| Original minimal dump Behavior Pack | P1 | Data extraction | Must be independently authored and licensed appropriately. |
| Ghidra headless install/script/pilot | P1 | Static analysis | Pin release, Java 25, bounded project, selected exports. |
| Behavioral harness and fixtures | P1 | Behavioral research | Repeatable world/trigger/observation records. |
| BDS ↔ BREAD differential harness | P2 | Compatibility tests | After BREAD harness exists. |
| License decision for original materials | P1 | Publication/use | Separate from BDS terms. |
| Documentation link updates | P0 | Operator usability | Update after relocation. |

## 7. Technical risks

| Risk | Likelihood / impact | Why it matters | Mitigation / trigger |
|---|---|---|---|
| Workflow remains invisible or unregistered | High / High | No automation can run; phone workflow is blocked. | Relocate package, commit, verify with API and smoke run. |
| BDS acquisition or redistribution is not permitted as assumed | Medium / High | Entire BDS-dependent track could be blocked or non-publishable. | Legal review of official terms before acquisition; keep binaries out of Git/artifacts; document provenance. |
| Insecure or non-reproducible binary ingest | Medium / High | Arbitrary URLs, mutable downloads, or checksum gaps undermine evidence and security. | Version-pinned official adapter, trusted checksums, fail-closed validation, no URL input. |
| Ghidra OOM/timeout/disk exhaustion | High / High | Full BDS analysis can exceed private-runner 8 GB RAM or 14 GB disk; output can be huge. | Scope analysis, set heap/CPU/time limits, pilot on small binary, split jobs, record resource use; public 16 GB tier preferred. |
| BDS does not run headlessly on runner | Medium / High | Data extraction and behavior tracks depend on runtime compatibility. | M2 runtime smoke test with dependency logging; record OS/lib versions; fail early with clear report. |
| BDS is stripped / symbols unavailable | Medium / Medium | Static triage yields fewer named functions; decompilation is less informative. | Report symbol availability explicitly; use dynamic imports, build ID, strings, xrefs; do not overclaim. |
| Toolchain/version drift | Medium / Medium | Results differ across runner image updates. | Pin action SHAs, record tool versions/checksums, use fixed runner labels, re-baseline deliberately. |
| Action supply-chain compromise | Medium / Medium | Mutable tags can change behavior. | Pin full commit SHAs and review updates. |
| Proprietary artifact leakage | Medium / High | Current repository is public; accidental uploads may violate terms and expose data. | Explicit allowlists, cleanup, no bulk Ghidra exports, no secrets, review before long-term storage. |
| Evidence overclaim / vocabulary confusion | High / High | Hypotheses could be recorded as facts; incompatible labels break schemas. | Adopt two-axis model, review gate, per-claim scope and methods. |
| Timing/order measurement limitations | Medium / Medium | Logs alone may not expose tick ordering. | Repeat runs, record limitations, cross-validate with dumps/other methods; do not infer ordering from final state. |
| Version drift in BDS | Medium / Medium | Mixed results lose validity. | One primary version/build per experiment; cross-version results stored as comparisons. |
| Quota/storage exhaustion | Medium / Medium | Large artifacts and repeated runs consume plan storage. | Short retention, small JSON/text outputs, no binary artifacts, size budgets. |
| Public repository exposes unpublished research | Low / Medium | Current repository is public, contrary to the guide's private-repo suggestion. | Confirm intended visibility; keep unpublished/legal-sensitive material out of the public repo until reviewed. |

## 8. Proposed initial repository structure

Recommended canonical layout (create only directories needed for the current milestone; do not pre-create empty research folders):

```text
BREAD-BDS-Research/
├── README.md                          # root entry point and current status
├── LICENSE                            # decision required; original materials only
├── .gitignore                         # reports/, build/, local temp outputs
├── docs/
│   ├── README.md                      # package overview / operator quick start
│   ├── INITIAL_AUDIT.md               # this audit
│   ├── RESEARCH_ROADMAP.md
│   ├── TOOLCHAIN_ASSESSMENT.md
│   ├── PRD.md
│   ├── WORKFLOW_SPEC.md
│   └── GITHUB_ACTIONS_GUIDE.md
├── .github/
│   └── workflows/
│       ├── runner-smoke.yml           # relocated, pinned, registered
│       └── elf-triage-dry-run.yml     # first executable research workflow (R2)
├── config/
│   ├── versions.json                  # target BDS build registry; no binary payloads
│   └── toolchain.json                 # pinned/observed tool versions
├── schemas/
│   ├── experiment.schema.json
│   ├── binary-manifest.schema.json
│   └── finding.schema.json
├── scripts/
│   ├── record_env.sh                  # runner/tool metadata
│   ├── triage_elf.sh                  # bounded binutils triage
│   └── validate_records.py            # schema/allowlist validation
├── tests/
│   └── fixtures/
│       └── elf_probe.c                # harmless synthetic fixture source
├── packs/
│   └── bds-dump/                      # later: original research Behavior Pack
├── experiments/                       # later: one directory per fixture family
│   ├── redstone/
│   ├── blocks/
│   ├── ticks-updates/
│   └── mechanics/
├── specs/                             # later: reviewed behavioral specifications
│   ├── redstone/
│   └── engine-behavior/
└── reports/                           # generated; gitignored, not committed
```

Notes:

- `reports/` is a generated-output location, not a committed evidence store. Reviewed findings move to `specs/` or `experiments/` only after review.
- `packs/`, `experiments/`, and `specs/` should be created only when the first real artifact for each exists.
- If the project prefers to keep PRD/guide files at repository root to match `PRD.md:197-237`, update that target tree and all links consistently. The important requirement is one canonical location; the proposed `docs/` layout matches the requested deliverables.
- The package README currently references `runner-smoke.yml` and documents relative links; after relocation those links must be updated.

## 9. Decisions required before implementation

1. **Canonical confidence model.** Recommended two-axis model:
   - `claim_type`: `question`, `hypothesis`, `observation`, or `conclusion`.
   - `confidence`: `UNVERIFIED`, `OBSERVED`, `REPEATED`, `CROSS_VALIDATED`, or `VERIFIED`.
   - `methods`: the existing provenance tags (`bds_dump`, `behavior_pack`, `runtime_observation`, `binary_analysis`, `community_reference`, plus `differential_test`).
   - Mapping: PRD `UNTESTED`/`HYPOTHESIS` become `claim_type` with `confidence: UNVERIFIED`; `CROSS_CHECKED` becomes `CROSS_VALIDATED`; `DIFFERENTIAL_VERIFIED` becomes `VERIFIED` with method `differential_test` and a fixture-scoped `scope` field. This preserves the PRD's nuance without contradicting the mission scale.
2. **Repository visibility and license.** Confirm whether the repository remains public. Choose a license for original code/docs; do not treat it as a license to redistribute BDS materials.
3. **BDS acquisition and handling policy.** Identify the official source, permitted automation/terms, checksum trust model, and secret storage before any BDS download job is enabled.
4. **Documentation layout.** Adopt `docs/` or root-level documents, but do not maintain both.
5. **First research question.** Choose the first bounded data-extraction or behavioral question after the foundation milestone; do not start with a broad “dump everything” pack or full-binary decompilation.

## 10. Audit conclusion

**Established (`OBSERVED`):**

- The repository currently contains one tracked README and an untracked documentation package.
- No workflow is registered with GitHub; the smoke workflow cannot yet be dispatched.
- The current repository is public and has no declared license.
- The runner environment is `ubuntu-24.04` x64; capacity differs by repository visibility.
- Binutils-based ELF triage works on a synthetic fixture and can detect symbol absence.
- Ghidra 12.2 metadata and requirements are known, but BDS performance is unmeasured.

**Not established (`UNVERIFIED`):**

- BDS Linux binary format details beyond the project's assumptions (ELF class, PIE, dependencies, symbols, packing, size).
- Whether BDS runs successfully on the GitHub-hosted runner and shuts down cleanly.
- Whether Ghidra can analyze the full BDS binary within 16 GB / 8 GB RAM and 14 GB disk limits.
- The lawful, reproducible BDS acquisition path.
- Any BDS behavioral or data-extraction result.

No existing project files were modified during this audit, and no BDS binary was acquired or uploaded.
