---
audit_id: AUD-TASK-0014
date: 2026-12-01
gate: A
scope: "Gate A delta security and privacy review of PR #2, 306f34b..0dd8e32 (1 commit, 24 files, +213/−31). Checks the fixes for AUD-TASK-0011 S6-01..S6-06 (claimed in AUDIT_FINDINGS F-0058..F-0067); the new CI probe step and the checkout change (permissions, injection); the data safety of the delta, including git log -p; whether any control was weakened; and whether the new 'Not planned' task status can bypass the Completed rule."
reviewer: security-privacy-auditor
implementer: "Claude orchestrator session (backend-engineer, project-manager roles)"
commit: 0dd8e324e967562e48a5703dd4a851cb478410ba
branch: feature/T-201-new-build-foundation
pr: 2
requirements: [T-201, "CLAUDE.md §3 rule 2", "CLAUDE.md §3 rule 7"]
files_examined: [".github/workflows/ci.yml", "pnpm-workspace.yaml", "package.json", "tsconfig.check.json (renamed from tsconfig.eslint.json)", "eslint.config.js", ".gitignore", "packages/shared/tsconfig.tsbuildinfo (deleted)", "scripts/check_project.py", "tests/test_governance.py", "governance/AUDIT_SKILL_REGISTRY.md", "governance/AUDIT_FINDINGS.md", "project-management/TASK_BOARD.md", "project-management/NEXT_ACTION.md", "README.md", ".claude/audits/chain.jsonl", ".claude/audits/task-reviews/AUD-TASK-0011.md", ".claude/audits/task-reviews/AUD-TASK-0012.md", "git log -p 306f34b..0dd8e32 (all files, grep)"]
tests_executed:
  - "git fetch origin feature/T-201-new-build-foundation; git checkout --detach 0dd8e32 → HEAD 0dd8e324e967562e48a5703dd4a851cb478410ba; git diff --stat 306f34b..HEAD → 24 files, 213 insertions, 31 deletions; pnpm-lock.yaml not in the delta"
  - "python3 -m unittest discover -s tests → Ran 63 tests, OK"
  - "python3 scripts/check_project.py --since 7cd6760 → PROJECT CHECK: OK; --since 306f34b → OK"
  - "python3 scripts/audit/audit_chain.py verify --strict → AUDIT CHAIN: OK (25 sealed records)"
  - "check_append_only.py 306f34b HEAD → OK; check_append_only.py main → OK; git diff --diff-filter=MD under .claude/audits → only chain.jsonl (append of seq 24, 25)"
  - "sha256sum AUD-TASK-0011.md = 8dff3372…aa7, AUD-TASK-0012.md = e212590f…a59 → both match chain.jsonl seq 24/25"
  - "git ls-files '*.tsbuildinfo' → 0; git check-ignore -v packages/shared/tsconfig.tsbuildinfo → .gitignore:47:*.tsbuildinfo"
  - "git archive HEAD into the scratchpad; pnpm 10.28.0 / node 22.23.5: pnpm install --frozen-lockfile → Done; pnpm typecheck rc 0; pnpm lint rc 0; pnpm test → 9 passed; pnpm build → writes tsconfig.tsbuildinfo, which is now ignored"
  - "CI probe reproduced: wrote the gate-probe.ts line → pnpm typecheck rc 2, 'error TS2322' in packages/shared/test/gate-probe.ts → the test directory is type-checked; file removed"
  - "pnpm config get minimumReleaseAge → 4320; strictDepBuilds → true"
  - "Supply-chain probe (scratch copy): pnpm add -D -w esbuild@0.25.0 → 'ERR_PNPM_IGNORED_BUILDS Ignored build scripts: esbuild@0.25.0' (strictDepBuilds enforced); pnpm add -D -w typescript@7.1.0-dev.20261201.1 (published 2026-12-01T08:13Z) → rc 1, refused under minimumReleaseAge"
  - "Not-planned probes via the test helper ProjectCheckHardeningTests.errs: (A) 'Not planned' with Verification '—' and the only audit FAIL → [] (accepted); (B) a Ready task depending on a Not-planned task → [] (accepted); (C) Completed citing a FAIL audit → rejected 'Completed but newest audit … FAIL'; (D) 'not planned' (lower case) → rejected 'invalid status'"
  - "git log -p 306f34b..HEAD grepped for api key/secret/token/password/private key/ghp_/gho_/sk-/AKIA/e-mail domains/iCloud/'/Users/'/'/home/'/phone/grade patterns → matches only in audit prose, hashes and finding text; no secrets, personal identifiers, learning data or course material"
  - "gh api …/commits/0dd8e32/check-runs (GET) → Governance checks success, TypeScript packages success, Secret scan success; gh api …/actions/jobs/142629118778 (GET) → Install, Typecheck, 'Typecheck gate rejects an injected type error', Lint, Tests (90%) all success"
  - "gh api …/pulls/2 (GET) → head 0dd8e32, base setup/foundation, open; gh api …/branches/main/protection (GET) → 404 'Branch not protected'"
  - "End state: git status --porcelain --ignored → only __pycache__ directories; HEAD 0dd8e32 unchanged"
