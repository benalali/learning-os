#!/usr/bin/env python3
"""Deterministic project-governance checks (run in CI and by /daily-audit).

1. Required planning and governance files exist and are non-empty.
2. TASK_BOARD.md: one well-formed table, valid statuses and IDs, no duplicates,
   known dependencies, and the Completed rule:
     - at least one cited audit record lists the task ID in `requirements`;
     - the newest cited record for the task has verdict PASS or CONDITIONAL PASS;
     - a CONDITIONAL PASS must be referenced in governance/AUDIT_FINDINGS.md.
3. Every file in the review directories is a valid audit record: all mandatory
   front-matter fields (AUDIT_POLICY §2), a valid verdict, unique audit_id,
   reviewer different from implementer (case-insensitive).
4. Data-safety guard: no tracked files with extensions or names that indicate
   personal learning data or third-party course material, and no large files
   (SECURITY.md, ADR-007).
"""
from __future__ import annotations

import re
import subprocess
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
APPROVING = {"PASS", "CONDITIONAL PASS"}
REQUIRED_FM = ["audit_id", "date", "gate", "scope", "reviewer", "implementer", "commit", "branch", "pr",
               "requirements", "files_examined", "tests_executed", "verdict"]
REVIEW_DIRS = ["task-reviews", "daily-reviews", "phase-reviews", "security-reviews", "release-reviews"]
AUDIT_ID_RE = re.compile(r"AUD-(TASK|DAY|PHASE|SEC|REL)-\d{4}")
TASK_COLS = ["ID", "Description", "Priority", "Dependencies", "Agent", "Status",
             "Acceptance criteria", "Verification"]
FORBIDDEN_EXT = {".pdf", ".heic", ".heif", ".jpg", ".jpeg", ".png", ".note", ".mp4", ".mov", ".m4a", ".docx", ".pptx", ".xlsx"}
FORBIDDEN_NAMES = {"courses.json", "קורסים.json", "מעקב שליטה בחומר.md"}
ALLOWED_ASSET_PREFIXES = ("docs/assets/",)
MAX_BYTES = 1_000_000


def split_row(line: str) -> list[str]:
    cells, cur, i, s = [], [], 0, line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    while i < len(s):
        if s[i] == "\\" and i + 1 < len(s) and s[i + 1] == "|":
            cur.append("|")
            i += 2
            continue
        if s[i] == "|":
            cells.append("".join(cur).strip())
            cur = []
        else:
            cur.append(s[i])
        i += 1
    cells.append("".join(cur).strip())
    return cells


def parse_task_table(md: str) -> tuple[list[str], list[list[str]]]:
    """Return header and rows of the first table whose header starts with '| ID |'."""
    lines = md.splitlines()
    for i, ln in enumerate(lines):
        if ln.strip().startswith("|") and split_row(ln)[:1] == ["ID"]:
            header = split_row(ln)
            rows = []
            for body in lines[i + 2:]:
                if not body.strip().startswith("|"):
                    break
                rows.append(split_row(body))
            return header, rows
    return [], []


def front_matter(text: str) -> dict[str, str]:
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    if not m:
        return {}
    fm: dict[str, str] = {}
    key = None
    for line in m.group(1).splitlines():
        if line and not line.startswith((" ", "\t", "-")) and ":" in line:
            k, v = line.split(":", 1)
            key = k.strip()
            v = v.strip()
            if not (v.startswith('"') or v.startswith("'")):
                v = v.split(" #", 1)[0].strip()
            fm[key] = v.strip("\"'")
        elif key and line.strip():
            fm[key] = (fm.get(key, "") + " " + line.strip()).strip()  # block list items count as a value
    return fm


def audit_records(root: Path) -> tuple[dict[str, tuple[Path, dict]], list[str]]:
    out: dict[str, tuple[Path, dict]] = {}
    errs: list[str] = []
    for d in REVIEW_DIRS:
        base = root / ".claude/audits" / d
        if not base.is_dir():
            continue
        for f in sorted(base.rglob("*")):
            if not f.is_file() or f.name in {".gitkeep", "README.md"}:
                continue
            rel = f.relative_to(root)
            fm = front_matter(f.read_text(encoding="utf-8"))
            aid = fm.get("audit_id", "")
            if not aid:
                errs.append(f"{rel}: not a valid audit record (missing front matter / audit_id)")
                continue
            if not AUDIT_ID_RE.fullmatch(aid):
                errs.append(f"{rel}: audit_id '{aid}' does not match AUD-{{TASK|DAY|PHASE|SEC|REL}}-NNNN")
            if aid in out:
                errs.append(f"{rel}: duplicate audit_id {aid} (also in {out[aid][0].relative_to(root)})")
                continue
            out[aid] = (f, fm)
    return out, errs


