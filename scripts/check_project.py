#!/usr/bin/env python3
"""Deterministic project-governance checks (run in CI and by /daily-audit).

1. Required planning and governance files exist and are non-empty.
2. TASK_BOARD.md: valid statuses, unique IDs, known dependencies,
   and every Completed task cites an existing audit record whose verdict is
   PASS or CONDITIONAL PASS.
3. Every audit record has the mandatory front-matter fields, a valid verdict,
   and reviewer != implementer.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

REQUIRED = [
    "CLAUDE.md", "README.md", "CONTRIBUTING.md", "SECURITY.md", "CHANGELOG.md", ".env.example",
    *[f"project-management/{n}.md" for n in (
        "MASTER_PLAN", "PRODUCT_REQUIREMENTS", "TECHNICAL_ARCHITECTURE", "EXECUTION_PLAN", "TASK_BOARD",
        "DAILY_LOG", "DECISIONS", "RISKS", "QUALITY_REPORT", "NEXT_ACTION", "RELEASE_PLAN")],
    *[f"governance/{n}.md" for n in (
        "AUDIT_GOVERNANCE", "AUDIT_COUNCIL", "AUDIT_POLICY", "AUDIT_SKILL_REGISTRY", "AUDIT_FINDINGS",
        "AUDIT_METRICS", "DECISION_LOG")],
]
STATUSES = {"Backlog", "Ready", "In Progress", "Blocked", "In Review", "Completed"}
VERDICTS = {"PASS", "CONDITIONAL PASS", "FAIL", "INCOMPLETE"}
REQUIRED_FM = ["audit_id", "date", "gate", "scope", "reviewer", "implementer", "commit", "verdict"]
TASK_COLS = ["ID", "Description", "Priority", "Dependencies", "Agent", "Status",
             "Acceptance criteria", "Verification"]


def parse_table(md: str) -> tuple[list[str], list[list[str]]]:
    rows = [ln for ln in md.splitlines() if ln.strip().startswith("|")]
    if len(rows) < 2:
        return [], []
    split = lambda ln: [c.strip() for c in ln.strip().strip("|").split("|")]  # noqa: E731
    header = split(rows[0])
    body = [split(r) for r in rows[2:]]
    return header, body


def front_matter(text: str) -> dict[str, str]:
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    if not m:
        return {}
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            fm[k.strip()] = v.split("#", 1)[0].strip().strip('"')
    return fm


def audit_records(root: Path) -> dict[str, tuple[Path, dict]]:
    out = {}
    for f in (root / ".claude/audits").rglob("*.md"):
        if f.name in {"INDEX.md", "README.md"}:
            continue
        fm = front_matter(f.read_text(encoding="utf-8"))
        if fm.get("audit_id"):
            out[fm["audit_id"]] = (f, fm)
    return out


def check(root: Path) -> list[str]:
    errs: list[str] = []
    for rel in REQUIRED:
        p = root / rel
        if not p.is_file() or not p.read_text(encoding="utf-8").strip():
            errs.append(f"missing or empty required file: {rel}")

    records = audit_records(root)
    for aid, (f, fm) in records.items():
        rel = f.relative_to(root)
        for k in REQUIRED_FM:
            if not fm.get(k):
                errs.append(f"{rel}: front matter missing '{k}'")
        if fm.get("verdict") and fm["verdict"] not in VERDICTS:
            errs.append(f"{rel}: invalid verdict '{fm['verdict']}'")
        if fm.get("reviewer") and fm.get("reviewer") == fm.get("implementer"):
            errs.append(f"{rel}: reviewer and implementer are the same ({fm['reviewer']}); self-approval forbidden")

    tb = root / "project-management/TASK_BOARD.md"
    if tb.is_file():
        header, body = parse_table(tb.read_text(encoding="utf-8"))
        if header != TASK_COLS:
            errs.append(f"TASK_BOARD header must be {TASK_COLS}, got {header}")
        else:
            ids = [r[0] for r in body if len(r) == len(TASK_COLS)]
            if len(ids) != len(set(ids)):
                errs.append("TASK_BOARD: duplicate task IDs")
            known = set(ids)
            for r in body:
                if len(r) != len(TASK_COLS):
                    errs.append(f"TASK_BOARD: malformed row {r[:1]}")
                    continue
                tid, deps, status, verification = r[0], r[3], r[5], r[7]
                if not re.fullmatch(r"T-\d{3}", tid):
                    errs.append(f"TASK_BOARD: bad task ID '{tid}'")
                if status not in STATUSES:
                    errs.append(f"{tid}: invalid status '{status}'")
                for d in re.findall(r"T-\d{3}", deps):
                    if d not in known:
                        errs.append(f"{tid}: unknown dependency {d}")
                if status == "Completed":
                    cited = re.findall(r"AUD-[A-Z]+-\d{4}", verification)
                    ok = [c for c in cited if c in records and records[c][1].get("verdict") in {"PASS", "CONDITIONAL PASS"}]
                    if not ok:
                        errs.append(f"{tid}: Completed without a cited PASS/CONDITIONAL PASS audit record")
    return errs


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    errs = check(root)
    if errs:
        print("PROJECT CHECK: FAIL", file=sys.stderr)
        for e in errs:
            print(f"  - {e}", file=sys.stderr)
        return 1
    print("PROJECT CHECK: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
