"""Tests for the audit chain, the protective hook and the project checks."""
from __future__ import annotations

import io
import json
import shutil
import sys
import tempfile
import textwrap
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/audit"))
sys.path.insert(0, str(ROOT / "scripts/hooks"))
sys.path.insert(0, str(ROOT / "scripts"))

import audit_chain  # noqa: E402
import check_project  # noqa: E402
import protect_audits  # noqa: E402

RECORD = textwrap.dedent("""\
    ---
    audit_id: AUD-TASK-0001
    date: 2026-12-01
    gate: A
    scope: "test"
    reviewer: code-quality-auditor
    implementer: backend-engineer
    commit: abc123
    verdict: PASS
    ---
    body
    """)


class TempRepo:
    def __enter__(self) -> Path:
        self.dir = Path(tempfile.mkdtemp())
        (self.dir / ".claude/audits/task-reviews").mkdir(parents=True)
        return self.dir

    def __exit__(self, *exc) -> None:
        shutil.rmtree(self.dir)


def write(root: Path, rel: str, text: str) -> Path:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


class AuditChainTests(unittest.TestCase):
    def test_empty_chain_verifies(self):
        with TempRepo() as r:
            self.assertEqual(audit_chain.verify(r), [])

    def test_append_and_verify(self):
        with TempRepo() as r:
            a = write(r, ".claude/audits/task-reviews/A.md", "one")
            b = write(r, ".claude/audits/task-reviews/B.md", "two")
            audit_chain.append(r, [a], now="2026-12-01T00:00:00+00:00")
            audit_chain.append(r, [b], now="2026-12-01T00:00:01+00:00")
            chain = audit_chain.load_chain(r)
            self.assertEqual([e["seq"] for e in chain], [1, 2])
            self.assertEqual(chain[0]["prev"], audit_chain.GENESIS)
            self.assertEqual(chain[1]["prev"], chain[0]["entry_hash"])
            self.assertEqual(audit_chain.verify(r, strict=True), [])

    def test_detects_edited_record(self):
        with TempRepo() as r:
            a = write(r, ".claude/audits/task-reviews/A.md", "verdict: FAIL")
            audit_chain.append(r, [a])
            a.write_text("verdict: PASS", encoding="utf-8")
            problems = audit_chain.verify(r)
            self.assertTrue(any("content changed" in p for p in problems), problems)

    def test_detects_deleted_record(self):
        with TempRepo() as r:
            a = write(r, ".claude/audits/task-reviews/A.md", "x")
            audit_chain.append(r, [a])
            a.unlink()
            self.assertTrue(any("deleted" in p for p in audit_chain.verify(r)))

    def test_detects_edited_chain_line(self):
        with TempRepo() as r:
            a = write(r, ".claude/audits/task-reviews/A.md", "x")
            audit_chain.append(r, [a])
            cp = r / ".claude/audits/chain.jsonl"
            entry = json.loads(cp.read_text())
            entry["sha256"] = "0" * 64
            cp.write_text(json.dumps(entry) + "\n")
            problems = audit_chain.verify(r)
            self.assertTrue(any("entry_hash invalid" in p for p in problems), problems)

    def test_detects_removed_chain_line(self):
        with TempRepo() as r:
            a = write(r, ".claude/audits/task-reviews/A.md", "x")
            b = write(r, ".claude/audits/task-reviews/B.md", "y")
            audit_chain.append(r, [a, b])
            cp = r / ".claude/audits/chain.jsonl"
            lines = cp.read_text().splitlines()
            cp.write_text(lines[1] + "\n")
            problems = audit_chain.verify(r, strict=True)
            self.assertTrue(any("chain broken" in p or "seq" in p for p in problems), problems)
            self.assertTrue(any("not sealed" in p for p in problems), problems)

    def test_rejects_double_seal_and_outside_paths(self):
        with TempRepo() as r:
            a = write(r, ".claude/audits/task-reviews/A.md", "x")
            audit_chain.append(r, [a])
            with self.assertRaises(audit_chain.ChainError):
                audit_chain.append(r, [a])
            other = write(r, "docs/x.md", "x")
            with self.assertRaises(audit_chain.ChainError):
                audit_chain.append(r, [other])
            index = write(r, ".claude/audits/INDEX.md", "index")
            with self.assertRaises(audit_chain.ChainError):
                audit_chain.append(r, [index])

    def test_strict_flags_unsealed(self):
        with TempRepo() as r:
            write(r, ".claude/audits/task-reviews/A.md", "x")
            self.assertEqual(audit_chain.verify(r), [])
            self.assertTrue(audit_chain.verify(r, strict=True))

    def test_cli_verify_exit_codes(self):
        with TempRepo() as r:
            a = write(r, ".claude/audits/task-reviews/A.md", "x")
            audit_chain.append(r, [a])
            cwd = Path.cwd()
            try:
                import os
                os.chdir(r)
                with redirect_stdout(io.StringIO()):
                    self.assertEqual(audit_chain.main(["verify", "--strict"]), 0)
                a.write_text("tampered")
                with redirect_stderr(io.StringIO()):
                    self.assertEqual(audit_chain.main(["verify"]), 1)
            finally:
                os.chdir(cwd)


