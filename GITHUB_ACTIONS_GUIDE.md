# GitHub Actions Operations Guide for BREAD Research

**Document version:** 0.1  
**Operator target:** Android phone + GitHub browser; no local PC required.  
**Initial workflow:** `BREAD Research — Runner Smoke`.

## 1. Quick overview

GitHub Actions runs workflow YAML files on GitHub-provided Linux runners. Each job on a GitHub-hosted runner uses a fresh instance; files created during a job are not permanent storage. Results that need to be reviewed after a job finishes must be uploaded as **workflow artifacts** or stored through a deliberately designed persistence mechanism.

BREAD Research uses this pattern:

```text
Phone / GitHub browser
       │ Run workflow / inspect logs / download artifact
       ▼
GitHub Actions (headless Linux x64 runner)
       │ run tools + research scripts
       ▼
Reports (TXT / JSON / HTML)
       │ upload-artifact
       ▼
Workflow run summary page
       │ download ZIP
       ▼
Phone: read / extract / document results
```

Codespaces and Actions are not the same:

- **Codespaces** is an interactive development workspace for editing files, opening a terminal, and testing scripts.
- **Actions** is an automated/ephemeral execution environment. It is suitable for headless batch analysis, tests, and artifact generation.
- The Actions runner filesystem is temporary. Do not expect files from one run to remain available in the next run.

## 2. Repository setup

1. Create a repository, for example `bread-bds-research`.
2. Upload this documentation package and `.github/workflows/runner-smoke.yml`.
3. Make sure the default branch matches the branch you will select when starting the workflow (for example, `main`).
4. Open **Settings → Actions → General** and make sure Actions are allowed for the repository.
5. At this stage, the workflow only needs repository read permission. Do not add a Personal Access Token (PAT) or unnecessary secrets.

**Recommendation:** a private repository is useful for unpublished notes. However, do not upload BDS binaries, raw decompilation output, or proprietary assets to Git, artifacts, cache, issues, or logs unless you have verified that the applicable permissions and terms allow it. Private visibility does not mean unrestricted redistribution is permitted.

## 3. Run the workflow from a phone

1. Open the repository on GitHub.
2. Select the **Actions** tab.
3. Select **BREAD Research — Runner Smoke** from the workflow list.
4. Tap **Run workflow**.
5. Select branch `main` (or the branch containing the workflow file).
6. Leave the `profile` input set to `minimal`.
7. Tap the green **Run workflow** button.
8. Wait for the run to appear in the list, then open it to inspect the job status.

Common statuses:

- **Queued:** waiting for a runner.
- **In progress:** the job is running.
- **Success:** all steps completed.
- **Failure:** one or more steps failed; open the red step to inspect the error.
- **Cancelled:** the run was manually stopped or cancelled by concurrency settings.

## 4. Read workflow logs

On the run page:

1. Open the `runner-smoke` job.
2. Open each step to inspect its output.
3. Start with the first failed step, not only the final error message.
4. Record the workflow name, date, run ID, commit SHA, target version, and important error details in the experiment notes.

Never copy secrets, tokens, private URLs, or credentials into issues/logs. If a sensitive value appears in a log, stop the run and rotate the affected secret.

## 5. Download artifacts

When the workflow succeeds:

1. Return to the run summary page.
2. Find the **Artifacts** section near the bottom.
3. Download `bread-runner-smoke-<run_id>`.
4. Extract the ZIP on your phone.
5. Open:
   - `reports/runner-report.txt` — runner and tool information.
   - `reports/elf-probe-report.txt` — report for the sample ELF created during the workflow.

An artifact is a run output, not a cache. GitHub describes artifacts as a way to store and share files produced by a workflow after a job finishes. Retention is configurable; the example workflow sets 7 days to prevent storage from accumulating.

## 6. Runner capacity and limitations

The example workflow uses `ubuntu-24.04` so the Linux x64 environment does not change merely because the `ubuntu-latest` label moves to a newer image.

According to the GitHub documentation checked on December 30, 2026, the standard `ubuntu-24.04` x64 hosted runner provides:

- **Public repositories:** 4 CPUs, 16 GB RAM, and 14 GB SSD.
- **Private repositories:** 2 CPUs, 8 GB RAM, and 14 GB SSD.

