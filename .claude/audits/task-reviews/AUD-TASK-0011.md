---
audit_id: AUD-TASK-0011
date: 2026-12-01
gate: A
scope: "Gate A security and privacy review of PR #2, 7cd6760..306f34b (2 commits: 68dada9 DE-0012/ADR-011 and register updates; 306f34b T-201 tooling). Covers the new npm dependencies and pnpm-lock.yaml (supply chain, pinning, registry entries); the new CI job 'TypeScript packages' (permissions, action pinning, cache); whether DE-0012 reports the founder's delegation accurately; and data safety of the whole diff, including git log -p."
reviewer: security-privacy-auditor
implementer: "Claude orchestrator session (backend-engineer, project-manager roles)"
commit: 306f34bccb4331648076c81184909f66339fbf06
branch: feature/T-201-new-build-foundation
pr: 2
requirements: [T-201, "CLAUDE.md §3 rule 7", "CLAUDE.md §3 rule 2", "Founder message 2026-12-01 14:03 Asia/Jerusalem ('Choose what make more sense') recorded as DE-0012"]
files_examined: [".github/workflows/ci.yml", "package.json", "pnpm-lock.yaml", "pnpm-workspace.yaml", "tsconfig.base.json", "tsconfig.json", "tsconfig.eslint.json", "vitest.config.ts", "eslint.config.js", "packages/shared/package.json", "packages/shared/tsconfig.json", "packages/shared/tsconfig.tsbuildinfo", "packages/shared/src/index.ts", "packages/shared/test/index.test.ts", ".gitignore", ".claude/audits/decision-log/DE-0012.md", ".claude/audits/chain.jsonl", "governance/AUDIT_SKILL_REGISTRY.md", "governance/AUDIT_FINDINGS.md", "governance/DECISION_LOG.md", "governance/AUDIT_POLICY.md", "project-management/DECISIONS.md", "project-management/NEXT_ACTION.md", "project-management/TASK_BOARD.md", "CLAUDE.md", "CONTRIBUTING.md", "SECURITY.md (grep)", ".claude/audits/task-reviews/AUD-TASK-0009.md (format)"]
tests_executed:
  - "git fetch origin feature/T-201-new-build-foundation; git checkout --detach 306f34b → HEAD 306f34bccb4331648076c81184909f66339fbf06; git diff --stat 7cd6760..HEAD → 24 files, 1827 insertions, 26 deletions"
  - "python3 -m unittest discover -s tests → Ran 62 tests, OK"
  - "python3 scripts/check_project.py --since 7cd6760 → PROJECT CHECK: OK"
  - "python3 scripts/audit/audit_chain.py verify --strict → AUDIT CHAIN: OK (23 sealed records)"
  - "python3 scripts/audit/check_append_only.py 7cd6760 HEAD → OK; check_append_only.py main → OK"
  - "sha256sum DE-0012.md = d315f284…f6 → matches chain.jsonl seq 23"
  - "git archive HEAD into the scratchpad; pnpm 10.28.0 / node 22.23.5: pnpm install --frozen-lockfile → 'Lockfile is up to date', 144 packages, no ignored-build-script warnings; pnpm typecheck → rc 0; pnpm lint → rc 0; pnpm test → 9 tests passed, coverage 100/100/100/100"
  - "Negative probes in a second scratch copy: injected type error → tsc -b rc 1 (TS2322), so the committed tsbuildinfo does not turn typecheck into a no-op; an uncovered branch → pnpm test rc 1 (threshold); an empty catch → pnpm lint rc 1"
  - "Python check of all 169 pnpm-lock.yaml 'resolution.integrity' values against registry.npmjs.org dist.integrity → 169 checked, 0 mismatch; grep for non-registry tarball/git/github sources → none"
  - "Scan of the installed node_modules for preinstall/install/postinstall scripts → none; lockfile has no requiresBuild; esbuild is only a peer-optional reference"
  - "npm publish dates: eslint 10.16.0 2026-11-27, vite 8.4.0 2026-11-26, vitest/@vitest/coverage-v8 5.1.2 2026-11-25, @types/node 22.20.7 2026-11-25, typescript-eslint 8.74.0 2026-11-23, typescript 6.0.3 2026-04-16, @eslint/js 10.0.1 2026-02-06"
  - "git ls-remote: actions/checkout v4.2.2 → 11bd7190…; actions/setup-node v4.4.0 → 49933ea5…; pnpm/action-setup v4.4.0^{} → fc06bc12… (all match the pins in ci.yml)"
  - "gh api repos/benalali/learning-os/commits/306f34b/check-runs (GET) → 'TypeScript packages' success, 'Governance checks' success, 'Secret scan' success (run 46642754462)"
  - "gh api …/actions/jobs/142625903875 (GET) → steps Install, Typecheck (strict), Lint, Tests with coverage thresholds (90%) all success"
  - "gh api repos/benalali/learning-os/pulls/2 (GET) → head 306f34b, base setup/foundation, open"
  - "gh api …/branches/main/protection (GET) → 404 'Branch not protected'; repo visibility → public"
  - "git log -p 7cd6760..306f34b (excluding lockfile) grepped for key/secret/token/password/private-key/ghp_/sk-/AKIA/e-mail/iCloud/'/Users/'/phone patterns → only governance prose, no secrets or personal identifiers; tsbuildinfo has only relative paths"
  - "End state: git status --porcelain --ignored → only __pycache__ directories from the test run; HEAD 306f34b unchanged"
