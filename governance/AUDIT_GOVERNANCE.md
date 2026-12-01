# AUDIT_GOVERNANCE

**Purpose:** how the audit system actually operates day to day: the workflow, the tooling that enforces it, how it connects to GitHub, and how sessions resume. Policy rules are in `AUDIT_POLICY.md`.

## 1. Flow of a change

```
task Ready (TASK_BOARD) → branch feature/T-xxx → implement + tests
   → CI (deterministic): unit tests · project checks · audit-chain verify · secret scan
   → Gate A: /task-audit skill spawns the relevant auditor agent(s) with the requirement IDs, diff and SHA
   → report written to .claude/audits/task-reviews/AUD-TASK-NNNN.md and sealed (audit_chain.py append)
   → blocking findings fixed by implementer → re-verified by a different reviewer → new sealed record
   → PR description links the audit IDs; TASK_BOARD Verification cell updated → founder/maintainer merges
```

## 2. Enforcement (deterministic, cannot be skipped by an agent)

| Control | Where |
|---|---|
| Unit tests for governance tooling | `tests/`, CI |
| TASK_BOARD schema; Completed requires an existing PASS/CONDITIONAL PASS audit record | `scripts/check_project.py`, CI |
| Required project/governance files exist | `scripts/check_project.py`, CI |
| Audit records tamper-evident (SHA-256 chain; edits and deletions detected) | `scripts/audit/audit_chain.py verify`, CI |
| Sealed records cannot be edited in a Claude Code session | `scripts/hooks/protect_audits.py` (PreToolUse hook in `.claude/settings.json`) |
| No secrets committed | gitleaks in CI |
| No merge to `main` without green CI and review | Branch protection — **not yet enforced** (requires private repo on a plan that supports it, or public repo; to be configured and verified after the visibility decision) |

## 3. GitHub integration

- Every audit record stores the commit SHA, branch and PR.
- PR template requires task IDs, tests run and audit IDs.
- An approval is void for later commits that touch audited files; the reviewer re-checks the delta.

## 4. Session continuity

The `/session-start` skill (and the SessionStart hook) make every new session read, in order: `CLAUDE.md` → `NEXT_ACTION.md` → `TASK_BOARD.md` → last `DAILY_LOG.md` entry → latest daily/task audits → open findings → `git status`/`git log`. The `/daily-audit` skill closes a session.

## 5. Scheduling (proposal — not configured)

The environment supports scheduled cloud runs (triggers). **None has been created.** Proposed, pending founder approval because it consumes the founder's usage:

- **Daily development run, 09:00 Israel time on weekdays (only on days and hours the founder sets):** runs `/session-start`, takes the top Ready task, implements on a branch, runs Gate A, opens/updates a PR, runs `/daily-audit`, updates NEXT_ACTION. It never merges, deploys, or touches personal data or the calendar.
- **Fallback if not approved:** the founder or coordinator starts a session that says "continue the Learning OS", which runs the same skills.

## 6. Metrics

Collected in `AUDIT_METRICS.md` at every daily audit.
