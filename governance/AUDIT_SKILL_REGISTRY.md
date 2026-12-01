# AUDIT_SKILL_REGISTRY

**Purpose:** every third-party Skill, MCP server, plugin or dev tool considered for this project, with its security review and approval status. Nothing third-party is installed without an entry here marked Approved.

Review checklist (all must be answered): full instructions read · bundled scripts read · permissions · filesystem access · network access / data egress · dependencies · source reputation & maintenance · prompt-injection / policy-override text · usefulness · decision.

| Name | Source | Version | Date | Purpose | Permissions / egress | Security review | Functional evaluation | Status |
|---|---|---|---|---|---|---|---|---|
| audit-trail (listing referenced in founder brief) | mcpmarket.com listing | n/a | 2026-12-01 | Audit trail of decisions | Unknown — page not retrievable | Not performed (could not read contents) | Concept adopted, implemented in-house (ADR-006) | **Not installed** |
| audit-trail-helper | github.com/jeremylongshore/claude-code-plugins-plus-skills (via tessl / skills.sh) | n/a | 2026-12-01 | Audit-trail scaffolding | Not reviewed | Not performed | Superseded by in-house tool | **Not installed** |
| signed-audit-trails recipe | github.com/wshobson/agents | n/a | 2026-12-01 | Signed audit logs | Not reviewed | Not performed | Idea of signing noted for later (GPG-signed tags at phase gates) | **Not installed** |
| gitleaks (GitHub Action) | github.com/gitleaks/gitleaks-action | v2.3.9 @ `ff98106e4c7b2bc287b24eaf42907196329070c7` | 2026-12-01 | Secret scanning in CI | Reads repo in CI runner; no secrets passed besides GITHUB_TOKEN | Widely used OSS; runs inside GitHub Actions; license key not required for personal accounts | Required by Part 8.5 | **Approved (CI only)** |
| actions/checkout, actions/setup-python | GitHub | checkout v4.2.2 @ `11bd71901bbe5b1630ceea73d27597364c9af683`; setup-python v5.6.0 @ `a26af69be951a213d495a4c3e4e4022e16d87065` | 2026-12-01 | CI | Standard | First-party | Needed | **Approved** |
| actions/setup-node | GitHub | v4.4.0 @ `49933ea5288caeca8642d1e84afbd3f7d6820020` | 2026-12-01 | CI: Node 22 for TypeScript packages | Standard; pnpm cache only | First-party | Needed for T-201 | **Approved (CI only)** |
| pnpm/action-setup | github.com/pnpm/action-setup | v4.4.0 @ `fc06bc1257f339d1d5d8b3a19a8cae5388b55320` | 2026-12-01 | CI: installs pnpm | Downloads pnpm; no secrets passed | Official pnpm action, widely used; pinned by SHA | Needed for T-201 | **Approved (CI only)** |
| npm dev dependencies (typescript ~6.0, vitest 5, @vitest/coverage-v8 5, eslint 10, typescript-eslint 8, @eslint/js 10, @types/node 22) | npm registry | exact versions in `pnpm-lock.yaml` | 2026-12-01 | Build, test, lint tooling | Dev/CI only, not shipped; no network at runtime | Mainstream OSS; lockfile + `--frozen-lockfile` in CI; TypeScript held at 6.0 because typescript-eslint 8.74 supports <6.1 | Needed for T-201 | **Approved (dev only)** |
| Claude in Chrome / built-in browser / Gmail / Calendar / Drive connectors | Anthropic / Google | session | 2026-12-01 | Available in this environment | Access to personal accounts | High sensitivity | Not needed for current tasks | **Not used**; calendar write access forbidden (PR-04) |
