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

## 2. Controls and their limits

Stated honestly: what each control catches, and what it does not.

| Control | Where | Catches | Does not catch |
|---|---|---|---|
| Unit tests for governance tooling | `tests/`, CI | regressions in the scripts below | anything outside those scripts |
| Task-board and audit-record rules (schema; Completed needs a cited PASS/CONDITIONAL PASS record listing the task; 13 mandatory fields; reviewer ≠ implementer) | `scripts/check_project.py`, CI | missing/forged-by-omission records, self-approval by name | a reviewer name that is truthful-looking but false (see Q-14 control below) |
| Data-safety guard (forbidden extensions/names, files >1 MB) | `scripts/check_project.py`, CI, `.gitignore` | course PDFs, photos, notebooks, the mastery tracker, exports | personal data pasted into an allowed file type (secret scan and review cover part of this) |
| In-tree hash chain | `scripts/audit/audit_chain.py verify --strict`, CI | edited records, deleted records whose chain line remains, edited/reordered middle lines, unsealed records | removing the newest record with its line; a full consistent rewrite |
| Git-anchored append-only check | `scripts/audit/check_append_only.py <base>`, CI | the two gaps above, for any state that was ever pushed and is in the PR/push range | changes made and erased between two pushes; history rewritten on `main` itself (blocked by branch protection once enabled) |
| Edit hook | `scripts/hooks/protect_audits.py` (PreToolUse) | Edit/Write on sealed records or `chain.jsonl` in a Claude Code session; fails closed if the chain is unreadable | — |
| Bash hook (best effort) | same hook | obvious write commands naming the audit tree | obfuscated commands (variables, scripts); CI is the authoritative control |
| Auditor isolation | `/task-audit`: auditors run with `isolation: worktree`, no Edit/Write tools; orchestrator records `git status --porcelain`, `HEAD` and `git ls-remote` before and after | any change an auditor makes to the main tree or the remote → audit invalid | an auditor's Bash *could* still push before the check runs; detected afterwards, not prevented, until branch protection (residual risk, DE-0006, needs founder acceptance) |
| Report binding (Q-14) | orchestrator stores the report's SHA-256 in the PR body at sealing; the Chief Auditor compares sealed records with the agent transcripts at Gate B | a record altered between the auditor's output and sealing | a dishonest orchestrator that also edits the transcript (out of scope for a single-founder project) |
| No secrets committed | gitleaks in CI | known secret patterns | novel formats |
| No merge to `main` without green CI and a human | branch protection — **not yet enforced** | — | until enabled, only the deny rules in `.claude/settings.json` and process stop a push to `main` |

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
