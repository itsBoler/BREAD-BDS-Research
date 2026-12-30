# BDS Acquisition and Publication Decision

- **Document ID:** `ACQUISITION-DECISION-2026-12-30-03`
- **Date:** 2026-12-30
- **Status:** Owner decision recorded — options 4 and 5 selected; BDS-dependent work on hold
- **Scope:** Terms assessment for obtaining/running Minecraft Bedrock Dedicated Server (BDS), handling BDS-derived data in a public repository, a no-acquisition official-docs research option, and a behavior-only fallback roadmap
- **BDS version:** N/A — no BDS binary was downloaded, executed, or inspected for this document
- **Owner decision (2026-12-30):** Research from official public documentation only (§6) and seek written permission (§8.1). The owner will send the permission request personally; it is **not yet sent**. No BDS download or EULA acceptance. R3, R4, R5, and all BDS-dependent milestones remain on hold.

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

### 2.2 Minecraft EULA — what is expressly granted

From the same page, under “what you can and can’t do with Minecraft software and content”:

> “When you buy our games, that means you can download, install, and play them. For the server version of Minecraft: Java Edition, you can install it on a server and host online play. However, you must not distribute anything we've made unless we specifically agree to it.”

> “By ‘distribute anything we've made’ what we mean is: give copies of our game software or content to anyone else; make commercial use of anything we've made; try to make money from anything we've made; or let other people get access to anything we've made in a way that is unfair or unreasonable.”

The EULA also says:

> “Do not distribute or make commercial use of anything we've made without our permission.”

The EULA’s mods paragraph begins:

> “If you've bought Minecraft: Java Edition, you may play around with it and modify it by adding modifications, tools, or plugins, which we will refer to collectively as ‘Mods.’”

That paragraph is expressly framed for **Minecraft: Java Edition**. It should not be read as a Bedrock-specific permission for reverse engineering, emulation, or redistribution.

### 2.3 Microsoft Services Agreement — software license restrictions

From Microsoft Services Agreement §8.b, retrieved 2026-12-30:

> “The software is licensed, not sold, and Microsoft reserves all rights to the software not expressly granted by Microsoft, whether by implication, estoppel, or otherwise. This license does not give you any right to, and you may not:”

> “ii. disassemble, decompile, decrypt, hack, emulate, exploit, or reverse engineer any software or other aspect of the Services that is included in or accessible through the Services, except and only to the extent that the applicable copyright law expressly permits doing so;”

> “iv. publish, copy, rent, lease, sell, export, import, distribute, or lend the software or the Services, unless Microsoft expressly authorizes you to do so;”

**Important:** §8.b.ii is broader than “disassembly/decompilation.” It also names **“emulate”** and **“reverse engineer any software or other aspect of the Services.”** The stated exception is limited to what “applicable copyright law expressly permits.” BREAD Research does **not** assume that any such exception applies to its activities. A legal determination would be required before relying on it.

## 3. Activity-by-activity assessment

