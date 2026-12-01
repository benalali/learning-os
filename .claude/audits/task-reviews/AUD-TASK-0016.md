---
audit_id: AUD-TASK-0016
date: 2026-12-01
gate: A
scope: "Gate A task audit (code quality), PR #3, T-203 learner-model package, diff 9117fac..699f67b (17 files, +787/-9). Checked packages/learner-model against docs/specs/LEARNER_MODEL_SPEC.md: correctness, the numerical accuracy of the Beta CDF and quantile against independent reference values, edge cases, determinism and purity. Measured test strength with 33 hand-made mutants. Checked that the per-package coverage floor fails when coverage drops (F-0062), that typecheck and tests resolve workspace packages to sources on a clean tree and with a stale dist/ (F-0068), and project conventions."
reviewer: code-quality-auditor
implementer: "Claude orchestrator session (ai-engineer role)"
commit: 699f67b1d4e1ae50889d10bd22fee0908dda6384
branch: feature/T-203-learner-model-spec
pr: 3
requirements: [T-203, "PR-02", "PR-20", "PR-21", "CLAUDE.md §3.5", "CLAUDE.md §5", "F-0062", "F-0068"]
files_examined: ["docs/specs/LEARNER_MODEL_SPEC.md", "packages/learner-model/{package.json,tsconfig.json,src/beta.ts,src/config.ts,src/events.ts,src/index.ts,src/model.ts,src/types.ts,test/model.test.ts}", "packages/shared/{package.json,src/index.ts}", "vitest.config.ts", "tsconfig.json", "tsconfig.check.json", "package.json", "pnpm-workspace.yaml", "pnpm-lock.yaml (diff)", "eslint.config.js", ".github/workflows/ci.yml", "governance/AUDIT_FINDINGS.md (diff, F-0062/F-0068)", "governance/AUDIT_POLICY.md (verdict rules)", "project-management/{TASK_BOARD.md,TECHNICAL_ARCHITECTURE.md} (diff)", ".claude/audits/task-reviews/AUD-TASK-0013.md (format)"]
tests_executed:
  - "Tools I had: Bash, Read, Grep, Glob, SubagentHandback. I had no Edit or Write tool. Worktree: git fetch, then a detached checkout of 699f67b. `git status --short` was empty at the end."
  - "Node v22.23.5, pnpm 10.28.0. I extracted `git archive 699f67b` into the scratchpad. The extracted tree had no packages/*/dist."
  - "pnpm install --frozen-lockfile → 'Done', rc=0"
  - "pnpm typecheck → rc=0 (no dist/ present)"
  - "pnpm lint → rc=0"
  - "pnpm test → Test Files 2 passed, Tests 41 passed, rc=0. Coverage: All files Stmts 97.11 / Branch 95.03 / Funcs 100 / Lines 99.4; learner-model/src 97.04 / 94.96 / 100 / 99.38; beta.ts branches 86.11 (line 51 uncovered); model.ts branches 93.75 (line 106)"
  - "pnpm build (tsc -b) → rc=0. I then deleted dist/ and tsbuildinfo."
  - "Coverage floor probe 1: I added an untested 9-branch function to learner-model/src. pnpm test → rc=1 with 'Coverage for branches (85.16%) does not meet \"packages/learner-model/src/**\" threshold (90%)' plus the matching global errors."
  - "Coverage floor probe 2: original code, with only the glob's branch threshold raised to 99. pnpm test → rc=1, 'Coverage for branches (94.96%) does not meet \"packages/learner-model/src/**\" threshold (99%)'. This shows the glob is checked separately from the global floor."
  - "Stale-dist probe: I ran pnpm build, then renamed InvariantError→InvariantErrorX in shared/src only. pnpm typecheck → 8× 'error TS2724 … has no exported member named InvariantError' in learner-model/src. vitest → 13 failed ('InvariantError is not a constructor'). Both use sources, not the stale dist."
  - "Numerical probe: betaCdf and betaQuantile on a 15×(11 x + 5 p) grid, (a,b) from (0.001,1) to (2000,3000). CDF compared with mpmath 1.4.1 betainc at 50 digits; quantile compared with scipy 1.18.1 betaincinv. Both were installed in a scratch venv. 240 points, 0 exceptions, max absolute error 2.58e-14. The only large relative errors are underflow cases with absolute error ≤ 4e-31, which is the bisection floor."
  - "Large-parameter probe: Beta(1e4,1e4), Beta(1e5,1e5), Beta(1e6,3), Beta(5e4,20). No convergence error. q0.05 of Beta(1e4,1e4) = 0.4941847, which matches the normal approximation 0.494184. Beta(1e5,1e5) CDF(0.5) = 0.49999999968 (error 3e-10, irrelevant at realistic posterior sizes)."
  - "Date probe (node): Date.parse('2026-02-30T10:00:00Z') = 1772445600000, which is 2 March and is accepted. Month 13, minute 60 and offset +25:00 → NaN, rejected."
  - "Mutation testing: 33 hand-made sed mutants, run with `vitest run packages/learner-model`. 15 killed, 18 survived. M11 is an equivalent mutant and M18 is likely equivalent. The 16 meaningful survivors are listed in Q8-01..Q8-04."
  - "python3 -m unittest discover -s tests → Ran 63 tests, OK"
  - "python3 scripts/check_project.py --since main → PROJECT CHECK: OK, rc=0"
  - "python3 scripts/audit/audit_chain.py verify --strict → AUDIT CHAIN: OK (27 sealed records), rc=0"
  - "python3 scripts/audit/check_append_only.py main → AUDIT APPEND-ONLY CHECK: OK, rc=0"
  - "CI for PR #3: not checked (may still be running)."
