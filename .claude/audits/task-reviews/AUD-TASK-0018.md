---
audit_id: AUD-TASK-0018
date: 2026-12-01
gate: A
scope: "Gate A re-verification (learning science and AI quality), PR #3, delta 699f67b..b2b1e38 (13 files, +480/-120). Covers: whether the amended docs/specs/LEARNER_MODEL_SPEC.md and packages/learner-model resolve AUD-TASK-0015 M-01 (thin or massed evidence reaching solid), M-02 (stale high-level success) and M-03 (practising for a learner failing almost everything); whether L-01..L-07 are handled as claimed in F-0071..F-0076; whether the new defaults satisfy PR-12 strictly; whether the spec still keeps states away from learners until T-204; whether the new rules create new failure modes (struggling hiding progress, lo ≥ 0.5 vs realistic exam preparation, distinct-day and level-weight rules vs the 21-day half-life); pnpm and governance gates on a clean copy."
reviewer: learning-science-auditor
implementer: "Claude orchestrator session (ai-engineer role)"
commit: b2b1e38b8bb8603520fa1c5c361e157f6cf4d6fb
branch: feature/T-203-learner-model-spec
pr: 3
requirements: [T-203, PR-01, PR-02, PR-12, PR-20, PR-21, PR-22, "CLAUDE.md §3.5", "CLAUDE.md §5", F-0071, F-0072, F-0073, F-0074, F-0075, F-0076]
files_examined: ["docs/specs/LEARNER_MODEL_SPEC.md", "packages/learner-model/src/{config.ts,events.ts,model.ts,types.ts}", "packages/learner-model/test/model.test.ts", "governance/AUDIT_FINDINGS.md (F-0070..F-0076)", ".claude/audits/task-reviews/AUD-TASK-0015.md", "git diff --stat 699f67b..b2b1e38"]
tests_executed:
  - "Tools I had: Read, Grep, Glob, Bash (no Edit/Write). The harness refused heredocs containing some code patterns, so I reused the data-driven probe runner from the AUD-TASK-0015 scratchpad (only the case-file path changed) with a new case list. All probe and mutation work was done in a scratchpad copy only."
  - "git fetch origin feature/T-203-learner-model-spec; git checkout --detach b2b1e38b8bb8603520fa1c5c361e157f6cf4d6fb (worktree). git archive -o <scratchpad>/r18.tar b2b1e38, extracted to <scratchpad>/r18"
  - "Node v22.23.5, pnpm 10.28.0. pnpm install --frozen-lockfile → 'Done in 512ms', rc=0"
  - "pnpm typecheck (tsc -p tsconfig.check.json) → rc=0"
  - "pnpm lint (eslint .) → rc=0"
  - "pnpm test → 'Test Files 2 passed (2)', 'Tests 55 passed (55)', rc=0. Coverage: All files Stmts 97.52 / Branch 95.95 / Funcs 100 / Lines 99.48. learner-model/src Branch 95.9 (beta.ts 86.11, line 51 uncovered; model.ts 94.11, line 119)"
  - "Probe: 70 scenarios against estimateSkills with DEFAULT_CONFIG (lm-1.1.0) and now = 2026-12-01T12:00:00Z. These were AUD-TASK-0015 P01–P26 (except P19) plus new cases N01–N07 (massed practice and distinct days), X01–X11 (exam preparation), S01–S11 (struggling and assisted) and W01–W06 (level weight vs half-life, level pooling). Outputs are quoted in the findings."
  - "Mutation (scratchpad copy, model.ts restored and verified with cmp afterwards), model.test.ts only: (a) `w >= config.solidLevelMinWeight` → `w >= 0.5`: 46/46 pass (SURVIVES). (b) `hi < c.strugglingMaxHi` → `hi < 0.3`: 46/46 pass (SURVIVES). (c) `hi` → `mean` in the struggling rule: 2 failed (killed). (d) struggling-by-hi only when there are no independent successes (old M-03 behaviour): 1 failed (killed)"
  - "python3 -m unittest discover -s tests → Ran 63 tests, OK"
  - "python3 scripts/check_project.py --since main → PROJECT CHECK: OK"
  - "python3 scripts/audit/audit_chain.py verify --strict → AUDIT CHAIN: OK (29 sealed records)"
  - "python3 scripts/audit/check_append_only.py main → AUDIT APPEND-ONLY CHECK: OK"
  - "git status --porcelain in the worktree after the run → empty; HEAD b2b1e38b8bb8603520fa1c5c361e157f6cf4d6fb"
