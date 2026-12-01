#!/usr/bin/env python3
"""Injected-violation demo (T-006): prove that each governance control catches its violation.

Clones the current HEAD into a fresh temporary directory (never an existing one), injects
four violations, runs the matching check and asserts the expected exit code. Exits 1 if any
control fails to react as expected, so it can be used as an end-to-end check.

Usage: inject_violations.py            (prints results; the temp clone is removed afterwards)
       inject_violations.py --keep     (keeps the temp clone and prints its path)
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SRC = Path(__file__).resolve().parents[2]
ENV = {**os.environ, "GIT_AUTHOR_NAME": "demo", "GIT_AUTHOR_EMAIL": "demo@example.invalid",
       "GIT_COMMITTER_NAME": "demo", "GIT_COMMITTER_EMAIL": "demo@example.invalid"}


def git(d: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=d, check=True, capture_output=True, text=True, env=ENV).stdout.strip()


def case(d: Path, label: str, expected: int, needle: str, *cmd: str) -> bool:
    """Pass only if the exit code matches AND the output names the expected reason (needle)."""
    r = subprocess.run(list(cmd), cwd=d, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip()
    ok = r.returncode == expected and needle in out
    print(f"### {label}: exit {r.returncode} (expected {expected}, reason {needle!r}) {'OK' if ok else 'UNEXPECTED'}")
    print(out + "\n")
    return ok


def run(d: Path) -> bool:
    head = git(SRC, "rev-parse", "HEAD")
    subprocess.run(["git", "clone", "-q", "--no-local", str(SRC), str(d)], check=True)
    git(d, "checkout", "-q", "--detach", head)
    print(f"(clone of {head[:7]})\n")
    audits = d / ".claude" / "audits"
    chain = audits / "chain.jsonl"
    results = []

    # 1. Edit a sealed record.
    rec = audits / "task-reviews" / "AUD-TASK-0001.md"
    orig = rec.read_text()
    rec.write_text(orig.replace("verdict: FAIL", "verdict: PASS", 1))
    results.append(case(d, "1 edit sealed verdict FAIL->PASS", 1, "AUD-TASK-0001", sys.executable, "scripts/audit/audit_chain.py", "verify", "--strict"))
    rec.write_text(orig)

    # 2. On a PR branch, drop the newest record and its chain line; test it as GitHub does (merge commit).
    git(d, "checkout", "-q", "-b", "pr")
    lines = chain.read_text().splitlines(keepends=True)
    (d / json.loads(lines[-1])["path"]).unlink()
    chain.write_text("".join(lines[:-1]))
    git(d, "commit", "-qam", "quietly drop newest record")
    git(d, "checkout", "-q", "--detach", head)
    git(d, "merge", "-q", "--no-ff", "-m", "test merge", "pr")
    results.append(case(d, "2a in-tree verify on the merge commit (documented blind spot)", 0,
                        "AUDIT CHAIN: OK", sys.executable, "scripts/audit/audit_chain.py", "verify", "--strict"))
    results.append(case(d, "2b git-anchored check, merge commit vs base", 1, "AUDIT APPEND-ONLY CHECK: FAIL", sys.executable, "scripts/audit/check_append_only.py", head))
    git(d, "checkout", "-q", head)

    # 3. Seal a newer FAIL for T-004, cite it, and mark T-004 Completed: only the verdict rule may fire.
    fail = audits / "task-reviews" / "AUD-TASK-9999.md"
    fail.write_text("---\naudit_id: AUD-TASK-9999\ndate: 2026-12-01\ngate: A\nscope: demo\n"
                    "reviewer: code-quality-auditor\nimplementer: demo-implementer\ncommit: " + head + "\n"
                    "branch: demo\npr: 0\nrequirements: [T-004]\nfiles_examined: [demo]\n"
                    "tests_executed: [demo]\nverdict: FAIL\n---\n\nDemo record.\n")
    subprocess.run([sys.executable, "scripts/audit/audit_chain.py", "append", str(fail.relative_to(d))],
                   cwd=d, check=True, capture_output=True)
    board = d / "project-management" / "TASK_BOARD.md"
    text = board.read_text()
    row = next(ln for ln in text.splitlines() if ln.startswith("| T-004 |"))
    cells = row.split(" | ")
    cells[5] = "Completed"
    cells[-1] = "AUD-TASK-9999 |"
    board.write_text(text.replace(row, " | ".join(cells), 1))
    results.append(case(d, "3 T-004 marked Completed while its newest audit is FAIL", 1,
                        "newest audit AUD-TASK-9999 by code-quality-auditor for it has verdict FAIL",
                        sys.executable, "scripts/check_project.py"))
    board.write_text(text)

    # 4. Course material added, then removed (still in public history).
    (d / "lecture.pdf").write_bytes(b"%PDF")
    git(d, "add", "-f", "lecture.pdf")
    git(d, "commit", "-qm", "add pdf")
    git(d, "rm", "-q", "lecture.pdf")
    git(d, "commit", "-qm", "remove pdf")
    results.append(case(d, "4 PDF added then removed, range scan", 1, "lecture.pdf", sys.executable, "scripts/check_project.py", "--since", head))
    return all(results)


def main(argv: list[str]) -> int:
    keep = argv == ["--keep"]
    if argv and not keep:
        print(__doc__, file=sys.stderr)
        return 2
    tmp = Path(tempfile.mkdtemp(prefix="inject-violations-"))
    try:
        ok = run(tmp / "repo")
    finally:
        if keep:
            print(f"clone kept at {tmp / 'repo'}")
        else:
            shutil.rmtree(tmp)  # only ever the directory this script just created
    print("DEMO: all controls reacted as expected" if ok else "DEMO: FAIL – a control did not react as expected")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
