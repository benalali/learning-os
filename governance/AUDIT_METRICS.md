# AUDIT_METRICS

**Purpose:** measure whether the audit system catches real problems at proportionate cost. Updated at each daily audit.

| Metric | Definition | Current (AUD-DAY-0001, 2026-12-01) |
|---|---|---|
| Findings per task | findings in Gate A records ÷ tasks reviewed | 44 ÷ 7 ≈ 6.3 (11 per audit; 4 Gate A audits, all FAIL) |
| Findings per phase | by severity | Phase 0: Critical 0 · High 6 · Medium 17 · Low 16 · Info 5 |
| Time to resolve | median hours, open → closed (by severity) | 2 closed (F-0028, F-0029), both within the same night; too few for a median |
| Repeated defects | findings whose root cause matches an earlier closed finding | 0 (chains: F-0005 → F-0022; F-0006 → F-0029/F-0030 → F-0035) |
| Regressions | defects reintroduced after a closing audit | 0 |
| Test coverage | branch coverage of product/core code | n/a (no product code yet); governance tooling: 52 tests |
| Failed verification attempts | re-reviews that did not close a finding | 6 (S-01, S-04, S-07, Q-01, Q-06, Q-14) + 2 partial (F-0023, F-0030) |
| Post-release defects | found by the learner after a release | 0 |
| False positives | findings withdrawn after evidence review | 0 |
| Missed issues | defects later found in already-PASSed scope | 0 (nothing has passed yet) |
| Audit overhead | reviewer sessions ÷ implementation sessions | 5 ÷ 1 |

Improvement rule: any "missed issue" produces a new check (test, CI rule or checklist item) recorded in the decision log.