verdict: CONDITIONAL PASS
---

# AUD-TASK-0018: Gate A re-verification, T-203 learner model (learning science and AI quality)

## Summary

The amendment fixes every case I reported in AUD-TASK-0015:
- P01, P02, P03 and P16 (three fresh successes in one sitting, any source) are now `practising`, not `solid`.
- P07 (a stale level-5 success, weight 0) no longer qualifies.
- P06 and P20 (one success plus 10 or 20 current failures) are now `struggling`.
- L-01 through L-04 are fixed in code and spec. L-05, L-06, L-07 and I-02 are written into the spec as T-204/T-205 obligations.
- PR-12 now holds strictly: defaults are 1.0 > 0.9 > 0.75 > 0.6 and validation uses `>`.
- The spec still says states are not shown to a learner until T-204 has evaluated the thresholds.
- All gates pass and branch coverage is 95.9%.

Three gaps remain:
1. **M-01 is only partly resolved.** The distinct-day rule counts days from undecayed events and uses UTC dates. So one sitting can still reach `solid`, either with a weight-0 success from years ago or with a late-night sitting that crosses UTC midnight. The spec's own sentence "Massed practice in one sitting … cannot produce `solid`" is therefore false (N-01).
2. **Easy successes can carry `solid` (new).** Because the estimate ignores level, many easy (level-1) successes can carry `solid` while the learner fails most exercises at level 3 or higher (N-02).
3. **Two configured thresholds are not pinned by any test** (N-05).

None of these blocks merging the package, because no learner-facing surface uses the states yet. They must be resolved before the states are shown.

## Findings

