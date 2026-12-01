---
name: task-audit
description: Run Gate A (task-level audit) on a finished task or PR with independent auditor subagents, then save and seal the report. Use after every meaningful implementation task.
---

# Gate A — task audit

Inputs: task ID(s), requirement IDs, branch, PR number.

1. Get the exact commit: `git rev-parse HEAD`. Run the full local checks and keep raw output.
2. Choose reviewers per `project-management/EXECUTION_PLAN.md` §Audit requirements (always add `security-privacy-auditor` if data, auth, CI, secrets, agents, dependencies or public exposure are touched). The implementer is never a reviewer.
3. **Snapshot before:** save `git status --porcelain`, `git rev-parse HEAD` and `git ls-remote origin` to the scratchpad.
4. For each reviewer, spawn the subagent with `isolation: "worktree"` and a neutral brief containing: the **verbatim** requirement/acceptance text from TASK_BOARD and PRD, the commit SHA, branch, diff range (`git diff main...HEAD --stat`), and the next free audit ID. Do **not** summarize the work as good, do not suggest a verdict, do not hide failing output.
5. **Snapshot after** and diff against step 3. Any difference caused by an auditor → the audit is void: record a finding, restore nothing yourself without founder approval if the remote changed, and re-run with a different reviewer.
6. Save each returned report verbatim to `.claude/audits/task-reviews/<audit_id>.md` (if the reviewer used the wrong ID, fix only the filename to match its front matter), then seal: `python3 scripts/audit/audit_chain.py append <files>`, and note each report's `sha256sum` for the PR description.
7. Add findings to `governance/AUDIT_FINDINGS.md`. Blocking (Critical/High) → implementer fixes → a *different* reviewer verifies with a new sealed record.
8. Update TASK_BOARD Verification with the audit IDs; Completed only after PASS/CONDITIONAL PASS and merge. Put audit IDs and SHA in the PR description.
