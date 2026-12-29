# Binary-Analysis Toolchain Assessment

- **Assessment ID:** `TOOLCHAIN-2026-12-30-01`
- **Date:** 2026-12-30
- **Scope:** ELF inspection, disassembly, and headless decompilation feasibility for GitHub Actions
- **BDS target:** N/A — no BDS binary was acquired or analyzed
- **Companion documents:** `docs/INITIAL_AUDIT.md`, `docs/RESEARCH_ROADMAP.md`, `docs/WORKFLOW_SPEC.md`

> All tool versions and release sizes below were checked on 2026-12-30. Performance figures for a real BDS binary are **UNVERIFIED** until a lawful binary is available and a bounded pilot is run.

## 1. Assessment criteria

Tools were evaluated against the project's requirements:

- **Headless operation:** no GUI, no desktop session, scriptable in Actions.
- **Reproducibility:** version can be pinned and recorded; outputs can be hashed and compared.
- **Evidence traceability:** results can be tied to binary SHA-256, address, tool version, and analysis ID.
- **Resource fit:** must fit within a 14 GB disk and either 16 GB (public) or 8 GB (private) RAM runner, with a 6-hour maximum job.
- **Bounded output:** must support selected-region/function output rather than only bulk dumps.
- **Safety:** analysis must not execute the binary; artifacts must exclude the binary and unreviewed proprietary output.
- **Maintenance:** avoid unnecessary dependencies and avoid a tool that cannot be validated within the project's budget.

## 2. Tool comparison

| Tool | Role | Headless integration | Strengths | Limitations | Runner fit | Recommendation |
|---|---|---|---|---|---|---|
| `file` (5.45 on runner image; 5.46 local) | Format identification | Trivial CLI | Fast; identifies ELF class, architecture, PIE, stripped status, interpreter | Metadata only; heuristics | Negligible | **Tier 0 — required** |
| GNU binutils (`readelf`, `objdump`, `nm`, `strings`, `size`) | ELF metadata, headers, symbols, imports, bounded disassembly/strings | Native CLI; JSON via a small wrapper script | Fast, low memory, preinstalled on runner image (2.42 at audit time), deterministic for fixed input | No decompilation; stripped binaries lose static symbols; unbounded `objdump`/`strings` output can explode | Low; output size is the main risk | **Tier 1 — primary MVP** |
| radare2 (latest 6.2.6 at audit time) | Scriptable disassembly, function analysis, xrefs | `r2 -q`/`-j` commands; JSON output | Small install; scriptable; useful cross-check of function boundaries/xrefs | No default high-level decompiler; analysis quality/performance varies; needs pinning; not preinstalled | Moderate; install feasible, runtime unmeasured | **Tier 2 — optional pilot/cross-check** |
| Ghidra Headless (12.2 at audit time) | Full disassembly/decompilation with custom scripts | `analyzeHeadless` + Java post-scripts; project in temporary storage | Decompiler, xrefs, function metadata, scriptable exports | Java 25; 570 MB download; 4 GB RAM / 1 GB storage minimum; project DB grows; full-binary analysis may be slow/OOM; pseudocode is not ground truth | Conditional; public 16 GB more likely than private 8 GB | **Tier 3 — bounded pilot only** |
| LLVM tools (`llvm-objdump`, etc.; present on runner image) | Alternative disassembly | CLI | Useful fallback/cross-check | Not necessary for MVP; another dependency surface | Low | **Optional fallback**, not primary |

### 2.1 GNU binutils

**Observed availability:** The `ubuntu-24.04` runner image README lists `binutils 2.42-4ubuntu2.11` and `file 1:5.45-3build1` as installed. The existing smoke workflow still installs `binutils`, `file`, and `gcc` with `apt-get`; this works but package versions can drift with the image and apt repositories.

**Local validation (synthetic fixture):**

- Environment: Alpine Linux 3.21.7 aarch64; GNU binutils 2.43.1; GCC 14.2.0.
- Built a small C fixture with `gcc -O0 -g -fno-inline`.
- `file` identified both binaries as ELF 64-bit LSB PIE, ARM aarch64, dynamically linked, with a build ID.
- `readelf -Ws` found 2 matches (`add_values`, `main`) before stripping and 0 after `strip`.
- `readelf -S` reported 35 sections before stripping and 24 after.
- `readelf -n` reported the GNU build ID.
- `objdump -d` still produced 173 lines of disassembly for the stripped binary.
- `sha256sum` produced the binary fingerprint.

**Interpretation:** Binutils is sufficient for a first triage stage and correctly exposes the "symbols absent" condition. The aarch64 local result validates the commands, not x64 BDS behavior.

**Bounding rules:**

- Never run unbounded `objdump -d` or `strings` on a large binary as part of an artifact-producing job.
- Use `objdump -d` only on a selected symbol/address range, or write a bounded summary.
- Bound `strings` by minimum length, maximum matches, and maximum bytes; record the limits in the manifest.
- Use `readelf -Ws`/`-d`/`-n`/`-S` summaries rather than dumping every table if the output is large.
- Report explicitly when `.symtab` is absent and only dynamic symbols/imports remain.
- Record exact tool versions in the manifest; apt package drift is a reproducibility risk.