| ID | Severity | Finding | Evidence | Recommended action | Blocking? |
|---|---|---|---|---|---|
| N-01 | Medium | **M-01 only partly resolved.** `independentDays` counts distinct UTC days over **all** `alone` events, whatever their decayed weight, and uses UTC calendar dates. (1) A single sitting plus any old success, even one with weight 0, meets `solidMinDistinctDays`. (2) A 20-minute sitting that crosses 00:00 UTC (02:00 Israel winter time, 03:00 summer time) counts as two days. The spec §5 claim "Massed practice in one sitting … cannot produce `solid`" over-claims. | N01: 4× alone/notebook/L3 at 11:50 today + 1 alone/L1 200 days ago (weight 0.0014) → `solid`, independentDays 2, mean 0.8333, [0.5493, 0.9898]. N01b: same with the old event 2 years ago (weight 0) → `solid`. N03b: 2× at 01:50+02:00 and 2× at 02:10+02:00 on the same night → `solid`, independentDays 2. Control N02 (6 in one sitting, no old event) → `practising`. Code: model.ts:97 `a.independentDays.add(new Date(attemptMs).toISOString().slice(0, 10))`, which is not gated on `w`. | Count a day only if that day's success carries decayed weight ≥ a floor (as for the level rule). Define spacing as a minimum gap between qualifying successes (for example ≥ 12–20 h), or use the learner's local day, instead of UTC calendar days. Fix the spec sentence, add tests for N01 and N03b, and evaluate in T-204. | No (blocks any learner-facing state display) |
| N-02 | Medium | **New: easy work can carry `solid`.** The mean pools all levels, and the level rule needs only **one** current success at level ≥3. A learner who fails 3 of 4 level-3 exercises today but solves several level-1 exercises is `solid`. PR-20's wording is met literally, but the label claims exam-level mastery that the evidence contradicts (PR-01 risk). | W05: 1× alone L3 + 3× failed L3 (today) + 8× alone L1 over 2 days → `solid`, mean 0.7117, [0.5013, 0.8863]. W06: 10× L1 + 1× L3 → `solid`, mean 0.922. Spec §3 has no level term; §5 needs only "an `alone` event at level ≥ `solidMinLevel`". | In T-204, evaluate a level-aware condition: for example, a separate posterior or success rate on level ≥ `solidMinLevel` attempts with its own `lo` floor, or difficulty-weighted updates. At minimum, record this as a known v1 limitation in the spec next to the state rules. | No (same condition as N-01) |
| N-03 | Low | **M-03 mostly resolved. Residual: `struggling` needs a lot of evidence, and it can hide recent improvement.** With `hi < 0.4`, a learner at about 80% failure with fewer than 8 attempts, or self-marked, is still `practising`. In the other direction, because the Beta pools the last weeks, 4/4 successes over the last two days after 20 failures over 10 days shows as `struggling`. That label hides a real turn-around. The spec text "current evidence is poor" covers both cases, but neither is calibrated. | S04: 1 alone + 6 failed now → `practising`, mean 0.2224, hi 0.4712. S06 (self): 2 alone + 10 failed → `practising`, mean 0.2393. S05: 1 + 8 failed → `struggling` (hi 0.3946). S02: 20 failed (2–10 days ago) + 4 alone (last 2 days) → `struggling`, mean 0.22, hi 0.3743. S01: 12 failed + 3 alone today → `practising`. P06/P20 → `struggling` (fixed). | T-204 should evaluate `strugglingMaxHi` and a recency/trend signal (for example, the last k attempts) so that a recent run of successes is not labelled `struggling`. The planner/UI (T-205) should show the recent run next to the state. | No |
| N-04 | Low | **`lo ≥ 0.5` makes `solid` demanding but reachable for exam preparation. It is not calibrated.** Daily practice at ≥80% over two weeks reaches `solid`. A learner at about 75% across four weeks, or at 83% in five timed exam simulations, stays `practising`. Self-marked work at 83% stays `practising`. This is honest given the uncertainty, but whether 0.5 is the right floor is a calibration question. | X02 (10 alone / 2 failed, daily, 2 weeks) → `solid` [0.5581, 0.9388]. X01 (12/16 over 4 weeks) → `practising`, lo 0.4668. X05 (timed 5/6 over 10 days) → `practising`, lo 0.4269. X07 (self 10/12) → `practising`, lo 0.4728. X08 (6/7, mixed L2/L3) → `practising`, lo 0.493. X09 (4/5 over 3 weeks) → `practising`. | T-204: report how often `solid` is reached against real outcomes (Brier/log loss and the precision of `solid` against later independent success) for `solidMinLower` ∈ {0.4, 0.45, 0.5}. A planner should explain "close to solid" rather than leave a strong learner at `practising` without a reason. | No |
| N-05 | Low | Two configured thresholds are not pinned by tests, despite spec §8.1 ("each `solid` condition is pinned on its boundary … current level"). `solidLevelMinWeight` is tested only with a 1-year-old event (weight ≈ 0). `strugglingMaxHi` is tested only far below the threshold. | Mutant `w >= config.solidLevelMinWeight` → `w >= 0.5`: 46/46 tests pass. Mutant `hi < c.strugglingMaxHi` → `hi < 0.3`: 46/46 pass. (The mutants "struggling on mean" and "struggling only without successes" were killed.) | Add boundary tests: a level-3 success with weight just above and just below 0.25 (for example notebook at 41 vs 43 days, see W03/W04), and a case with `hi` just above and just below `strugglingMaxHi`. | No |
| N-06 | Info | Level-weight rule and half-life interact as expected, but the qualifying window depends on the source, and `solid` drops to `practising` from time alone. With halfLife 21 and floor 0.25, a level ≥3 success qualifies for about 42 days (notebook), 39 days (timed), 33 days (guided) or 26 days (self). The state then drops with no new attempt, so no attempt "caused" the change (PR-21). | W02 (self L3, 26 days) → `solid`; W01 (27 days) → `practising`. W03 (notebook, 41 days, weight 0.2584) → `solid`; W04 (43 days, 0.2419) → `practising`. | Consistent with PR-12. T-205 must attribute time-driven state changes ("level-3 evidence aged out") rather than list attempts only. Record this in the spec §5 note on PR-21. | No |
| N-07 | Info | Changing the parameters from lm-1.0.0 to lm-1.1.0 without an eval-harness run conflicts with the letter of CLAUDE.md §5 and PR-22. No harness exists yet, no learner has used either version, and both are labelled uncalibrated. Acceptable for now (same as AUD-TASK-0015 I-01). | config.ts: "lm-1.1.0: initial, uncalibrated values … Change only after an eval-harness run (PR-22)". Spec §6: "(`lm-1.0.0` was the first draft, never used by a learner.)" | T-204 must run before any further parameter change and before states are displayed. | No |