| Activity | Apparent status | Notes |
|---|---|---|
| Downloading BDS in CI | **UNCLEAR** | The official page offers BDS for download after an EULA/Privacy consent checkbox, and the EULA contemplates downloading/using Services. However, no official automated CI download API or non-interactive acceptance path is documented on the page. An agent or workflow must not accept the EULA/checkbox on the owner’s behalf. |
| Running BDS | **UNCLEAR** | The EULA expressly says games may be downloaded, installed, and played, and expressly grants **Java Edition** server hosting. It does **not** contain a corresponding express hosting grant for Bedrock Dedicated Server. The official BDS page advertises a free BDS download and says it can host a multiplayer world, but that page does not resolve the license scope. Do not treat running BDS as clearly allowed. |
| Behavior-pack data dumps | **UNCLEAR** | The official Bedrock page points to protocol documentation for modding, and BREAD’s Behavior Pack work uses a supported interface, but BREAD’s purpose includes reconstructing and reimplementing BDS behavior. MSA §8.b.ii covers “emulate” and “reverse engineer any software or other aspect of the Services”; these terms do not expressly authorize extracting behavior for an independent reimplementation. Publication of raw dumps is additionally unclear. |
| Behavioral experiments | **UNCLEAR** | Controlled experiments intended to uncover BDS implementation behavior for an independent implementation may fall within “reverse engineer”/“emulate” of “any software or other aspect of the Services” under MSA §8.b.ii. The EULA does not expressly grant Bedrock server hosting or behavioral-reimplementation rights. Do not assume a copyright-law exception applies. |
| ELF metadata triage | **UNCLEAR — treat as PROHIBITED pending legal review** | `file`/`readelf` metadata inspection is not literally named in §8.b.ii, but the MSA broadly prohibits reverse engineering software. BREAD does not assume a copyright-law exception. Keep this activity on hold. |
| Disassembly | **PROHIBITED on the face of MSA §8.b.ii** | §8.b.ii expressly names “disassemble.” The only stated exception is an applicable copyright-law permission; BREAD does not assume that exception applies. |
| Ghidra decompilation | **PROHIBITED on the face of MSA §8.b.ii** | §8.b.ii expressly names “decompile.” The only stated exception is an applicable copyright-law permission; BREAD does not assume that exception applies. |

### 3.1 Concrete scope of the EULA grants

- **Expressly stated for games generally:** “you can download, install, and play them.”
- **Expressly stated for servers:** “For the server version of Minecraft: Java Edition, you can install it on a server and host online play.”
- **Not expressly stated for BDS:** a Bedrock Dedicated Server hosting grant, a right to emulate or reimplement BDS, or a right to extract BDS behavior for an independent implementation.
- **Expressly stated restriction:** “you must not distribute anything we've made unless we specifically agree to it,” with “distribute” defined to include giving copies of game software/content to others, commercial use, or letting others access it unfairly/unreasonably.
- **MSA §8.b.ii:** disassembly, decompilation, emulation, and reverse engineering of the Services are restricted except to the extent applicable copyright law expressly permits.

### 3.2 Consequence for the current roadmap

- **R3 (data extraction)** and **R6–R8 (behavior/differential/coverage)** are BDS-dependent and are **not cleared** by this document; their activity assessments are **UNCLEAR**.
- **R4 (BDS binary triage)** and **R5 (Ghidra pilot)** involve binary analysis and remain **on hold**.
- R2’s synthetic-ELF workflow is not a BDS activity and remains valid; its synthetic-only full-disassembly allowance must not be applied to BDS.
- If the owner wants progress without BDS acquisition, see §6 (official public documentation option).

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

Everything else should be treated as **not publishable by default**. Raw behavior-pack dumps, world files, logs, and extracted block/item data are especially risky because they may reproduce game content or distributions of “anything we've made” under the EULA. Behavioral specifications derived from reverse engineering/emulation also require review before publication. Any proposal to publish such data requires explicit owner approval after review.

### 5.3 Handling rules if acquisition is ever approved

- Acquire only from the official page after the owner’s explicit EULA acceptance.
- Keep the download and extracted files under ephemeral storage outside Git, such as `$RUNNER_TEMP`.
- Do not upload BDS files or raw logs as artifacts; upload only independently authored reports after an explicit allowlist review.
- Do not use cache actions for BDS files or derived data.
- Avoid printing raw BDS output to public workflow logs; if logs must be retained internally, sanitize them before any publication.
- Delete temporary BDS files at the end of the job.

## 6. Option: research from official public documentation (no BDS acquisition)

This option avoids downloading or running BDS entirely, but it is not automatically free of terms: each source has its own license and the official terms still apply. **Do not copy or redistribute source documents or assets into this public repository unless the source’s license permits it and attribution requirements are met.** Items not individually reviewed below are **UNVERIFIED**.

