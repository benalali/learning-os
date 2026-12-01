# AUDIT_FINDINGS

**Purpose:** the open-findings register across all audits. One row per finding; closed rows stay with the closing audit ID. Source of truth for "what blocks progress".

| Finding | From audit | Severity | Summary | Owner | Plan / due | Status | Closed by |
|---|---|---|---|---|---|---|---|
| F-0001 | SELF-P0-001; confirmed AUD-TASK-0001 (S-10) | High | Repository is public; personal data and copyrighted course content must not be committed | founder (visibility) / security-engineer | Founder to make repo private; ADR-007 meanwhile | Open | — |
| F-0002 | SELF-P0-001 | High | Product source not under version control (lives in another project) | backend-engineer | T-008 after F-0001 | Open | — |
| F-0003 | SELF-P0-001 | Medium | Learner-model parameters uncalibrated, no eval harness | ai-engineer | T-203/T-204 | Open | — |
| F-0004 | SELF-P0-001; confirmed AUD-TASK-0001 (S-10) | Medium | Branch protection not configured/verified | security-engineer | After F-0001 | Open | — |

`SELF-…` sources are self-assessments, not audits; those findings stay open until an audit confirms or closes them.

### Gate A, foundation PR #1 (AUD-TASK-0001 security-privacy, AUD-TASK-0002 code-quality)

Status "Fixed – pending verification" means the implementer has changed the code; it closes only when a *different* reviewer's sealed record confirms it.

| Finding | From audit | Severity | Summary | Owner | Plan / due | Status | Closed by |
|---|---|---|---|---|---|---|---|
| F-0005 | AUD-TASK-0001 S-01 / AUD-TASK-0002 Q-04 | High | Auditors had Bash and could modify what they review | security-engineer | ADR-010: worktree isolation + before/after detection (d39c085); residual push risk until branch protection | Partly resolved per AUD-TASK-0003; continues as F-0022 | — |
| F-0006 | AUD-TASK-0002 Q-01 / AUD-TASK-0001 S-04 | High | Chain blind to tail deletion and consistent rewrite | backend-engineer | `check_append_only.py` in CI (d39c085); demo in QUALITY_REPORT | Partly resolved per AUD-TASK-0004; continues as F-0029 | — |
| F-0007 | AUD-TASK-0002 Q-05 | High | Development agents missing required fields | project-manager | Fields added (d39c085) | Fixed – pending verification | — |
| F-0008 | AUD-TASK-0001 S-02 / Q-02 | Medium | Hook ignored Bash | security-engineer | Best-effort Bash rule; CI is authoritative (d39c085) | Fixed – pending verification | — |
| F-0009 | AUD-TASK-0001 S-03 / Q-03 | Medium (Low in S-03) | Hook failed open (cwd root, malformed chain) | backend-engineer | Root from file location; fail closed (d39c085) | Fixed – pending verification | — |
| F-0010 | AUD-TASK-0001 S-05 / Q-15 | Medium | CI actions pinned by tag; duplicate runs | qa-engineer | SHA pins; push limited to main (d39c085) | Fixed – pending verification | — |
| F-0011 | AUD-TASK-0001 S-06 | Medium | No guard against committing personal data / course material | security-engineer | Data-safety check + .gitignore (d39c085) | Fixed – pending verification | — |
| F-0012 | AUD-TASK-0002 Q-06, Q-07, Q-09 | Medium | check_project bypasses (any PASS satisfies any task; partial field check; table parsing) | qa-engineer | Rewritten (d39c085) | Partly resolved per AUD-TASK-0004 (Q-06 remainder fixed in 0074d04, F-0032) – pending verification | — |
| F-0013 | AUD-TASK-0002 Q-08 | Medium | Tests miss real defects (5/10 mutants survived) | qa-engineer | 41 tests incl. hardening and git-anchor tests (d39c085) | Original mutants killed per AUD-TASK-0004; new gaps continue as F-0034b | — |
| F-0014 | AUD-TASK-0002 Q-10 | Medium | ADRs without alternatives; ADR-009 without event | product-architect | Alternatives added; DE-0005 | Fixed – pending verification | — |
| F-0015 | AUD-TASK-0002 Q-14 | Medium | Sealed report not bound to reviewer output | chief-auditor | Report SHA-256 in PR body; Gate B transcript comparison (AUDIT_POLICY §6) | Verified for AUD-TASK-0003/0004 by AUD-DAY-0001 (D-07); 0001/0002 not transcript-checked | — |
| F-0016 | AUD-TASK-0001 S-07 | Low | Public docs hold more personal learning detail than needed | founder | Founder to accept, or move PHASE0 §1/§3 detail to `private/` | Open – founder decision | — |
| F-0017 | AUD-TASK-0001 S-08 | Low | `.env` deny only for Read; no Bash deny rules | security-engineer | Bash deny rules added (d39c085) | Fixed – pending verification | — |
| F-0018 | AUD-TASK-0002 Q-11 | Low | F-0001..F-0004 cited a non-audit ID | project-manager | Relabelled SELF-P0-001 | Fixed – pending verification | — |
| F-0019 | AUD-TASK-0002 Q-12 | Low | Injected-violation demo not recorded | qa-engineer | Recorded in QUALITY_REPORT | Fixed – pending verification | — |
| F-0020 | AUD-TASK-0002 Q-13 | Low | Completed rule inconsistent between skill and board | project-manager | Board rule states audit + merge | Fixed – pending verification | — |
| F-0021 | AUD-TASK-0002 Q-15 | Low | verify/append robustness (types, paths, atomicity) | backend-engineer | d39c085 | Fixed – pending verification | — |