verdict: CONDITIONAL PASS
---

## Tools available to this auditor

My function list had Read, Grep, Glob, Bash and SubagentHandback. I had no Edit, Write or ToolSearch. MCP server instructions for Claude Docs, Gmail, Google Calendar, Google Drive and Google Sheets were in my context, but their tools were not in my function list. I did not call them. This is the residual risk in F-0022, which the founder accepted (DE-0009).

What I did against remote services:
- `gh` REST GETs only. One `gh pr checks` attempt went through GraphQL and the proxy refused it.
- `git ls-remote` against public action repos.
- Anonymous GETs to registry.npmjs.org and `pnpm install` from it. Only package names were sent.

I wrote nothing to the repository or any remote. All experiments ran on `git archive` copies in the session scratchpad.

Limit: I cannot see the founder's message itself. I checked DE-0012 only against the verbatim text and context in my brief.

## Findings

| ID | Severity | Finding | Evidence | Recommended action | Blocking? |
|---|---|---|---|---|---|
| S6-01 | Low | **The new CI gate is not in the founder's list of required checks.** T-201's job runs and is green. But the branch-protection request in NEXT_ACTION still names only "Governance checks" and "Secret scan". If the founder follows that list, typecheck, lint and test failures would not block a merge. | `project-management/NEXT_ACTION.md` "Waiting on the founder" item 1. ci.yml job `typescript` is named "TypeScript packages". The check-runs GET shows three checks. | Add "TypeScript packages" to the required-checks list in NEXT_ACTION and in any branch-protection instructions before PR #1/#2 merge. | No (pre-merge condition through F-0004) |
| S6-02 | Low | **DE-0012 is accurate, but one place states the delegation more strongly than the record does.** DE-0012 quotes "Choose what make more sense" verbatim. It says the agent chose the recommended options. Its front matter says `decided_by: founder (delegated …)`. DECISIONS (ADR-011 "founder delegated"), DECISION_LOG ("Founder (delegated)") and F-0033 ("founder accepted (delegated)") all match. The TASK_BOARD T-004 row says only "accepted by the founder in DE-0012", without "delegated". This matters because the T-004 criterion was the implementer's own rewording of an audit control. Under CLAUDE.md §4, changes to security policy need the founder, and F-0033 started as an overstatement of exactly this kind. In substance, the founder answered that question with a delegation, not an explicit yes. | `project-management/TASK_BOARD.md` T-004 row. `.claude/audits/decision-log/DE-0012.md:9,12`. | In the next board edit, write "accepted by the founder by delegation (DE-0012)". Optionally mention in the next founder batch that the delegation was applied to the T-004 control criterion. | No |
| S6-03 | Low | **The registry entry for npm dev dependencies is thin and was approved by the implementer.** The row covers 7 direct packages and says only "Mainstream OSS". The checklist above the table says all items must be answered, including bundled scripts, dependencies and egress. Not covered: the 137 transitive packages (144 installed, 169 lock entries including optional platform binaries), the install-script policy, or provenance. I checked these myself and found no problem: all integrity hashes match the registry and there are no install scripts. The actions/setup-node and pnpm/action-setup rows are adequate, and I confirmed their SHA pins. | `governance/AUDIT_SKILL_REGISTRY.md` last 3 rows and the checklist line. My integrity and install-script checks (tests_executed). | Expand the row to cover the transitive count, the rule that pnpm 10 does not run dependency build scripts, frozen-lockfile, and lockfile review on every dependency PR. Cite this audit as the independent review. | No |
| S6-04 | Low | **Some pinned dependencies are very new, and nothing enforces a minimum release age.** eslint 10.16.0 was published 4 days before this commit. vite 8.4.0, vitest 5.1.2 and @types/node 22.20.7 were published 5–6 days before. Recent npm compromises usually involve freshly published versions. The lockfile limits this to the reviewed versions, but future updates have no cooldown. The `packageManager` field (`pnpm@10.28.0`) has no `+sha512` hash. | npm `time` field query (tests_executed). `package.json:5`. `pnpm-workspace.yaml` has only `packages:`. | Add `minimumReleaseAge` (for example 4320 minutes) and an explicit `onlyBuiltDependencies: []` / `strictDepBuilds: true` to pnpm-workspace.yaml. Optionally add the corepack hash to `packageManager`. | No |
| S6-05 | Low | **Hardening for the CI job.** `actions/checkout` keeps its default `persist-credentials: true`, so the read-only GITHUB_TOKEN stays in `.git/config` while third-party dev tooling (eslint, vitest, vite) runs. Exposure is small because the workflow is `contents: read`, the trigger is `pull_request` (not `_target`) and the repo is public. The pnpm cache through setup-node is keyed on the lockfile and scoped by ref, which is acceptable. | `.github/workflows/ci.yml:16-21`, top-level `permissions: contents: read`, `on: pull_request`. | Add `with: persist-credentials: false` to the checkout in the `typescript` job. | No |
| S6-06 | Low | **A build artifact is committed.** `packages/shared/tsconfig.tsbuildinfo` is tracked, and `.gitignore` has no `*.tsbuildinfo`. The content is safe: relative paths only, no personal data. My probe showed it does not hide type errors (tsc -b rc 1 on an injected error). But every local build rewrites it, so later commits could pick up noise or paths from the machine. | `git diff --stat` lists the file. `.gitignore` has `dist/` and `coverage/` but no tsbuildinfo. Probe output. | Remove it from git and add `*.tsbuildinfo` to `.gitignore`. | No |
| S6-07 | Info | **The founder's exam timing is in public docs.** DE-0012 and ADR-011 mention the physics midterm "about two weeks away" and a "25.1.27" date. This is low sensitivity and already covered by the open F-0016 (personal-detail level in public docs). | `.claude/audits/decision-log/DE-0012.md:14,19`. `project-management/DECISIONS.md` ADR-011 Context. | Handle under F-0016. | No |
| S6-08 | Info | **DE-0012 goes beyond the literal card on scope.** It marks T-301..T-306 "Not planned", including T-303 (midterm simulation pack). That follows from "keep old app for exams" plus ADR-011's "no further changes". From a privacy view this lowers risk: no past-exam material is being prepared for the repo. It is a product consequence the founder may want to see stated explicitly. Separately, F-0002 is closed as "superseded" while the old artifact, still in use, remains without source control. | `project-management/TASK_BOARD.md` T-301..T-306 rows. `governance/AUDIT_FINDINGS.md` F-0002. | Mention it in the next founder batch. No change needed for security. | No |

