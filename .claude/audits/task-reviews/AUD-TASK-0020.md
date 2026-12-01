---
audit_id: AUD-TASK-0020
date: 2026-12-01
gate: A
scope: "Gate A delta re-verification (learning science and AI quality), PR #3, delta b2b1e38..26a8114 (9 files, +252/-13). Checks: the AUD-TASK-0018 N-01 fix (distinct days count only alone successes with decayed weight ≥ solidLevelMinWeight); the spec §5 v1-limitation notes for N-01 (UTC midnight), N-02, N-03 and N-06; the N-05 boundary tests; PR-20 (assisted ≠ mastered); the F-0072 and F-0080..F-0082 register rows; pnpm and governance gates on a clean copy."
reviewer: learning-science-auditor
implementer: "Claude orchestrator session (ai-engineer role)"
commit: 26a8114260633f6daecacd9488f6d5ab5a49e315
branch: feature/T-203-learner-model-spec
pr: 3
requirements: [T-203, PR-01, PR-02, PR-12, PR-20, PR-21, PR-22, "CLAUDE.md §3.5", "CLAUDE.md §5", F-0072, F-0078, F-0080, F-0081, F-0082]
files_examined: ["git diff b2b1e38..26a8114 (docs/specs/LEARNER_MODEL_SPEC.md, governance/AUDIT_FINDINGS.md, packages/learner-model/src/config.ts, packages/learner-model/src/model.ts, packages/learner-model/test/model.test.ts, project-management/TASK_BOARD.md)", "packages/learner-model/src/types.ts", "docs/specs/LEARNER_MODEL_SPEC.md §4-§6, §8", ".claude/audits/task-reviews/AUD-TASK-0018.md"]
tests_executed:
  - "Worktree: git fetch origin feature/T-203-learner-model-spec; git checkout --detach 26a8114260633f6daecacd9488f6d5ab5a49e315. git archive 26a8114 extracted to <scratchpad>/r20. All pnpm, probe and mutation work ran there."
  - "Node v22.23.5, pnpm 10.28.0. pnpm install --frozen-lockfile → 'Done in 472ms'"
  - "pnpm typecheck → rc=0; pnpm lint → rc=0; pnpm test → rc=0, 'Test Files 2 passed (2)', 'Tests 63 passed (63)'. Coverage: All files Branch 95.95; learner-model/src Stmts 97.46 / Branch 95.9 / Funcs 100 / Lines 99.47 (beta.ts 86.11 branch, line 51 uncovered; model.ts 94.11, line 121 uncovered)"
  - "Probe: reused the AUD-TASK-0018 runner with a new case file, cases20.txt (65 scenarios, DEFAULT_CONFIG lm-1.2.0, now 2026-12-01T12:00:00Z). Inputs: the earlier P/N/X/S/W controls, plus new cases Y01-Y08 (weekly, fortnightly and monthly practice; self vs notebook day windows), Z01-Z07 (PR-20 leaks into level and days; re-mark day) and Q01-Q02 (undecayed count condition). Probe file removed before the gate runs."
  - "Mutation (model.ts only, restored with cmp and confirmed 'restored'): level floor `w >= 0.5` killed (2 tests); `w > solidLevelMinWeight` killed; `hi < 0.3` killed; `hi <= strugglingMaxHi` SURVIVES; day added from entry t1 instead of attempt time killed; hint or solution raising currentIndependentLevel killed (each by its PR-20 test); hint adding a day killed; days gated separately with floor 0 killed, 0.26 killed, 0.3 killed, 0.01 SURVIVES, 0.2 SURVIVES"
  - "python3 -m unittest discover -s tests → Ran 63 tests, OK"
  - "python3 scripts/check_project.py --since main → PROJECT CHECK: OK"
  - "python3 scripts/audit/audit_chain.py verify --strict → AUDIT CHAIN: OK (31 sealed records)"
  - "python3 scripts/audit/check_append_only.py main → AUDIT APPEND-ONLY CHECK: OK"
  - "Worktree after the run: git status --short → empty; HEAD 26a8114260633f6daecacd9488f6d5ab5a49e315 (unchanged)"
verdict: CONDITIONAL PASS
---

# AUD-TASK-0020: Gate A delta re-verification, T-203 learner model (learning science and AI quality)

## Findings