### Gate A re-verification, PR #1 (AUD-TASK-0003 security-privacy)

| Finding | From audit | Severity | Summary | Owner | Plan / due | Status | Closed by |
|---|---|---|---|---|---|---|---|
| F-0022 | AUD-TASK-0003 S2-01 | High | Tool restriction not bound to spawned reviewers; connectors outside detection; ignored files not snapshotted | security-engineer | Skill spawns named agent type, `--ignored` snapshot, limits documented (DE-0007). **Cannot be met in the cloud session that ran Gate A**: it does not offer the project's agent types. Re-run Gate A from a session that loads `.claude/agents/` (e.g. Claude Code opened in the repo) | Open – blocks T-004 | — |
| F-0023 | AUD-TASK-0003 S2-02 | Medium | Force-push could rewrite PR-branch-only records unnoticed | backend-engineer | CI also checks against the previous PR head; test added; deny `git push * +*`; branch protection (F-0004) | Partly resolved per AUD-DAY-0001 (D-02); continues as F-0035 | — |
| F-0024 | AUD-TASK-0003 S2-03 | Low | Sanctioned-command exemption abusable via `$()`, backticks, newline; `find -delete` | backend-engineer | Patterns tightened; tests added | Fixed – pending verification | — |
| F-0025 | AUD-TASK-0003 S2-04 | Low | Deny rules miss push/env variants | security-engineer | Variants added; docs say "partly deter" | Fixed – pending verification | — |
| F-0026 | AUD-TASK-0003 S2-05 | Low | Data-safety guard HEAD-only, narrow extension list | qa-engineer | `--since BASE` scans every commit in range; list widened; test added | Fixed – pending verification | — |
| F-0027 | AUD-TASK-0003 S2-06 | Low | DE-0006 overstated as accepted | security-engineer | DE-0007 correction | Fixed – pending verification | — |
| F-0028 | AUD-TASK-0003 S2-08 | Info | Action tag↔SHA mapping not verified by the reviewer | chief-auditor | Orchestrator evidence: `git ls-remote https://github.com/<repo> refs/tags/<tag>` returns exactly the pinned SHAs for checkout v4.2.2, setup-python v5.6.0, gitleaks-action v2.3.9. Chief Auditor to confirm at Gate B | Closed | AUD-DAY-0001 (D-08) |

### Gate A re-verification, PR #1 (AUD-TASK-0004 code-quality)

| Finding | From audit | Severity | Summary | Owner | Plan / due | Status | Closed by |
|---|---|---|---|---|---|---|---|
| F-0029 | AUD-TASK-0004 Q2-01 | High | Append-only check saw only base→test-merge in CI | backend-engineer | All parents walked; CI checks PR head; merge-commit test; demo 2b (0074d04) | Closed (Q2-01 scope) | AUD-DAY-0001 (D-09) |
| F-0030 | AUD-TASK-0004 Q2-02 | Medium | Branch rewrite undetected | backend-engineer | Same fix as F-0023 | Partly resolved per AUD-DAY-0001 (D-02); continues as F-0035 | — |
| F-0031 | AUD-TASK-0004 Q2-03, Q2-08, Q2-10 | Medium | Hook: sanctioned bypass; fail-open on odd payloads; case-sensitive paths; /dev/null false positive | backend-engineer | 0074d04 + tests | Fixed – pending verification | — |
| F-0032 | AUD-TASK-0004 Q2-04, Q2-09 | Medium | Uncited newer FAIL; substring self-approval; silent git errors; unvalidated dates/empty lists | qa-engineer | 0074d04 + tests | Fixed – pending verification | — |
| F-0033 | AUD-TASK-0004 Q2-05 | Medium | T-004 wording changed and DE-0006 overstated without founder | founder | DE-0007 sets ADR-010 to proposed; founder decision pending; T-004 cannot be Completed before it | Open – founder decision | — |
| F-0034a | AUD-TASK-0004 Q2-06 | Medium | PR body stale, no audit IDs or hashes | project-manager | PR body rewritten with IDs and SHA-256 | Fixed – pending verification | — |
| F-0034b | AUD-TASK-0004 Q2-07 | Low | Untested code paths | qa-engineer | 11 new tests (52 total) | Fixed – pending verification | — |
| F-0034c | AUD-TASK-0004 Q2-11 | Info | Demo label; session-start missing append-only check; no append lock | qa-engineer | Demo re-run and committed (`scripts/demo/`); session-start updated. Append lock: **proposed** to accept (single writer per session), awaiting founder | Fixed / lock: open – founder decision | — |

### Gate B, 2026-12-01 (AUD-DAY-0001 chief-auditor, verdict FAIL)

| Finding | From audit | Severity | Summary | Owner | Plan / due | Status | Closed by |
|---|---|---|---|---|---|---|---|
| F-0035 | AUD-DAY-0001 D-02 | Medium | Previous-head check misses a force-push followed by a normal push | backend-engineer | Check every `head_ref_force_pushed` event's `before` from the PR timeline; required status check once branch protection exists | Open | — |
| F-0036 | AUD-DAY-0001 D-03..D-06, D-11 | Low | Metrics stale; register notes; last SHA missing; per-audit orchestrator notes; demo not reproducible | project-manager | All updated in this handoff commit; demo committed | Fixed – pending verification | — |
| F-0037 | AUD-DAY-0001 D-10 | Info | Founder's grant for iCloud and artifact access not cited in the repo | founder | Cited in DAILY_LOG from the session's approval prompt; founder to confirm scope | Open – founder confirmation | — |