class HookTests(unittest.TestCase):
    def payload(self, r: Path, tool: str, rel: str) -> dict:
        return {"tool_name": tool, "cwd": str(r), "tool_input": {"file_path": str(r / rel)}}

    def test_blocks_sealed_record_edit(self):
        with TempRepo() as r:
            a = write(r, ".claude/audits/task-reviews/A.md", "x")
            audit_chain.append(r, [a])
            code, msg = protect_audits.decide(self.payload(r, "Edit", ".claude/audits/task-reviews/A.md"), r)
            self.assertEqual(code, 2)
            self.assertIn("sealed", msg)

    def test_blocks_chain_write(self):
        with TempRepo() as r:
            code, _ = protect_audits.decide(self.payload(r, "Write", ".claude/audits/chain.jsonl"), r)
            self.assertEqual(code, 2)

    def test_allows_new_record_and_other_files_and_reads(self):
        with TempRepo() as r:
            self.assertEqual(protect_audits.decide(self.payload(r, "Write", ".claude/audits/task-reviews/NEW.md"), r)[0], 0)
            self.assertEqual(protect_audits.decide(self.payload(r, "Edit", "README.md"), r)[0], 0)
            a = write(r, ".claude/audits/task-reviews/A.md", "x")
            audit_chain.append(r, [a])
            self.assertEqual(protect_audits.decide(self.payload(r, "Read", ".claude/audits/task-reviews/A.md"), r)[0], 0)


class ProjectCheckTests(unittest.TestCase):
    def make_repo(self, r: Path, board_rows: str, record: str | None = RECORD) -> None:
        for rel in check_project.REQUIRED:
            write(r, rel, "content")
        header = "| " + " | ".join(check_project.TASK_COLS) + " |\n|" + "---|" * len(check_project.TASK_COLS) + "\n"
        write(r, "project-management/TASK_BOARD.md", header + board_rows)
        if record:
            write(r, ".claude/audits/task-reviews/AUD-TASK-0001.md", record)

    def test_valid_board_passes(self):
        with TempRepo() as r:
            self.make_repo(r, "| T-001 | d | P0 | — | a | Completed | c | AUD-TASK-0001 |\n"
                              "| T-002 | d | P1 | T-001 | a | Ready | c | — |\n")
            self.assertEqual(check_project.check(r), [])

    def test_completed_without_audit_fails(self):
        with TempRepo() as r:
            self.make_repo(r, "| T-001 | d | P0 | — | a | Completed | c | looks fine |\n")
            self.assertTrue(any("Completed without" in e for e in check_project.check(r)))

    def test_completed_with_failed_audit_fails(self):
        with TempRepo() as r:
            self.make_repo(r, "| T-001 | d | P0 | — | a | Completed | c | AUD-TASK-0001 |\n",
                           RECORD.replace("verdict: PASS", "verdict: FAIL"))
            self.assertTrue(any("Completed without" in e for e in check_project.check(r)))

    def test_invalid_status_and_unknown_dep(self):
        with TempRepo() as r:
            self.make_repo(r, "| T-001 | d | P0 | T-999 | a | Done | c | — |\n")
            errs = check_project.check(r)
            self.assertTrue(any("invalid status" in e for e in errs))
            self.assertTrue(any("unknown dependency" in e for e in errs))

    def test_self_approval_rejected(self):
        with TempRepo() as r:
            self.make_repo(r, "| T-001 | d | P0 | — | a | Ready | c | — |\n",
                           RECORD.replace("implementer: backend-engineer", "implementer: code-quality-auditor"))
            self.assertTrue(any("self-approval" in e for e in check_project.check(r)))

    def test_missing_required_file(self):
        with TempRepo() as r:
            self.make_repo(r, "| T-001 | d | P0 | — | a | Ready | c | — |\n")
            (r / "governance/AUDIT_POLICY.md").unlink()
            self.assertTrue(any("AUDIT_POLICY" in e for e in check_project.check(r)))

    def test_real_repository_passes(self):
        self.assertEqual(check_project.check(ROOT), [])


if __name__ == "__main__":
    unittest.main()