The repository is currently public, so the public-repository tier applies. If the repository is made private, re-baseline memory, CPU, and Ghidra budgets for the smaller private tier. Either tier is substantially more capable than running a large analysis directly on a phone, but neither is an unlimited workstation. The 14 GB disk must accommodate tools, working files, caches, and reports.

Keep in mind:

- Every job receives a fresh instance.
- The maximum job duration for GitHub-hosted runners is documented as 6 hours; our design should use shorter jobs that can be retried.
- Full BDS decompilation may consume substantial RAM, disk, and time. Split analysis into measurable stages; do not import every binary and export all pseudocode without filtering.
- An x64 runner is suitable for static analysis of Linux x64 binaries. Static analysis is not the same as executing the binary. Runtime compatibility depends on OS, architecture, libraries, and BDS prerequisites.
- Usage quotas, artifact storage, and billing policies depend on repository type and plan. Check the account's Usage/Billing page before scheduling heavy runs.

## 7. Common failures

| Symptom | Possible cause | Action |
|---|---|---|
| `workflow not found` | File is not on the default branch or YAML is invalid | Check `.github/workflows/` path and YAML validity |
| Job remains queued | Runner/quota/service issue | Check Actions usage and GitHub Status |
| `command not found` | Tool was not installed | Add an explicit package-install step |
| `No space left on device` | Temporary files or analysis project too large | Remove intermediate output, limit imports, split the job |
| `Killed` / exit 137 | Memory pressure or OOM kill | Reduce parallelism, analyze a subset, use smaller jobs |
| `Exec format error` | Attempt to execute a binary for another architecture | Perform static inspection only or use a compatible runtime |
| No artifact appears | Output path is wrong or upload step was skipped | Verify files exist before upload and use `if-no-files-found: error` |
| Results differ between runs | BDS/tool versions differ | Record version, SHA-256, tool versions, and commit together |

If only one job fails, use **Re-run failed jobs** after understanding the cause. A rerun does not replace research notes; record whether the initial failure came from the environment or the analysis itself.

## 8. Secrets and permissions

The smoke workflow does not require secrets.

For later stages, if a verified and permitted official BDS acquisition adapter is established:

- Store required credentials in **Settings → Secrets and variables → Actions**.
- Never put tokens in YAML, source code, literal command-line arguments, issues, or commits.
- Give `GITHUB_TOKEN` the minimum required permissions. The example workflow only uses `contents: read`.
- Do not execute binaries or scripts from untrusted sources in a job that has secrets.
- For supply-chain stability, pin third-party actions to full commit SHAs after verifying their release and repository. The smoke workflow pins `actions/checkout` to v7.0.1 (`3d3c42e5aac5ba805825da76410c181273ba90b1`) and `actions/upload-artifact` to v7.0.2 (`cf430e030ddbb5b0abf93d22962f4752f3646cd9`); update pins deliberately and verify the new SHAs against the official repositories.

## 9. Research output storage rules

**Potentially suitable for storage as reviewed research output:**

- SHA-256 and binary metadata (without uploading the binary itself).
- BDS version/build ID, OS, architecture, and tool versions.
- Independently written behavioral summaries.
- Original test fixtures, experiment inputs, and independently authored expected outputs.
- Statistical reports and function/address indexes that do not include substantial proprietary code excerpts.

**Do not upload automatically:**

- BDS executables, installers, or proprietary packages.
- Full Ghidra projects without review.
- Bulk pseudocode/disassembly dumps.
- Credentials, tokens, signed URLs, or secret configuration files.
- World/save data that has not been checked for licensed content or personal data.

By default, artifact uploads must use an explicit allowlist of output files, not `path: .` or `path: **/*`.

## 10. Artifact vs cache vs repository

- **Artifact:** output from a workflow run, such as JSON/HTML reports or test results. Suitable for review/download.
- **Cache:** dependencies or regeneratable files used to speed up a run. Not a permanent evidence store.
- **Repository:** documentation, scripts, schemas, original tests, and reviewed summaries.

Important results should have a manifest and be copied to an appropriate long-term location only after legal and privacy review.

## 11. Official references

- Workflow syntax: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- Choose a runner: https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job
- GitHub-hosted runners: https://docs.github.com/en/actions/reference/runners/github-hosted-runners
- Workflow artifacts: https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts
- Actions limits: https://docs.github.com/en/actions/reference/limits
- `GITHUB_TOKEN`: https://docs.github.com/en/actions/concepts/security/github_token
