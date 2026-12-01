# TASK_BOARD

**Authoritative source of task status.** GitHub issues/PRs reference task IDs; if they disagree, this file wins and the other is corrected.

Rules (enforced by `scripts/check_project.py` in CI):
- Status ∈ Backlog · Ready · In Progress · Blocked · In Review · Completed
- A task may be **Completed** only when (a) its Verification cell cites an audit record whose `requirements` list the task ID, (b) the newest such record has verdict PASS or CONDITIONAL PASS (CONDITIONAL PASS findings must be in `governance/AUDIT_FINDINGS.md`), and (c) the PR is merged to `main`. CI checks (a) and (b); (c) is checked by the reviewer of the board change.
- Dependencies must reference existing task IDs.

| ID | Description | Priority | Dependencies | Agent | Status | Acceptance criteria | Verification |
|---|---|---|---|---|---|---|---|
| T-001 | Phase 0 current-state audit and repository map | P0 | — | product-architect | In Review | Inventory of assets, map of built app, strengths/weaknesses with evidence labels | Rounds 1–3 FAIL/INCOMPLETE (AUD-TASK-0001..0006); round 4 AUD-TASK-0007/0008 CONDITIONAL PASS at 2358667; delta AUD-TASK-0009/0010 CONDITIONAL PASS at b3d0e29; Low leftovers F-0053..F-0057 for a follow-up PR |
| T-002 | Project-management files (11) with defined purposes | P0 | T-001 | project-manager | In Review | All 11 files exist, each states its purpose; check script passes | Rounds 1–3 FAIL/INCOMPLETE (AUD-TASK-0001..0006); round 4 AUD-TASK-0007/0008 CONDITIONAL PASS at 2358667; delta AUD-TASK-0009/0010 CONDITIONAL PASS at b3d0e29; Low leftovers F-0053..F-0057 for a follow-up PR |
| T-003 | Development agent definitions | P0 | — | project-manager | In Review | Each agent: responsibility, inputs/outputs, tools, data access, escalation, evaluation | Rounds 1–3 FAIL/INCOMPLETE (AUD-TASK-0001..0006); round 4 AUD-TASK-0007/0008 CONDITIONAL PASS at 2358667; delta AUD-TASK-0009/0010 CONDITIONAL PASS at b3d0e29; Low leftovers F-0053..F-0057 for a follow-up PR |
| T-004 | Audit council agents + governance docs (7) | P0 | — | project-manager | In Review | 8 auditor definitions; 7 governance docs; *[reworded 2026-12-01 by the implementer, pending founder confirmation (F-0033, DE-0011) — original: "reviewers have no write tools"]* reviewers have no Edit/Write tools, run in an isolated worktree, and any change they make is detected and voids the audit (ADR-010) | Rounds 1–3 FAIL/INCOMPLETE (AUD-TASK-0001..0006); round 4 AUD-TASK-0007/0008 CONDITIONAL PASS at 2358667; delta AUD-TASK-0009/0010 CONDITIONAL PASS at b3d0e29; Low leftovers F-0053..F-0057 for a follow-up PR |
| T-005 | Hash-chained audit trail + tests + protecting hook | P0 | — | backend-engineer | In Review | Append/verify CLI; tamper and deletion detected in tests; hook blocks edits to sealed records | Rounds 1–3 FAIL/INCOMPLETE (AUD-TASK-0001..0006); round 4 AUD-TASK-0007/0008 CONDITIONAL PASS at 2358667; delta AUD-TASK-0009/0010 CONDITIONAL PASS at b3d0e29; Low leftovers F-0053..F-0057 for a follow-up PR |
| T-006 | CI: tests, project checks, audit-chain verify, secret scan | P0 | T-005 | qa-engineer | In Review | Workflow runs green on PR; failure on injected violation demonstrated locally | Rounds 1–3 FAIL/INCOMPLETE (AUD-TASK-0001..0006); round 4 AUD-TASK-0007/0008 CONDITIONAL PASS at 2358667; delta AUD-TASK-0009/0010 CONDITIONAL PASS at b3d0e29; Low leftovers F-0053..F-0057 for a follow-up PR |
| T-007 | Unified instructions: CLAUDE.md, CONTRIBUTING, SECURITY, PR template, session-start skill | P0 | T-002 | technical-writer | In Review | Session-start procedure lists files to read; approval boundaries stated once | Rounds 1–3 FAIL/INCOMPLETE (AUD-TASK-0001..0006); round 4 AUD-TASK-0007/0008 CONDITIONAL PASS at 2358667; delta AUD-TASK-0009/0010 CONDITIONAL PASS at b3d0e29; Low leftovers F-0053..F-0057 for a follow-up PR |
| T-008 | Import artifact source (`_mvp`, builds, e2e) into repo | P0 | — | backend-engineer | Blocked | Reproducible build producing byte-identical or explained-diff artifact | Blocked: repo is public; needs founder decision + export from other project |
| T-101 | Notebook OCR/vision accuracy study design (20 pages) | P1 | T-001 | ai-engineer | Backlog | Protocol, metrics, consent for using personal pages | — |
| T-102 | Pricing / willingness-to-pay pre-sale design | P2 | — | product-researcher | Backlog | Survey + landing copy draft in Hebrew | — |
| T-103 | Privacy-law and content-rights brief (for counsel) | P1 | — | security-engineer | Backlog | Questions list for counsel; data inventory | — |
| T-104 | PRD v1 approval | P0 | T-101 | product-researcher | Backlog | Founder approves requirements with IDs | — |
| T-201 | Monorepo tooling: pnpm, TypeScript strict, vitest, eslint, CI | P0 | T-006 | backend-engineer | Backlog | `pnpm test` and `pnpm lint` run in CI | — |
| T-202 | content-schema package + validation of all exercises | P0 | T-201, T-008 | backend-engineer | Backlog | Every exercise validates or is listed with reason | — |
| T-203 | learner-model package (port of `assess()` + tests + versioned config) | P0 | T-201 | ai-engineer | Backlog | Parity tests vs current artifact on fixture logs; ≥90% branch coverage | — |
| T-204 | eval-harness (calibration on replayed logs) | P1 | T-203 | ai-engineer | Backlog | Brier/log-loss vs baseline reported | — |
| T-205 | planner package (exam-weighted priority) | P1 | T-203 | ai-engineer | Backlog | Matches PR-40; explanations included | — |
| T-301 | Artifact: fix double-counted re-marks | P0 | T-008 | frontend-engineer | Backlog | Re-mark within 60 s edits same doc; test proves it | — |
| T-302 | Artifact: real start/pause/stop timer | P0 | T-008 | frontend-engineer | Backlog | t0/t1 recorded; pause excluded | — |
| T-303 | Physics midterm simulation pack (real past exams) | P0 | T-302 | frontend-engineer | Backlog | 8–10 real questions, guided solutions, timed no-hint mode | — |
| T-304 | Mistake book + pre-exercise checklist | P1 | T-301 | frontend-engineer | Backlog | PR-30, PR-31 | — |
| T-305 | Missing units: calculus derivatives, switching 12–13 | P1 | T-008 | content (ai-engineer) | Backlog | Units validate; answers SymPy-checked where numeric | — |
| T-306 | Final-exam mode for three courses | P1 | T-303 | frontend-engineer | Backlog | PR-41, PR-42 per course | — |
| T-401 | Ingestion accuracy study execution | P1 | T-101 | ai-engineer | Backlog | Accuracy per field with CI on 20 pages | — |
