# BREAD Research — BDS Reverse-Engineering Lab

**Design documentation v0.1 · December 30, 2026**

BREAD Research is a research lab for independently reconstructing the **observable behavior of Minecraft Bedrock Dedicated Server (BDS)**. GitHub Actions provides headless compute; an Android phone is used to operate workflows, inspect logs, and review reports.

> Research objective: understand and document behavior that can be observed, then implement that behavior independently in BREAD. The goal is not to copy Mojang source code.

## Package contents

- [`GITHUB_ACTIONS_GUIDE.md`](GITHUB_ACTIONS_GUIDE.md) — operating and monitoring Actions from a phone/browser.
- [`PRD.md`](PRD.md) — product requirements, scope, milestones, and acceptance criteria.
- [`WORKFLOW_SPEC.md`](WORKFLOW_SPEC.md) — pipeline design and evidence-handling rules.
- [`.github/workflows/runner-smoke.yml`](.github/workflows/runner-smoke.yml) — initial workflow for validating the runner and toolchain.

## Getting started from a phone

1. Create a GitHub repository, for example `bread-bds-research` (the name is flexible). A private repository is suitable for unpublished research notes. Private visibility does not automatically grant permission to redistribute binaries or licensed materials.
2. Upload the entire package to the repository root, preserving `.github/workflows/`.
3. Open the repository's **Actions** tab and enable Actions if GitHub prompts you.
4. Select **BREAD Research — Runner Smoke** → **Run workflow** → choose branch `main` → **Run workflow**.
5. Open the resulting run, inspect each step, then download the `bread-runner-smoke-...` artifact from the run summary.
6. Read `reports/runner-report.txt` and `reports/elf-probe-report.txt` inside the ZIP.

This smoke test **does not download, open, or analyze BDS**. It only verifies that the workflow, Linux x64 runner, compiler, `readelf`, `objdump`, and artifact upload work. BDS stages will be enabled only after a lawful, verified, and secure input path has been designed.

## Core principles

1. **Version-pinned:** every piece of evidence is tied to a BDS version/build and the SHA-256 of the binary under examination.
2. **Evidence-first:** hypotheses must never be presented as verified facts.
3. **Separate research tracks:** data extraction, behavior testing, and binary analysis remain distinct.
4. **Headless by default:** prefer text/JSON/HTML reports over remote desktop GUIs.
5. **No proprietary payloads in Git:** do not commit BDS binaries, proprietary worlds, keys, or decompiled source to the repository.
6. **Independent implementation:** document behavior/algorithms abstractly and write BREAD's implementation independently.

## Implementation status

| Area | Status |
|---|---|
| PRD and operating documentation | Draft v0.1 |
| Runner smoke workflow | Ready to test |
| BDS acquisition adapter | Not implemented; awaiting a verifiable official distribution path |
| BDS data-dump pack | Not implemented |
| Ghidra headless pipeline | Designed; runner capacity and binary format need validation |
| Behavior test harness | Not implemented |
| BDS ↔ BREAD differential testing | Not implemented |

## Primary references

- Helix Bedrock: https://github.com/helix-bedrock/helix
- Helix Data: https://github.com/helix-bedrock/helix-data
- GitHub Actions workflow syntax: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- GitHub-hosted runner selection: https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job
- Workflow artifacts: https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts
