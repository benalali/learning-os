# Audit records index

Append-only records, sealed in `chain.jsonl` (verify: `python3 scripts/audit/audit_chain.py verify --strict`).

| Directory | Contents | ID pattern |
|---|---|---|
| `task-reviews/` | Gate A reports | AUD-TASK-NNNN |
| `daily-reviews/` | Gate B reports | AUD-DAY-NNNN |
| `phase-reviews/` | Gate C reports | AUD-PHASE-NNNN |
| `security-reviews/` | Dedicated security reviews | AUD-SEC-NNNN |
| `release-reviews/` | Gate D reports | AUD-REL-NNNN |
| `decision-log/` | Decision events | DE-NNNN (index: `governance/DECISION_LOG.md`) |

Tracing a decision to code: `governance/DECISION_LOG.md` → event file (rationale, affected files) → `git log --follow <file>` → PR → audit IDs in the PR → records here.
