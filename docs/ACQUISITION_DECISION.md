# BDS Acquisition and Publication Decision

- **Document ID:** `ACQUISITION-DECISION-2026-12-30-01`
- **Date:** 2026-12-30
- **Status:** Draft for owner decision — no approval granted, no acquisition authorized
- **Scope:** Terms assessment for obtaining/running Minecraft Bedrock Dedicated Server (BDS), handling BDS-derived data in a public repository, and a behavior-only fallback roadmap
- **BDS version:** N/A — no BDS binary was downloaded, executed, or inspected for this document

> This is a compliance and risk assessment, not legal advice. It records what the official terms currently say and adopts a conservative default where terms are unclear. It does not assert that any copyright-law exception applies.

## 1. Official terms reviewed

Retrieved on **2026-12-30**:

1. **Minecraft End(er)-User License Agreement (“EULA”)**
   - URL: https://www.minecraft.net/en-us/eula
   - The page describes the agreement between the user and Mojang AB/Microsoft Corporation and states that the Minecraft EULA and Microsoft Services Agreement together apply to all Minecraft services.
2. **Microsoft Services Agreement**
   - URL: https://www.microsoft.com/en-us/servicesagreement/
   - Page states: **Published July 30, 2026; Effective September 30, 2026.**
   - Section 8 (“Software License”) applies to software provided as part of the Services.
3. **Minecraft Bedrock Server Download page**
   - URL: https://www.minecraft.net/en-us/download/server/bedrock
   - Official page for Windows and Ubuntu (Linux) Bedrock Dedicated Server downloads, including preview variants.

These terms can change. Re-check the official pages before any acquisition decision is executed.

## 2. Relevant clauses

### 2.1 Minecraft EULA — incorporation and acceptance

From the official Minecraft EULA, retrieved 2026-12-30:

> “This Minecraft EULA and the Microsoft Services Agreement, together, apply to all Minecraft services.”

> “If you buy, download, or use any of our Services, or if you click to accept this EULA, that means you agree to this Minecraft EULA and the Microsoft Services Agreement, so please read through them carefully.”

### 2.2 Minecraft EULA — distribution and modification boundaries

From the same page, under “what you can and can’t do with Minecraft software and content”:

> “When you buy our games, that means you can download, install, and play them. For the server version of Minecraft: Java Edition, you can install it on a server and host online play. However, you must not distribute anything we've made unless we specifically agree to it.”

> “By ‘distribute anything we've made’ what we mean is: give copies of our game software or content to anyone else; make commercial use of anything we've made; try to make money from anything we've made; or let other people get access to anything we've made in a way that is unfair or unreasonable.”

The EULA also says:

> “Do not distribute or make commercial use of anything we've made without our permission.”

The EULA’s mods paragraph begins:

> “If you've bought Minecraft: Java Edition, you may play around with it and modify it by adding modifications, tools, or plugins, which we will refer to collectively as ‘Mods.’”

That paragraph is expressly framed for **Minecraft: Java Edition**. It should not be read as a Bedrock-specific permission for reverse engineering or redistribution.

### 2.3 Microsoft Services Agreement — software license restrictions

From Microsoft Services Agreement §8.b, retrieved 2026-12-30:

> “The software is licensed, not sold, and Microsoft reserves all rights to the software not expressly granted by Microsoft, whether by implication, estoppel, or otherwise. This license does not give you any right to, and you may not:”

> “ii. disassemble, decompile, decrypt, hack, emulate, exploit, or reverse engineer any software or other aspect of the Services that is included in or accessible through the Services, except and only to the extent that the applicable copyright law expressly permits doing so;”

> “iv. publish, copy, rent, lease, sell, export, import, distribute, or lend the software or the Services, unless Microsoft expressly authorizes you to do so;”

**Important:** the §8.b.ii exception is limited to what “applicable copyright law expressly permits.” BREAD Research does **not** assume that any such exception applies to its activities. A legal determination would be required before relying on it.

## 3. Activity-by-activity assessment

