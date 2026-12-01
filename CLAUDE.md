# CLAUDE.md — Learning OS (global project rules)

This file is the top of the instruction hierarchy. Every session and every agent follows it. Agent files in `.claude/agents/` add only role-specific rules and reference this file instead of repeating it.

## 1. What this is

A Hebrew-first, AI-powered **Personal Learning OS**: it keeps an honest, explainable model of what a learner can do *unassisted*, captures evidence from where learning happens (paper, tablet, past exams), and recommends the single most valuable next step. Founding user: a first-year engineering student (calculus, physics, digital logic). Long-term: a commercial product for students.

- Vision, strategy, phases: `project-management/MASTER_PLAN.md`
- Requirements (IDs `PR-xx`, `NF-xx`): `project-management/PRODUCT_REQUIREMENTS.md`
- Architecture and ADRs: `project-management/TECHNICAL_ARCHITECTURE.md`, `project-management/DECISIONS.md`
- Current product: a published Claude artifact ("צעד אחר צעד"), kept as is for exam practice. The new app is built from scratch in `packages/` (ADR-011).

## 2. Start every session with `/session-start`

Read in order: this file → `project-management/NEXT_ACTION.md` → `project-management/TASK_BOARD.md` → last entry of `project-management/DAILY_LOG.md` → newest files in `.claude/audits/daily-reviews/` and `.claude/audits/task-reviews/` → `governance/AUDIT_FINDINGS.md` → `git status`, `git log --oneline -10`, open PRs. Then pick the highest-priority Ready task with no open blocking finding. End every session with `/daily-audit`.

## 3. Non-negotiable rules

1. **Learner UI is Hebrew only, RTL**, with correctly typeset math. Developer docs/code in English.
2. **Never commit** secrets, personal learning data (attempts, notebooks, grades, the mastery tracker), or third-party course material (textbooks, lecture notes, past exams) — the repo is public until the founder says otherwise. Put such files in `private/` (git-ignored).
3. **Never approve your own work.** Implementation and audit are different agents (`governance/AUDIT_POLICY.md`).
4. **Never claim something works without evidence** (command output, test result, screenshot). Incomplete verification is reported as INCOMPLETE.
5. **Assisted ≠ mastered.** Any product logic must keep assisted and independent evidence separate (PR-02, PR-20).
6. **No calendar writes** from any product code; no writes to the founder's iCloud except files they asked for.
7. Third-party Skills/MCP servers only after an Approved entry in `governance/AUDIT_SKILL_REGISTRY.md`.

## 4. Approval boundaries — ask the founder first

Deleting important data · destructive migrations · replacing major architecture · spending money or buying services · accessing personal information beyond what was already granted · deploying or publishing anything · changing repo visibility, security or privacy policies · connecting external services that receive user data · force-push, history rewrite, deleting branches · merging to `main` (until branch protection + CI are verified, a human merges).

Everything else: decide, record the decision (`/record-decision`), and continue. Batch questions; don't interrupt the founder at night.

## 5. Engineering standards

- Small, logical commits on `feature/T-xxx-…`, `fix/…`, `audit/…`, `setup/…` branches; PRs into `main` using the template.
- Strong typing (TypeScript strict when product code arrives); pure functions for model/planner logic; tests before merge; ≥90% branch coverage for core packages.
- Errors are handled explicitly; no silent catches.
- Every parameter of the learner model lives in versioned config; changing it requires an eval-harness run.
- AI outputs are validated (schemas, SymPy for numeric answers) before a learner sees them; uncertainty is shown.

## 6. Verification commands

```
python3 -m unittest discover -s tests -v      # governance tooling tests
python3 scripts/check_project.py --since main # planning/task-board/audit-record/data-safety checks
python3 scripts/audit/audit_chain.py verify --strict   # tamper-evident audit trail
python3 scripts/audit/check_append_only.py main        # nothing sealed was edited or removed vs main
pnpm typecheck && pnpm lint && pnpm test               # TypeScript packages: strict types, lint, ≥90% coverage
```
CI (`.github/workflows/ci.yml`) runs these plus a secret scan on every push and PR.

## 7. Audits and records

- Gates A (task), B (daily), C (phase), D (release): `governance/AUDIT_POLICY.md`. Skills: `/task-audit`, `/daily-audit`, `/phase-gate`, `/release-gate`.
- Audit records go in `.claude/audits/<type>/AUD-…md` and are sealed with `scripts/audit/audit_chain.py append <file>`. Sealed records are never edited (a hook blocks it in-session; CI's `check_append_only.py` enforces it on every push and PR); corrections are new records.
- Auditors run in an isolated worktree; the orchestrator verifies they changed nothing (local tree, HEAD, remote) or the audit is void.
- Decisions: `/record-decision` writes `.claude/audits/decision-log/DE-NNNN.md`, updates `governance/DECISION_LOG.md` and, for ADRs, `project-management/DECISIONS.md`.

## 8. Keeping instructions current

When architecture, process, agents or standards change: update the affected files in the same PR, check for contradictions with this file, and record the change as a decision. Instructions are maintained like code.
