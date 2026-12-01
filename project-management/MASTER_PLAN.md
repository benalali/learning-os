# MASTER_PLAN

**Purpose of this file:** the single top-level view of *why* we are building, *what* we are building, and *in what order*. Every other planning file elaborates one part of it. If anything contradicts this file, this file wins until a decision in `DECISIONS.md` changes it.

Status: **PROPOSED — awaiting founder approval of direction (Part 16 Step 7).** Nothing in Phase 2+ starts until approved.

## 1. Mission

Build a Hebrew-first, AI-powered **Personal Learning OS** that keeps an honest, explainable model of what a learner can do *unassisted*, captures evidence from where learning really happens (paper, tablet, past exams), and tells the learner the single most valuable thing to do next — first for one engineering student, then for many.

## 2. The thesis (what we believe and must prove)

1. Learners don't lack explanations; they lack an accurate picture of their own gaps and a plan they will follow. (Research: `docs/research/RESEARCH_REPORT.md` §1.)
2. Evidence from real work beats self-report. Assisted success is not mastery.
3. A product that requires the learner to change where they practise will not be used. Meet them on paper.
4. Explainable, simple models with real data beat sophisticated models without data.

## 3. Strategy: two tracks with a shared core

| Track | Horizon | Goal | Rule |
|---|---|---|---|
| **A — Semester** | now → end of January 2027 exams | The founding user keeps practicing on the *existing* artifact | **Use as is; no further changes** (ADR-011, DE-0012) |
| **B — New build** | Dec 2026 → mid 2027 | The new app, built from scratch, first for the founder, later for others | Built test-first in `packages/`; ships nothing to users until its phase gate passes |
| **Shared core** | starts Phase 2 | Pure, tested libraries used by both: content schema + validators, learner model, error taxonomy, exam-priority planner | Consumed by the new app only (ADR-011) |

*Updated by ADR-011 (DE-0012):* the artifact's source is not reachable, so the artifact no longer consumes the core. The core is written fresh from a specification and used by the new app.

## 4. Product pillars (see `PRODUCT_REQUIREMENTS.md`)

1. **Evidence capture** — two-tap logging in-app, and *notebook ingestion* (photo → extracted attempts → confirm).
2. **Learner model** — per-skill mastery with assisted/independent separation, forgetting, uncertainty, and evidence trails.
3. **Mistake memory** — tagged errors, similar-item retests, fading pre-exercise checklists.
4. **Exam engine** — past-exam weighting, timed sets, full simulations from real exams.
5. **Tutor** — hint ladder first, grounded in the learner's own course material, logs everything as assisted.
6. **Command center** — one card: what to do now, for how long, and why.

Out of scope until justified: social features, institutional dashboards, non-Hebrew UI, native apps, a separate graph database, autonomous multi-agent runtime in production.

## 5. Phases and gates (detail in `EXECUTION_PLAN.md`)

| Phase | Name | Exit gate |
|---|---|---|
| 0 | Discovery & baseline | Gate C: current-state audit + infra operational |
| 1 | Research & product strategy | Gate C: PRD v1 approved by founder |
| 2 | Architecture & shared core | Gate C: core libraries ≥90% branch coverage, eval harness runs |
| 3 | Semester track improvements (A) | Gate A per change; founder uses it ≥10 days |
| 4 | Evidence ingestion (notebook → attempts) | Gate C: accuracy measured on ≥20 real pages |
| 5 | Platform MVP (accounts, sync, PWA, Hebrew) | Gate C + Gate D for any external user |
| 6 | Closed pilot (5–20 students) | Gate D; privacy + content-rights clearance |
| 7+ | Tutor grounding, visual learning, commercialization | per `RELEASE_PLAN.md` |

## 6. How work is governed

- Development agents and audit agents are separate (`.claude/agents/`, `governance/AUDIT_COUNCIL.md`).
- Four audit gates (A task, B daily, C phase, D release) — `governance/AUDIT_POLICY.md`.
- Deterministic checks in CI are mandatory; AI review is additive, never sufficient.
- Approval boundaries: `CLAUDE.md` §Approval boundaries.

## 7. Where things stand

See `NEXT_ACTION.md` (always current) and `TASK_BOARD.md` (authoritative task status).
