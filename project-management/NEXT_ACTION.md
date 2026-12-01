# NEXT_ACTION

**Purpose:** the one place a new session reads to know exactly what to do next. Overwritten at the end of every session (history is in `DAILY_LOG.md` and git).

_Last updated: 2026-12-01, session 2 afternoon (DE-0012: new build from scratch)._

## Answered by the founder (do not ask again)

- ADR-001, 003, 004, 005 approved (DE-0008). Read-only access to the founder's notes folder confirmed (DE-0010).
- Scheduled daily run: only after an audit approves its design (DE-0010). None exists.
- Residual auditor risks (connectors visible, force-push then normal push) accepted (DE-0009).
- Repo visibility: undecided ("idk for now"); treat the repo as public, ADR-007 applies.
- Artifact source: the notes folder holds only built HTML; the other Claude project is not reachable from this session (DE-0011). Superseded: new build from scratch, old app kept as is (ADR-011, DE-0012).
- Reworded T-004 criterion accepted (DE-0012).

## Waiting on the founder

1. **Enable branch protection on `main`** (GitHub blocks the agent's API write): require a PR, required checks "Governance checks", "Secret scan" and "TypeScript packages", no force pushes, no deletions.
2. **Exam practice before the physics midterm (~15.12):** the old artifact's planned midterm pack (T-303) is dropped with ADR-011. Offer a content-only alternative that does not touch the artifact (AUD-TASK-0012 Q6-04).
3. Personal-detail level in public docs (F-0016, includes F-0045 and DE-0010) and a risk-acceptance clause for AUDIT_POLICY (F-0052).

## Next tasks (in order)

1. Delta Gate A review of the round-4 fixes (F-0046..F-0051) by the named auditor types, then merge PR #1 by a human once branch protection is on.
2. T-201 monorepo tooling (branch feature/T-201-new-build-foundation, stacked on PR #1), then T-203 learner-model spec + package and T-202 content schema.
3. Follow-up PR for F-0053..F-0057.

## Do not

- Do not rewrite the artifact, deploy, publish, or touch calendar/personal data without approval.
