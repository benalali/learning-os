# Security and data handling

## Repository visibility

This repository is **public** as of 2026-12-01. Until the founder changes that:

- Do **not** commit: personal learning data (attempt logs, notebook photos, grades, the mastery tracker, calendar data), the published app snapshot, exercise banks, lecture notes, textbook excerpts, past exams, or anything else derived from third-party course material.
- Such files live in `private/` or outside the repo (both git-ignored).
- Every PR is checked by the Security & Privacy auditor for accidental exposure, and CI runs a secret scan.

## Secrets

- No API keys or tokens in code or docs. Use environment variables (`.env`, git-ignored; template in `.env.example`) and GitHub Actions secrets.
- If a secret is committed: rotate it first, then remove it from history with founder approval.

## Personal data principles (for the product)

- Data minimization; private by default; export and delete on request.
- No training of third-party models on learner data; providers chosen with no-training terms.
- Calendar: read-only at most; never write from product code.
- AI agents and MCP servers get the minimum tools and data needed (see `governance/AUDIT_SKILL_REGISTRY.md`).

## Reporting

Report a vulnerability privately to the repository owner (not in a public issue).
