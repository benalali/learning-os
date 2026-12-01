# NEXT_ACTION

**Purpose:** the one place a new session reads to know exactly what to do next. Overwritten at the end of every session (history is in `DAILY_LOG.md` and git).

_Last updated: 2026-12-01, session 2 (after the founder's answers, DE-0008..DE-0011)._

## Answered by the founder (do not ask again)

- ADR-001, 003, 004, 005 approved (DE-0008). Read-only access to the founder's notes folder confirmed (DE-0010).
- Scheduled daily run: only after an audit approves its design (DE-0010). None exists.
- Residual auditor risks (connectors visible, force-push then normal push) accepted (DE-0009).
- Repo visibility: undecided ("idk for now"); treat the repo as public, ADR-007 applies.
- Artifact source: the agent checked the notes folder itself; it holds only built HTML, no source (DE-0011).

## Waiting on the founder

1. **Enable branch protection on `main`** (GitHub blocks the agent's API write): require a PR, required checks "Governance checks" and "Secret scan", no force pushes, no deletions.
2. **Keep vs rebuild the app** (ADR-002 contested; decision card sent with recommendation "new build, keep the old app frozen for exams").
3. **Confirm the reworded T-004 criterion** (F-0033): "no Edit/Write tools + isolated worktree + detection" instead of "no write tools".
4. Personal-detail level in public docs (F-0016, includes F-0045 and DE-0010) and a risk-acceptance clause for AUDIT_POLICY (F-0052).

## Next tasks (in order)

1. Delta Gate A review of the round-4 fixes (F-0046..F-0051) by the named auditor types, then merge PR #1 by a human once branch protection is on.
2. After the keep-vs-rebuild decision: either T-008/T-301..T-303 (keep) or a new-build plan (rebuild), with the physics midterm (~15.12) as the deadline that matters.
3. T-201 monorepo tooling, then T-203 learner-model port with parity tests.

## Do not

- Do not rewrite the artifact, deploy, publish, or touch calendar/personal data without approval.