### 2.2 radare2

**Observed metadata:** Latest release at audit time is 6.2.6; the Linux amd64 `.deb` asset is approximately 8.9 MB. It is not listed as preinstalled on the `ubuntu-24.04` runner image.

**Feasibility:** Installing a pinned release or package is technically feasible. Headless JSON output and scripted analysis fit the pipeline. It is not required for the first workflow because binutils covers metadata triage and radare2 does not provide the decompiler capability that motivates a later stage.

**Recommended use:** Optional Tier 2 after R2/R4 if there is a specific question about function boundaries, xrefs, or disassembly consistency. Validate on a small fixture before using it on BDS. Do not treat its auto-analysis as ground truth.

### 2.3 Ghidra Headless

**Observed metadata and requirements (Ghidra 12.2, checked 2026-12-30):**

- Release tag: `Ghidra_12.2_build`.
- Public distribution asset: `ghidra_12.2_PUBLIC_20261016.zip`, 569,712,708 bytes (~543 MiB).
- Official Getting Started requirements: 4 GB RAM, 1 GB storage for installed binaries, Java 25 64-bit JDK, Python 3.9–3.15 (for PyGhidra; not required for basic headless scripts).
- The `ubuntu-24.04` runner image lists Java 25 (`JAVA_HOME_25_X64`, version 25.0.5+2 at audit time) but uses Java 17 as the default. A Ghidra job must explicitly select Java 25.
- Ghidra supports headless batch mode through `analyzeHeadless` and custom scripts. Project storage and analysis memory are additional to the install size.

**Feasibility assessment:**

| Scenario | Assessment |
|---|---|
| Install/extract Ghidra 12.2 on runner | Feasible in principle: ~570 MB download, at least 1 GB extracted, plus JDK 25 already available. Must be pinned and checksum-verified. |
| Headless analysis of a small synthetic ELF | Likely feasible within minutes; should be the first pilot. |
| Headless analysis of a small/medium approved real binary | Plausible; measure wall time, peak RSS, project size, and output size. |
| Full auto-analysis of a large stripped C++ BDS binary on 8 GB private runner | **High risk / UNVERIFIED.** Java heap plus project DB plus OS/tool overhead may exceed memory or time. |
| Full auto-analysis on 16 GB public runner | **Plausible but UNVERIFIED.** Still requires a scoped pilot; full-project export is prohibited regardless. |
| Bulk decompilation export | **Not acceptable.** Large output, review burden, and proprietary-code handling risk. |

**Required controls for any Ghidra job:**

- Pin a specific Ghidra release and verify the downloaded asset checksum against the official release page.
- Set `JAVA_HOME` to the runner's Java 25 installation (or install a pinned JDK 25).
- Put the Ghidra project and temporary files under `$RUNNER_TEMP`, not the repository workspace.
- Set bounded heap, CPU, and analysis time; run a small fixture first.
- Export only selected structured metadata (function index, addresses, xrefs, selected summaries) through an allowlisted post-script.
- Never upload `.rep`/`.gpr` projects, bulk disassembly, bulk pseudocode, or the binary.
- Delete the temporary project and binary at the end of the job.
- Label every exported function/pseudocode item as a tool reconstruction, not verified BDS behavior.

## 3. Resource requirements

| Component | Download/install | Runtime resources | Notes |
|---|---|---|---|
| `file` | Already present; negligible | Negligible | Metadata only |
| GNU binutils | Already present on runner image (still installed by smoke workflow) | Low CPU/RAM; disk/output depends on selected commands | Bound output; a full disassembly can be very large |
| radare2 | ~8.9 MB `.deb` at audit time; installed footprint to be measured | Moderate; depends on binary size and analysis depth | Not preinstalled; pin version |
| Ghidra 12.2 | ~570 MB zip; ≥1 GB installed storage per official minimum | ≥4 GB RAM per official minimum; project DB additional; CPU/time scale with binary | Java 25 required; measure project size on pilot |
| GitHub-hosted runner | — | Public: 4 CPU / 16 GB RAM / 14 GB disk; private: 2 CPU / 8 GB RAM / 14 GB disk; 6 h max job | Fresh VM per job; artifact storage plan-limited |

**Planning budgets (proposed, to be validated in R5):**

- Keep at least 2 GB free disk during a Ghidra pilot.
- Cap Ghidra heap below the runner's physical RAM (for example, ~10 GB on a 16 GB runner and ~5 GB on an 8 GB runner); treat these as starting limits, not guarantees.
- Set a job timeout and an analysis timeout; a pilot should complete in under 60 minutes or be recorded as infeasible for that scope.
- Bound output to small JSON/text reports; do not export full projects.

## 4. Recommended staged toolchain

