---
audit_id: AUD-TASK-0015
date: 2026-12-01
gate: A
scope: "Gate A task audit (learning science and AI quality), PR #3, diff 9117fac..699f67b (17 files, +787/-9). Covers: whether docs/specs/LEARNER_MODEL_SPEC.md is a sound and honest mastery model for exam preparation (assisted evidence, hint credit, solution views, forgetting, source weights, state rules, uncertainty interval, risk of over-confident or misleading states); whether packages/learner-model matches the spec exactly, tested with my own inputs; whether the pnpm and governance gates pass on a clean copy."
reviewer: learning-science-auditor
implementer: "Claude orchestrator session (ai-engineer role)"
commit: 699f67b1d4e1ae50889d10bd22fee0908dda6384
branch: feature/T-203-learner-model-spec
pr: 3
requirements: [T-203, PR-01, PR-02, PR-10, PR-12, PR-20, PR-21, PR-22, "CLAUDE.md §3.5", "CLAUDE.md §5", F-0062, F-0068]
files_examined: ["docs/specs/LEARNER_MODEL_SPEC.md", "packages/learner-model/src/{beta.ts,config.ts,events.ts,index.ts,model.ts,types.ts}", "packages/learner-model/test/model.test.ts", "packages/learner-model/{package.json,tsconfig.json}", "vitest.config.ts", "tsconfig.json", "tsconfig.check.json", "governance/AUDIT_FINDINGS.md (diff)", "project-management/TASK_BOARD.md (diff)", "project-management/TECHNICAL_ARCHITECTURE.md (diff)", "project-management/PRODUCT_REQUIREMENTS.md (PR-01, 02, 10, 12, 20, 21, 22)", ".claude/audits/task-reviews/AUD-TASK-0013.md (format only)"]
tests_executed:
  - "Tools I had: Read, Grep, Glob, Bash (no Edit/Write). The harness refused some Bash heredocs that contained shell-like brace patterns, so I wrote the probe as a data-driven test file plus a case list. All of it went into the scratchpad copy only."
  - "git fetch origin feature/T-203-learner-model-spec; git checkout --detach 699f67b (worktree). `git archive -o <scratchpad>/r15.tar 699f67b`, extracted to <scratchpad>/r15"
  - "Node v22.23.5, pnpm 10.28.0. pnpm install --frozen-lockfile → rc=0"
  - "pnpm typecheck (tsc -p tsconfig.check.json) → rc=0"
  - "pnpm lint (eslint .) → rc=0"
  - "pnpm test (vitest run --coverage) → Test Files 2 passed, Tests 41 passed, rc=0. Coverage: All files Stmts 97.11 / Branch 95.03 / Funcs 100 / Lines 99.4. learner-model/src: Branch 94.96 (beta.ts 86.11, uncovered line 51 = non-convergence throw; model.ts 93.75, line 106)"
  - "Probe: added packages/learner-model/test/probe.test.ts plus a case list, in the scratchpad copy only. Ran 26 scenarios against estimateSkills with DEFAULT_CONFIG and now = 2026-12-01T12:00:00Z (results quoted in the findings)"
  - "Probe: compared betaQuantile with closed forms. Beta(4,1) gives 0.05^(1/4)=0.4729 and 0.95^(1/4)=0.9873, Beta(2.8,1) gives 0.05^(1/2.8)=0.3430; all match. Non-closed-form cases Beta(1.3,1.7) q05/q95, Beta(500,3) q05 and Beta(1000.5,200.25) q95: I checked these with my own Python midpoint integration (stdlib lgamma, N=2e5), and the CDF at the returned quantile was 0.05000 / 0.95000. SciPy, SymPy and mpmath are not installed in this environment."
  - "node: new Date(Date.parse('2026-02-30T10:00:00Z')).toISOString() → 2026-03-02T10:00:00.000Z"
  - "python3 -m unittest discover -s tests → Ran 63 tests, OK"
  - "python3 scripts/check_project.py --since main → PROJECT CHECK: OK"
  - "python3 scripts/audit/audit_chain.py verify --strict → AUDIT CHAIN: OK (27 sealed records)"
  - "python3 scripts/audit/check_append_only.py main → AUDIT APPEND-ONLY CHECK: OK"
  - "git status --porcelain in the worktree after the run → empty (no changes)"
verdict: CONDITIONAL PASS
---

# AUD-TASK-0015: Gate A, T-203 learner model (learning science and AI quality)

## Summary

The spec is short, explicit and honest in several important ways:
- Assisted outcomes can never produce `solid`.
- Solution views count fully against the unassisted estimate.
- Counters are kept separate.
- Fully decayed evidence returns the estimate to the prior's wide interval [0.05, 0.95] rather than keeping a stale high value.
- Each output carries the interval, the evidence and the config version.

In every probe the implementation matched the spec's formulas exactly, except for two validation gaps (L-01, L-02). The Beta quantiles are numerically correct. All gates pass on a clean copy, and branch coverage for learner-model is 94.96%.

