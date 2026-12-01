# TECHNICAL_ARCHITECTURE (v0.1 — proposed)

**Purpose:** the target system design, the boundaries between components, and the rejected alternatives. Each decision here links to an ADR in `DECISIONS.md`. Status: **proposed; requires founder approval (major architecture).**

## 1. Principles

1. **Shared deterministic core, thin AI edges.** Learner model, scheduling, priority and validation are pure, tested code. LLMs do perception (reading notebooks), language (hints, explanations) and drafting content, always with verification.
2. **Modular monolith** over services until a measured need appears.
3. **Multi-tenant from the data model up** (every row has `learner_id`; row-level security), even while there is one user.
4. **Events are the source of truth.** Attempts, confirmations and corrections are append-only events; mastery is derived and recomputable.
5. **Hebrew RTL first**; math pre-rendered at build time where possible.

## 2. Components

```
                 ┌────────────────────────── packages/ (shared core, TypeScript, pure) ─────────────────────────┐
                 │ content-schema   learner-model   planner        error-taxonomy    eval-harness (Node CLI)    │
                 │ (zod schemas,    (per-skill      (exam-weighted (tags, fading      (replays event logs,      │
                 │  validators)      mastery,        priority,      checklists)        reports calibration)     │
                 │                   forgetting)     spacing)                                                    │
                 └───────────────┬──────────────────────────────┬──────────────────────────────────────────────┘
                                 │ bundled into                  │ imported by
             ┌───────────────────▼─────────────┐   ┌─────────────▼──────────────────────────────────────────┐
 Track A →   │ apps/artifact (NOT PLANNED,     │   │ apps/web (Phase 5): Next.js PWA, Hebrew RTL,           │  ← Track B
             │ ADR-011: artifact kept as is)   │   │ Postgres (+RLS, pgvector), object storage, auth        │
             └─────────────────────────────────┘   │ services/ingest: notebook photo → attempts (LLM vision │
                                                   │   + confirmation UI)                                   │
                                                   │ services/verify: SymPy numeric/symbolic answer checks  │
                                                   │ jobs: scheduled recompute, backups, digests            │
                                                   └────────────────────────────────────────────────────────┘
```

## 3. Data model (core entities)

`learner` · `course` · `lesson` · `skill` (method-level, e.g. "moment arm", "K-map 4-var grouping") · `skill_prereq` (edge) · `exercise` (course, level, skills[], source, rights) · `exam_question` (exam, year, skills[], weight) · `attempt_event` (learner, exercise, mode, outcome, hints_used, t0, t1, source, error_tags[], schema_v) · `correction_event` · `mastery_snapshot` (derived) · `material` (file, owner, rights, embedding refs).

Knowledge graph = `skill` + `skill_prereq` + exercise/exam links in relational tables. A dedicated graph DB is rejected (ADR-004).

## 4. Learner model (v1 design)

- Per skill: weighted Beta posterior with exponential forgetting, evidence weights by source and mode (PR-12), assisted outcomes capped at 0.5. Normative detail: `docs/specs/LEARNER_MODEL_SPEC.md` (v1, `packages/learner-model`).
- Separate counters: independent successes, assisted successes, failures, by level.
- States derived by explicit rules (PR-20) and reported with uncertainty.
- Retention scheduling per skill using an FSRS-style stability estimate once ≥200 reviews exist; until then, the existing interval heuristic.
- **Every parameter lives in a versioned config**; changes require an eval-harness run (PR-22) and are recorded as decisions.

## 5. AI architecture

| Job | Approach | Guardrail |
|---|---|---|
| Notebook reading | Vision model extracts per-exercise final answers + steps; compare to known answers | Learner confirms; confidence shown; accuracy tracked on a fixed set |
| Error classification | LLM proposes tag from taxonomy | Learner can change; disagreements logged for evaluation |
| Hints/tutor | Prompted with exercise, worked steps, learner's last attempts, retrieved course passages | Hint ladder; never full solution unprompted; all logged as assisted |
| Content drafting | LLM drafts variants of exercises | SymPy verification + human review before publishing |
| Retrieval | pgvector over the learner's own materials, cited by page | No cross-learner retrieval of copyrighted material |

"Agents" in the product are **role-scoped functions with fixed tools**, orchestrated by plain code — not autonomous long-running processes (ADR-005).

## 6. Development-time agents

Defined in `.claude/agents/`. They build and audit the product; they are not part of the runtime.

## 7. Infrastructure (proposed, needs approval where it costs money)

- GitHub (repo, Actions CI, PRs, branch protection once private/plan allows).
- Phase 5 hosting candidate: Supabase (Postgres + auth + RLS + storage + pgvector) + Vercel or Cloudflare for the web app. **Requires approval (external service, cost, personal data).**
- Backups: nightly logical dump to separate storage; restore drill each phase.

## 8. Rejected alternatives (summary)

| Alternative | Why rejected |
|---|---|
| Rewrite the artifact now | Exam season; working product; no source in repo yet |
| Microservices | One developer team, one user; operational cost without benefit |
| Neo4j / dedicated graph DB | Graph is small; relational edges + recursive CTEs suffice |
| Separate vector DB | pgvector is enough at this scale |
| Deep knowledge tracing | Needs data we don't have; less explainable |
| LangChain-style autonomous agent runtime | Hard to test and audit; role-scoped functions are sufficient |
| Native mobile apps | PWA covers iPad/phone; revisit for handwriting capture only if needed |