| Activity | Apparent status | Notes |
|---|---|---|
| Downloading BDS in CI | **UNCLEAR** | The official page offers BDS for download after an EULA/Privacy consent checkbox, and the EULA contemplates downloading/using Services. However, no official automated CI download API or non-interactive acceptance path is documented on the page. An agent or workflow must not accept the EULA/checkbox on the owner’s behalf. |
| Running BDS | **ALLOWED** (subject to valid EULA acceptance and no distribution) | The EULA contemplates downloading, installing, and playing Minecraft, and the official BDS page presents the server software for hosting play. Public CI logs/artifacts must not expose BDS files or raw game content; see §5. |
| Behavior-pack data dumps | **ALLOWED** for using the supported Behavior Pack interface; publication of raw dumps is **UNCLEAR** | The EULA permits developing tools/plug-ins that do not appear official, and the official BDS page points to Bedrock protocol documentation for modding. That does not grant a right to publish extracted game data/content or the software itself. |
| Behavioral experiments | **ALLOWED** for private research runs; publication of raw logs/worlds is **UNCLEAR** | Controlled inputs and observation are part of running the server. Recording raw console/world output creates BDS-derived data that falls under the publication restrictions in §5. |
| ELF metadata triage | **UNCLEAR — treat as PROHIBITED pending legal review** | `file`/`readelf` metadata inspection is not literally named in §8.b.ii, but the MSA broadly prohibits reverse engineering software. BREAD does not assume a copyright-law exception. Keep this activity on hold. |
| Disassembly | **PROHIBITED on the face of MSA §8.b.ii** | §8.b.ii expressly names “disassemble.” The only stated exception is an applicable copyright-law permission; BREAD does not assume that exception applies. |
| Ghidra decompilation | **PROHIBITED on the face of MSA §8.b.ii** | §8.b.ii expressly names “decompile.” The only stated exception is an applicable copyright-law permission; BREAD does not assume that exception applies. |

### 3.1 Consequence for the current roadmap

- **R3 (data extraction)** and **R6–R8 (behavior/differential/coverage)** are behavior-side activities, but they still require the acquisition/EULA and publication decisions in this document.
- **R4 (BDS binary triage)** and **R5 (Ghidra pilot)** involve binary analysis and should remain **on hold**. R2’s synthetic-ELF workflow is not a BDS activity and remains valid; its synthetic-only full-disassembly allowance must not be applied to BDS.

## 4. Official download path, checksum, and EULA acceptance

### 4.1 Official download path

Official page: https://www.minecraft.net/en-us/download/server/bedrock

Observed page content on 2026-12-30:

- The page is titled “Minecraft Bedrock Server Download” and offers Windows and Ubuntu (Linux) Bedrock Dedicated Server downloads, plus preview variants.
- It says to download the Bedrock Dedicated Server for Windows or Ubuntu/Linux, extract the ZIP into an empty folder, launch the server, and adjust configuration.
- It lists **Ubuntu 22.04 LTS or later** as the supported Linux environment and **4 GB RAM** as a system requirement.
- The page links to the official Mojang Bedrock protocol documentation for modding.
- The download is offered as a ZIP/container; individual download URLs are generated through the page and were not downloaded for this decision.

No third-party download sites, mirrors, or unofficial repackagings should be used.

### 4.2 Official checksum

On the official download page as retrieved on 2026-12-30, **no official checksum, SHA-256, SHA-1, or MD5 value was published**. Therefore:

- Do not claim an official checksum exists.
- If acquisition is later approved, compute a local SHA-256 for provenance and record the exact official URL, retrieval timestamp, page state, and tool versions.
- A local hash cannot substitute for an official signature/checksum; lacking an official checksum, provenance rests on the official HTTPS source and controlled retrieval process.
- If an official checksum is later published, record its location and verify against it.

### 4.3 EULA acceptance

The official download page’s embedded configuration contains a required consent control:

> “I agree to the Minecraft End User License Agreement and Privacy Policy”

with links to the Minecraft EULA and Microsoft Privacy Policy. The EULA states that downloading or using the Services, or clicking to accept, means agreement to the Minecraft EULA and Microsoft Services Agreement.

**Project rule:** neither an agent nor a workflow may click the checkbox, submit an acceptance form, create/accept an `eula.txt`, pass an acceptance flag, or otherwise accept the EULA on the owner’s behalf without the owner’s explicit approval. The owner must make the acceptance decision personally. Whether the downloaded package contains an additional first-run acceptance step is **unverified** because no download was performed.

## 5. Public-repository publication policy

The repository is public. Private visibility would not by itself cure redistribution restrictions, and the current public state makes every commit, artifact, cache entry, log, issue/PR comment, and release a potential publication.

### 5.1 Default rule

**Do not publish BDS files or raw BDS-derived data anywhere in the repository, workflow artifacts, caches, or logs.**

This includes:

- BDS server ZIPs/executables, shared libraries, or any part of the BDS distribution.
- Extracted symbols, strings, headers, disassembly, decompilation, Ghidra projects, or bulk function/address dumps.
- Raw BDS console logs, raw world saves, raw behavior-pack dump datasets, or extracted game data tables.
- Secrets, tokens, signed download URLs, or operator account/session data.
- Any temporary files that contain the above.

