#!/usr/bin/env python3
"""Claude Code SessionStart hook: print the resume context.

Stdout is added to the new session's context. Keeps it short: the current
NEXT_ACTION, branch/status, and audit-chain health. The full procedure is the
/session-start skill.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/audit"))
import audit_chain  # noqa: E402


def git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:  # noqa: BLE001
        return "(git unavailable)"


def main() -> int:
    print("== Learning OS — resume context ==")
    print(f"Branch: {git('rev-parse', '--abbrev-ref', 'HEAD')} @ {git('rev-parse', '--short', 'HEAD')}")
    status = git("status", "--short")
    print("Working tree: " + ("clean" if not status else f"{len(status.splitlines())} changed paths"))
    try:
        problems = audit_chain.verify(ROOT)
        print("Audit chain: " + ("OK" if not problems else f"FAIL ({len(problems)} problems) — fix before any work"))
    except Exception as e:  # noqa: BLE001
        print(f"Audit chain: could not verify ({e})")
    na = ROOT / "project-management/NEXT_ACTION.md"
    if na.exists():
        print("\n" + na.read_text(encoding="utf-8")[:4000])
    print("\nRun the /session-start skill before starting work.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