verdict: FAIL
---

# AUD-TASK-0016 — Gate A, T-203 learner-model (PR #3, 699f67b)

## Findings

| ID | Severity | Finding | Evidence | Recommended action | Blocking? |
|---|---|---|---|---|---|
| Q8-01 | High | The tests do not pin the two boundaries of the PR-20 `solid` rule (assisted ≠ mastered). T-203 requires that "tests cover every rule" and that independent and assisted evidence stay separate. (a) Survivor M12: `independentSuccesses >= solidMinIndependent - 1` passes, so **2** independent successes would be enough for `solid`. (b) Survivor M01: hint events also raise `maxIndependentLevel`, so 3 `alone` events at level 1–2 plus one level-5 hint would become `solid`. This is the core separation rule. The 10-hint test (spec §8.1) misses it because it has 0 independent successes. (c) Survivor M14: the mean threshold `mean > solidMinMean - 0.2` passes, so `solidMinMean` is not pinned. | model.ts:28-31 (deriveState), model.ts:84 (maxIndependentLevel only in `alone`). test/model.test.ts:63-72 tests only 3 successes → solid and 3 successes with mean ≈0.36. Mutation run output: "M01-hint-sets-maxLevel: SURVIVED", "M12-indep-ge-minIndep-off-by-one: SURVIVED", "M14-solidmean-gt: SURVIVED" | Add tests for: 2 `alone` at level ≥3 with high mean → not `solid`; 3 `alone` at levels 1–2 plus `hint`/`solution` at level 5 → `practising` with `maxIndependentLevel` 2; a mean just below and just above `solidMinMean` (a custom config is fine). Re-run the mutants. | Yes |
| Q8-02 | Medium | No test checks the reported 90% credible interval (spec §3: equal-tailed, `credibleMass`). Halving the tail is never verified, and neither is the use of `credibleMass`. Tests only check `lo ≤ mean ≤ hi` and that more evidence narrows the interval. | model.ts:104 `const tail = (1 - config.credibleMass) / 2;`. Survivors "M02-tail-not-halved" (tail = 0.1) and "M03-tail-fixed-0.01" (ignores config). test/model.test.ts:109-117 | Assert `lo`/`hi` for a known posterior against reference values, e.g. Beta(1,1) → [0.05, 0.95], or Beta(4,2) from a fixed event set, to ≥1e-8. Add one test with a different `credibleMass`. | Yes (part of "tests cover every rule") |
| Q8-03 | Medium | Some update rules and outputs are not pinned. Doubling the `failed` weight survives (M31). Making `solution` add `0.5·w` to β survives (M27). A `solution` that also increments `failures` survives (M10), so the counter separation in spec §4 is unchecked. An evidence weight hard-coded to 1 survives (M26, PR-21 "with its weight"). A hard-coded `configVersion` survives (M28). | Mutation run: M10, M26, M27, M28, M31 SURVIVED. test/model.test.ts:73-83 and 118-125 (weights only checked `> 0`, version only for the default config). | Add exact-mean tests for `failed` and `solution` at age 0 (the existing `hint` test at :102-105 is the pattern to copy). Assert all counters on mixed input. Assert the evidence weight equals `eventWeight(...)`. Assert `configVersion` with a non-default version. | No |
| Q8-04 | Low | Some config and event constraints are untested. The order `guided ≥ self` (M04) is untested. The lower bounds of `assistedCredit` (M05), `credibleMass` (M06), `solidMinIndependent ≥ 1` (M07) and `solidMinLevel ≥ 1` (M08) are untested. The upper bound `solidMinMean < 1` (M09), `level ≤ 5` (M19) and the quantile check `p ≤ 1` (M33) are also untested. The code is correct; only the tests are missing. | Mutation run: M04–M09, M19, M33 SURVIVED. test/model.test.ts:161-198 | Extend the `bad` table to cover each bound on both sides, and add `level: 6` and `betaQuantile(1.1, …)`. | No |
| Q8-05 | Low | An invalid calendar date is silently repaired, which breaks spec §1.1 ("rejected with a reason, never silently dropped or repaired"). `2026-02-30T10:00:00Z` passes the regex, and V8 turns it into 2 March. | events.ts:4-13. node: `Date.parse("2026-02-30T10:00:00Z") → 1772445600000` | Round-trip check: rebuild Y-M-D from the parsed value (with the offset applied) and compare it with the input, or check day ≤ days-in-month. Add a test. | No |
| Q8-06 | Low | Spec §1.1 defines `supersedes` as the "id of an **earlier** event", but nothing checks that the superseding event's `t1` is at or after the target's. "A correction of the future" is accepted silently. | events.ts:42-61 has no t1 comparison. Spec line 20 | Enforce it (`t1(B) ≥ t1(A)`, with a test), or reword the spec to say "another event". Record which one was chosen. | No |
| Q8-07 | Low | F-0068 is fixed for typecheck, lint and tests, but the agreed action also said "extend the CI probe", and CI still has only the same-package type-error probe. A regression to dist-based resolution would only be caught by chance. | Stale-dist probe passes (see tests_executed). ci.yml:29-32 is unchanged and still probes only `packages/shared/test/gate-probe.ts`. F-0068 row says "extend the CI probe" | Add a CI probe that puts a cross-package type error in place without dist/ and expects typecheck to fail. Or record that this part was dropped. Mark F-0068 Closed only after that. | No |
| Q8-08 | Info | F-0062 is verified: the per-package floor exists and is checked separately from the global floor (probes 1 and 2). New core packages must be added to `thresholds` by hand, and `shared` has no per-package floor of its own. | vitest.config.ts:20-26 | Note in CONTRIBUTING/QA checklist that each new core package adds its own glob. F-0062 can be closed with this audit as evidence. | No |
| Q8-09 | Info | The numbers are accurate. Over 240 reference points the max absolute error is 2.6e-14 against mpmath/scipy. No convergence failures up to Beta(1e6,3). Determinism and purity hold: there is no clock or I/O, inputs are copied before sorting, and DEFAULT_CONFIG is frozen. The evidence sort compares `t1` as strings, not instants. That is deterministic but not chronological when time-zone offsets are mixed. The spec does not define evidence order. | beta.ts, model.ts:73. Numerical probe output | Optional: sort by parsed ms, then id. Document evidence order in spec §7. | No |
| Q8-10 | Info | The lockfile has changes unrelated to the new package. `postcss` → `source-map-js` went from 1.3.0 to **1.2.4** (a new 1.2.4 entry), and `libc:` fields were added. This is probably caused by re-resolution under `minimumReleaseAge`, but the PR does not explain it. | pnpm-lock.yaml diff, lines ~737-744 and 1491-1494 | Mention it in the PR description, or regenerate so that only the learner-model importer changes. | No |
| Q8-11 | Info | The structure follows the conventions. TypeScript is strict; typecheck and lint (strictTypeChecked) pass. Model logic is pure. Errors are explicit `InvariantError`s with field or event names, with no catches. Config is versioned (`lm-1.0.0`) and validated at load. The spec is in docs and linked from TECHNICAL_ARCHITECTURE §4. The task board is set to In Review. One small point: the exported `eventWeight` does not validate its config argument. | config.ts, events.ts, model.ts:10-13 | Optional: document that `eventWeight` expects a validated config. | No |