## Verification of the claimed fixes

| Prior item | Claim | Result |
|---|---|---|
| M-01 | `lo ≥ 0.5`, ≥2 distinct days | Partly resolved. Thin and massed cases without other history are fixed (P01 `practising` [0.343, 0.9818]; P02 `practising` lo 0.4729; P16, N02, N05, N07 `practising`). The bypasses in N-01 remain. |
| M-02 | Current level ≥3 success with weight ≥ 0.25 | Resolved for staleness (P07 → `practising`; W03/W04 boundary behaves as specified). The level-pooling issue is new (N-02). |
| M-03 | `struggling` when `hi < 0.4`, ahead of `practising` | Resolved for the reported cases (P06 → `struggling` hi 0.2589; P20 → `struggling` hi 0.21). Residuals in N-03. |
| L-01 | Calendar check | Fixed. 2026-02-30, 2025-02-29, 2026-04-31, hour 25 and month 13 are rejected. A real leap day is accepted (existing test). |
| L-02 | Future check on all events | Fixed. events.ts `countedEvents` checks every event. Test "rejects a future event even when it is superseded" exists. P12 is now rejected (here by the back-dated rule, which runs first). |
| L-03 | Corrections not back-dated; weighted by the root `t1` | Fixed. P13 is rejected ("dated before it"). P13b: a re-mark entered 2026-11-30 for an attempt on 2026-10-01 has weight 0.1313, which is 0.5^(61.5/21), the original attempt time. |
| L-04 | Strict PR-12 order | Fixed. config.ts uses `w.notebook > w.timed && w.timed > w.guided && w.guided > w.self`. Defaults 1.0 / 0.9 / 0.75 / 0.6 are confirmed in the evidence weights (P04 timed weight 0.3343 at 30 days = 0.9 × 0.3715). PR-12 is satisfied strictly. |
| L-05, L-06 | Rationale in spec, alternatives in T-204 | Done (spec §3 "Rationale notes"). Still open as F-0075, which is correct. |
| L-07, I-02 | Delegated to T-205 / UI | Done (spec §5 last paragraph). Open as F-0075. |
| Gate on display | "States are not shown to a learner until T-204 has evaluated these thresholds" | Present in spec §6. |
| Assisted ≠ mastered | Unchanged | Holds. 60 hints → `assisted-only` (S07); hint/solution levels never raise the qualifying level (existing test); counters stay separate in every probe. |

## Verdict rationale

**T-203: CONDITIONAL PASS.** The acceptance criteria are met:
- the spec is in docs;
- every rule has at least one test (with the boundary gaps in N-05);
- assisted and independent evidence stay separate, and `solid` excludes assisted evidence (PR-02, PR-20);
- learner-model branch coverage is 95.9% (≥ 90%);
- typecheck, lint, tests and governance checks pass on a clean copy.

M-02, M-03 and L-01..L-04 are resolved. M-01 is only partly resolved: N-01 shows `solid` reached from one sitting, contrary to the spec's own claim. N-02 is a new way for easy work to produce `solid`. Both stay non-blocking only because the spec still forbids showing states to a learner before T-204.

**Conditions:**
1. N-01 and N-02 must be fixed in the spec, tests and model, or evaluated in T-204 with the result recorded, before any learner-facing surface shows `solid`/`practising`/`struggling`. Until then, the N-01 sentence in spec §5 should be corrected so the spec does not over-claim.
2. Add the N-05 boundary tests in a follow-up.
3. Register N-01..N-06 in governance/AUDIT_FINDINGS.md. F-0072 should not move to Verified for M-01 until N-01 is closed.

**Overall: CONDITIONAL PASS**, with the conditions above.

Relevant paths:
- /home/claude/learning-os/.claude/worktrees/agent-a39040acb0c419953/docs/specs/LEARNER_MODEL_SPEC.md
- /home/claude/learning-os/.claude/worktrees/agent-a39040acb0c419953/packages/learner-model/src/model.ts
- Probe artifacts (scratchpad only):
  - /tmp/claude-0/-home-claude/8cd37f2d-80c5-5386-bfbf-36bb179cc806/scratchpad/cases18.txt
  - /tmp/claude-0/-home-claude/8cd37f2d-80c5-5386-bfbf-36bb179cc806/scratchpad/r18/packages/learner-model/test/probe.test.ts
