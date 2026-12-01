#!/usr/bin/env python3
"""Claude Code PreToolUse hook: block edits to sealed audit records.

Reads the hook JSON on stdin. If the tool would write to a file under
.claude/audits/ that is already sealed in chain.jsonl (or to chain.jsonl
itself via Edit/Write), exits 2 so Claude Code blocks the call and shows
the reason. Corrections must be recorded as new files.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "audit"))
import audit_chain  # noqa: E402

WRITE_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}


def decide(payload: dict, root: Path) -> tuple[int, str]:
    if payload.get("tool_name") not in WRITE_TOOLS:
        return 0, ""
    tin = payload.get("tool_input") or {}
    fp = tin.get("file_path") or tin.get("notebook_path")
    if not fp:
        return 0, ""
    path = Path(fp)
    if not path.is_absolute():
        path = Path(payload.get("cwd") or root) / path
    try:
        rel = path.resolve().relative_to(root.resolve())
    except ValueError:
        return 0, ""
    audit_dir = audit_chain.AUDIT_DIR_REL
    if audit_dir not in rel.parents:
        return 0, ""
    if rel.name == audit_chain.CHAIN_NAME:
        return 2, "chain.jsonl is append-only; use scripts/audit/audit_chain.py append"
    if rel.as_posix() in audit_chain.sealed_paths(root):
        return 2, (f"{rel.as_posix()} is a sealed audit record and cannot be modified. "
                   "Record a correction as a new audit file that references the original audit_id.")
    return 0, ""


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0  # never break the session on malformed input
    root = Path(payload.get("cwd") or ".")
    try:
        root = audit_chain.repo_root(root)
    except audit_chain.ChainError:
        return 0
    code, msg = decide(payload, root)
    if code:
        print(msg, file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())
