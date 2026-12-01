---
audit_id: AUD-TASK-0013
date: 2026-12-01
gate: A
scope: "Gate A re-verification (code quality), PR #2, delta 306f34b..0dd8e32 (24 files, +213/-31). Checks the fixes for AUD-TASK-0012 blocking findings Q6-01, Q6-02 and Q6-03, and the Low items claimed fixed (F-0061, F-0064, F-0065, F-0066). Also checks for regressions in the pnpm, Python, demo and CI gates, the new pnpm-workspace.yaml supply-chain settings under pnpm 10.28 with the existing lockfile, and whether the docs agree with ADR-011 and CLAUDE.md."
reviewer: code-quality-auditor
implementer: "Claude orchestrator session (backend-engineer, project-manager roles)"
commit: 0dd8e324e967562e48a5703dd4a851cb478410ba
branch: feature/T-201-new-build-foundation
pr: 2
requirements: [T-201, "CLAUDE.md §5", "CLAUDE.md §8", "DE-0012 / ADR-011", "AUD-TASK-0012 Q6-01..Q6-03", "F-0058", "F-0059", "F-0061", "F-0064", "F-0065", "F-0066"]
files_examined: ["package.json", "pnpm-workspace.yaml", "tsconfig.check.json (renamed from tsconfig.eslint.json)", "tsconfig.json", "tsconfig.base.json", "packages/shared/{package.json,tsconfig.json,src/index.ts,test/index.test.ts}", "eslint.config.js", "vitest.config.ts", ".github/workflows/ci.yml", ".gitignore", "README.md", "CLAUDE.md", "CONTRIBUTING.md", "scripts/check_project.py", "tests/test_governance.py", "governance/{AUDIT_FINDINGS.md (F-0058..F-0067),AUDIT_SKILL_REGISTRY.md}", ".claude/audits/task-reviews/{AUD-TASK-0011.md,AUD-TASK-0012.md}", "project-management/{DECISIONS.md,MASTER_PLAN.md,EXECUTION_PLAN.md,RELEASE_PLAN.md,TECHNICAL_ARCHITECTURE.md,RISKS.md,QUALITY_REPORT.md,TASK_BOARD.md,NEXT_ACTION.md}", "docs/audit/PHASE0_CURRENT_STATE.md (grep only)", "CI run 46643664187 (gh, read only)"]
tests_executed:
  - "Tooling: Node v22.23.5, pnpm 10.28.0. Fresh `git archive 0dd8e32` extracted into the scratchpad (r13). The extracted tree has no *.tsbuildinfo; `git ls-files | grep -c tsbuildinfo` → 0; `git check-ignore -v` → .gitignore:47:*.tsbuildinfo"
  - "pnpm install --frozen-lockfile → 144 packages, rc=0. `pnpm config get minimumReleaseAge` → 4320; `strictDepBuilds` → true"
  - "pnpm typecheck (tsc -p tsconfig.check.json) → rc=0; --listFilesOnly (non-node_modules) = shared/src/index.ts, shared/test/index.test.ts, vitest.config.ts"
  - "pnpm lint → rc=0; pnpm test → 9/9 passed, coverage 100% (5/5 statements, 2/2 branches, 2/2 functions, 5/5 lines), rc=0; pnpm build (tsc -b) → rc=0, emits dist and an ignored tsbuildinfo; lint after build → rc=0"
  - "Probe: type error in src with the src mtime set to 2020 → TS2322, rc=2"
  - "Probe: type error in test/index.test.ts → TS2322, rc=2"
  - "Probe: new packages/foo (no tsconfig, no root reference), error in src → TS2322, rc=2; error in packages/foo/test → TS2322, rc=2"
  - "Probe: type error in vitest.config.ts → TS2322, rc=2"
  - "Probe: CI probe step run with `bash -e` (the shell CI uses: `/usr/bin/bash -e {0}`). Real typecheck → rc=0, probe file removed. typecheck = old `tsc -b` → 'typecheck accepted a type error', rc=1. typecheck = `true` → rc=1"
  - "Probe: new package importing `@learning-os/shared` (workspace dep) → typecheck TS2307 'Cannot find module', rc=2, on a clean tree; rc=0 only after `pnpm build`"
  - "Probe: strictDepBuilds, local file: dependency with a postinstall → ERR_PNPM_IGNORED_BUILDS; the script did not run"
  - "Probe: minimumReleaseAge, `pnpm add next@16.5.0-canary.75 --lockfile-only` (published 2026-11-30) in a scratch project with the same settings → refused, with a hint about minimumReleaseAgeExclude"
  - "python3 -m unittest discover -s tests → Ran 63 tests, OK"
  - "python3 scripts/check_project.py --since main → PROJECT CHECK: OK; --since 7cd6760 → OK"
  - "python3 scripts/audit/audit_chain.py verify --strict → AUDIT CHAIN: OK (25 sealed records)"
  - "python3 scripts/audit/check_append_only.py main → OK; check_append_only.py 306f34b 0dd8e32 → OK"
  - "python3 scripts/demo/inject_violations.py → 'DEMO: all controls reacted as expected', rc=0"
  - "CI run 46643664187 (pull_request, head 0dd8e32): Secret scan ✓ 10s, TypeScript packages ✓ 21s (the 'Typecheck gate rejects an injected type error' step ran), Governance checks ✓ 7s. Annotations: Node 20 actions forced to Node 24 (checkout, setup-node, setup-python, gitleaks)"
  - "Worktree after all runs: `git status --short` empty, HEAD 0dd8e324e967562e48a5703dd4a851cb478410ba"
