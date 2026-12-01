# Learning OS

A Hebrew-first, AI-powered personal learning operating system for engineering students: an honest model of what you can do on your own, built from your real work, and one clear recommendation of what to do next.

> Status: **Phase 0 — discovery and governance setup.** The working product today is a published Claude artifact ("צעד אחר צעד"), kept as is for exam practice. The new app is being built from scratch in `packages/` (ADR-011). See `project-management/NEXT_ACTION.md`.

## Repository layout

| Path | What |
|---|---|
| `CLAUDE.md` | Global rules for every development session and agent |
| `project-management/` | Master plan, requirements, architecture, execution plan, task board, logs, risks, releases |
| `governance/` | Audit policy, council, findings, metrics, decision log, third-party tool registry |
| `docs/audit/`, `docs/research/` | Phase 0 current-state audit; market & technology research |
| `.claude/agents/` | Development team and independent audit council (Claude Code subagents) |
| `.claude/skills/` | Session start, task/daily/phase/release audits, decision recording |
| `.claude/audits/` | Append-only, hash-chained audit records |
| `scripts/` | Audit chain, project checks, Claude Code hooks |
| `tests/` | Tests for the governance tooling |

## Development

Requirements: Python 3.10+ and git. Product tooling (Node/pnpm) arrives with task T-201.

```bash
python3 -m unittest discover -s tests -v
python3 scripts/check_project.py
python3 scripts/audit/audit_chain.py verify --strict
```

See `CONTRIBUTING.md` for the workflow and `SECURITY.md` for data rules.

## License

Not yet chosen; all rights reserved until the founder decides.