def norm(name: str) -> str:
    return re.sub(r"\s+", " ", name.strip().lower())


def tracked_files(root: Path) -> list[str]:
    try:
        res = subprocess.run(["git", "ls-files", "-z"], cwd=root, capture_output=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return []
    return [p for p in res.stdout.decode().split("\0") if p]


def check(root: Path) -> list[str]:
    errs: list[str] = []
    for rel in REQUIRED:
        p = root / rel
        if not p.is_file() or not p.read_text(encoding="utf-8").strip():
            errs.append(f"missing or empty required file: {rel}")

    records, rec_errs = audit_records(root)
    errs += rec_errs
    for aid, (f, fm) in records.items():
        rel = f.relative_to(root)
        for k in REQUIRED_FM:
            if not fm.get(k):
                errs.append(f"{rel}: front matter missing '{k}'")
        if fm.get("verdict") and fm["verdict"] not in VERDICTS:
            errs.append(f"{rel}: invalid verdict '{fm['verdict']}'")
        if fm.get("reviewer") and fm.get("implementer") and norm(fm["reviewer"]) in norm(fm["implementer"]):
            errs.append(f"{rel}: reviewer '{fm['reviewer']}' is (part of) the implementer; self-approval forbidden")

    findings_path = root / "governance/AUDIT_FINDINGS.md"
    findings = findings_path.read_text(encoding="utf-8") if findings_path.is_file() else ""

    tb = root / "project-management/TASK_BOARD.md"
    if tb.is_file():
        header, body = parse_task_table(tb.read_text(encoding="utf-8"))
        if header != TASK_COLS:
            errs.append(f"TASK_BOARD header must be {TASK_COLS}, got {header}")
        elif not body:
            errs.append("TASK_BOARD: no task rows")
        else:
            ids = [r[0] for r in body]
            dupes = {i for i in ids if ids.count(i) > 1}
            if dupes:
                errs.append(f"TASK_BOARD: duplicate task IDs {sorted(dupes)}")
            known = set(ids)
            for r in body:
                if len(r) != len(TASK_COLS):
                    errs.append(f"TASK_BOARD: malformed row {r[:1]} ({len(r)} cells)")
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
                    errs += completed_rule(tid, verification, records, findings)
    for path in tracked_files(root):
        p = Path(path)
        if path.startswith(ALLOWED_ASSET_PREFIXES):
            continue
        if p.suffix.lower() in FORBIDDEN_EXT or p.name in FORBIDDEN_NAMES:
            errs.append(f"data-safety: tracked file '{path}' looks like personal data or course material (SECURITY.md)")
        elif (root / p).is_file() and (root / p).stat().st_size > MAX_BYTES:
            errs.append(f"data-safety: tracked file '{path}' is larger than {MAX_BYTES} bytes")
    return errs


def completed_rule(tid: str, verification: str, records: dict, findings: str) -> list[str]:
    cited = [c for c in dict.fromkeys(m.group(0) for m in AUDIT_ID_RE.finditer(verification)) if c in records]
    relevant = [c for c in cited if re.search(rf"\b{re.escape(tid)}\b", records[c][1].get("requirements", ""))]
    if not relevant:
        return [f"{tid}: Completed without a cited audit record whose requirements include {tid}"]
    newest = max(relevant, key=lambda c: (records[c][1].get("date", ""), int(c[-4:])))
    verdict = records[newest][1].get("verdict")
    if verdict not in APPROVING:
        return [f"{tid}: Completed but newest cited audit {newest} has verdict {verdict}"]
    if verdict == "CONDITIONAL PASS" and newest not in findings:
        return [f"{tid}: CONDITIONAL PASS {newest} has no entries in governance/AUDIT_FINDINGS.md"]
    return []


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