verdict: CONDITIONAL PASS
---

**Tools I actually had:** Read, Grep, Glob and Bash (Node 22.23.5, pnpm 10.28.0, python3, git, and gh for read-only access). I had no Edit or Write tools. I ran every pnpm experiment on `git archive` extractions in the scratchpad: `/tmp/claude-0/-home-claude/8cd37f2d-80c5-5386-bfbf-36bb179cc806/scratchpad/{r13,x2,sdb,mra}`. I ran the Python checks in the detached worktree, which was still clean afterwards. I did not commit, push or comment.

**Verification of the claimed fixes**

| Claim | Result |
|---|---|
| F-0058 / Q6-01: typecheck skipped on a clean checkout | **Fixed.** The buildinfo is untracked and ignored. `typecheck` is now a non-incremental `tsc -p` with noEmit, so file mtimes have no effect. A src error with the oldest mtime was caught (rc=2). |
| F-0058 / Q6-02: tests not type-checked | **Fixed.** Type errors in test files and in vitest.config.ts are caught (rc=2). |
| F-0058 / Q6-07: new packages left out | **Fixed.** The glob `packages/*/src`, `packages/*/test` picks up a new package's files without a reference. |
| CI probe step | **Works.** Run with `bash -e`, it fails when typecheck accepts the error: rc=1 with the old `tsc -b`, rc=1 with a no-op typecheck. It passes with the real gate. CI shows it ran green. |
| F-0059 / Q6-03: plan docs after ADR-011 | **Fixed in substance.** Every listed file now marks the artifact track as superseded or not planned. Some presentation leftovers remain (Q7-02). |
| F-0061 | **Fixed.** `Not planned` is in the board rules and in `check_project.py` (line 35), with a test that accepts it and rejects an unknown status. T-008 and T-301..T-306 are `Not planned` with ADR-011 cited. T-201 is In Review and cites the audits. |
| F-0064 | **Fixed.** NEXT_ACTION item 1 now lists "TypeScript packages" among the required checks. |
| F-0065 | **Fixed.** The T-004 row says "by delegation (DE-0012)". The registry row now covers transitive packages, integrity hashes, build-script policy and release age. |
| F-0066 | **Partly fixed, as claimed.** `minimumReleaseAge`, `strictDepBuilds` and `onlyBuiltDependencies: []` are recognised by pnpm 10.28, work with the existing lockfile, and I showed both settings blocking what they should. `persist-credentials: false` is set on the TypeScript job. Not done: the Node 20 action bumps (deferred, as stated) and the `packageManager` `+sha512` hash from S6-04. |

