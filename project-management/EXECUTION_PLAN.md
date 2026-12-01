# EXECUTION_PLAN

**Purpose:** phases → milestones → workstreams → tasks, with dependencies, effort and the audit each needs. Task-level status lives only in `TASK_BOARD.md` (authoritative); this file holds the plan.

Effort unit: **S** ≤ 1 session · **M** 2–3 sessions · **L** 4–8 sessions · **XL** > 8. Estimates are rough and will be re-baselined at each phase gate.

## Phase 0 — Discovery & baseline (Dec 1–3)

| Milestone | Tasks | Effort | Gate |
|---|---|---|---|
| M0.1 Current-state audit | T-001 | S | reviewed by Architecture + Product auditors |
| M0.2 Governance operational | T-002 … T-007 | M | Gate C (Chief Auditor) |
| ~~M0.3 Source under version control~~ | T-008 — not planned (ADR-011, DE-0012) | — | — |

## Phase 1 — Research & strategy (Dec 2–10, light; exam prep has priority)

| Milestone | Tasks | Effort |
|---|---|---|
| M1.1 Research deepening (OCR accuracy, pricing, privacy law) | T-101, T-102, T-103 | M |
| M1.2 PRD v1 approved | T-104 | S |

## Phase 2 — Architecture & shared core (Dec 3 → Jan)

| Milestone | Tasks | Effort |
|---|---|---|
| M2.1 Monorepo tooling (pnpm, TS strict, vitest, eslint, CI) | T-201 | S |
| M2.2 content-schema + validators over the 417 exercises | T-202 | M |
| M2.3 learner-model library (port + tests + config) | T-203 | M |
| M2.4 eval-harness replaying attempt logs | T-204 | M |
| M2.5 planner (exam-weighted priority) | T-205 | M |

## Phase 3 — Semester track (Dec 2 → Jan 25) — runs in parallel, highest priority until Dec 15

Aligned with the 2026‑12‑01 upgrade-plan document (stages 0–3, 5–6).

| Milestone | Tasks | Effort | Deadline driver |
|---|---|---|---|
> **Not planned (ADR-011, DE-0012):** M3.1–M3.5 changed the old artifact, which is now kept as is. Exam-season value has to come from the new build or from content-only work.

| M3.1 Fix double counting + real timer | T-301, T-302 | S | physics midterm |
| M3.2 Physics midterm simulation pack (real past exams only) | T-303 | M–L | physics midterm |
| M3.3 Mistake book + checklist | T-304 | M | |
| M3.4 Missing units (calculus derivatives, switching 12–13) | T-305 | L | Jan finals |
| M3.5 Final-exam mode for all three courses | T-306 | M | Jan finals |

## Phase 4 — Evidence ingestion (Jan → Feb)

T-401 OCR/vision accuracy study on 20 pages · T-402 confirm UI (Hebrew) · T-403 ingestion into attempt events. Effort L.

## Phase 5 — Platform MVP (Feb → Apr)

T-501 data model + migrations · T-502 auth + RLS · T-503 web PWA shell (Hebrew) · T-504 sync + offline queue · T-505 backups + restore drill. Effort XL. **Requires approval** of hosting/services.

## Phase 6 — Closed pilot (Apr → Jun)

Content-rights clearance, privacy policy, 5–20 learners, weekly metrics. Gate D.

## Phases 7–10

Grounded tutor & retrieval, visual learning (K-maps, force diagrams, graphs), UX refinement, full QA, commercial readiness, final independent validation — planned at the Phase 5 gate with real data.

## Critical path

T-201 tooling → learner-model spec + package (T-203) and content schema (T-202) → eval harness (T-204) → planner (T-205) → ingestion study (T-401) → new-app MVP. (Superseded path via T-008/T-301..T-303: ADR-011.)

## Audit requirements per task type

| Task type | Required review |
|---|---|
| Docs/process | Gate A by Code Quality or Product auditor |
| Learner-model / planner logic | Gate A by Learning Science auditor + Code Quality |
| Anything touching personal data, auth, external services | Gate A by Security & Privacy auditor |
| UI | Gate A by UX auditor with 390/820 px screenshots |
| Phase completion | Gate C: all relevant auditors + Chief Auditor |
