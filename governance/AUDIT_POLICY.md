# AUDIT_POLICY

**Purpose:** the binding rules for audits: gates, report format, verdicts, severities, independence. Agents and humans follow this file; `AUDIT_GOVERNANCE.md` explains how the system runs, `AUDIT_COUNCIL.md` who the reviewers are.

## 1. Gates

| Gate | When | Minimum reviewers | Output location |
|---|---|---|---|
| **A — Task** | After every meaningful implementation task / PR | 1 specialist relevant to the change (+ Security & Privacy if data, auth, secrets, external services or agent permissions are touched) | `.claude/audits/task-reviews/` |
| **B — Daily** | End of each development session | Chief Auditor (reads the day's commits, CI results, open findings) | `.claude/audits/daily-reviews/` |
| **C — Phase** | Before declaring a phase complete | All relevant specialists + Chief Auditor | `.claude/audits/phase-reviews/` |
| **D — Release** | Before any release to a user | Security & Privacy, Performance & Reliability, UX, Learning Science, Chief Auditor | `.claude/audits/release-reviews/` |

Gate A steps: run relevant tests → read the actual diff → compare to requirement IDs → check regressions and side effects → record findings → fix blockers → independent re-verification of fixes.

## 2. Report format (mandatory fields)

Every report is a Markdown file with this front matter:

```yaml
audit_id: AUD-TASK-0001          # AUD-{TASK|DAY|PHASE|SEC|REL}-NNNN
date: 2026-12-01
gate: A
scope: "short description"
reviewer: security-privacy-auditor   # agent name or human
implementer: backend-engineer        # must differ from reviewer
commit: <full SHA examined>
branch: setup/foundation
pr: <number or none>
requirements: [PR-03, T-005]
files_examined: [...]
tests_executed: ["python3 -m unittest -v → 12 passed"]
verdict: PASS | CONDITIONAL PASS | FAIL | INCOMPLETE
```

Reports are saved exactly as returned; the only permitted difference is one trailing newline added by the save tool (AUD-DAY-0001 D-07). The orchestrator records, in the PR description and in the next Gate B record, `agent_type` actually spawned, `tools_available` (or "inherited – not restricted"), the before/after snapshot result, and the report's SHA-256. From 2026-12-02 these become mandatory front-matter fields written by the reviewer.

Body: findings table — `ID | Severity | Finding | Evidence (file:line, command output) | Recommended action | Blocking?` — then a verdict rationale.

## 3. Verdicts

- **PASS** — all mandatory criteria met.
- **CONDITIONAL PASS** — only documented non-blocking issues remain, each with owner, justification and resolution plan in `AUDIT_FINDINGS.md`.
- **FAIL** — a blocking requirement is not met.
- **INCOMPLETE** — verification could not be completed. Never reported as PASS.

## 4. Severity

| Severity | Meaning | Blocks? |
|---|---|---|
| Critical | Data loss/exposure, security breach, learner harmed (wrong mastery causing wrong study), legal exposure | Yes |
| High | Requirement not met, likely user-visible defect, missing tests for core logic | Yes |
| Medium | Maintainability or quality gap with a workaround | No (needs owner + plan) |
| Low | Minor improvement | No |
| Informational | Observation | No |

Critical and High block progression until fixed **and independently verified** by someone other than the fixer.

## 5. Independence and anti-bias rules

1. Reviewers receive the original requirement text, not the implementer's summary alone.
2. Reviewers read code and run commands themselves; evidence is quoted.
3. Prompts to reviewers never ask for approval or suggest a verdict.
4. Failed tests and unresolved findings are never omitted.
5. The implementer may not approve their own work; the Chief Auditor never implements what it audits.
6. Disagreements are recorded and escalated to the Chief Auditor; unresolved ones go to the founder.
7. Deadlines never override a Critical/High finding.
8. An approval applies to the commit SHA examined. Any later change to audited files requires re-review of that delta.

## 6. Records

- Records are append-only. Corrections are new records that reference the earlier `audit_id`.
- Every record is sealed into `.claude/audits/chain.jsonl` with `scripts/audit/audit_chain.py append <file>`; CI runs `verify`.
- A protective hook blocks editing sealed records in Claude Code sessions (Bash coverage is best effort).
- CI runs `scripts/audit/check_append_only.py` against the PR base or push `before`, so records and chain lines can be added but never edited, removed or rewritten once pushed.
- An audit is valid only if the orchestrator's before/after snapshot (`git status --porcelain --ignored`, `HEAD`, `git ls-remote origin`; actions through external connectors are outside this detection and are prevented only by spawning the named agent type) shows no change made by the auditor; otherwise the report is discarded, the event is recorded as a finding, and the audit is re-run.
- The SHA-256 of each saved report is listed in the PR description; the Chief Auditor checks it against the auditor transcript at Gate B.
