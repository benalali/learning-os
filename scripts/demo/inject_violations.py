#!/usr/bin/env python3
"""Injected-violation demo (T-006): clone setup/foundation into DIR (must be a throw-away path),
inject four violations and show each check fails.  Usage: inject_violations.py DIR"""
import subprocess, shutil, sys, json
from pathlib import Path
src=Path(__file__).resolve().parents[2]; d=Path(sys.argv[1])
if d.exists(): shutil.rmtree(d)
subprocess.run(["git","clone","-q","--no-local","-b","setup/foundation",str(src),str(d)],check=True)
E=dict(GIT_AUTHOR_NAME="t",GIT_AUTHOR_EMAIL="t@t",GIT_COMMITTER_NAME="t",GIT_COMMITTER_EMAIL="t@t")
import os; env={**os.environ,**E}
def g(*a): return subprocess.run(["git",*a],cwd=d,check=True,capture_output=True,text=True,env=env).stdout.strip()
def run(label,*cmd):
    r=subprocess.run(list(cmd),cwd=d,capture_output=True,text=True)
    print(f"### {label}: exit {r.returncode}\n{(r.stdout+r.stderr).strip()}\n")
head=g("rev-parse","HEAD"); print(f"(clone of setup/foundation @ {head[:7]})\n")
A=d/".claude"/"audits"; ch=A/"chain.jsonl"; rec=A/"task-reviews"/"AUD-TASK-0001.md"
o=rec.read_text(); rec.write_text(o.replace("verdict: FAIL","verdict: PASS",1))
run("1 edit sealed verdict FAIL->PASS","python3","scripts/audit/audit_chain.py","verify","--strict"); rec.write_text(o)
# 2 GitHub-style: PR branch drops newest record+line, tested as merge commit on base
g("checkout","-q","-b","pr")
lines=ch.read_text().splitlines(keepends=True); last=json.loads(lines[-1])["path"]
(d/last).unlink(); ch.write_text("".join(lines[:-1])); g("commit","-qam","quietly drop newest record")
g("checkout","-q","--detach",head); g("merge","-q","--no-ff","-m","test merge","pr")
run("2a in-tree verify on the merge commit (known blind spot)","python3","scripts/audit/audit_chain.py","verify","--strict")
run("2b git-anchored check, merge commit vs base","python3","scripts/audit/check_append_only.py",head)
g("checkout","-q",head)
# 3 Completed citing only FAIL audits
tb=d/"project-management"/"TASK_BOARD.md"; t=tb.read_text()
import re
t2=re.sub(r"(\| T-004 \|.*?\| )In Review( \|.*?\| )[^|]*\|\n", r"\1Completed\2AUD-TASK-0002, AUD-TASK-0004 |\n", t, count=1)
tb.write_text(t2)
run("3 T-004 marked Completed citing its (FAIL) audits","python3","scripts/check_project.py"); tb.write_text(t)
# 4 course material added then removed
(d/"lecture.pdf").write_bytes(b"%PDF"); g("add","-f","lecture.pdf"); g("commit","-qm","add pdf"); g("rm","-q","lecture.pdf"); g("commit","-qm","remove pdf")
run("4 PDF added then removed, range scan","python3","scripts/check_project.py","--since",head)