verdict: CONDITIONAL PASS
---

## Tools available to this auditor

I had Read, Grep, Glob, Bash and SubagentHandback. I had no Edit, Write or ToolSearch. MCP server instructions for Claude Docs, Gmail, Google Calendar, Google Drive and Google Sheets were in my context, but I did not call any of those tools. This is the residual risk already accepted under F-0022 (DE-0009).

What I did against remote services:
- `git fetch` of the PR branch.
- `gh` REST GETs only.
- Anonymous npm registry GETs and installs. Only package names were sent.

All experiments ran on a `git archive` copy in the session scratchpad. Nothing was written to the repository or to any remote. The worktree guard refused two compound commands. I split them and re-ran them, with no effect on scope.

## Findings

| ID | Severity | Finding | Evidence | Recommended action | Blocking? |
|---|---|---|---|---|---|
| S7-01 | Info | **S6-01 fixed.** The required checks that NEXT_ACTION asks the founder to enable now include "TypeScript packages". The check-run name at 0dd8e32 matches exactly. | `project-management/NEXT_ACTION.md` "Waiting on the founder" item 1. Check-runs GET: "TypeScript packages completed success". | F-0064 can be closed after this review. Branch protection itself is still off (404), so F-0004 remains the merge condition. | No |
| S7-02 | Info | **S6-02 fixed.** The T-004 row now reads "accepted by the founder by delegation (DE-0012)". | `project-management/TASK_BOARD.md` T-004 row. | None. | No |
| S7-03 | Info | **S6-03 fixed.** The registry row now covers the transitive count (144 installed, 169 lock entries), registry-only sources, integrity, no install scripts, `strictDepBuilds`/`onlyBuiltDependencies: []`, `minimumReleaseAge`, `--frozen-lockfile` and lockfile review. It cites AUD-TASK-0011 as the independent check. Every claim matches what I verified. | `governance/AUDIT_SKILL_REGISTRY.md` npm dev dependencies row. Probes in tests_executed. | None. | No |
| S7-04 | Info | **S6-04 fixed and working.** `pnpm-workspace.yaml` sets `minimumReleaseAge: 4320`, `strictDepBuilds: true` and `onlyBuiltDependencies: []`. pnpm reads all three. A package with a build script is rejected (ERR_PNPM_IGNORED_BUILDS). A version published the same day is refused. The optional corepack `+sha512` on `packageManager` was not added. That item was optional. | `pnpm-workspace.yaml:4-8`. Config and probe output. `package.json` `packageManager`. | Optional: add the corepack hash when convenient. | No |
| S7-05 | Info | **S6-05 fixed for the job in scope.** The `typescript` job's checkout has `persist-credentials: false`. Workflow permissions remain `contents: read`, and the trigger is `pull_request`, not `_target`. The `governance` and `secrets` jobs still persist credentials. Those jobs run only first-party scripts and the pinned gitleaks action, and they were outside S6-05. | `.github/workflows/ci.yml:16-18`, top-level `permissions`, `on:`. | Optional: add `persist-credentials: false` to the `governance` job too. Its PR-head fetch works without credentials on a public repo, but test that first. | No |
| S7-06 | Info | **S6-06 fixed.** The tsbuildinfo file is deleted from git and `*.tsbuildinfo` is ignored. `typecheck` is now a non-incremental `tsc -p tsconfig.check.json` over src, test and the vitest config, so a stale build cache cannot skip it. | `git ls-files` → 0. `.gitignore:47`. `package.json` scripts. Probe TS2322 rc 2. | None. | No |
| S7-07 | Info | **The new CI probe step has no injection or permission problem.** The `run:` block has no `${{ }}` expressions and no untrusted input. It writes a fixed literal to a file and removes it before Lint and Tests run, and it needs no token. One weakness: the step passes if `pnpm typecheck` fails for *any* reason, because output goes to `/dev/null`. The step just before it proves typecheck runs cleanly, so the gap is small. | `.github/workflows/ci.yml` step "Typecheck gate rejects an injected type error". Job steps GET: all success. | Optional: capture the output and `grep -q TS2322` so the probe fails for the expected reason. | No |
| S7-08 | Low | **'Not planned' cannot bypass the Completed rule, but its own rule is not enforced.** The board rule says a Not-planned task's "Verification cell names" the decision that dropped it. `check_project.py` only adds the status to `STATUSES` and checks nothing else. A task with a failing audit (for example an In Review task after FAIL) can therefore be marked Not planned with "—" and no decision, and CI stays green. Other tasks can also still depend on a Not-planned task without any error. Under CLAUDE.md §4, dropping scope is a recorded decision, so this is a governance gap, not a security hole. Completed still requires an approving audit (probe C). | `scripts/check_project.py:35,288-294`. Probes A and B → `[]`; probe C → rejected. The `TASK_BOARD.md` rules line. | Require that a Not-planned Verification cell cites a `DE-\d{4}` or `ADR-\d{3}` that exists in the decision log. Optionally flag non-Not-planned tasks whose dependencies are Not planned. Add tests. Until then, reviewers of board diffs must check this by hand. | No |
| S7-09 | Info | **The delta adds no secrets, personal learning data or course material.** NEXT_ACTION adds "physics midterm (~15.12)". That is the same low-sensitivity exam-timing detail already tracked in F-0067/F-0016. The newly sealed AUD-TASK-0011/0012 contain only repo, run and check identifiers. | git log -p grep (tests_executed). `project-management/NEXT_ACTION.md` item 2. | Handle under F-0016. | No |
| S7-10 | Info | **No control was weakened.** The lockfile is unchanged. The only edit to the audit trail is the append of seq 24/25, and both hashes match. Append-only checks pass against the base and against main. The one change to `check_project.py` widens the status set (see S7-08). The tests grew from 62 to 63. Node 20 action deprecation is still open, as F-0066 states ("Partly fixed"). | Chain and append-only output. `git diff --diff-filter=MD`. | Keep F-0066 open until the action versions are bumped (F-0053 follow-up). | No |