| Official source | URL | License / terms checked (2026-12-30) | Status / caveats |
|---|---|---|---|
| **Mojang Bedrock Protocol Documentation** (`Mojang/bedrock-protocol-docs`) | https://github.com/Mojang/bedrock-protocol-docs | `LICENSE`: “(c) Mojang AB. All rights reserved. By downloading the files in this repository, you agree to the [Minecraft End User License Agreement] and that these files are subject to its terms.” | Checked. Not an open-source license; **EULA applies**. No permission to republish the documentation or assets found. Research may read it subject to the EULA; do not copy it into the repo. |
| **Mojang Bedrock Add-On Samples** (`Mojang/bedrock-samples`) | https://github.com/Mojang/bedrock-samples | `LICENSE.md`: same Mojang “All rights reserved” notice and Minecraft EULA incorporation. | Checked. **EULA applies**; no open license found. Per-file/asset terms beyond the repo notice: **UNVERIFIED**. |
| **Minecraft Creator documentation source** (`MicrosoftDocs/minecraft-creator`) | https://github.com/MicrosoftDocs/minecraft-creator | `LICENSE`: Creative Commons Attribution 4.0 International (**CC-BY-4.0**). | Checked. CC-BY-4.0 requires attribution and license notice for reused material; exact attribution scope for individual docs/assets: **UNVERIFIED**. |
| **Minecraft Creator documentation rendered site** (Microsoft Learn) | https://learn.microsoft.com/minecraft/creator/ | Microsoft Learn **Terms of Use** (retrieved 2026-12-30) state a personal/non-commercial limitation and restrictions on copying/derivative works unless explicit license terms control; the `MicrosoftDocs/minecraft-creator` repo declares CC-BY-4.0. | Site terms checked; interaction/priority between Learn TOU and repo CC-BY-4.0: **UNVERIFIED**. Treat reuse as requiring review. |
| **Microsoft Minecraft Samples** (`microsoft/minecraft-samples`) | https://github.com/microsoft/minecraft-samples | `LICENSE`: MIT License (Copyright (c) Microsoft Corporation). README also points to Microsoft trademark guidance. | Checked at repo level. Per-folder/sample asset and trademark terms: **UNVERIFIED**. |
| **Minecraft Bedrock Server Download page** | https://www.minecraft.net/en-us/download/server/bedrock | Official page; no separate content license identified. It presents the EULA/Privacy consent and server download. | Page content/terms checked only at a high level; standalone license for reusing page text/assets: **UNVERIFIED**. Not a substitute for BDS behavior data. |
| **Minecraft EULA and Microsoft Services Agreement** | https://www.minecraft.net/en-us/eula and https://www.microsoft.com/en-us/servicesagreement/ | Legal terms governing Minecraft services/software; not a content reuse license. | Checked for this document. Re-check before any decision. |

### 6.1 What this option can and cannot answer

- **Can:** study documented add-on formats, protocol schemas, creator documentation, sample behavior packs, official version notes, and documented behavior/protocol changes; build independent test fixtures and specifications from published documentation.
- **Cannot by itself:** establish undocumented BDS implementation behavior, update ordering, internal algorithms, or exact server behavior under adversarial inputs. Those questions require either BDS experimentation or explicit permission/legal clearance.
- **Attribution:** if using CC-BY-4.0 or MIT material, preserve the license, copyright notice, attribution, and modification notices as required; do not relicense third-party material as BREAD-owned.
- **No BDS acquisition:** this option requires no BDS download, no EULA checkbox, and no BDS binary handling.

## 7. Proposed behavior-only roadmap if binary analysis stays on hold

**Risk statement:** a behavior-only path reduces risk compared with binary analysis, but it does **not** remove it. Behavioral experiments and behavior-pack extraction can still be characterized as reverse engineering or emulation of “any software or other aspect of the Services” under MSA §8.b.ii, and the EULA does not expressly grant BDS hosting or reimplementation rights. This path still requires the owner’s decision and, where appropriate, legal review or written permission.

If the owner decides that binary analysis remains on hold, R4 and R5 do not run. The behavior-side path becomes:

### B0 — Authorization and handling gate

- Owner decides whether to accept the EULA personally and whether BDS acquisition/use is approved.
- Confirm the official download path and any updated terms/checksum information.
- Establish ephemeral storage and public-artifact/log hygiene; no agent/workflow acceptance.
- Record whether legal review or written permission is being sought.
- **Exit criterion:** explicit owner decision recorded; no acquisition without it.

