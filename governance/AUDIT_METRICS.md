# AUDIT_METRICS

**Purpose:** measure whether the audit system catches real problems at proportionate cost. Updated at each daily audit.

| Metric | Definition | Current |
|---|---|---|
| Findings per task | findings in Gate A records ÷ tasks reviewed | — (first gate pending) |
| Findings per phase | by severity | — |
| Time to resolve | median hours, open → closed (by severity) | — |
| Repeated defects | findings whose root cause matches an earlier closed finding | 0 |
| Regressions | defects reintroduced after a closing audit | 0 |
| Test coverage | branch coverage of product/core code | n/a (no product code yet) |
| Failed verification attempts | re-reviews that did not close a finding | 0 |
| Post-release defects | found by the learner after a release | 0 |
| False positives | findings withdrawn after evidence review | 0 |
| Missed issues | defects later found in already-PASSed scope | 0 |
| Audit overhead | reviewer sessions ÷ implementation sessions | — |

Improvement rule: any "missed issue" produces a new check (test, CI rule or checklist item) recorded in the decision log.