## Verdict rationale

**T-201: PASS.** The acceptance criterion is "`pnpm test` and `pnpm lint` run in CI". The "TypeScript packages" job at 306f34b ran Install (frozen lockfile), Typecheck, Lint and Tests with 90% thresholds, and every step succeeded. I reproduced all of them locally. Negative probes show that each gate (type error, coverage threshold, empty catch) fails when it should.

Supply chain:
- All 169 lockfile integrity hashes match the npm registry.
- No dependency comes from git or a tarball.
- No dependency has an install script.
- All three new actions are pinned to full SHAs that match their upstream tags.
- The job inherits `contents: read`.

The new third-party tooling has registry entries marked Approved, so rule 7 is met in form. S6-03 asks for those entries to be completed.

Data safety (rule 2): neither commit in the range adds secrets, personal learning data or course material. The committed tsbuildinfo contains no machine-specific paths.

**DE-0012 is accurate overall.** It quotes the delegation verbatim, says plainly that the agent chose the recommended options, and records it as delegated in every register except one board cell (S6-02). The sealed record's hash matches the chain, and the append-only checks pass against both the base and main.

**Overall: CONDITIONAL PASS.** No finding is Critical, High or Medium. Six Low and two Informational items remain. Under AUDIT_POLICY §3, Low items S6-01..S6-06 should be entered in `governance/AUDIT_FINDINGS.md` with an owner and plan. S6-01 should be done before any merge, because otherwise branch protection would not enforce the T-201 gate.

Context that still applies: `main` is unprotected (404) and the repo is public, so F-0001 and F-0004 remain the controlling open risks for merging.
