---
name: change-manager
description: Manage an Investment Platform Change from scope and local validation through task branches, PRs and READY. Reuse the same Change across feedback in a delivery round. Use mukun-release-manager for release preparation or execution.
---

# Change Manager

Use the platform [AGENTS.md](../../../AGENTS.md) for Change, branch and authorization policy. Reuse instructions already in context. Only read [SYSTEM_MAP.yaml](../../../SYSTEM_MAP.yaml) entries and repository instructions relevant to affected work.

1. **Scope.** Read the chat's active Change first. Keep one Change per delivery round and add feedback as acceptance items. Split only for explicitly independent delivery or a concrete risk that prevents safe joint delivery. After release, link the next round to the prior Change. Read-only questions need no Change. For an authorized new Change, find the next unused date sequence and use [changes/TEMPLATE.md](../../../changes/TEMPLATE.md).
2. **Implement and validate.** Reuse the Change's task branch and worktree per affected repository. Keep unrelated work out. Use [development validation](../../../docs/development-validation.md) to select checks for functional outcomes, affected integration boundaries and relevant performance. Log the workload, result, skipped checks and evidence links once in the Change or PR.
3. **Deliver within authorization.** Default to local implementation, verification and demonstration. Follow explicit authorization for commit, push, PR and merge. Put version and necessary changelog updates in the business PR when a business release is needed. Review the scoped diff and reuse existing evidence unless the code, merge result or verification changes.
4. **Record status.** Report completed local work as REVIEW with actual Git status. READY requires merged PRs, passed required checks and recorded release and rollback impact. Local READY can precede one authorized governance closeout. Keep branch cleanup separate from readiness.

For release preparation or formal release, hand off the selected Change ID, merged PR/SHA, evidence links, and release/rollback impact to [mukun-release-manager](../mukun-release-manager/SKILL.md). That workflow uses the existing record directly.

For each business change, follow [MCP coverage](../../../docs/mcp-coverage.md). Record the affected pages, datasets, fields, rules and authorization boundary in the same Change. Update read adapters, catalog, declared contracts and MCP tests together. For exclusions record why. Never add a grant, collection trigger or write action as a side effect.
