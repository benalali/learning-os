#!/usr/bin/env python3
"""Append-only, hash-chained audit trail for .claude/audits/.

Each sealed record gets one line in .claude/audits/chain.jsonl:
  {"seq", "path", "sha256", "prev", "entry_hash", "sealed_at"}
entry_hash = sha256 of the canonical JSON of (seq, path, sha256, prev, sealed_at).
`prev` is the previous line's entry_hash ("GENESIS" for the first).

verify (this file) detects, within one working tree: edited records,
deleted records whose chain line is still present, edited/reordered/removed
middle chain lines, and (with --strict) record files that were never sealed.

It CANNOT detect, on its own, removal of the newest record together with its
chain line, or a complete, consistent rewrite of the chain. Those are caught by
scripts/audit/check_append_only.py, which compares against git history (base
branch and every commit in a PR or push range) in CI. See
governance/AUDIT_GOVERNANCE.md §2 for the full list of controls and limits.

Usage:
  audit_chain.py append <record.md> [<record.md> ...]
  audit_chain.py verify [--strict]
  audit_chain.py status <record.md>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

AUDIT_DIR_REL = Path(".claude/audits")
CHAIN_NAME = "chain.jsonl"
GENESIS = "GENESIS"
# Files in the audit tree that are not records and are allowed to change.
NON_RECORD_NAMES = {CHAIN_NAME, "INDEX.md", "README.md", ".gitkeep"}


class ChainError(Exception):
    pass


def repo_root(start: Path | None = None) -> Path:
    p = (start or Path.cwd()).resolve()
    for cand in [p, *p.parents]:
        if (cand / AUDIT_DIR_REL).is_dir():
            return cand
    raise ChainError(f"no {AUDIT_DIR_REL} directory found above {p}")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def entry_hash(seq: int, path: str, digest: str, prev: str, sealed_at: str) -> str:
    canon = json.dumps(
        {"seq": seq, "path": path, "sha256": digest, "prev": prev, "sealed_at": sealed_at},
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(canon.encode()).hexdigest()


def load_chain(root: Path) -> list[dict]:
    chain_path = root / AUDIT_DIR_REL / CHAIN_NAME
    if not chain_path.exists():
        return []
    entries = []
    for n, line in enumerate(chain_path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            entries.append(json.loads(line))
        except json.JSONDecodeError as e:
            raise ChainError(f"chain line {n} is not valid JSON: {e}") from e
    return entries


def is_record(rel: Path) -> bool:
    return rel.name not in NON_RECORD_NAMES and rel.suffix in {".md", ".json", ".yaml", ".yml"}


def to_rel(root: Path, path: Path) -> str:
    abs_path = path if path.is_absolute() else (Path.cwd() / path)
    abs_path = abs_path.resolve()
    try:
        rel = abs_path.relative_to(root)
    except ValueError as e:
        raise ChainError(f"{path} is outside the repository") from e
    if AUDIT_DIR_REL not in rel.parents:
        raise ChainError(f"{rel} is not under {AUDIT_DIR_REL}")
    if not is_record(rel):
        raise ChainError(f"{rel} is not an audit record file")
    return rel.as_posix()


def sealed_paths(root: Path) -> set[str]:
    return {e["path"] for e in load_chain(root)}


def append(root: Path, paths: list[Path], now: str | None = None) -> list[dict]:
    chain = load_chain(root)
    already = {e["path"] for e in chain}
    prev = chain[-1]["entry_hash"] if chain else GENESIS
    seq = (chain[-1]["seq"] + 1) if chain else 1
    new = []
    for p in paths:
        rel = to_rel(root, p)
        if rel in already:
            raise ChainError(f"{rel} is already sealed; record a correction as a new file")
        full = root / rel
        if not full.is_file():
            raise ChainError(f"{rel} does not exist")
        digest = sha256_file(full)
        sealed_at = now or datetime.now(timezone.utc).replace(microsecond=0).isoformat()
        eh = entry_hash(seq, rel, digest, prev, sealed_at)
        entry = {"seq": seq, "path": rel, "sha256": digest, "prev": prev, "entry_hash": eh, "sealed_at": sealed_at}
        new.append(entry)
        already.add(rel)
        prev, seq = eh, seq + 1
    chain_path = root / AUDIT_DIR_REL / CHAIN_NAME
    existing = chain_path.read_bytes() if chain_path.exists() else b""
    if existing and not existing.endswith(b"\n"):
        existing += b"\n"
    addition = "".join(json.dumps(e, sort_keys=True, ensure_ascii=False) + "\n" for e in new).encode()
    tmp = chain_path.with_suffix(".jsonl.tmp")
    tmp.write_bytes(existing + addition)
    os.replace(tmp, chain_path)  # atomic on POSIX: readers see old or new chain, never a partial one
    return new


def verify(root: Path, strict: bool = False) -> list[str]:
    """Return a list of problems (empty list = chain intact)."""
    problems: list[str] = []
    try:
        chain = load_chain(root)
    except ChainError as e:
        return [str(e)]
    prev = GENESIS
    seen: set[str] = set()
    for i, e in enumerate(chain, 1):
        missing = {"seq", "path", "sha256", "prev", "entry_hash", "sealed_at"} - e.keys()
        if missing:
            problems.append(f"entry {i}: missing fields {sorted(missing)}")
            continue
        if type(e["seq"]) is not int or not all(isinstance(e[k], str) for k in ("path", "sha256", "prev", "entry_hash", "sealed_at")):
            problems.append(f"entry {i}: field types invalid")
            continue
        rel_path = Path(e["path"])
        if rel_path.is_absolute() or ".." in rel_path.parts or AUDIT_DIR_REL not in rel_path.parents:
            problems.append(f"entry {i}: path {e['path']!r} is outside {AUDIT_DIR_REL}")
            continue
        if e["seq"] != i:
            problems.append(f"entry {i}: seq is {e['seq']} (expected {i}); lines removed or reordered")
        if e["prev"] != prev:
            problems.append(f"entry {i} ({e['path']}): prev hash does not match previous entry; chain broken")
        expected = entry_hash(e["seq"], e["path"], e["sha256"], e["prev"], e["sealed_at"])
        if e["entry_hash"] != expected:
            problems.append(f"entry {i} ({e['path']}): entry_hash invalid; chain line was edited")
        if e["path"] in seen:
            problems.append(f"entry {i}: {e['path']} sealed twice")
        seen.add(e["path"])
        full = root / e["path"]
        if not full.is_file():
            problems.append(f"{e['path']}: sealed record was deleted")
        elif sha256_file(full) != e["sha256"]:
            problems.append(f"{e['path']}: content changed after sealing")
        prev = e["entry_hash"]
    if strict:
        audit_dir = root / AUDIT_DIR_REL
        for f in sorted(audit_dir.rglob("*")):
            if f.is_file():
                rel = f.relative_to(root)
                if is_record(rel) and rel.as_posix() not in seen:
                    problems.append(f"{rel.as_posix()}: record not sealed (run audit_chain.py append)")
    return problems


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("append")
    a.add_argument("files", nargs="+", type=Path)
    v = sub.add_parser("verify")
    v.add_argument("--strict", action="store_true")
    s = sub.add_parser("status")
    s.add_argument("file", type=Path)
    args = ap.parse_args(argv)
    try:
        root = repo_root()
        if args.cmd == "append":
            for e in append(root, args.files):
                print(f"sealed #{e['seq']} {e['path']} {e['entry_hash'][:12]}")
            return 0
        if args.cmd == "verify":
            problems = verify(root, strict=args.strict)
            if problems:
                print("AUDIT CHAIN: FAIL", file=sys.stderr)
                for p in problems:
                    print(f"  - {p}", file=sys.stderr)
                return 1
            print(f"AUDIT CHAIN: OK ({len(load_chain(root))} sealed records)")
            return 0
        if args.cmd == "status":
            rel = to_rel(root, args.file)
            print("sealed" if rel in sealed_paths(root) else "unsealed")
            return 0
    except ChainError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    sys.exit(main())