## Verdict rationale

**T-203: FAIL. Overall: FAIL.**

The implementation looks correct against the spec in every case I could probe. The Beta CDF and quantile match independent references to about 1e-14. Assisted and independent evidence are kept in separate counters, and `solid` depends only on independent evidence. Every command passed on a clean copy with no dist/: install, typecheck, lint, 41/41 tests, 95.03% branch coverage, and all four Python checks with rc=0. The F-0062 coverage floor is real: it fails when coverage drops, and it is checked separately from the global floor. The F-0068 source resolution also works, both on a tree without dist/ and with a stale dist/.

The acceptance criterion "tests cover every rule" is not met in the place where it matters most. Mutation testing shows the current tests would still pass if 2 independent successes were enough for `solid` (M12), or if a hint at level 5 met the `solid` level requirement (M01). M01 is exactly the leak from assisted to mastered that PR-20 and CLAUDE.md §3.5 forbid. The reported credible interval, a required output under spec §3 and PR-02, is not checked against any value (M02, M03). Under AUDIT_POLICY a requirement not met is a FAIL, not a CONDITIONAL PASS.

The fix is small and affects tests only: Q8-01 and Q8-02 need a few targeted tests, and the surviving mutants should be re-run. Q8-03..Q8-07 should go into AUDIT_FINDINGS with owners. After that a re-audit could give PASS or CONDITIONAL PASS.

Scratch artefacts (outside the repository):
- /tmp/claude-0/-home-claude/8cd37f2d-80c5-5386-bfbf-36bb179cc806/scratchpad/mut.sh
- /tmp/claude-0/-home-claude/8cd37f2d-80c5-5386-bfbf-36bb179cc806/scratchpad/probe/cmp.py
- /tmp/claude-0/-home-claude/8cd37f2d-80c5-5386-bfbf-36bb179cc806/scratchpad/probe/grid.json
- /tmp/claude-0/-home-claude/8cd37f2d-80c5-5386-bfbf-36bb179cc806/scratchpad/probe/ts.json

The repository worktree was not modified (`git status --short` was empty), and nothing was pushed.
