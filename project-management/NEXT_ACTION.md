# NEXT_ACTION

**Purpose:** the one place a new session reads to know exactly what to do next. Overwritten at the end of every session (history is in `DAILY_LOG.md` and git).

_Last updated: 2026-12-01, end of session 1._

## Waiting on the founder (do not proceed past these)

1. **Make `benalali/learning-os` private** (Settings → General → Danger Zone → Change visibility). Until then, ADR-007 applies.
2. **Approve or change the direction** in the foundation PR / initial plan (two tracks + shared core; artifact kept through exams).
3. **Export the artifact source** (`_mvp` and build scripts) from the other Claude project into this repo (unblocks T-008).
4. Decide whether to create a **scheduled daily development run** (proposal in `governance/AUDIT_GOVERNANCE.md` §Scheduling). None exists.
5. Accept or reduce the personal-detail level in public docs (F-0016 / S-07).
6. Accept the residual auditor risk in DE-0006 until branch protection; then enable branch protection on `main`.

## Next tasks when unblocked (in order)

1. Third Gate A review of 0074d04+ by reviewers who did not write the fixes, **spawned as the named auditor agent types** (`subagent_type: security-privacy-auditor`, `code-quality-auditor`). Needs a session that loads `.claude/agents/` (Claude Code opened in the repo); the cloud session used on 2026-12-01 could not (F-0022). Merge PR #1 only after an approving record and founder approval.
2. T-008 import source → T-301 double count → T-302 timer → T-303 physics simulation pack (deadline: physics midterm).
3. T-201 monorepo tooling, then T-203 learner-model port with parity tests.

## Do not

- Do not rewrite the artifact, deploy, publish, or touch calendar/personal data without approval.
