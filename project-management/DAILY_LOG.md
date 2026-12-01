# DAILY_LOG

**Purpose:** append-only diary of each development session: what was done, commits, test results, blockers, and the handoff. Newest entry at the bottom. Never edit past entries; add a correction entry instead.

---

## 2026-12-01 (session 1, overnight while founder sleeps)

**Branch:** `setup/foundation` · **Base:** `main` @ `c81d5eb`

Done:
- Located the real product (a published Claude artifact) and confirmed no source repo existed. Snapshotted the live artifact privately (not in git) for analysis.
- Phase 0 current-state audit (`docs/audit/PHASE0_CURRENT_STATE.md`) and first research report (`docs/research/RESEARCH_REPORT.md`).
- Created project-management files, governance docs, development and audit agents, audit skills, hash-chained audit trail with tests, protective hook, CI workflow.

Found:
- **The GitHub repo is public.** Kept personal data, exercise banks and the app snapshot out of git. Blocks T-008.
- Real usage of the current app is ~7 attempts; engagement is the core product risk.

Blockers (need founder in the morning): repo visibility; approval of two-track direction; whether to set up a scheduled daily run; source export from the other project.

Tests: see PR description and `QUALITY_REPORT.md`.

Last commit: recorded in the PR.

---

## 2026-12-01 (session 1, continued)

**Branch:** `setup/foundation`

Done:
- Gate A on PR #1 by two independent auditors: AUD-TASK-0001 (security-privacy) FAIL, AUD-TASK-0002 (code-quality) FAIL. Both sealed.
- Fixed all findings that need no founder decision (d39c085 + docs commit): git-anchored append-only CI check, hook hardening, project-check rewrite, SHA-pinned CI, auditor isolation (ADR-010), agent fields, ADR alternatives, DE-0005/DE-0006 sealed, findings F-0005…F-0021 registered.
- Injected-violation demo recorded in QUALITY_REPORT.

Tests: 41 unit tests pass; project check OK; chain OK (8 records); append-only vs main OK.

Open for founder: F-0001 (visibility), F-0016 (S-07 detail level), DE-0006 residual risk, DE-0004 direction, source export, scheduled run.

Next: independent re-verification by new reviewers, then Gate B.

### Continued: re-verification round

- AUD-TASK-0003 (security-privacy) FAIL: S2-01 High — the audit skill did not spawn auditors as their named agent type, so this run's reviewers had Edit/Write and connectors. This cloud session does not offer the project's agent types, so it cannot satisfy T-004; Gate A must be re-run from a session that loads `.claude/agents/` (F-0022).
- AUD-TASK-0004 (code-quality) FAIL: Q2-01 High — CI checked GitHub's test merge with a first-parent walk and missed commits inside the PR. Fixed in 0074d04 (all parents, PR head), reproduced and caught in the demo.
- Both auditors changed nothing: HEAD, remote refs and tracked files identical before and after (only harness worktrees appeared, now git-ignored).
- 52 tests pass; checks OK; 11 sealed records. DE-0007 corrects DE-0006 to "proposed".

### Gate B handoff (AUD-DAY-0001, FAIL)

- Last commit before Gate B: `c693c10aaa74fedfd04591149152b99ab5094b5f`; CI green. `main` untouched at c81d5eb.
- Gate B verified: Q-14 binding for AUD-TASK-0003/0004 (byte-identical / one trailing newline), action pins, the Q2-01 fix. New: F-0035 (force-push followed by a normal push), F-0036, F-0037.
- Orchestrator notes per audit (AUDIT_POLICY §2): AUD-TASK-0001/0002 — generic agents, tools inherited, snapshot not recorded (procedure did not exist yet). AUD-TASK-0003/0004 and AUD-DAY-0001 — generic agents with `isolation: worktree`, tools inherited; HEAD, remote refs and tracked files unchanged before/after; only harness worktree folders appeared.
- Access to the founder's data (D-10): the iCloud folder "סיכומי שיעורים" was read through the device folder-access approval the founder granted in this project on 2026-12-01; the live artifact is the founder's own published artifact. Founder to confirm the scope (F-0037).
- Blocking: F-0022 (Gate A must run as named agent types from a session that loads `.claude/agents/`), F-0001, F-0002. Nothing merged.

---

## 2026-12-01 (morning, same session)

- 08:00 Israel time: batched decisions posted to the founder.
- The project's agent types became available after a session restart, so Gate A round 3 ran as the **named, tool-restricted** auditors: AUD-TASK-0005 (security-privacy) INCOMPLETE, AUD-TASK-0006 (code-quality) FAIL. Both had only Read, Grep, Glob, Bash.
- Orchestrator snapshot (`--ignored`, HEAD, ls-remote) before/after: unchanged apart from harness worktree folders.
- Fixed in 5a07ff0: gh deny rules, hook gaps, merge/large-blob history scan, self-approval regression (F-0041), sealed-only and per-role Completed rule, demo rewritten and added to CI, 60 tests.
- Remaining blockers are founder decisions: F-0022 connector residual risk (DE-0007), F-0033 T-004 wording, F-0001 visibility, F-0002 source export.

## 2026-12-01 — session 2 (morning)

- Founder answered the six open questions at 08:55; recorded as DE-0008..DE-0010.
- Gate A round 4 by named auditor types in isolated worktrees: AUD-TASK-0007 (security-privacy) CONDITIONAL PASS, AUD-TASK-0008 (code-quality) CONDITIONAL PASS at 2358667. Before/after snapshots (`--ignored`, HEAD, ls-remote) identical.
- Both found that 2358667 overstated the founder's answer on T-004's wording; corrected by DE-0011 (F-0033 reopened, ADR-002 contested).
- Fixes for F-0046..F-0051: wider gh deny list, large-blob history scan, hook covers the whole `.claude` tree, demo asserts reasons, 2 new tests (62 total).
- Branch protection: the API write was refused by the session's GitHub proxy; the founder will enable it in GitHub settings.
- Notes folder checked for the app's source: only built HTML files.
