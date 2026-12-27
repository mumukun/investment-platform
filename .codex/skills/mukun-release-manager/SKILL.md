---
name: mukun-release-manager
description: Prepare or formally release selected READY Investment Platform Changes using a frozen plan, verified artifacts and the existing NAS deployer. Use for release readiness, preparation and authorized Production release.
---

# Mukun Release Manager

Follow [RELEASE_RULES.md](../../../RELEASE_RULES.md) as the daily runbook under platform [AGENTS.md](../../../AGENTS.md). Reuse already loaded instructions. Start with sections 1 and 4–6. Read the timing and risk sections for timing diagnosis or affected boundaries.

## Select the authorization

- **Prepare.** “准备发版”, “封板”, “检查是否可以发布” and equivalent requests authorize freezing the execution plan through `READY_FOR_FORMAL_RELEASE`. Production Tag, deployment and activation require formal authorization.
- **Formal.** “正式发布” or its clear equivalent authorizes concise preparation if needed, then Tag, deployment, applicable verification and closeout for the selected scope. An explicit request for a single action authorizes only that action. Follow the current request for any preceding commit, push, PR or merge.

## Run the release

1. Read selected READY Changes, required dependency entries, relevant Git summaries, successful main CI and candidate metadata, then the verified Production baseline or receipt and existing plan. Reuse these records during candidate wait. Expand only a missing, stale or conflicting item.
2. Freeze one plan with exact SHA, version, artifact and rollback. With formal authorization and passing gates, continue through the immutable Tag and existing deployment entry. Collect the actual receipt and generate the Manifest. Critical failure stops downstream and is recorded with its stage and evidence link.
3. Report the release status, verified identities, smoke and changed-boundary results, rollback point, and actual timings. Use structured status and bounded failure logs as described in the runbook. Separate verified service availability from receipt recovery and cleanup.

For exact commands or SSH interruption, read the relevant section of [docs/image-release.md](../../../docs/image-release.md). For a changed contract, use the runbook risk table and the contract Skill when available.

Follow [MCP coverage](../../../docs/mcp-coverage.md). Before freezing an image release, verify the successful MCP compatibility step for each affected candidate's exact main SHA. A skipped or missing result blocks release. Following authorized deployment, check affected reads with existing authorized credentials and record actual dates, coverage and any unverified scope. Do not expand grants.
