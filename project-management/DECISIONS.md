# DECISIONS (Architecture & Product Decision Records)

**Purpose:** the *current* set of decisions, one ADR each, with context, alternatives and consequences. The append-only history of how each decision was proposed, reviewed, approved or superseded lives in `.claude/audits/decision-log/` (indexed by `governance/DECISION_LOG.md`). Status values: Proposed · Accepted · Superseded · Rejected.

| ADR | Title | Status | Date |
|---|---|---|---|
| ADR-001 | Two tracks with a shared deterministic core | Accepted (founder, DE-0008); Track A narrowed to 'use as is' by ADR-011 | 2026-12-01 |
| ADR-002 | Keep the existing artifact through exam season; no rewrite | Superseded by ADR-011 (DE-0012) | 2026-12-01 |
| ADR-003 | Modular monolith; TypeScript core; Postgres for relational + vector + graph | Accepted (founder, DE-0008) | 2026-12-01 |
| ADR-004 | No dedicated graph database | Accepted (founder, DE-0008) | 2026-12-01 |
| ADR-005 | Product "agents" are role-scoped functions, not autonomous runtimes | Accepted (founder, DE-0008) | 2026-12-01 |
| ADR-006 | In-repo hash-chained audit trail instead of a third-party skill | Accepted (dev process, reversible) | 2026-12-01 |
| ADR-007 | Personal data and course material stay out of git while the repo is public | Accepted (safety default) | 2026-12-01 |
| ADR-008 | Hebrew-only learner UI | Accepted (founder instruction) | 2026-12-01 |
| ADR-009 | TASK_BOARD.md is the authoritative task status; GitHub issues mirror it | Accepted | 2026-12-01 |
| ADR-010 | Auditors spawned as named agent type, isolated by worktree + change detection | Accepted (DE-0009 risks, DE-0012 criterion) | 2026-12-01 |
| ADR-011 | Build the new app from scratch; keep the existing artifact as is for exams | Accepted (founder delegated, DE-0012) | 2026-12-01 |

---

### ADR-001 Two tracks with a shared deterministic core
- **Context:** Exams in Dec/Jan; a working artifact; a long-term commercial ambition requiring a real stack.
- **Decision:** Track A improves the artifact surgically; Track B builds the platform; both consume shared, tested core packages.
- **Alternatives:** (a) rewrite now — risky in exam season; (b) only extend the artifact — cannot become multi-user (runs on the user's own subscription, 16 MB cap); (c) only build the platform — no value before exams.
- **Consequences:** Core packages must build for both a single-file bundle and a web app; parity tests needed.
- **Update (ADR-011, DE-0012):** Track A is now "use the artifact as is"; core packages target the new app only; no parity tests with old code.

### ADR-002 Keep the artifact through exam season
- **Context:** 1.12 upgrade plan and the 25.11 commercialization report both recommend no backend before February.
- **Status:** Superseded by ADR-011 (DE-0012).
- **Decision (historical):** Accept; changes to the artifact are small, reversible, and audited.
- **Alternatives:** freeze the artifact entirely (rejected: known defects such as the double count and missing timer hurt exam prep); port to the platform before exams (rejected: see ADR-001).

### ADR-003 Modular monolith, TypeScript, Postgres
- **Decision:** One deployable web app + background jobs; TypeScript end-to-end for app and core; Python only for SymPy verification; Postgres with RLS and pgvector.
- **Alternatives (rejected):** microservices, separate vector DB, NoSQL document store (weak relational integrity for learner events).

### ADR-004 No graph database
- **Decision:** Skills, prerequisites and links as relational tables with recursive queries. Revisit only if graph queries exceed ~50 ms at p95 with real data.
- **Alternatives:** Neo4j or another graph DB (rejected: a second datastore to secure, back up and keep consistent, for a graph of a few thousand nodes); embedding prerequisites in JSON documents (rejected: no referential integrity).

### ADR-005 Role-scoped functions, not autonomous agents (runtime)
- **Decision:** Each AI job is a function with a fixed prompt, tool list and output schema, called by deterministic orchestration; outputs validated; evaluations per function.
- **Alternatives:** autonomous multi-agent runtime (rejected: hard to test, evaluate and bound in cost; failure modes reach the learner); one general tutor prompt (rejected: cannot enforce the no-answer-giving rule per mode, PNAS 2025 evidence).

### ADR-006 In-repo audit trail
- **Decision:** `scripts/audit/audit_chain.py` maintains an append-only SHA-256 chain over audit records; CI verifies it. Third-party audit-trail skills evaluated, not installed (see `governance/AUDIT_SKILL_REGISTRY.md`). CI's `check_append_only.py` anchors the chain to git history.
- **Alternatives:** see DE-0001 (third-party skill; signed commits only; external notarisation).

### ADR-007 Public-repo safety default
- **Decision:** Until the founder makes the repo private, `.gitignore` excludes `private/`, `app/baseline/`, data snapshots and extracted content; CI secret scan runs on every push; `check_project.py` blocks tracked files that look like personal data or course material.
- **Alternatives:** see DE-0002 (separate private data repo; encrypting files in git).

### ADR-008 Hebrew-only UI
- **Decision:** All learner-facing text Hebrew RTL; no i18n framework yet, but strings kept in one module per app to allow later extraction.
- **Alternatives:** bilingual UI from day one (rejected by the founder, 2026-12-01); i18n framework now with Hebrew only (deferred: cost without a second language).

### ADR-009 Single source of truth for tasks
- **Decision:** `project-management/TASK_BOARD.md` is authoritative; CI validates it.
- **Alternatives:** GitHub Issues/Projects as the source (rejected: not readable offline by every session, not checkable in CI without API tokens); both equal (rejected: drift). Event: DE-0005.

### ADR-010 Auditor isolation by worktree and detection
- **Context:** Gate A found that auditors with Bash can modify what they review (S-01, Q-04). Claude Code cannot restrict Bash to read-only commands.
- **Decision:** Auditors are spawned as their named agent type (no Edit/Write, no connectors), run with `isolation: worktree`, and the orchestrator snapshots the local tree, HEAD and `git ls-remote` before and after; any change voids the audit. Branch protection on `main` (after the visibility decision) removes the remaining push risk.
- **Alternatives:** remove Bash (rejected: auditors must run tests themselves, AUDIT_POLICY §5.2); a Bash allow-list hook (rejected as sole control: bypassable, see S-02); separate GitHub token without write scope (not available in this environment).
- **Residual risk:** until branch protection, an auditor could push to a branch before detection. Event: DE-0006.

### ADR-011 New build from scratch; existing artifact kept as is
- **Context:** the artifact's build source lives in another Claude project and is not reachable; the founder is unsure about continuing it and considered a rebuild; the physics midterm is about two weeks away (DE-0011, DE-0012).
- **Decision:** all development goes into a new code base in this repo (Track B of ADR-001). The existing artifact is used as is for exam practice and gets no further changes.
- **Alternatives:** retire the artifact now (rejected: no practice tool before exams if the new app is late); improve the artifact first (rejected: no source; delays the platform to February).
- **Consequences:** T-008 and the artifact tasks T-301..T-306 are not planned; core packages target the web app only; learner-model tests follow a written specification, not parity with old code; course content stays in `private/` (ADR-007).
