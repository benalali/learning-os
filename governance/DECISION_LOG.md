# DECISION_LOG

**Purpose:** the traceability index from each important decision to its rationale, its reviews and approvals, the code it affected, and decisions that depend on it. Entries are append-only events stored as files in `.claude/audits/decision-log/` and sealed in the audit chain; this file is the human index. Current decision text lives in `project-management/DECISIONS.md`.

| Event | Date | Decision | Type | Rationale ref | Depends on | Affects | Reviewed / approved by | Record |
|---|---|---|---|---|---|---|---|---|
| DE-0001 | 2026-12-01 | ADR-006 in-house audit trail | Process | DECISIONS.md#adr-006 | — | scripts/audit/, .github/workflows/ci.yml | Pending Gate A | `.claude/audits/decision-log/DE-0001.md` |
| DE-0002 | 2026-12-01 | ADR-007 keep personal/copyrighted data out of public repo | Security | DECISIONS.md#adr-007 | — | .gitignore, SECURITY.md | Pending Gate A | `.claude/audits/decision-log/DE-0002.md` |
| DE-0003 | 2026-12-01 | ADR-008 Hebrew-only learner UI | Product | Founder instruction 2026-12-01 | — | PRD PR-00, all apps | Founder | `.claude/audits/decision-log/DE-0003.md` |
| DE-0004 | 2026-12-01 | ADR-001…005 proposed direction | Architecture | MASTER_PLAN §3, TECHNICAL_ARCHITECTURE | DE-0003 | Entire roadmap | Founder (DE-0008) | `.claude/audits/decision-log/DE-0004.md` |
| DE-0005 | 2026-12-01 | ADR-009 TASK_BOARD.md is the single source of task status | Process | DECISIONS.md#adr-009 | — | project-management/TASK_BOARD.md, scripts/check_project.py | Pending re-verification | `.claude/audits/decision-log/DE-0005.md` |
| DE-0006 | 2026-12-01 | ADR-010 auditor isolation by worktree + change detection | Security | DECISIONS.md#adr-010 | DE-0001 | auditor agents, task-audit skill, AUDIT_POLICY §6 | Founder (DE-0009) | `.claude/audits/decision-log/DE-0006.md` |
| DE-0007 | 2026-12-01 | Correction: ADR-010 is proposed, awaiting founder; named agent type required | Security | AUD-TASK-0003 S2-01, S2-06 | DE-0006 | task-audit skill, AUDIT_GOVERNANCE §2 | Founder (DE-0009) | `.claude/audits/decision-log/DE-0007.md` |
| DE-0008 | 2026-12-01 | Founder approves ADR-001…005; ADR-002 flagged (rebuild under consideration) | Architecture | Founder message 2026-12-01 | DE-0004 | Entire roadmap | Founder | `.claude/audits/decision-log/DE-0008.md` |
| DE-0009 | 2026-12-01 | Founder accepts ADR-010 residual risk; enable branch protection | Security | Founder message 2026-12-01 | DE-0006, DE-0007 | main branch, F-0022, F-0035 | Founder | `.claude/audits/decision-log/DE-0009.md` |
| DE-0010 | 2026-12-01 | iCloud read-only confirmed; scheduled run only after audit; visibility unchanged | Process | Founder message 2026-12-01 | DE-0002 | F-0037, scheduled runs | Founder | `.claude/audits/decision-log/DE-0010.md` |
| DE-0011 | 2026-12-01 | Correction: T-004 rewording not accepted by founder (F-0033 reopened); ADR-002 contested; item 3 recorded | Process | AUD-TASK-0007 S4-01, AUD-TASK-0008 Q4-01 | DE-0008, DE-0009 | TASK_BOARD T-004, DECISIONS ADR-002, F-0022, F-0033 | Pending founder (F-0033) | `.claude/audits/decision-log/DE-0011.md` |
| DE-0012 | 2026-12-01 | ADR-011 new build from scratch, artifact kept as is; reworded T-004 criterion accepted | Architecture | Founder message 2026-12-01 14:03 (delegated) | DE-0008, DE-0009, DE-0011 | DECISIONS ADR-001/002/010/011, TASK_BOARD, F-0033, F-0056 | Founder (delegated) | `.claude/audits/decision-log/DE-0012.md` |

To trace a decision: find its event → open the record (rationale, alternatives) → follow "Affects" to files → `git log --follow <file>` for the commits → audit IDs in those PRs.