### 5.2 What may be published, if any

Subject to owner review and any legal advice, the narrowest candidate set is:

- **Non-expressive provenance facts:** BDS version/build identifier, platform/architecture, file size, SHA-256 fingerprint, official source URL, retrieval timestamp, and tool versions.
- **Independently authored research outputs:** behavioral specifications, experiment procedures, methodology, findings, and test fixtures written by BREAD Research that do not reproduce BDS code, assets, or raw game data.
- **Original BREAD code and original Behavior Pack source**, provided it is independently authored and contains no copied Mojang code/assets or extracted game data.

Everything else should be treated as **not publishable by default**. Raw behavior-pack dumps, world files, logs, and extracted block/item data are especially risky because they may reproduce game content or distributions of “anything we've made” under the EULA. Any proposal to publish such data requires explicit owner approval after review.

### 5.3 Handling rules if acquisition is ever approved

- Acquire only from the official page after the owner’s explicit EULA acceptance.
- Keep the download and extracted files under ephemeral storage outside Git, such as `$RUNNER_TEMP`.
- Do not upload BDS files or raw logs as artifacts; upload only independently authored reports after an explicit allowlist review.
- Do not use cache actions for BDS files or derived data.
- Avoid printing raw BDS output to public workflow logs; if logs must be retained internally, sanitize them before any publication.
- Delete temporary BDS files at the end of the job.

## 6. Proposed behavior-only roadmap if binary analysis stays on hold

If the owner decides that binary analysis remains on hold, R4 and R5 do not run. The behavior-side path becomes:

### B0 — Authorization and handling gate

- Owner decides whether to accept the EULA personally and whether BDS acquisition/use is approved.
- Confirm the official download path and any updated terms/checksum information.
- Establish ephemeral storage and public-artifact/log hygiene; no agent/workflow acceptance.
- **Exit criterion:** explicit owner decision recorded; no acquisition without it.

### B1 — Data extraction proof of concept (maps to R3)

- Start only after B0 approval.
- Use the official BDS + an original minimal Behavior Pack for one bounded dump.
- Verify clean startup/shutdown and a completion sentinel.
- Keep raw BDS data ephemeral; publish only an independently authored extraction procedure and, if approved, non-expressive provenance metadata—not raw dumps.
- **Exit criterion:** one documented extraction procedure and, if approved, a provenance-tagged output; repeatability recorded without publishing proprietary material.

### B2 — Behavioral test harness (maps to R6)

- Build controlled world fixtures and repeatable trigger procedures.
- Record inputs, initial conditions, transitions, timing, and limitations.
- Use fresh fixture copies and fresh server processes for each repetition; at least 3 repetitions before `REPEATED`.
- Publish only independently authored specs/fixtures that pass review.
- **Exit criterion:** one component experiment can be rerun and produces a structured report.

### B3 — BDS ↔ BREAD differential testing (maps to R7)

- Run identical fixtures/conditions against BDS and BREAD.
- Compare state, event sequence, timing, and measurable outputs; record mismatches.
- Keep raw BDS outputs private/ephemeral; publish only scoped mismatch summaries and regression cases authored independently.
- **Exit criterion:** a known matching case passes and an intentionally different case is detected.

### B4 — Controlled behavior coverage expansion (maps to R8)

- Expand in groups: power sources/dust, torches/signal processing, repeaters/comparators/observers, pistons/movable blocks, update ordering/edge cases.
- Attach confidence labels, version boundaries, limitations, and fixture provenance.
- **Exit criterion:** each supported behavior has a traceable spec and regression fixture.

### Explicitly out of scope while binary analysis is on hold

- R4 binary triage on BDS (`file`/`readelf`/`nm`/`strings` on the BDS binary).
- R5 Ghidra headless analysis or any disassembly/decompilation of BDS.
- Any workflow that downloads BDS or accepts the EULA automatically.

## 7. Decision requested

The owner should choose one path explicitly:

1. **Behavior-only path approved with conditions** — B0 then B1–B4; binary analysis remains on hold; public output limited per §5.
2. **Binary-analysis activities remain on hold indefinitely** — behavior path may proceed only after separate approval.
3. **Seek legal review/express permission** before any binary analysis or publication of BDS-derived data.
4. **No BDS acquisition at this time.**

Until the owner records a decision, no workflow may download BDS, accept the EULA, upload BDS-derived data, or begin R3/R4.
