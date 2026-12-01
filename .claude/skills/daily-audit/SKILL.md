---
name: daily-audit
description: Run Gate B at the end of a development session: review the day's commits, CI, findings and plan drift; write the daily report and handoff. Use as the last step of every session.
---

# Gate B — daily audit and handoff

1. Collect evidence: `git log --since=midnight --stat`, CI results for pushed SHAs (`gh api repos/benalali/learning-os/commits/<sha>/check-runs`), test/check output, open PRs, new findings.
2. Spawn `chief-auditor` with: EXECUTION_PLAN milestones for the current phase, TASK_BOARD, the evidence above, and open findings. Ask for a Gate B report (audit ID `AUD-DAY-NNNN`): progress vs plan, unresolved bugs/debt, failed tests, architecture risks, vision alignment, required changes for tomorrow.
3. Save to `.claude/audits/daily-reviews/`, seal it, update `governance/AUDIT_FINDINGS.md`, `governance/AUDIT_METRICS.md`, `project-management/QUALITY_REPORT.md`, `RISKS.md`.
4. Update `TASK_BOARD.md`, append `DAILY_LOG.md` (include last commit SHA), overwrite `NEXT_ACTION.md` so a fresh session can continue.
5. Commit on the working branch and push (never to main directly).