The weaknesses are in the state rules. As written, `solid` can be reached on thin, massed or stale evidence while the model's own interval still allows about 34% success (M-01, M-02). `practising` also covers learners who currently fail almost everything (M-03). The parameters are explicitly uncalibrated and tied to T-204, and no learner-facing surface consumes the states yet. So these issues do not block merging the package, but they must be fixed before any state label reaches a learner.

## Findings

| ID | Severity | Finding | Evidence | Recommended action | Blocking? |
|---|---|---|---|---|---|
| M-01 | Medium | `solid` can be reached with thin or massed evidence and very wide uncertainty. The mean gate (0.7) with prior (1,1) is met by 3 fresh successes from any source, including self-marks, all in one sitting. The state rule never looks at `lo` or at spacing, so the label claims more than the model's own interval supports (PR-01 risk). | P01 (3× alone/self/L3, now) → `"solid"`, mean 0.7368, interval [0.343, 0.9818]. P02 (notebook) → solid [0.4729, 0.9873]. P03 (guided) → solid [0.4143, 0.985]. P16 (self, 1 day old) → solid [0.3353, 0.9815]. Spec §5 row `solid` and model.ts `deriveState` use only counts, max level and mean. | Amend the spec: require `lo ≥` a threshold (or a minimum effective evidence weight), and require independent successes on at least two distinct days, or exclude `self` from the solid count. Add these as config parameters and evaluate them in T-204 before any learner sees `solid`. | No (blocks any learner-facing state display) |
| M-02 | Medium | `maxIndependentLevel` and all counters never decay, so the level ≥3 condition of `solid` can rest on a single success that has fully decayed. Exam readiness at level ≥3 is then inferred from fresh level-1 work. | P07 (3× alone L1 now + 1× alone L5 eleven months ago) → `"solid"`, maxIndependentLevel 5, evidence `["e30",0]` (the L5 event has weight 0). Spec §4 "Counters per skill (not decayed)". | Require the qualifying level ≥ solidMinLevel success to have a decayed weight above a floor (or fall inside a window), or apply solidMinIndependent to decayed weight. Keep raw counts for display. | No (same condition as M-01) |
| M-03 | Medium | `practising` covers learners who fail almost everything now. One old success plus many recent failures shows as `practising`, and `struggling` is only reachable with zero successes ever. Showing that label to a learner is misleading. | P06 (1 alone a year ago, weight 0, + 10 failed now) → `"practising"`, mean 0.0833, [0.0047, 0.2384]. P20 (1 alone + 20 failed) → `"practising"`, mean 0.087. Spec §5: `struggling` = "only failures". | Base `struggling` (or a new state) on current evidence, for example `hi < x` or mean below a threshold, and not only on "never succeeded". Add tests. | No (same condition as M-01) |
| L-01 | Low | Event validation accepts impossible calendar dates. Spec §1.1 says validation is strict, "never silently … repaired", but `2026-02-30` is silently moved to 2 March. | P14 `t1 2026-02-30T10:00:00Z` → accepted, weight 0.0001. `node`: Date.parse('2026-02-30T10:00:00Z') → 2026-03-02T10:00:00.000Z. events.ts:137-143 checks only the regex plus NaN. | Round-trip check (parsed Y-M-D must equal the input fields) and a test. | No |
| L-02 | Low | A superseded event with `t1` in the future is accepted silently. The future-`t1` check (model.ts) runs only on counted events, so clock skew in a corrected record is hidden. This conflicts with spec §3: "clock skew must be visible, not absorbed". | P12 (fa at 2027-01-01, superseded by fb) → no error; evidence `["fb",0.9973]`. | Apply the future-`t1` check to all events in `effectiveEvents`/`validateEvent`, or state the exemption in the spec. | No |
| L-03 | Low | Corrections are not tied to the original attempt time. Spec §1.1 says `supersedes` targets "an earlier event", but neither ordering nor `t1` is constrained. A re-mark entered later with its own (newer) `t1` gets more weight than the original attempt would have, which partly cancels forgetting. | P13: lb (t1 2026-11-01) supersedes la (t1 2026-11-30) → accepted. Nothing in events.ts compares the t1 values. | Spec: the correction inherits the original `t1` (or must equal it). Reject a correction dated before its target. Add a test. | No |
| L-04 | Low | PR-12 requires a strict order (`notebook > timed in-app > …`). Spec and validation allow ≥, and the default config sets notebook = timed = 1.0. | PRODUCT_REQUIREMENTS line 25. Spec §6 comment `notebook ≥ timed ≥ guided ≥ self`. config.ts `w.notebook >= w.timed`. DEFAULT_CONFIG notebook 1.0, timed 1.0. | Either record a decision that ties are allowed, or make the inequalities strict and change the default (after T-204). | No |
| L-05 | Low | Hint outcomes count 70% as failure (`β += 0.7w`), so hint use lowers the unassisted mean as much as most of a failure. That is defensible as conservative, but it may discourage the hint-before-solution behaviour PR-02 wants, and the spec gives no rationale. | P09 (3 alone + 10 hints) → mean 0.4667, against 0.8 for 3 alone alone (P02/timed). P25: one hint → mean 0.4333 (< prior 0.5). | State the rationale in the spec. In T-204, compare against hint = no update to the mean (counter only) or a smaller β share. | No |
| L-06 | Low | Multi-skill events give full weight to every listed skill, both success and failure. A failure on a 3-skill exercise counts as a full failure on each skill, which overstates the evidence. | model.ts: `for (const skill of new Set(e.skillIds))` adds the same `w` to each. Test "counts an event once per distinct skill". | Document as a v1 simplification, or split the weight. Evaluate in T-204. | No |
| L-07 | Low | PR-21 asks that "every state change … lists the attempts that caused it". The output lists all contributing events and their weights, but not which events caused a change of state. | Spec §3 `evidence`. model.ts pushes every event. No diff between successive states. | Acceptable for v1. Record that state-change attribution is a planner/UI obligation (T-205) or add it to the spec. | No |
| I-01 | Info | No eval harness enforces PR-22 / CLAUDE.md §5 yet. Parameters are labelled uncalibrated, which is honest. | config.ts comment "lm-1.0.0: initial, uncalibrated values … Change only after an eval-harness run (PR-22)". Spec §6. | T-204 must cover the M-01..M-03 alternatives and the L-05 hint credit, and report Brier/log loss against a naive baseline. | No |
| I-02 | Info | An `unseen` skill reports mean 0.5 with interval [0.05, 0.95]. That is correct as a prior, but it must never be shown as "50%". | Test "unseen without events" expects mean 0.5. P05/P18 decay to 0.5 [0.05, 0.95]. | UI/planner should show "no evidence" rather than the number. Note for T-205/UI. | No |
| I-03 | Info | Test gaps relative to "tests cover every rule": no test for an impossible date, a superseded future event, the stale level ≥3 case, or `practising` with a very low mean. Otherwise each spec §8 obligation has a test. | test/model.test.ts (reviewed in full). | Add tests along with L-01, L-02, M-02 and M-03. | No |
| I-04 | Info | F-0062 (per-package coverage floor) and F-0068 (`paths` to sources) are in the diff and typecheck passes on a tree without dist/. I did not separately prove that the per-package floor fails on its own when only learner-model drops below 90%. | vitest.config.ts thresholds entry `"packages/learner-model/src/**"`. typecheck rc=0 on the archive copy. | The code-quality auditor should verify the per-package floor with a tamper probe before closing F-0062. | No |