### B1 — Data extraction proof of concept (maps to R3)

- Start only after B0 approval and any required legal clearance.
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

## 8. Decision requested

The owner should choose one path explicitly:

1. **Behavior-only path approved with conditions** — B0 then B1–B4; binary analysis remains on hold; public output limited per §5; risk is reduced but not removed.
2. **Binary-analysis activities remain on hold indefinitely** — behavior path may proceed only after separate approval.
3. **Seek legal review/express permission** before any binary analysis or publication of BDS-derived data.
4. **No BDS acquisition; official-documentation research only** — use §6; no BDS download, EULA acceptance, or BDS-derived data.
5. **Ask Mojang/Microsoft for written permission** — use the draft below; only the owner sends it.

### 8.1 Draft written-permission request (not sent)

> **Subject:** Request for written permission regarding independent behavioral research on Minecraft Bedrock Dedicated Server
>
> Dear Mojang/Microsoft team,
>
> I am the owner of **BREAD Research**, an independent, non-commercial research project that studies observable behavior of Minecraft Bedrock Dedicated Server (BDS) in order to document and independently implement compatible behavior. We are not distributing Mojang/Microsoft software, assets, or decompiled source code.
>
> We would like written clarification or permission concerning the following activities:
>
> 1. Downloading the official Bedrock Dedicated Server package from the official Minecraft download page and running it in a controlled, non-public test environment under the Minecraft EULA and Microsoft Services Agreement.
> 2. Using official Behavior Packs and controlled world fixtures to observe and record server behavior, including update ordering and block/redstone mechanics.
> 3. Performing static analysis of the official BDS Linux binary, including ELF metadata inspection, disassembly, and headless decompilation, solely to understand behavior and interoperability, with no redistribution of the binary or decompiled/disassembled output.
> 4. Publishing independently written behavioral specifications, test procedures, and results, and publishing limited non-expressive provenance metadata such as version/build strings and SHA-256 hashes.
> 5. Clarifying what, if any, BDS-derived data may be published in a public research repository, and what attribution, scope limits, or separate license terms would apply.
>
> We will not redistribute the BDS binary, extracted assets, bulk decompilation output, or raw game data, and we will follow any conditions you specify. Please let us know whether written permission is possible and what terms or process we should use.
>
> Thank you,
> [Owner name]
> [BREAD Research contact/repository]

**Do not send this request without the owner’s explicit instruction.** It is a draft only.

## 9. Owner decision record (2026-12-30)

The owner selected **options 4 and 5**:

- **Option 4 — Official public documentation only:** work from publicly documented official sources (§6). This is the active research path.
- **Option 5 — Seek written permission:** pursue written permission from Mojang/Microsoft using the draft in §8.1. The **owner will send the request personally**. Request status: **NOT YET SENT**.
- **No BDS acquisition:** do not download BDS. Do not accept the EULA or the download-page consent checkbox. No agent or workflow may perform acceptance on the owner’s behalf.
- **Hold:** R3, R4, R5, and every BDS-dependent milestone (including behavior-only B0–B4 and differential/coverage work) remain on hold. Documentation-only research under §6 may proceed.
- **Publication:** continue to follow the public-repository restrictions in §5; no BDS files or BDS-derived data in Git, artifacts, caches, or logs.

### 9.1 Official permission-request channel findings (2026-12-30)

**No dedicated official channel specifically for EULA/MSA §8.b.ii reverse-engineering or emulation permission could be verified.** The closest official starting points found are:

1. **Minecraft Usage Guidelines** — https://www.minecraft.net/en-us/usage-guidelines (retrieved 2026-12-30). The guidelines state: “If something isn't covered by these guidelines and we haven't otherwise said it's okay, that probably means we don't want you to do it. In any case if it isn't covered, please don't do it without getting written permission from us.” The page links:
   - “submit a partnership proposal” → https://aka.ms/mc-partnerships
   - “Contact us” → https://help.minecraft.net/hc/en-us/articles/4408904068621-Feedback-and-Fan-Mail
   - **Unverified:** whether these routes accept or route a software reverse-engineering/EULA permission request. They are the documented Minecraft community/partnership/help routes, not a verified legal-permissions desk.