### Tier 0 — Always: identity and format

- `sha256sum`
- `file`
- `readelf -h` (ELF header), `readelf -n` (notes/build ID)

**Purpose:** Establish binary identity and basic format; fail closed on unexpected format/architecture.

### Tier 1 — MVP: bounded ELF triage

- `readelf -h/-l/-S/-d/-Ws/-n`
- `nm`/`readelf -Ws` symbol summary, explicitly reporting absence
- `objdump` bounded disassembly (only if scoped/selected)
- `strings` with strict count/length limits
- Small wrapper script emitting schema-valid JSON and a human report

**Purpose:** Satisfy F-03 for a first triage workflow without Ghidra. This is the recommended first research workflow (R2), using a harmless synthetic fixture.

### Tier 2 — Optional: radare2 cross-check

- Pinned radare2 release
- Selected function/xref JSON exports
- Used only for specific questions or cross-validation

**Purpose:** Add a second implementation for function boundaries/xrefs when binutils is insufficient. Do not block MVP on it.

### Tier 3 — Bounded pilot: Ghidra headless

- Pinned Ghidra 12.2 (or a later reviewed version)
- Java 25 selected explicitly
- Small fixture first, then approved real binary, then narrowly scoped BDS
- Custom post-script exporting only allowlisted metadata
- Resource measurements recorded

**Purpose:** Decompilation/hypothesis generation only after resource and legal gates pass.

## 5. Headless validation protocol for M4/R5

Before using Ghidra on BDS, run this pilot matrix and record results in a report with an analysis ID:

| Stage | Input | What to measure | Pass condition |
|---|---|---|---|
| P0 | Tiny synthetic ELF | Install time, disk, wall time, exit code, JSON export | Completes without GUI; project deleted; no binary uploaded |
| P1 | Small independently authored C/C++ binary with symbols | Same, plus function count/xref export | Deterministic metadata; within budget |
| P2 | Small approved real binary (if legally permitted) | Same, plus stripped/unstripped behavior | No OOM/timeout; output allowlist enforced |
| P3 | BDS binary, narrowly scoped | Wall time, peak RSS, temp disk, output size, analysis completion | Completes within explicit budget; otherwise record scope as infeasible |

**Metrics to capture:**

- Runner label, repository visibility, CPU/RAM/disk available
- Tool version and checksum
- Input SHA-256 and size
- Wall time and exit status
- Peak RSS (for example via `/usr/bin/time -v`)
- Temporary disk use (`du -sh` on project/temp directories)
- Output file list and sizes
- Analysis limitations, timeouts, and unanalyzed regions

**Failure handling:** If full analysis exceeds memory/time/disk, do not retry blindly. Reduce scope (selected functions/regions), split jobs, or defer to a larger runner. Record the failure as a resource finding; do not present partial analysis as complete.

## 6. Security and legal constraints

- Do not execute the BDS binary in an analysis-only job; static analysis and runtime behavior remain separate tracks.
- Do not upload BDS binaries, full Ghidra projects, bulk disassembly/pseudocode, credentials, or unreviewed world data.
- Run analysis jobs without secrets. Use `permissions: contents: read`, `persist-credentials: false`, and an explicit artifact allowlist.
- Pin third-party actions and downloaded tools; verify checksums from official sources.
- Treat decompiler output as a hypothesis source. A pseudocode excerpt is not a verified BDS implementation detail.
- The current repository is public; verify handling rules before producing any artifact that could contain proprietary material.
- Ghidra and radare2 have their own licenses/terms; review them before redistribution of tools or outputs. Do not confuse a tool license with permission to redistribute BDS materials.

## 7. Recommendation

1. **Use binutils as the mandatory triage tier.** It is available, fast, and sufficient for R2 and R4.
2. **Do not install Ghidra for M0/R2.** First make the workflow runnable and the evidence schema stable.
3. **Trial radare2 only if a specific need appears** after R2/R4; it is not required for the first workflow.
4. **Run a Ghidra pilot (R5) only after R4 and a legal input gate.** Use a small fixture first, pin the release, select Java 25, bound heap/time/disk, and export only allowlisted metadata.
5. **Do not claim full-binary BDS decompilation is feasible** until the P3 pilot produces measured results within budget.

## 8. References checked

- GitHub-hosted runners: https://docs.github.com/en/actions/reference/runners/github-hosted-runners
- Actions limits: https://docs.github.com/en/actions/reference/limits
- Ubuntu 24.04 runner image README: https://github.com/actions/runner-images/blob/main/images/ubuntu/Ubuntu2404-Readme.md
- Ghidra releases: https://github.com/NationalSecurityAgency/ghidra/releases
- Ghidra 12.2 Getting Started: https://github.com/NationalSecurityAgency/ghidra/blob/Ghidra_12.2_build/GhidraDocs/GettingStarted.md
- radare2 releases: https://github.com/radareorg/radare2/releases
- GNU binutils documentation: https://sourceware.org/binutils/docs/