| ID | Severity | Finding | Evidence | Recommended action | Blocking? |
|---|---|---|---|---|---|
| L10-01 | Info (resolved) | **N-01 core fix verified.** Distinct days now count only `alone` successes whose decayed weight is ≥ `solidLevelMinWeight`, using the original attempt time. The two cases that bypassed the rule (one sitting plus an old success) are now `practising`. The controls are unchanged. | model.ts:95-99: the `independentDays.add(new Date(attemptMs)…)` call is inside `if (w >= config.solidLevelMinWeight)`. Probe: N01 (4×L3 today + L1 200 d ago) → `practising`, independentDays 1 (was `solid`). N01b (L1 self 2 y ago) → `practising`, days 1. Controls: N02 → `practising`; N04 → `solid` [0.545, 0.9897]; N06 → `solid`; N05 and N07 → `practising` (lo 0.4671 / 0.4676). Z07 (re-mark of an 11-30 attempt) counts 11-30, and the entry-time mutant is killed by model.test.ts:203. | None. | No |
| L10-02 | Info | **UTC-midnight remainder is documented accurately as a v1 limitation.** The documentation is correct, but the behaviour is unchanged. The corrected spec sentence ("massed practice in one sitting within one UTC day … cannot produce `solid`") is accurate, given that any other *current* success on another day still counts as spacing (test line 199, a 41-day-old L1 → `solid`). | N03b (2× at 01:50+02:00, 2× at 02:10+02:00) → `solid`, independentDays 2. The same is true for N03. Spec §5: "A single sitting that crosses 00:00 UTC (02:00 Israel winter time, 03:00 summer time) counts as two days". Both clock times are correct (UTC+2 / UTC+3). F-0080 status "Partly fixed – UTC-midnight case open for T-204" is correct. | T-204: learner-local day or a minimum gap between qualifying successes, as written. | No (blocks learner-facing display, as in the spec) |
| L10-03 | Low | **The day floor is pinned from one side only.** The level and day gates share one `if`, so the level boundary test protects both. But the N-01 test pins the day floor only against "weight 0" and "0.258 must count". A refactor that gives days their own floor anywhere in (0, 0.258] passes every test. One example is a floor of 0.2, which would count a 48-day-old notebook success. | Mutants with a separate day gate: floor 0.01 → 63/63 pass; 0.2 → 63/63 pass; 0 killed; 0.26 and 0.3 killed (model.test.ts:193 "an old, decayed success does not count as a second day"). | Add the just-below case to the N-01 test: an L1 notebook success 43 days ago (weight 0.2419) gives independentDays 1 and `practising`, mirroring W04. | No |
| L10-04 | Low | **New side effect: delayed-retrieval evidence no longer counts as spacing, and this is not listed as a limitation.** In learning science, a success after a long gap is the strongest evidence of durable learning. Under lm-1.2.0, a learner who solved 5 level-3 exercises 45 days ago and 4 again today gets one day and stays `practising`, although mean 0.86 and lo 0.613 meet the other conditions. Self-marked practice spaced about monthly can never reach two days: the self day window is about 26.5 days (0.6·0.5^(d/21) ≥ 0.25). Weekly and fortnightly practice are fine, including weekly self-marked practice. Within a source, day evidence and level evidence age at the same rate. Across sources, a self day ages about 16 days before a notebook level success. This follows PR-12 and is not a defect. | Y03 → `practising`, days 1, [0.613, 0.9917]. Y02 (self 28 d + self today) → `practising`, days 1. Y07/Y08 (self L1 27 d / 26 d + 3 notebook today) → days 1 / 2. Y01 (weekly self, 4 weeks) → `solid`. Y06 (weekly self, last 7 days ago) → `solid`, days 3. Y04 (fortnightly notebook) → `solid`. Y05 (monthly notebook) → `solid`, days 2. | Add to the spec §5 limitations, as a T-204 item: "spacing ignores successes older than the floor, so a delayed retrieval after a long gap does not count as a second day". T-204 should evaluate a gap-based spacing rule that lets an older success at level ≥ `solidMinLevel` provide spacing but not currency, without reopening N01b. | No |
| L10-05 | Low | **The "Time-driven changes" limitation note is incomplete.** It names only level-3 evidence ageing. Under lm-1.2.0 there are two more ways a `solid` skill can drop with no new attempt: a second day ageing below the floor, and `lo` falling as the weights decay. T-205 needs all three to attribute changes honestly (PR-21). | Spec §5 note: "when its level-3 evidence ages below `solidLevelMinWeight`". Day ageing: Y02b and Y08 show days counted by age and source. `lo` decay: X10 (30 successes 2-3 months ago) → `practising`, lo 0.437. | Reword the note: "level evidence, day evidence or the posterior interval ages". F-0082 can carry this. | No |
| L10-06 | Low | **Stale documentation of `independentDays`.** Spec §4 is headed "Counters per skill (not decayed)", but `independentDays` is now decay-gated and time-dependent. So a displayed "days" counter can fall from one day to the next. The public type comment and the spec §6 config comment still describe the old rule. | Spec §4 heading vs its own new definition (line 63). types.ts:46 `/** Distinct UTC days with an independent success. */`. Spec line 101: `solidLevelMinWeight … decayed weight of the qualifying level ≥ solidMinLevel success` (it now also gates days). model.ts:25 is correct. | Update the three comments. Move `independentDays` out of "not decayed" or mark it "current". Tell T-205 not to show it as a lifetime count. | No |
| L10-07 | Info | **The count condition still uses undecayed successes**, unlike the day and level conditions. PR-20's "≥3 independent successes" can be met by successes below the floor. | Q01: 1 L3 today + 1 yesterday + 20 successes 50 days ago (weight 0.19 each) → `solid`, independentSuccesses 22, days 2, [0.6439, 0.9925]. Q02 (5 from 2 years ago) → `practising` (lo 0.3641), so `lo` usually guards this. Q01 is defensible as real but old evidence. | Record this for T-204 to evaluate alongside L10-04. No change required now. | No |
| L10-08 | Info | **N-05 resolved.** Both thresholds are now pinned on their boundaries. The only surviving mutant is `hi <= strugglingMaxHi`, which differs from the spec only at exact equality (probability zero for continuous `hi`). | model.test.ts:185 kills level floor `0.5` and `>`. model.test.ts:231 kills `hi < 0.3`. `hi <=` → 63/63 pass. The `solidLevelMinWeight: 0.6` self-at-age-0 case is exact (0.6·0.5^0). | Optional: assert the strict `<` with `strugglingMaxHi: hi`. | No |
| L10-09 | Info (resolved) | **PR-20 / assisted ≠ mastered holds.** A level-5 hint or solution cannot raise the qualifying level or add a day. The test uses evidence where only the level condition fails (mean and lo are asserted to pass). | model.test.ts:178 (it.each hint/solution). Mutants "hint/solution updates currentIndependentLevel" are each killed by their case. "Hint adds a day" is killed. Probe: Z03/Z04/Z05 (6×L2 on 2 days + L5 hint/solution/10 hints) → `practising`, maxIndependentLevel 2. Z06 (+1 L3 alone) → `solid`. Z01/Z02 (L5 hint/solution yesterday) → days 1, `practising`. S07 (60 hints) → `assisted-only`. | None. | No |
| L10-10 | Info | **Register rows are correct.** F-0080 matches N-01 and its status (Partly fixed; UTC open) is right. F-0081 matches N-02 (Open – T-204). F-0082 covers N-03, N-04, N-06 and N-07, with obligations for T-204 (strugglingMaxHi, solidMinLower, recency, eval before any further parameter change) and T-205 (ageing attribution). F-0078 includes N-05. F-0072 "Partly resolved per AUD-TASK-0018 (M-02, M-03 resolved); M-01 remainder continues as F-0080" is accurate. N-02 and N-03 notes in spec §5 are accurate. lm-1.2.0 is a new version for a behaviour change with the same numbers, labelled uncalibrated, consistent with N-07 / PR-22. | governance/AUDIT_FINDINGS.md rows F-0072, F-0078, F-0080..F-0082 (diff b2b1e38..26a8114). Spec §6: "`lm-1.2.0`, uncalibrated … neither was used by a learner". | After this audit, F-0078 and the day-rule part of F-0080 can be marked verified, citing AUD-TASK-0020. Add L10-04 and L10-05 to F-0082, and L10-03 and L10-06 to F-0078 or a new row. | No |

