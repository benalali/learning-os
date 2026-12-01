#!/usr/bin/env python3
"""Git-anchored append-only check for the audit trail (CI control).

For a range BASE..HEAD it checks every commit in the range against each of its
parents (all parents, not only the first, so a PR merged or tested as a merge
commit is still walked commit by commit), plus the direct BASE→HEAD comparison:

  * chain.jsonl in the newer commit must start with the exact bytes of
    chain.jsonl in the older commit (lines may only be appended);
  * every audit record that existed in the older commit must exist, unchanged,
    in the newer commit (no edit, delete or rename).

This catches what in-tree verification cannot: deleting the newest record with
its chain line, or rewriting the whole chain consistently — as long as the
earlier state was ever pushed and is in the range (PR base or push "before").
If BASE is not an ancestor of HEAD (force-push / history rewrite), the direct
comparison still applies, so audit history cannot be dropped silently.

Usage: check_append_only.py BASE [HEAD]     (HEAD defaults to HEAD)
       BASE may be empty or all zeros (new branch) → only HEAD's own history
       back to the root is checked.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

AUDIT_PREFIX = ".claude/audits/"
CHAIN = AUDIT_PREFIX + "chain.jsonl"
NON_RECORD = {"INDEX.md", "README.md", ".gitkeep"}
RECORD_SUFFIXES = (".md", ".json", ".yaml", ".yml")


def git(root: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, check=check)


def tree_files(root: Path, rev: str) -> dict[str, str]:
    """path -> blob sha for audit files at rev."""
    out = git(root, "ls-tree", "-r", rev, "--", AUDIT_PREFIX).stdout.decode()
    files = {}
    for line in out.splitlines():
        meta, path = line.split("\t", 1)
        files[path] = meta.split()[2]
    return files


def blob(root: Path, sha: str) -> bytes:
    return git(root, "cat-file", "blob", sha).stdout


def is_record(path: str) -> bool:
    name = path.rsplit("/", 1)[-1]
    return path != CHAIN and name not in NON_RECORD and path.endswith(RECORD_SUFFIXES)


def compare(root: Path, old: str, new: str) -> list[str]:
    a, b = tree_files(root, old), tree_files(root, new)
    problems = []
    if CHAIN in a:
        old_chain = blob(root, a[CHAIN])
        new_chain = blob(root, b[CHAIN]) if CHAIN in b else None
        if new_chain is None:
            problems.append(f"{old[:10]}→{new[:10]}: chain.jsonl deleted")
        elif not new_chain.startswith(old_chain):
            problems.append(f"{old[:10]}→{new[:10]}: chain.jsonl is not an append-only extension (lines edited, removed or reordered)")
    for path, sha in a.items():
        if not is_record(path):
            continue
        if path not in b:
            problems.append(f"{old[:10]}→{new[:10]}: audit record deleted or renamed: {path}")
        elif b[path] != sha:
            problems.append(f"{old[:10]}→{new[:10]}: audit record modified: {path}")
    return problems


def is_null(rev: str) -> bool:
    return not rev or set(rev) == {"0"}


def parent_pairs(root: Path, rev_range: list[str]) -> list[tuple[str, str]]:
    """(parent, commit) for every commit in the range and every one of its parents."""
    out = git(root, "rev-list", "--reverse", "--parents", *rev_range).stdout.decode().splitlines()
    pairs = []
    for line in out:
        commit, *parents = line.split()
        pairs += [(p, commit) for p in parents]
    return pairs


def check(root: Path, base: str, head: str = "HEAD") -> list[str]:
    head = git(root, "rev-parse", head).stdout.decode().strip()
    if is_null(base):
        pairs = parent_pairs(root, [head])
        direct = []
    else:
        base = git(root, "rev-parse", "--verify", f"{base}^{{commit}}").stdout.decode().strip()
        pairs = parent_pairs(root, [f"{base}..{head}"])
        direct = [(base, head)]
    problems: list[str] = []
    for old, new in pairs + direct:
        for p in compare(root, old, new):
            if p not in problems:
                problems.append(p)
    return problems


def main(argv: list[str]) -> int:
    if not argv or len(argv) > 2:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        root = Path(git(Path.cwd(), "rev-parse", "--show-toplevel").stdout.decode().strip())
        problems = check(root, argv[0], argv[1] if len(argv) == 2 else "HEAD")
    except subprocess.CalledProcessError as e:
        err = (e.stderr or b"").decode().strip()
        print(f"AUDIT APPEND-ONLY CHECK: FAIL\n  - git failed ({' '.join(map(str, e.cmd))}): {err}", file=sys.stderr)
        return 1
    if problems:
        print("AUDIT APPEND-ONLY CHECK: FAIL", file=sys.stderr)
        for p in problems:
            print(f"  - {p}", file=sys.stderr)
        return 1
    print("AUDIT APPEND-ONLY CHECK: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