2. **Microsoft “Use of Microsoft Copyrighted Content”** — https://www.microsoft.com/en-us/legal/intellectualproperty/permissions (retrieved 2026-12-30). The page directs written questions about usage or licensing of Microsoft copyrighted materials to Microsoft Corporation, One Microsoft Way, Redmond, WA 98052-6399, and separately points game-content questions to the Game Content Usage Rules. **Unverified:** whether this copyright-permissions address handles EULA §8.b.ii software reverse-engineering/emulation requests; the page concerns copyrighted content usage and licensing generally.

**Recommendation:** the owner may send the §8.1 request through the Minecraft Usage Guidelines/Help Center route and/or the Microsoft legal address above, but because no dedicated channel was verified, the owner should expect routing or a request for legal review. No request has been sent by the agent.

The decision is recorded above. Until the owner changes it or obtains written permission, no workflow may download BDS, accept the EULA, upload BDS-derived data, or begin R3/R4/R5 or other BDS-dependent work.

## 10. Proposed first documentation-only milestone (not started)

**Proposed ID:** D1 — Redstone Repeater documentation-only hypothesis specification

**Status:** Proposal only; not authorized and not started.

**Scope**

- Study **one redstone component: the Redstone Repeater**.
- Use only publicly documented official sources listed in §6; primary candidates are Microsoft Learn Minecraft Creator documentation, Mojang Bedrock Protocol Documentation, and Mojang Bedrock Add-On Samples.
- No BDS download, server execution, EULA acceptance, binary analysis, or game-asset copying.
- Write every statement in BREAD Research’s own words; do not paste documentation passages or copy assets.

**Claim record requirements**

Every claim in the milestone must be a separate record with at least:

- `claim_id` and `component` (`redstone_repeater`)
- `statement` — a concise paraphrase in our own words
- `source_url` — direct URL to the official page or repository file
- `retrieved_on` — retrieval date (`YYYY-MM-DD`)
- `source_locator` — section/file/field when available
- `claim_type` — `hypothesis`
- `confidence` — `UNVERIFIED`
- `limitations` — what the source does not establish
- `open_questions` — follow-up questions for future BDS observation or permission-based research

No claim may be promoted above `UNVERIFIED` in this milestone. Multiple citations may support one claim, but each claim still requires at least one source URL and retrieval date.

**Proposed outputs (not created yet)**

- A short specification draft for the Redstone Repeater in `specs/redstone/repeater.md`
- A machine-readable claim ledger under `experiments/redstone/` or `specs/redstone/` matching the fields above
- A source/license note recording which official sources were used, their license terms, and any reuse restrictions

**Acceptance criteria (proposed)**

- Only official public sources are used for claims; any non-official material is omitted or clearly marked as an unverified lead rather than a source of a claim.
- Every claim has a source URL, retrieval date, own-words statement, `claim_type: hypothesis`, and `confidence: UNVERIFIED`.
- No copied documentation text or assets are committed.
- Documented block/component facts are kept separate from behavior questions the sources do not answer.
- The claim ledger and spec agree on IDs and statements.
- The milestone produces no BDS files, no BDS-derived raw data, and no behavioral claims above `UNVERIFIED`.

**Questions official sources may not answer (to verify and record, not assume)**

- Exact tick-level Repeater delay semantics and update scheduling in Bedrock
- Update ordering and priority relative to neighboring blocks and other redstone components
- Pulse behavior under rapid changes, especially pulse shortening, extension, or loss
- Locking behavior and interactions with comparators, observers, pistons, and other components
- Behavior across chunk boundaries, chunk unload/reload, world save/reload, and server restarts
- Version-specific differences between Bedrock releases and any undocumented edge cases

These gaps are the reason the milestone remains hypothesis-only and does not replace controlled BDS observation or written permission.
