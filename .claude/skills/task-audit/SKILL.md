---
name: task-audit
description: Run Gate A (task-level audit) on a finished task or PR with independent auditor subagents, then save and seal the report. Use after every meaningful implementation task.
---

# Gate A — task audit

Inputs: task ID(s), requirement IDs, branch, PR number.

1. Get the exact commit: `git rev-parse HEAD`. Run the full local checks and keep raw output.
2. Choose reviewers per `project-management/EXECUTION_PLAN.md` §Audit requirements (always add `security-privacy-auditor` if data, auth, CI, secrets, agents, dependencies or public exposure are touched). The implementer is never a reviewer.
3. For each reviewer, spawn the subagent with a neutral brief containing: the **verbatim** requirement/acceptance text from TASK_BOARD and PRD, the commit SHA, branch, diff range (`git diff main...HEAD --stat`), and the next free audit ID. Do **not** summarize the work as good, do not suggest a verdict, do not hide failing output.
4. Save each returned report verbatim to `.claude/audits/task-reviews/<audit_id>.md` (if the reviewer used the wrong ID, fix only the filename to match its front matter), then seal: `python3 scripts/audit/audit_chain.py append <files>`.
5. Add findings to `governance/AUDIT_FINDINGS.md`. Blocking (Critical/High) → implementer fixes → a *different* reviewer verifies with a new sealed record.
6. Update TASK_BOARD Verification with the audit IDs; Completed only after PASS/CONDITIONAL PASS and merge. Put audit IDs and SHA in the PR description.