## What matches the spec (probe evidence)

- Beta update rules (§3): one hint at age 0 gives mean (1+0.3)/(2+1)=0.4333 (P25). One solution view lowers the mean. Failure gives β += w.
- Decay: weight 0.3715 at 30 days (0.5^(30/21) = 0.3715). Weight 0 at 1 and 5 years, with the interval returning to [0.05, 0.95] (P04, P05, P18).
- Source weights 0.6 / 0.8 / 1.0 are applied as written (P01–P03).
- Corrections replace and are not double-counted. Unknown targets, cycles, self-reference and double supersede are rejected (existing tests).
- Future `t1` is rejected, including when expressed with a time-zone offset (P24). Level 6 is rejected. Month 13 is rejected.
- Assisted-only never reaches `solid`. Counters for independent successes, assisted successes, solution views and failures are separate in every probe.
- Output is deterministic and sorted. Each output carries `configVersion`.
- Beta quantiles are correct (closed forms and independent integration, see tests_executed).

## Verdict rationale

**T-203: CONDITIONAL PASS.** The acceptance criteria are met:
- the spec is in docs;
- each spec rule has a test, with the gaps listed in I-03;
- assisted and independent evidence are counted separately, and `solid` excludes assisted evidence (PR-02, PR-20);
- learner-model branch coverage is 94.96% (≥90%).

The implementation matches the spec's formulas apart from two validation gaps (L-01, L-02).

The conditions:
1. M-01, M-02 and M-03 must be resolved, through a spec amendment plus tests and an evaluation in T-204, before any learner-facing surface (planner explanations, UI) displays the `solid`, `practising` or `struggling` labels. As they stand, these rules can show a confident or reassuring label that the model's own uncertainty contradicts.
2. L-01 and L-02 must be fixed in a follow-up, because they contradict the spec's own "reject, never repair" and "clock skew must be visible" rules.
3. The Low and Info items should be registered in governance/AUDIT_FINDINGS.md.

None of the findings blocks merging the package itself: it has no consumers yet, and its parameters are explicitly uncalibrated pending T-204.

**Overall: CONDITIONAL PASS**, with the conditions above. Relevant paths: /home/claude/learning-os/.claude/worktrees/agent-a041ee876fd7cd97d/docs/specs/LEARNER_MODEL_SPEC.md and /home/claude/learning-os/.claude/worktrees/agent-a041ee876fd7cd97d/packages/learner-model/src/model.ts. The probe artifacts are in the scratchpad only: /tmp/claude-0/-home-claude/8cd37f2d-80c5-5386-bfbf-36bb179cc806/scratchpad/r15/packages/learner-model/test/probe.test.ts and /tmp/claude-0/-home-claude/8cd37f2d-80c5-5386-bfbf-36bb179cc806/scratchpad/cases.txt.
