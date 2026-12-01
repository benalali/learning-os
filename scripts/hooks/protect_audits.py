#!/usr/bin/env python3
"""Claude Code PreToolUse hook: block edits to sealed audit records.

Scope and limits (see governance/AUDIT_GOVERNANCE.md §2):
  * Edit / Write / MultiEdit / NotebookEdit on a sealed record or on chain.jsonl
    → blocked (exit 2).
  * Bash → best effort: a command that names the audit directory or chain.jsonl
    together with a write-like operation (rm, mv, cp, sed -i, >, >>, tee,
    truncate, git rm/mv/checkout/restore/reset, …) is blocked, except the
    sanctioned `scripts/audit/audit_chain.py append`. A determined command
    (e.g. variables, scripts) can evade this; the authoritative control is the
    git-anchored CI check scripts/audit/check_append_only.py.
  * Fails closed: if the chain cannot be read, writes under .claude/audits/ are
    blocked with an explanation.

The repository root is taken from this file's location, not from the session
cwd, so a session started outside the repo is still protected.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "audit"))
import audit_chain  # noqa: E402

WRITE_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
AUDIT_MENTION = re.compile(r"\.claude/audits|chain\.jsonl|audits/(task|daily|phase|security|release)-reviews|decision-log"
                           r"|\.claude\b[^\n]*\s-(delete|exec)|-path\s+\S*audits"
                           r"|(^|[\s;&|(`'\"=])\.claude/?(?=[\s;&|)`'\"]|$)", re.I)
BASH_WRITE = re.compile(
    r"(^|[\s;&|(`])(rm|mv|cp|dd|truncate|tee|shred|unlink|install|ln)\s"
    r"|sed\s+(-[a-zA-Z]*i|--in-place)"
    r"|perl\s+-[a-zA-Z]*i"
    r"|>>?(?!>)\s*(?!/dev/null\b|&[12]\b|>)\S"
    r"|git\s+(rm|mv|checkout|restore|reset|clean|stash|filter-branch|filter-repo|apply)\b"
    r"|open\([^)]*['\"][wa]"
    r"|write_text|write_bytes|unlink\(|os\.remove|os\.truncate|shutil\."
    r"|\s-delete\b|\s-exec(dir)?\s"
    r"|(^|[\s;&|(`])(rsync|tar|patch|chmod|chown|ex|ed|xargs|sponge|vim?)\s|\s-i\s*inplace\b"
)
SANCTIONED = re.compile(r"^\s*python3?\s+(\./)?scripts/audit/audit_chain\.py\s+(append|verify|status)\b[^;&|<>`$()\n\r]*$")


def _rel(path: Path, cwd: Path) -> Path | None:
    if not path.is_absolute():
        path = cwd / path
    try:
        return path.resolve().relative_to(ROOT)
    except ValueError:
        return None


def decide_file(payload: dict, root: Path = ROOT) -> tuple[int, str]:
    tin = payload.get("tool_input") or {}
    fp = tin.get("file_path") or tin.get("notebook_path")
    if not fp:
        return 0, ""
    cwd = Path(payload.get("cwd") or root)
    path = Path(fp) if Path(fp).is_absolute() else cwd / fp
    try:
        rel = path.resolve().relative_to(root.resolve())
    except ValueError:
        return 0, ""
    if audit_chain.AUDIT_DIR_REL.as_posix().lower() not in {p.as_posix().lower() for p in rel.parents}:
        return 0, ""
    if rel.name.lower() == audit_chain.CHAIN_NAME:
        return 2, "chain.jsonl is append-only; use scripts/audit/audit_chain.py append"
    try:
        sealed = audit_chain.sealed_paths(root)
    except audit_chain.ChainError as e:
        return 2, f"audit chain unreadable ({e}); refusing writes under .claude/audits until it is repaired"
    if rel.as_posix().lower() in {s.lower() for s in sealed}:  # case-insensitive filesystems (macOS)
        return 2, (f"{rel.as_posix()} is a sealed audit record and cannot be modified. "
                   "Record a correction as a new audit file that references the original audit_id.")
    return 0, ""


def decide_bash(payload: dict) -> tuple[int, str]:
    cmd = (payload.get("tool_input") or {}).get("command") or ""
    if not AUDIT_MENTION.search(cmd):
        return 0, ""
    if SANCTIONED.match(cmd):
        return 0, ""
    if "audit_chain.py" in cmd:
        return 2, ("Only the repository's own `python3 scripts/audit/audit_chain.py append|verify|status …` "
                   "may be run against the audit trail, as a single command.")
    if BASH_WRITE.search(cmd):
        return 2, ("This command appears to modify the audit trail (.claude/audits). Sealed records and "
                   "chain.jsonl are append-only: write new records with the Write tool and seal them with "
                   "`python3 scripts/audit/audit_chain.py append <file>`.")
    return 0, ""


def decide(payload: dict, root: Path = ROOT) -> tuple[int, str]:
    try:
        return _decide(payload, root)
    except Exception as e:  # noqa: BLE001 - any unexpected input must block, never fail open
        return 2, f"protect_audits: could not evaluate tool call ({type(e).__name__}: {e}); blocking to be safe"


def _decide(payload: dict, root: Path) -> tuple[int, str]:
    if not isinstance(payload, dict) or not isinstance(payload.get("tool_input") or {}, dict):
        raise TypeError("payload or tool_input is not an object")
    tool = payload.get("tool_name")
    if tool in WRITE_TOOLS:
        return decide_file(payload, root)
    if tool == "Bash":
        return decide_bash(payload)
    return 0, ""


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        print("protect_audits: malformed hook input; blocking to be safe", file=sys.stderr)
        return 2
    code, msg = decide(payload)
    if code:
        print(msg, file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())
