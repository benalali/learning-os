# QUALITY_REPORT

**Purpose:** the current, evidence-based quality status of the project: automated check results, open findings by severity, coverage, and the latest gate verdicts. Updated at each daily audit (Gate B). Historical reports live in `.claude/audits/daily-reviews/`.

## Snapshot — 2026-12-01

| Check | Status | Evidence |
|---|---|---|
| Unit tests (`python3 -m unittest`) | see PR | CI run on `setup/foundation` |
| Project structure check (`scripts/check_project.py`) | see PR | CI |
| Audit chain verify | see PR | CI |
| Secret scan (gitleaks) | see PR | CI |
| Product code tests | N/A | No product code in repo yet (T-008 blocked) |

Open findings: see `governance/AUDIT_FINDINGS.md`.

Latest gate verdicts: Gate A for the foundation PR — see `.claude/audits/task-reviews/`.
