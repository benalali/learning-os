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
| Task-board and audit-record rules (schema; Completed needs a cited PASS/CONDITIONAL PASS record listing the task; 13 mandatory fields; reviewer ≠ implementer) | `scripts/check_project.py`, CI | missing/forged-by-omission records, self-approval by name | a reviewer name that is truthful-looking but false (see Q-14 control below). Every record naming a task counts, cited or not; reviewer and implementer may share no role token |
| Data-safety guard (forbidden extensions/names, files >1 MB) | `scripts/check_project.py --since <base>`, CI, `.gitignore` | course PDFs, photos, slides, spreadsheets, notebooks, the mastery tracker, exports — at HEAD and in every commit of the range | personal data pasted into an allowed file type (secret scan and review cover part of this) |
| In-tree hash chain | `scripts/audit/audit_chain.py verify --strict`, CI | edited records, deleted records whose chain line remains, edited/reordered middle lines, unsealed records | removing the newest record with its line; a full consistent rewrite |
| Git-anchored append-only check | `scripts/audit/check_append_only.py <base>`, CI, on the PR head (not GitHub's test merge), walking every commit against **every** parent, against the PR base and, on every PR update, the previous PR head (fails if that head cannot be fetched) | the two gaps above, for any state that was ever pushed, including a force-push that rewrites records existing only on the PR branch | changes made and erased between two pushes (never pushed, so never public); history rewritten on `main` itself (blocked by branch protection once enabled) |
| Edit hook | `scripts/hooks/protect_audits.py` (PreToolUse) | Edit/Write on sealed records or `chain.jsonl` in a Claude Code session; fails closed if the chain is unreadable | — |
| Bash hook (best effort) | same hook | obvious write commands naming the audit tree, incl. `find -delete/-exec` and command substitution after the sanctioned command | obfuscated commands (variables, scripts); CI is the authoritative control |
| Auditor isolation | `/task-audit`: auditors spawned as their named agent type (tool list: Read, Grep, Glob, Bash; no connectors), `isolation: worktree`; orchestrator records `git status --porcelain --ignored`, `HEAD` and `git ls-remote` before and after | any change an auditor makes to the main tree (incl. ignored files such as `private/`) or the remote → audit invalid | an auditor's Bash *could* still push before the check runs (detected, not prevented, until branch protection); actions through external connectors are not detected at all, so they are prevented only by spawning the named agent type; an environment that cannot spawn named agent types cannot meet T-004 (AUD-TASK-0003 S2-01). Residual risks accepted by the founder (DE-0009); verified not callable in AUD-TASK-0007/0008 |
| Report binding (Q-14) | orchestrator stores the report's SHA-256 in the PR body at sealing; the Chief Auditor compares sealed records with the agent transcripts at Gate B | a record altered between the auditor's output and sealing | a dishonest orchestrator that also edits the transcript (out of scope for a single-founder project) |
| No secrets committed | gitleaks in CI | known secret patterns | novel formats |
| No merge to `main` without green CI and a human | branch protection — **not yet enforced** | — | until enabled, the deny rules in `.claude/settings.json` only partly deter a push or merge to `main` (git push variants; `gh pr merge`, `gh repo edit`, `gh api -X …` are denied, but other variants exist); process is the main control |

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
