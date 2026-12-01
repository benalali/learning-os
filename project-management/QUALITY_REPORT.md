# QUALITY_REPORT

**Purpose:** the current, evidence-based quality status of the project: automated check results, open findings by severity, coverage, and the latest gate verdicts. Updated at each daily audit (Gate B). Historical reports live in `.claude/audits/daily-reviews/`.

## Snapshot — 2026-12-01 (after the second round of Gate A fixes, commit 0074d04 and its follow-up)

| Check | Status | Evidence |
|---|---|---|
| Unit tests (`python3 -m unittest discover -s tests`) | 60 pass | local run; CI on PR #1 |
| Project check (`scripts/check_project.py --since main`) | OK | local run; CI |
| Audit chain (`audit_chain.py verify --strict`) | OK, 20 sealed records | local run; CI |
| Append-only vs `main` (`check_append_only.py`) | OK | local run; CI |
| Secret scan (gitleaks) | Pass on last CI run | CI on PR #1 |
| Product code tests | N/A | `pnpm test`: 9 tests, 100% coverage (packages/shared); T-201 |

## Injected-violation demonstration (T-006, findings Q-12, Q2-11a)

Run on a throw-away clone of `setup/foundation` at 0074d04 (`python3 scripts/demo/inject_violations.py` reproduces it and asserts every exit code; CI runs it on every push and PR). Case 2 reproduces AUD-TASK-0004 Q2-01: the PR is tested as a merge commit on the base, as GitHub does. 2a is the documented blind spot of the in-tree chain; 2b is the CI control that catches it.

```
(clone of setup/foundation @ 0074d04)

### 1 edit sealed verdict FAIL->PASS: exit 1
AUDIT CHAIN: FAIL
  - .claude/audits/task-reviews/AUD-TASK-0001.md: content changed after sealing

### 2a in-tree verify on the merge commit (known blind spot): exit 0
AUDIT CHAIN: OK (10 sealed records)

### 2b git-anchored check, merge commit vs base: exit 1
AUDIT APPEND-ONLY CHECK: FAIL
  - 0074d045c0→a8f3a58b45: chain.jsonl is not an append-only extension (lines edited, removed or reordered)
  - 0074d045c0→a8f3a58b45: audit record deleted or renamed: .claude/audits/decision-log/DE-0007.md
  - 0074d045c0→ea5fdd402e: chain.jsonl is not an append-only extension (lines edited, removed or reordered)
  - 0074d045c0→ea5fdd402e: audit record deleted or renamed: .claude/audits/decision-log/DE-0007.md

### 3 T-004 marked Completed citing its (FAIL) audits: exit 1
PROJECT CHECK: FAIL
  - T-004: Completed but newest audit AUD-TASK-0004 for it has verdict FAIL

### 4 PDF added then removed, range scan: exit 1
PROJECT CHECK: FAIL
  - data-safety: history file 'lecture.pdf' looks like personal data or course material (SECURITY.md)
```

## Gate verdicts

| Gate | Record | Reviewer | Verdict |
|---|---|---|---|
| A (PR #1) | AUD-TASK-0001 | security-privacy-auditor | FAIL (S-01 High) |
| A (PR #1) | AUD-TASK-0002 | code-quality-auditor | FAIL (Q-01, Q-04, Q-05 High) |
| A re-verification (6e5d38e) | AUD-TASK-0003 | security-privacy-auditor (new instance) | FAIL (S2-01 High) |
| A re-verification (6e5d38e) | AUD-TASK-0004 | code-quality-auditor (new instance) | FAIL (Q2-01 High) |
| B (c693c10) | AUD-DAY-0001 | chief-auditor (generic agent) | FAIL (D-01 High: no approving Gate A; F-0022) |
| A round 3 (1d47e1e) | AUD-TASK-0005 | security-privacy-auditor (named type) | INCOMPLETE (connector reachability, founder decisions) |
| A round 3 (1d47e1e) | AUD-TASK-0006 | code-quality-auditor (named type) | FAIL (Q3-01 High = F-0022) |

Open findings: `governance/AUDIT_FINDINGS.md` (F-0001…F-0045).
