---
name: session-start
description: Resume Learning OS work safely at the start of any session: read plan, task board, logs, audits, git state, then pick the next task. Use first in every development session.
---

# Session start

1. Read `CLAUDE.md`, `project-management/NEXT_ACTION.md`, `project-management/TASK_BOARD.md`, the last entry of `project-management/DAILY_LOG.md`.
2. Read the newest record in `.claude/audits/daily-reviews/` and any task reviews since then; read open rows in `governance/AUDIT_FINDINGS.md`.
3. Run and keep the output:
   ```bash
   git status --short && git branch --show-current && git log --oneline -10
   git fetch origin --prune && git status -sb
   python3 scripts/audit/audit_chain.py verify --strict
   python3 scripts/check_project.py --since main
   python3 scripts/audit/check_append_only.py main
   ```
   Check open PRs: `gh api repos/benalali/learning-os/pulls?state=open`.
4. If the audit chain or project check fails, that is the first task (record a finding; do not continue other work).
5. Identify blockers (items in NEXT_ACTION "Waiting on the founder"). Do not work around founder approvals.
6. Choose the highest-priority **Ready** task whose dependencies are Completed and that has no open blocking finding. Set it In Progress, create the branch, and write a one-line plan in DAILY_LOG under today's date.
