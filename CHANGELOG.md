# Changelog

All notable changes to this project. Format: Keep a Changelog; versions per `project-management/RELEASE_PLAN.md`.

## [Unreleased]

### Added
- Phase 0 current-state audit and first research report.
- Project-management system (11 files), governance and audit system (7 files).
- Development agents and independent audit council (Claude Code subagents); audit skills.
- Hash-chained audit trail with tests; hook protecting sealed records; session-start hook.
- CI: governance tests, project checks, audit-chain verification, secret scan.
- Git-anchored append-only check for the audit trail (`scripts/audit/check_append_only.py`).
- Data-safety guard in `check_project.py`; ADR-010 auditor isolation.

### Changed
- After Gate A (AUD-TASK-0001/0002, both FAIL): hardened hook (fail closed, Bash best effort), stricter project checks, atomic chain append, CI actions pinned to SHAs, agent definitions completed, governance docs list each control's limits.
