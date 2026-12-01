"""Tests for the audit chain, the protective hook and the project checks."""
from __future__ import annotations

import io
import json
import os
import subprocess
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
import check_append_only  # noqa: E402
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
    branch: b
    pr: 1
    requirements: [T-001]
    files_examined: [x]
    tests_executed: [y]
    verdict: PASS
    ---
    body
    """)


class TempRepo:
    def __enter__(self) -> Path:
        self.dir = Path(tempfile.mkdtemp())
        (self.dir / ".claude/audits/task-reviews").mkdir(parents=True)
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=self.dir, check=True)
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
            audit_chain.append(r, [write(r, ".claude/audits/task-reviews/AUD-TASK-0001.md", record)])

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
            self.assertTrue(any("has verdict FAIL" in e for e in check_project.check(r)))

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


class ChainHardeningTests(unittest.TestCase):
    def test_duplicate_seal_line_detected(self):
        with TempRepo() as r:
            a = write(r, ".claude/audits/task-reviews/A.md", "x")
            audit_chain.append(r, [a])
            cp = r / ".claude/audits/chain.jsonl"
            e = json.loads(cp.read_text())
            e2 = dict(e, seq=2, prev=e["entry_hash"])
            e2["entry_hash"] = audit_chain.entry_hash(2, e["path"], e["sha256"], e["entry_hash"], e["sealed_at"])
            cp.write_text(cp.read_text() + json.dumps(e2) + "\n")
            self.assertTrue(any("sealed twice" in p for p in audit_chain.verify(r)))

    def test_bad_types_and_paths_rejected(self):
        with TempRepo() as r:
            cp = r / ".claude/audits/chain.jsonl"
            base = {"seq": True, "path": ".claude/audits/x.md", "sha256": "0", "prev": "GENESIS", "entry_hash": "0", "sealed_at": "t"}
            cp.write_text(json.dumps(base) + "\n")
            self.assertTrue(any("types" in p for p in audit_chain.verify(r)))
            cp.write_text(json.dumps(dict(base, seq=1, path="../etc/passwd")) + "\n")
            self.assertTrue(any("outside" in p for p in audit_chain.verify(r)))
            cp.write_text(json.dumps(dict(base, seq=1, path=".claude/audits/../../x.md")) + "\n")  # Q3-06 (AC3b)
            self.assertTrue(any("outside" in p for p in audit_chain.verify(r)))

    def test_tail_truncation_not_detectable_in_tree(self):
        # Documents the known limit of in-tree verify; check_append_only covers it (see GitAnchorTests).
        with TempRepo() as r:
            a = write(r, ".claude/audits/task-reviews/A.md", "x")
            b = write(r, ".claude/audits/task-reviews/B.md", "y")
            audit_chain.append(r, [a, b])
            cp = r / ".claude/audits/chain.jsonl"
            cp.write_text(cp.read_text().splitlines()[0] + "\n")
            b.unlink()
            self.assertEqual(audit_chain.verify(r, strict=True), [])


def git(r: Path, *args: str) -> str:
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
    return subprocess.run(["git", *args], cwd=r, check=True, capture_output=True, text=True, env=env).stdout.strip()


class GitAnchorTests(unittest.TestCase):
    def setUp(self):
        self.tr = TempRepo()
        self.r = self.tr.__enter__()
        git(self.r, "init", "-q", "-b", "main")
        self.a = write(self.r, ".claude/audits/task-reviews/A.md", "a")
        self.b = write(self.r, ".claude/audits/task-reviews/B.md", "b")
        audit_chain.append(self.r, [self.a, self.b])
        write(self.r, ".claude/audits/INDEX.md", "index")
        git(self.r, "add", "-A")
        git(self.r, "commit", "-q", "-m", "base")
        self.base = git(self.r, "rev-parse", "HEAD")

    def tearDown(self):
        self.tr.__exit__(None, None, None)

    def commit(self, msg="c"):
        git(self.r, "add", "-A")
        git(self.r, "commit", "-q", "--allow-empty", "-m", msg)

    def test_append_is_ok_and_index_may_change(self):
        c = write(self.r, ".claude/audits/task-reviews/C.md", "c")
        audit_chain.append(self.r, [c])
        write(self.r, ".claude/audits/INDEX.md", "index v2")
        self.commit()
        self.assertEqual(check_append_only.check(self.r, self.base), [])

    def test_newest_record_and_line_removed_detected(self):
        cp = self.r / ".claude/audits/chain.jsonl"
        cp.write_text(cp.read_text().splitlines()[0] + "\n")
        self.b.unlink()
        self.commit()
        problems = check_append_only.check(self.r, self.base)
        self.assertTrue(any("append-only" in p for p in problems), problems)
        self.assertTrue(any("deleted" in p for p in problems), problems)

    def test_consistent_rewrite_detected(self):
        (self.r / ".claude/audits/chain.jsonl").unlink()
        self.a.write_text("tampered")
        audit_chain.append(self.r, [self.a, self.b])
        self.assertEqual(audit_chain.verify(self.r, strict=True), [])  # in-tree check is fooled …
        self.commit()
        problems = check_append_only.check(self.r, self.base)  # … the git-anchored check is not
        self.assertTrue(any("modified" in p for p in problems), problems)

    def test_seal_then_delete_inside_range_detected(self):
        c = write(self.r, ".claude/audits/task-reviews/C.md", "c")
        audit_chain.append(self.r, [c])
        self.commit("seal C")
        cp = self.r / ".claude/audits/chain.jsonl"
        cp.write_text("\n".join(cp.read_text().splitlines()[:2]) + "\n")
        c.unlink()
        self.commit("drop C")
        problems = check_append_only.check(self.r, self.base)
        self.assertTrue(any("C.md" in p for p in problems), problems)

    def test_rename_detected_and_null_base_supported(self):
        git(self.r, "mv", ".claude/audits/task-reviews/A.md", ".claude/audits/task-reviews/A.txt")
        self.commit()
        self.assertTrue(any("deleted or renamed" in p for p in check_append_only.check(self.r, self.base)))
        self.assertTrue(check_append_only.check(self.r, "0" * 40))


    def test_force_push_rewrite_of_branch_only_record_detected(self):
        """S2-02: records that exist only on the PR branch, rewritten by a force-push."""
        c = write(self.r, ".claude/audits/task-reviews/C.md", "verdict: FAIL")
        audit_chain.append(self.r, [c])
        self.commit("seal C on branch")
        before = git(self.r, "rev-parse", "HEAD")  # previous PR head, as GitHub reports it
        git(self.r, "reset", "-q", "--hard", self.base)  # rewrite history
        c = write(self.r, ".claude/audits/task-reviews/C.md", "verdict: PASS")
        audit_chain.append(self.r, [c])
        self.commit("rewritten")
        self.assertEqual(check_append_only.check(self.r, self.base), [])  # base-only check is blind …
        problems = check_append_only.check(self.r, before)  # … the previous-head check is not
        self.assertTrue(any("C.md" in p and "modified" in p for p in problems), problems)

    def test_pr_merge_commit_walks_branch_commits(self):
        """Q2-01: CI tests a merge commit whose first parent is the base; commits inside the PR still count."""
        git(self.r, "checkout", "-q", "-b", "pr")
        c = write(self.r, ".claude/audits/task-reviews/C.md", "verdict: FAIL")
        audit_chain.append(self.r, [c])
        self.commit("seal FAIL")
        cp = self.r / ".claude/audits/chain.jsonl"
        cp.write_text("\n".join(cp.read_text().splitlines()[:2]) + "\n")
        c.unlink()
        self.commit("quietly drop it")
        git(self.r, "checkout", "-q", "main")
        write(self.r, "other.md", "x")
        self.commit("main moves on")
        base = git(self.r, "rev-parse", "HEAD")
        git(self.r, "merge", "-q", "--no-ff", "-m", "merge pr", "pr")
        problems = check_append_only.check(self.r, base)
        self.assertTrue(any("C.md" in p for p in problems), problems)

    def test_chain_file_deleted_detected(self):
        """Q3-06 (CA5)."""
        (self.r / ".claude/audits/chain.jsonl").unlink()
        self.commit("drop chain")
        self.assertTrue(any("chain.jsonl deleted" in p for p in check_append_only.check(self.r, self.base)))

    def test_unknown_base_is_a_clean_failure(self):
        out = subprocess.run([sys.executable, str(ROOT / "scripts/audit/check_append_only.py"), "deadbeef"],
                             cwd=self.r, capture_output=True, text=True)
        self.assertEqual(out.returncode, 1)
        self.assertIn("git failed", out.stderr)
        self.assertNotIn("Traceback", out.stderr)

class HookHardeningTests(unittest.TestCase):
    def test_root_comes_from_hook_location(self):
        self.assertEqual(protect_audits.ROOT, ROOT)

    def test_fails_closed_on_corrupt_chain(self):
        with TempRepo() as r:
            write(r, ".claude/audits/chain.jsonl", "not json\n")
            p = {"tool_name": "Write", "cwd": str(r), "tool_input": {"file_path": str(r / ".claude/audits/task-reviews/N.md")}}
            code, msg = protect_audits.decide(p, r)
            self.assertEqual(code, 2)
            self.assertIn("unreadable", msg)

    def test_relative_path_and_dotdot_resolved(self):
        with TempRepo() as r:
            a = write(r, ".claude/audits/task-reviews/A.md", "x")
            audit_chain.append(r, [a])
            for fp, cwd in ((".claude/audits/task-reviews/A.md", r), ("../.claude/audits/task-reviews/A.md", r / "docs")):
                (r / "docs").mkdir(exist_ok=True)
                p = {"tool_name": "Edit", "cwd": str(cwd), "tool_input": {"file_path": fp}}
                self.assertEqual(protect_audits.decide(p, r)[0], 2, fp)

    def test_symlinked_dir_resolved(self):
        with TempRepo() as r:
            a = write(r, ".claude/audits/task-reviews/A.md", "x")
            audit_chain.append(r, [a])
            os.symlink(r / ".claude/audits", r / "link")
            p = {"tool_name": "Edit", "cwd": str(r), "tool_input": {"file_path": str(r / "link/task-reviews/A.md")}}
            self.assertEqual(protect_audits.decide(p, r)[0], 2)

    def test_malformed_stdin_blocks(self):
        """Q3-06 (HK6): non-JSON input to the hook process exits 2."""
        out = subprocess.run([sys.executable, str(ROOT / "scripts/hooks/protect_audits.py")], input="not json",
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, 2)

    def test_case_insensitive_chain_and_dir(self):
        with TempRepo() as r:
            a = write(r, ".claude/audits/task-reviews/A.md", "x")
            audit_chain.append(r, [a])
            for fp in (".claude/audits/CHAIN.JSONL", ".CLAUDE/Audits/task-reviews/a.md"):
                p = {"tool_name": "Write", "cwd": str(r), "tool_input": {"file_path": str(r / fp)}}
                self.assertEqual(protect_audits.decide(p, r)[0], 2, fp)

    def test_bash_round3_probes(self):
        """S3-02 / Q3-07."""
        bad = ["find .claude -name 'AUD-*' -delete", "rsync -a x/ .claude/audits/", "tar -x -f x.tar --directory .claude/audits",
               "chmod 000 .claude/audits/chain.jsonl", "echo x >> .CLAUDE/AUDITS/CHAIN.JSONL",
               "python3 /tmp/x/scripts/audit/audit_chain.py append .claude/audits/task-reviews/A.md",
               "find .claude/audits -name '*.md' -exec truncate -s0 {} +"]
        ok = ["grep -r verdict .claude/audits >>/dev/null", "grep -r verdict .claude/audits 2>/dev/null",
              "./scripts/audit/audit_chain.py verify --strict 2>&1 | tail -1" if False else "python3 ./scripts/audit/audit_chain.py verify --strict"]
        for c in bad:
            self.assertEqual(protect_audits.decide({"tool_name": "Bash", "tool_input": {"command": c}})[0], 2, c)
        for c in ok:
            self.assertEqual(protect_audits.decide({"tool_name": "Bash", "tool_input": {"command": c}})[0], 0, c)

    def test_bash_round4_probes(self):
        """S4-05 / Q4-08: whole-.claude deletes and moves, -path filters, vim and sponge."""
        bad = ["rm -rf .claude", "mv .claude /tmp/x", "git rm -r .claude", "git checkout main -- .claude",
               "cd .claude && rm -rf audits", "find . -path '*audits*' -delete",
               "vim -es .claude/audits/chain.jsonl", "echo x | sponge .claude/audits/chain.jsonl"]
        ok = ["ls .claude", "rm -rf .claude/worktrees/agent-x", "rm -rf node_modules"]
        for c in bad:
            self.assertEqual(protect_audits.decide({"tool_name": "Bash", "tool_input": {"command": c}})[0], 2, c)
        for c in ok:
            self.assertEqual(protect_audits.decide({"tool_name": "Bash", "tool_input": {"command": c}})[0], 0, c)

    def test_malformed_payload_shapes_block(self):
        """Q2-08a: unexpected shapes fail closed instead of crashing (exit 1 = non-blocking)."""
        for p in ([], {"tool_name": "Edit", "tool_input": "x"}, {"tool_name": "Bash", "tool_input": ["rm"]}):
            self.assertEqual(protect_audits.decide(p)[0], 2, p)

    def test_case_insensitive_sealed_path(self):
        """Q2-08b: macOS default filesystems are case-insensitive."""
        with TempRepo() as r:
            a = write(r, ".claude/audits/task-reviews/AUD-TASK-0001.md", "x")
            audit_chain.append(r, [a])
            p = {"tool_name": "Edit", "cwd": str(r), "tool_input": {"file_path": str(r / ".claude/audits/task-reviews/aud-task-0001.md")}}
            self.assertEqual(protect_audits.decide(p, r)[0], 2)

    def test_notebook_path_is_checked(self):
        with TempRepo() as r:
            a = write(r, ".claude/audits/task-reviews/N.json", "{}")
            audit_chain.append(r, [a])
            p = {"tool_name": "NotebookEdit", "cwd": str(r), "tool_input": {"notebook_path": str(a)}}
            self.assertEqual(protect_audits.decide(p, r)[0], 2)

    def test_bash_best_effort(self):
        bad = ["rm .claude/audits/task-reviews/A.md", "sed -i 's/FAIL/PASS/' .claude/audits/task-reviews/A.md",
               "echo x >> .claude/audits/chain.jsonl", "git checkout -- .claude/audits", "mv .claude/audits/a .claude/audits/b",
               "python3 -c \"open('.claude/audits/chain.jsonl','w')\""]
        ok = ["cat .claude/audits/task-reviews/A.md", "git add .claude/audits", "ls .claude/audits",
              "python3 scripts/audit/audit_chain.py append .claude/audits/task-reviews/N.md", "rm -rf build/", "git diff main -- .claude/audits",
              "grep -r verdict .claude/audits 2>/dev/null", "ls .claude/audits 2>&1 | head"]
        bad += ["python3 scripts/audit/audit_chain.py append .claude/audits/x.md $(rm .claude/audits/chain.jsonl)",
                "python3 scripts/audit/audit_chain.py append .claude/audits/x.md `rm .claude/audits/chain.jsonl`",
                "python3 scripts/audit/audit_chain.py append .claude/audits/x.md\nrm .claude/audits/chain.jsonl",
                "find .claude/audits -name 'AUD-*' -delete",
                "find .claude/audits -name '*.md' -exec sh -c ':> {}' \\;",
                "python3 -c \"import os; os.truncate('.claude/audits/chain.jsonl', 0)\""]
        for c in bad:
            self.assertEqual(protect_audits.decide({"tool_name": "Bash", "tool_input": {"command": c}})[0], 2, c)
        for c in ok:
            self.assertEqual(protect_audits.decide({"tool_name": "Bash", "tool_input": {"command": c}})[0], 0, c)


class ProjectCheckHardeningTests(unittest.TestCase):
    H = "| " + " | ".join(check_project.TASK_COLS) + " |\n|" + "---|" * len(check_project.TASK_COLS) + "\n"

    def repo(self, r: Path, rows: str, records: dict[str, str] | None = None, findings: str = "content") -> None:
        for rel in check_project.REQUIRED:
            write(r, rel, "content")
        write(r, "governance/AUDIT_FINDINGS.md", findings)
        write(r, "project-management/TASK_BOARD.md", "intro\n\n" + self.H + rows + "\n| Legend | x |\n|---|---|\n| a | b |\n")
        for name, text in (records or {"AUD-TASK-0001": RECORD}).items():  # sealed in the order given
            audit_chain.append(r, [write(r, f".claude/audits/task-reviews/{name}.md", text)])

    def rec(self, aid: str, verdict: str = "PASS", reqs: str = "[T-001]", reviewer: str = "code-quality-auditor") -> str:
        return (RECORD.replace("AUD-TASK-0001", aid).replace("verdict: PASS", f"verdict: {verdict}")
                .replace("requirements: [T-001]", f"requirements: {reqs}").replace("reviewer: code-quality-auditor", f"reviewer: {reviewer}"))

    def errs(self, rows, records=None, findings="content"):
        with TempRepo() as r:
            self.repo(r, rows, records, findings)
            return check_project.check(r)

    def test_legend_table_and_escaped_pipe_ok(self):
        self.assertEqual(self.errs("| T-001 | a \\| b | P0 | — | x | Ready | c | — |\n"), [])

    def test_unrelated_pass_does_not_complete(self):
        e = self.errs("| T-002 | d | P0 | — | a | Completed | c | AUD-TASK-0001 |\n")
        self.assertTrue(any("requirements include T-002" in x for x in e), e)

    def test_newest_fail_blocks(self):
        recs = {"AUD-TASK-0001": self.rec("AUD-TASK-0001"), "AUD-TASK-0002": self.rec("AUD-TASK-0002", "FAIL")}
        e = self.errs("| T-001 | d | P0 | — | a | Completed | c | AUD-TASK-0001, AUD-TASK-0002 |\n", recs)
        self.assertTrue(any("newest audit AUD-TASK-0002" in x for x in e), e)

    def test_uncited_newer_fail_still_blocks(self):
        """Q2-04a: leaving a newer FAIL out of the Verification cell does not help."""
        recs = {"AUD-TASK-0001": self.rec("AUD-TASK-0001"), "AUD-TASK-0002": self.rec("AUD-TASK-0002", "FAIL")}
        e = self.errs("| T-001 | d | P0 | — | a | Completed | c | AUD-TASK-0001 |\n", recs)
        self.assertTrue(any("newest audit AUD-TASK-0002" in x for x in e), e)

    def test_self_approval_by_role_tokens(self):
        """Q2-04b: superset names are caught; unrelated substrings are not false positives."""
        bad = self.rec("AUD-TASK-0001", reviewer="project-manager (acting as auditor)").replace(
            "implementer: backend-engineer", "implementer: project-manager")
        e = self.errs("| T-001 | d | P0 | — | a | Ready | c | — |\n", {"AUD-TASK-0001": bad})
        self.assertTrue(any("self-approval" in x for x in e), e)
        ok = self.rec("AUD-TASK-0001", reviewer="ux").replace("implementer: backend-engineer", "implementer: linux-dev")
        e = self.errs("| T-001 | d | P0 | — | a | Ready | c | — |\n", {"AUD-TASK-0001": ok})
        self.assertFalse(any("self-approval" in x for x in e), e)

    def test_date_and_empty_lists_validated(self):
        r = self.rec("AUD-TASK-0001").replace("date: 2026-12-01", "date: yesterday")
        r = r.replace("files_examined: [", "files_examined: []\nx_old: [")
        e = self.errs("| T-001 | d | P0 | — | a | Ready | c | — |\n", {"AUD-TASK-0001": r})
        self.assertTrue(any("YYYY-MM-DD" in x for x in e), e)
        self.assertTrue(any("'files_examined' is empty" in x for x in e), e)  # Q3-06
        e = self.errs("| T-001 | d | P0 | — | a | Ready | c | — |\n",
                      {"AUD-TASK-0001": self.rec("AUD-TASK-0001").replace("date: 2026-12-01", "date: 2026-13-45")})
        self.assertTrue(any("valid YYYY-MM-DD" in x for x in e), e)  # Q3-04

    def test_not_planned_status_accepted_and_unknown_rejected(self):
        """AUD-TASK-0012 Q6-05: 'Not planned' is a valid status; anything else unknown is not."""
        ok = self.errs("| T-001 | d | P0 | — | a | Not planned | c | ADR-011 |\n", {})
        self.assertFalse(any("status" in x.lower() for x in ok), ok)
        bad = self.errs("| T-001 | d | P0 | — | a | Cancelled | c | — |\n", {})
        self.assertTrue(any("status" in x.lower() for x in bad), bad)

    def test_self_approval_regressions(self):
        """Q3-02: names made of filler words and '_' spelling variants."""
        row = "| T-001 | d | P0 | — | a | Ready | c | — |\n"
        for rev, imp in (("claude", "claude"), ("Claude session", "Claude orchestrator session (backend-engineer)"),
                         ("project_manager", "project-manager")):
            r = self.rec("AUD-TASK-0001", reviewer=rev).replace("implementer: backend-engineer", f"implementer: {imp}")
            e = self.errs(row, {"AUD-TASK-0001": r})
            self.assertTrue(any("self-approval" in x for x in e), (rev, imp, e))
        r = self.rec("AUD-TASK-0001", reviewer="as the")
        e = self.errs(row, {"AUD-TASK-0001": r})
        self.assertTrue(any("not identifiable" in x for x in e), e)  # Q4-03

    def test_only_sealed_lowercase_records_count(self):
        """Q3-03: unsealed or oddly named PASS records cannot complete a task."""
        row = "| T-001 | d | P0 | — | a | Completed | c | AUD-TASK-0001 |\n"
        with TempRepo() as r:
            self.repo(r, "| T-001 | d | P0 | — | a | Ready | c | — |\n")
            write(r, "project-management/TASK_BOARD.md", "intro\n\n" + self.H + row)
            (r / ".claude/audits/task-reviews/AUD-TASK-0001.md").unlink()
            (r / ".claude/audits/chain.jsonl").unlink()
            write(r, ".claude/audits/task-reviews/AUD-TASK-0001.MD", RECORD)
            e = check_project.check(r)
            self.assertTrue(any("not a recognised record file" in x for x in e), e)
            self.assertTrue(any("Completed without a cited, sealed" in x for x in e), e)
            (r / ".claude/audits/task-reviews/AUD-TASK-0001.MD").unlink()
            write(r, ".claude/audits/task-reviews/AUD-TASK-0001.md", RECORD)  # valid name, but not sealed
            e = check_project.check(r)
            self.assertTrue(any("Completed without a cited, sealed" in x for x in e), e)

    def test_one_reviewers_pass_does_not_override_anothers_fail(self):
        """Q3-04: newest record per reviewer role must approve."""
        recs = {"AUD-TASK-0001": self.rec("AUD-TASK-0001", "FAIL"),
                "AUD-TASK-0002": self.rec("AUD-TASK-0002", reviewer="security-privacy-auditor")}
        e = self.errs("| T-001 | d | P0 | — | a | Completed | c | AUD-TASK-0002 |\n", recs)
        self.assertTrue(any("by code-quality-auditor" in x and "FAIL" in x for x in e), e)
        recs["AUD-TASK-0003"] = self.rec("AUD-TASK-0003")  # code-quality re-review passes
        e = self.errs("| T-001 | d | P0 | — | a | Completed | c | AUD-TASK-0002, AUD-TASK-0003 |\n", recs)
        self.assertEqual([x for x in e if "T-001" in x], [], e)

    def test_conditional_pass_needs_findings(self):
        recs = {"AUD-TASK-0001": self.rec("AUD-TASK-0001", '"CONDITIONAL PASS"')}
        row = "| T-001 | d | P0 | — | a | Completed | c | AUD-TASK-0001 |\n"
        self.assertTrue(any("CONDITIONAL PASS" in x for x in self.errs(row, recs)))
        self.assertEqual(self.errs(row, recs, findings="| F-1 | AUD-TASK-0001 | Medium |"), [])

    def test_self_approval_case_insensitive(self):
        recs = {"AUD-TASK-0001": self.rec("AUD-TASK-0001", reviewer="Backend-Engineer")}
        self.assertTrue(any("self-approval" in x for x in self.errs("| T-001 | d | P0 | — | a | Ready | c | — |\n", recs)))

    def test_duplicate_and_bad_task_ids_and_empty_board(self):
        e = self.errs("| T-001 | d | P0 | — | a | Ready | c | — |\n| T-001 | d | P0 | — | a | Ready | c | — |\n| X-1 | d | P0 | — | a | Ready | c | — |\n")
        self.assertTrue(any("duplicate task IDs" in x for x in e))
        self.assertTrue(any("bad task ID" in x for x in e))
        self.assertTrue(any("no task rows" in x for x in self.errs("")))

    def test_invalid_records_detected(self):
        recs = {"AUD-TASK-0001": RECORD, "AUD-TASK-0003": RECORD, "stray": "no front matter",
                "AUD-TASK-0004": RECORD.replace("AUD-TASK-0001", "AUD-TASK-0004").replace("branch: b\n", "")}
        e = self.errs("| T-001 | d | P0 | — | a | Ready | c | — |\n", recs)
        self.assertTrue(any("duplicate audit_id" in x for x in e), e)
        self.assertTrue(any("not a valid audit record" in x for x in e), e)
        self.assertTrue(any("missing 'branch'" in x for x in e), e)

    def test_single_quoted_verdict_accepted(self):
        recs = {"AUD-TASK-0001": RECORD.replace("verdict: PASS", "verdict: 'PASS'")}
        self.assertEqual(self.errs("| T-001 | d | P0 | — | a | Completed | c | AUD-TASK-0001 |\n", recs), [])

    def test_data_safety_guard(self):
        with TempRepo() as r:
            self.repo(r, "| T-001 | d | P0 | — | a | Ready | c | — |\n")
            git(r, "init", "-q")
            write(r, "notes/lecture.pdf", "x")
            write(r, "docs/assets/diagram.png", "x")
            write(r, "data/courses.json", "{}")
            git(r, "add", "-A")
            e = check_project.check(r)
            self.assertTrue(any("lecture.pdf" in x for x in e), e)
            self.assertTrue(any("courses.json" in x for x in e), e)
            self.assertFalse(any("diagram.png" in x for x in e), e)

    def test_large_file_and_bad_audit_id(self):
        """Q2-07: CP7 (>1 MB guard) and CP11 (audit_id format) mutants."""
        with TempRepo() as r:
            self.repo(r, "| T-001 | d | P0 | — | a | Ready | c | — |\n",
                      {"AUD-TASK-0001": self.rec("AUD-TASK-0001").replace("audit_id: AUD-TASK-0001", "audit_id: AUD-X-1")})
            (r / "big.md").write_bytes(b"x" * (check_project.MAX_BYTES + 1))
            git(r, "add", "-A")
            e = check_project.check(r)
            self.assertTrue(any("big.md" in x and "larger" in x for x in e), e)
            self.assertTrue(any("does not match" in x for x in e), e)

    def test_history_scan_covers_merges_and_large_blobs(self):
        """S3-03: files introduced in a merge commit, and large files later removed."""
        with TempRepo() as r:
            self.repo(r, "| T-001 | d | P0 | — | a | Ready | c | — |\n")
            git(r, "add", "-A")
            git(r, "commit", "-q", "-m", "base")
            base = git(r, "rev-parse", "HEAD")
            git(r, "checkout", "-q", "-b", "side")
            write(r, "side.md", "x")
            git(r, "add", "-A")
            git(r, "commit", "-q", "-m", "side")
            git(r, "checkout", "-q", "main")
            git(r, "merge", "-q", "--no-ff", "--no-commit", "side")
            write(r, "lecture.pdf", "x")
            (r / "scan.bin").write_bytes(b"x" * (check_project.MAX_BYTES + 1))
            git(r, "add", "-A")
            git(r, "commit", "-q", "-m", "evil merge")
            git(r, "rm", "-q", "lecture.pdf", "scan.bin")
            git(r, "commit", "-q", "-m", "remove")
            e = check_project.check(r, since=base)
            self.assertTrue(any("history file 'lecture.pdf'" in x for x in e), e)
            self.assertTrue(any("scan.bin" in x and "larger" in x for x in e), e)

    def test_large_blob_then_shrunk_at_same_path(self):
        """Q4-02 / S4-04: a large blob stays in history even if the path now holds a small file."""
        with TempRepo() as r:
            self.repo(r, "| T-001 | d | P0 | — | a | Ready | c | — |\n")
            git(r, "add", "-A")
            git(r, "commit", "-q", "-m", "base")
            base = git(r, "rev-parse", "HEAD")
            (r / "notes.md").write_bytes(b"x" * (check_project.MAX_BYTES + 1))
            git(r, "add", "-A")
            git(r, "commit", "-q", "-m", "big")
            write(r, "notes.md", "small")
            git(r, "commit", "-q", "-am", "shrink")
            e = check_project.check(r, since=base)
            self.assertTrue(any("notes.md" in x and "larger" in x for x in e), e)

    def test_data_safety_scans_history_in_range(self):
        """S2-05: a file added in one commit and removed in a later one is still caught."""
        with TempRepo() as r:
            self.repo(r, "| T-001 | d | P0 | — | a | Ready | c | — |\n")
            git(r, "init", "-q")
            git(r, "add", "-A")
            git(r, "commit", "-q", "-m", "base")
            base = git(r, "rev-parse", "HEAD")
            write(r, "slides/week3.pptx", "x")
            write(r, "scan.webp", "x")
            git(r, "add", "-A")
            git(r, "commit", "-q", "-m", "oops")
            git(r, "rm", "-q", "slides/week3.pptx")
            git(r, "commit", "-q", "-m", "remove")
            self.assertTrue(any("scan.webp" in x for x in check_project.check(r)))  # wider list
            self.assertFalse(any("week3" in x for x in check_project.check(r)))  # HEAD-only misses it
            e = check_project.check(r, since=base)
            self.assertTrue(any("history file 'slides/week3.pptx'" in x for x in e), e)


if __name__ == "__main__":
    unittest.main()
