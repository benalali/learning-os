# QUALITY_REPORT

**Purpose:** the current, evidence-based quality status of the project: automated check results, open findings by severity, coverage, and the latest gate verdicts. Updated at each daily audit (Gate B). Historical reports live in `.claude/audits/daily-reviews/`.

## Snapshot — 2026-12-01 (after Gate A fixes, commit d39c085 and its follow-up)

| Check | Status | Evidence |
|---|---|---|
| Unit tests (`python3 -m unittest discover -s tests`) | 41 pass | local run; CI on PR #1 |
| Project check (`scripts/check_project.py`) | OK | local run; CI |
| Audit chain (`audit_chain.py verify --strict`) | OK, 8 sealed records | local run; CI |
| Append-only vs `main` (`check_append_only.py`) | OK | local run; CI |
| Secret scan (gitleaks) | Pass on last CI run | CI on PR #1 |
| Product code tests | N/A | No product code in repo yet (T-008 blocked) |

## Injected-violation demonstration (T-006, finding Q-12)

Run on a throw-away clone of `setup/foundation` at d39c085 (script kept outside the repo). Each violation is detected except 2a, which is the documented blind spot of the in-tree chain and is caught by 2b in CI.

```
### baseline verify: exit 0
AUDIT CHAIN: OK (6 sealed records)

### 1 edit sealed verdict FAIL->PASS: exit 1
AUDIT CHAIN: FAIL
  - .claude/audits/task-reviews/AUD-TASK-0001.md: content changed after sealing

### 2a in-tree verify after tail deletion (known blind spot): exit 0
AUDIT CHAIN: OK (5 sealed records)

### 2b git-anchored check vs base: exit 1
AUDIT APPEND-ONLY CHECK: FAIL
  - d39c085c86→ebd76c3eba: chain.jsonl is not an append-only extension (lines edited, removed or reordered)
  - d39c085c86→ebd76c3eba: audit record deleted or renamed: .claude/audits/task-reviews/AUD-TASK-0002.md

### 3 Completed task citing only FAIL audits: exit 1
PROJECT CHECK: FAIL
  - T-004: Completed without a cited audit record whose requirements include T-004

### 4 tracked PDF: exit 1
PROJECT CHECK: FAIL
  - data-safety: tracked file 'lecture.pdf' looks like personal data or course material (SECURITY.md)
```

## Gate verdicts

| Gate | Record | Reviewer | Verdict |
|---|---|---|---|
| A (PR #1) | AUD-TASK-0001 | security-privacy-auditor | FAIL (S-01 High) |
| A (PR #1) | AUD-TASK-0002 | code-quality-auditor | FAIL (Q-01, Q-04, Q-05 High) |
| A re-verification | pending | different reviewers | — |

Open findings: `governance/AUDIT_FINDINGS.md` (F-0001…F-0021).