## Verdict rationale

**Fixes S6-01 to S6-06:** all six are verified as fixed at 0dd8e32 (S7-01 to S7-06), with command output for each. These findings came from AUD-TASK-0011. Their rows F-0064, F-0065 and the S6-04/S6-05/S6-06 parts of F-0066 and F-0058 can move to verified. F-0066 stays partly open only for the Node 20 action bump, which is outside S6-xx.

**T-201: PASS** (security and privacy view). The acceptance criterion is "`pnpm test` and `pnpm lint` run in CI". At 0dd8e32 the "TypeScript packages" job ran Install (frozen lockfile), Typecheck, the injected-error probe, Lint, and Tests with 90% thresholds, and every step succeeded. I reproduced all of them locally.

Supply-chain controls are now enforced, not just documented:
- Dependency build scripts are blocked.
- Packages younger than 3 days are refused.
- Actions remain SHA-pinned.
- The TypeScript job no longer leaves the token on disk.

Rule 7 is satisfied by an Approved registry entry that is now complete and independently checked. Rule 2: the delta contains no secrets, personal learning data or course material.

**Overall: CONDITIONAL PASS.** No finding is Critical, High or Medium. There is one Low item, S7-08: the "Not planned" rule is not machine-enforced, though the Completed rule cannot be bypassed through it. It should be entered in `governance/AUDIT_FINDINGS.md` with an owner and plan, as AUDIT_POLICY §3 requires.

This review does not replace the code-quality re-verification of AUD-TASK-0012's FAIL. The Completed rule takes the newest record per reviewer role, so T-201 also needs an approving code-quality record before it can be Completed.

Facts that still control merging: `main` branch protection is off (GET → 404) and the repo is public. F-0001 and F-0004 stay open, and a human must merge.