| ID | Severity | Finding | Evidence | Recommended action | Blocking? |
|---|---|---|---|---|---|
| Q7-01 | Low | **A cross-package import breaks the typecheck gate on a clean checkout.** `@learning-os/shared` exports `./dist/index.d.ts`. CI and `pnpm typecheck` never build, so once a package imports another workspace package, `pnpm typecheck` fails on a fresh checkout. The failure is loud, not a false pass. Locally, after a `pnpm build`, the check runs against a dist that may be stale. `tsconfig.check.json` also applies only the root base options, so a package that needs different compiler options (for example DOM lib for a web app) is checked with the wrong settings. Nothing imports across packages yet, which is why this is not blocking. | x2 probe: `import { clamp01 } from "@learning-os/shared"` → `TS2307 Cannot find module '@learning-os/shared'`, rc=2. After `pnpm build`, rc=0. `packages/shared/package.json` `exports`; `tsconfig.check.json` extends only `tsconfig.base.json`. | Before T-202/T-203 add the first dependency between packages, map workspace packages to source for the check: `compilerOptions.paths` in `tsconfig.check.json`, or a `"types"`/source export condition. The alternative is to run `tsc -b --force` before the check. Add a demo or CI probe with a cross-package import. Register this in AUDIT_FINDINGS. | No |
| Q7-02 | Low | **Leftovers from the ADR-011 doc update.** (a) In `EXECUTION_PLAN.md:36-44` the "Not planned" blockquote sits between the table's delimiter row and its body rows. That ends the table, so in GFM rows M3.1–M3.5 render as loose text. The Phase 3 heading (line 32) still says "highest priority until Dec 15". (b) `RELEASE_PLAN.md:14-18` adds a struck-through summary row but keeps the four artifact releases with dates and gates, unmarked. (c) `MASTER_PLAN.md` Shared core row: the Goal cell says "used by both" while the Rule cell says "Consumed by the new app only". (d) `TECHNICAL_ARCHITECTURE.md:22` still has the "bundled into" arrow pointing to the not-planned `apps/artifact`. (e) The `QUALITY_REPORT.md` snapshot still says 60 tests and 20 sealed records (now 63 and 25). Only the product-tests row was updated. (f) NEXT_ACTION "Next tasks" does not mention re-verifying PR #2 or merging it. Each superseded section is marked, so nobody is likely to act on the old plan. CLAUDE.md §8 is met in substance. | `git diff 306f34b..0dd8e32 -- project-management/`; `sed -n 30,46p EXECUTION_PLAN.md`; grep for T-30x, artifact-v1, bundle and Dec 15. | Move the blockquote above the table, or strike through or delete rows M3.x and the artifact-v1.x releases. Fix the MASTER_PLAN wording and the architecture arrow. Refresh the QUALITY_REPORT snapshot at the next Gate B. | No |
| Q7-03 | Low | The S6-04 recommendation to add a `+sha512` integrity hash to `packageManager` was not done and is not mentioned in F-0066. | `package.json:5` `"packageManager": "pnpm@10.28.0"`; the F-0066 text. | Add the hash, or record it in F-0066 as a deliberate deferral. | No |
| Q7-04 | Info | The CI probe only proves that a test-directory error in `packages/shared` fails. It does not cover src, other packages, or the cross-package case from Q7-01. It also passes if typecheck fails for any other reason, though the step before it requires typecheck to pass on the clean tree, so this is acceptable. | `ci.yml` "Typecheck gate rejects an injected type error". | Optional: extend the probe when Q7-01 is fixed. | No |
| Q7-05 | Info | The Node 20 deprecation annotations are still present (setup-node is now also listed). This is Q6-13 / F-0066, and the bump is deferred as stated. | Annotations on run 46643664187. | Bump the pins in the F-0053 follow-up and update AUDIT_SKILL_REGISTRY. | No |
| Q7-06 | Info | `docs/audit/PHASE0_CURRENT_STATE.md:93` still recommends improving the artifact surgically. It is a dated Phase 0 audit snapshot, so leaving it is acceptable. | grep output. | Optionally add a one-line "superseded by ADR-011" note. | No |

**Items that are fine and verified:**
- The four Python checks in CLAUDE.md §6 pass.
- The injected-violation demo shows every control reacting.
- The append-only check passes against both main and the previous PR head 306f34b. AUD-TASK-0011 and AUD-TASK-0012 are sealed, and the chain verifies 25 records.
- `pnpm install --frozen-lockfile`, typecheck, lint and test all pass with coverage at 100%.
- The rename to `tsconfig.check.json` is consistent between eslint and the typecheck script.
- `build` is now `tsc -b` at the root, and its buildinfo is ignored.
- CLAUDE.md §1 and §6 at this commit describe ADR-011 and the pnpm commands.
- CI is green on 0dd8e32, and the new probe step ran there.

**Verdict rationale.** All three blocking findings from AUD-TASK-0012 are resolved, and I reproduced each fix rather than relying on the implementer's notes. On a fresh archive copy, an injected type error in src (with the oldest mtime), in a test file, in vitest.config.ts and in a brand-new unreferenced package each fails `pnpm typecheck` with rc=2. The new CI step fails the job if typecheck accepts an error; I showed this against the old `tsc -b` and against a no-op. No regressions were found in the pnpm gates, the Python checks, the demo or CI. The pnpm-workspace.yaml settings work with pnpm 10.28 and the existing lockfile, and I showed both enforcement settings blocking. The docs now agree with ADR-011 in substance; the remaining problems are presentation leftovers (Q7-02). The new Lows (Q7-01, Q7-02, Q7-03) need entries in governance/AUDIT_FINDINGS.md with owners. Q7-01 must be fixed before the first dependency between packages (T-202/T-203).

**T-201: CONDITIONAL PASS.** Its acceptance criterion ("`pnpm test` and `pnpm lint` run in CI") is met, and the strict-TypeScript gate promised by the title and CLAUDE.md §5 now works on a clean checkout.

**Overall (PR #2 delta 306f34b..0dd8e32): CONDITIONAL PASS.** The condition is that Q7-01..Q7-03 are registered in AUDIT_FINDINGS. Merging to `main` remains a human decision under CLAUDE.md §4.
