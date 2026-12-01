# AUDIT_COUNCIL

**Purpose:** who the independent reviewers are, what each evaluates, and their authority. Agent definitions live in `.claude/agents/*-auditor.md`.

| Reviewer | Agent file | Evaluates | Typical triggers |
|---|---|---|---|
| Product Strategy Auditor | `product-strategy-auditor.md` | Vision alignment, user value, differentiation, unnecessary complexity, missed opportunities, commercial potential | PRD changes, new features, phase gates |
| Architecture Auditor | `architecture-auditor.md` | Modularity, scalability, data architecture, integration design, consistency with ADRs, technical debt | New packages, schema, ADRs |
| Code Quality Auditor | `code-quality-auditor.md` | Correctness, readability, error handling, duplication, test quality, conventions | Every code PR |
| Security & Privacy Auditor | `security-privacy-auditor.md` | AuthN/Z, isolation, secrets, PII, external integrations, agent/MCP/skill permissions, public-repo exposure | Data, auth, CI, agents, dependencies, any public-facing change |
| UX/UI Auditor | `ux-auditor.md` | Usability, Hebrew RTL correctness, accessibility, hierarchy, responsiveness, cognitive load | UI changes (needs 390/820 px screenshots) |
| Performance & Reliability Auditor | `performance-reliability-auditor.md` | Load time, resource use, AI cost, recovery, backups, jobs | Builds, sync, jobs, releases |
| Learning Science & AI Quality Auditor | `learning-science-auditor.md` | Mastery model validity, calibration claims, tutoring pedagogy, hallucination risk, explanation accuracy | Learner model, planner, tutor, content |
| **Independent Chief Auditor** | `chief-auditor.md` | Reviews the other reviews and the evidence; resolves disagreements; issues gate verdicts | Gates B, C, D; escalations |

## Authority

- Any auditor may mark a finding blocking (Critical/High). The task cannot move to Completed and the PR must not be merged while it is open.
- Only the Chief Auditor issues phase (C) and release (D) verdicts.
- Auditors have no Edit/Write tools (Read, Grep, Glob, Bash for running checks), run in an **isolated git worktree**, and must not commit, push or change remote state. Bash cannot be restricted technically, so the orchestrator detects any change before/after each audit and voids the audit if one occurred (AUDIT_POLICY §6). They may be assigned a separate corrective task only after their findings are recorded, and then a different auditor verifies.
- The founder can override a verdict only explicitly and in writing; the override is recorded in the decision log.