## Verdict rationale

**CONDITIONAL PASS.**

What the delta does:
- **N-01:** fixed in code and spec. N01 and N01b are now `practising`, the controls are unchanged, and the new tests kill the revert, entry-time and level-floor mutants.
- **N-05:** both thresholds are pinned on their boundaries.
- **PR-20:** still holds. Neither a hint nor a solution can raise the qualifying level or add a spacing day.
- **Limitation notes:** the spec §5 notes for the UTC-midnight remainder, level pooling (N-02), the `struggling` turn-around (N-03) and time-driven changes (N-06) are accurate.
- **Gates:** all pnpm and governance gates pass on a clean copy, with learner-model branch coverage at 95.9%.

What remains is documentation and test hardening, plus one new learning-science trade-off for T-204:
- L10-03: the day floor is pinned on one side only.
- L10-04: delayed retrieval no longer counts as spacing; self-marked monthly practice can never reach `solid`.
- L10-05: the time-driven-change note is incomplete.
- L10-06: stale `independentDays` docs.

None blocks merging the package, because the spec still forbids showing states to a learner before T-204.

**Conditions:**
1. Before any learner-facing state display, T-204 must evaluate: the UTC-day spacing (F-0080), level pooling (F-0081), the F-0082 items, and L10-04/L10-07.
2. Address L10-03, L10-05 and L10-06 in a follow-up: one test, one spec note, three comments.
3. Register L10-03..L10-06 in governance/AUDIT_FINDINGS.md.

Relevant paths:
- /home/claude/learning-os/.claude/worktrees/agent-a82b3cc39f3b8feb9/docs/specs/LEARNER_MODEL_SPEC.md
- /home/claude/learning-os/.claude/worktrees/agent-a82b3cc39f3b8feb9/packages/learner-model/src/model.ts
- /home/claude/learning-os/.claude/worktrees/agent-a82b3cc39f3b8feb9/packages/learner-model/src/types.ts
- /home/claude/learning-os/.claude/worktrees/agent-a82b3cc39f3b8feb9/packages/learner-model/test/model.test.ts
- Probe inputs and outputs (scratchpad only):
  - /tmp/claude-0/-home-claude/8cd37f2d-80c5-5386-bfbf-36bb179cc806/scratchpad/cases20.txt
  - /tmp/claude-0/-home-claude/8cd37f2d-80c5-5386-bfbf-36bb179cc806/scratchpad/probe20.out
