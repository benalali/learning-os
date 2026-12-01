# DECISIONS (Architecture & Product Decision Records)

**Purpose:** the *current* set of decisions, one ADR each, with context, alternatives and consequences. The append-only history of how each decision was proposed, reviewed, approved or superseded lives in `.claude/audits/decision-log/` (indexed by `governance/DECISION_LOG.md`). Status values: Proposed · Accepted · Superseded · Rejected.

| ADR | Title | Status | Date |
|---|---|---|---|
| ADR-001 | Two tracks with a shared deterministic core | Proposed | 2026-12-01 |
| ADR-002 | Keep the existing artifact through exam season; no rewrite | Proposed (aligns with 1.12 upgrade plan) | 2026-12-01 |
| ADR-003 | Modular monolith; TypeScript core; Postgres for relational + vector + graph | Proposed | 2026-12-01 |
| ADR-004 | No dedicated graph database | Proposed | 2026-12-01 |
| ADR-005 | Product "agents" are role-scoped functions, not autonomous runtimes | Proposed | 2026-12-01 |
| ADR-006 | In-repo hash-chained audit trail instead of a third-party skill | Accepted (dev process, reversible) | 2026-12-01 |
| ADR-007 | Personal data and course material stay out of git while the repo is public | Accepted (safety default) | 2026-12-01 |
| ADR-008 | Hebrew-only learner UI | Accepted (founder instruction) | 2026-12-01 |
| ADR-009 | TASK_BOARD.md is the authoritative task status; GitHub issues mirror it | Accepted | 2026-12-01 |

---

### ADR-001 Two tracks with a shared deterministic core
- **Context:** Exams in Dec/Jan; a working artifact; a long-term commercial ambition requiring a real stack.
- **Decision:** Track A improves the artifact surgically; Track B builds the platform; both consume shared, tested core packages.
- **Alternatives:** (a) rewrite now — risky in exam season; (b) only extend the artifact — cannot become multi-user (runs on the user's own subscription, 16 MB cap); (c) only build the platform — no value before exams.
- **Consequences:** Core packages must build for both a single-file bundle and a web app; parity tests needed.

### ADR-002 Keep the artifact through exam season
- **Context:** 1.12 upgrade plan and the 25.11 commercialization report both recommend no backend before February.
- **Decision:** Accept; changes to the artifact are small, reversible, and audited.

### ADR-003 Modular monolith, TypeScript, Postgres
- **Decision:** One deployable web app + background jobs; TypeScript end-to-end for app and core; Python only for SymPy verification; Postgres with RLS and pgvector.
- **Rejected:** microservices, separate vector DB, NoSQL document store (weak relational integrity for learner events).

### ADR-004 No graph database
- **Decision:** Skills, prerequisites and links as relational tables with recursive queries. Revisit only if graph queries exceed ~50 ms at p95 with real data.

### ADR-005 Role-scoped functions, not autonomous agents (runtime)
- **Decision:** Each AI job is a function with a fixed prompt, tool list and output schema, called by deterministic orchestration; outputs validated; evaluations per function.

### ADR-006 In-repo audit trail
- **Decision:** `scripts/audit/audit_chain.py` maintains an append-only SHA-256 chain over audit records; CI verifies it. Third-party audit-trail skills evaluated, not installed (see `governance/AUDIT_SKILL_REGISTRY.md`).

### ADR-007 Public-repo safety default
- **Decision:** Until the founder makes the repo private, `.gitignore` excludes `private/`, `app/baseline/`, data snapshots and extracted content; CI secret scan runs on every push.

### ADR-008 Hebrew-only UI
- **Decision:** All learner-facing text Hebrew RTL; no i18n framework yet, but strings kept in one module per app to allow later extraction.

### ADR-009 Single source of truth for tasks
- **Decision:** `project-management/TASK_BOARD.md` is authoritative; CI validates it.
