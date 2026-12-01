# Contributing

This project is developed mostly by Claude Code agents under the rules in `CLAUDE.md`. The same workflow applies to humans.

## Workflow

1. Pick a **Ready** task from `project-management/TASK_BOARD.md`; set it to In Progress.
2. Branch from `main`: `feature/T-xxx-short-name`, `fix/…`, `audit/…`, or `setup/…`.
3. Implement with tests. Keep commits small and logical; message format:
   `T-xxx: imperative summary` + body explaining why.
4. Run locally:
   ```bash
   python3 -m unittest discover -s tests -v
   python3 scripts/check_project.py
   python3 scripts/audit/audit_chain.py verify --strict
   pnpm install --frozen-lockfile   # Node 22, pnpm 10 (TypeScript packages in packages/*)
   pnpm typecheck && pnpm lint && pnpm test   # tests enforce 90% coverage
   ```
5. Open a PR with the template. Set the task to In Review.
6. Run `/task-audit` (Gate A). The reviewer writes and seals an audit record. Fix blocking findings; a different reviewer verifies.
7. When the audit verdict is PASS or CONDITIONAL PASS and CI is green, a maintainer merges and the task becomes Completed with the audit ID in its Verification cell.

## Never

- Commit secrets, personal learning data, or third-party course material (see `SECURITY.md`).
- Edit a sealed audit record. Write a correction record instead.
- Force-push shared branches or rewrite history without founder approval.
