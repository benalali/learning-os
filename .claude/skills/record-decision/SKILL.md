---
name: record-decision
description: Record an architectural, product, process or security decision in the append-only decision log and update the ADR list. Use whenever a significant decision is made, changed, approved or rejected.
---

# Record a decision

1. Next event ID: highest `DE-NNNN` in `.claude/audits/decision-log/` + 1.
2. Write `.claude/audits/decision-log/DE-NNNN.md`:
   ```yaml
   ---
   event_id: DE-NNNN
   date: YYYY-MM-DD
   type: architecture | product | process | security | requirement-change
   decision: "one sentence"
   status: proposed | accepted | superseded | rejected
   supersedes: DE-xxxx or none
   depends_on: [DE-xxxx]
   decided_by: founder | agent-name
   ---
   ```
   Body: context, options considered (incl. rejected and why), consequences, affected files/components, required follow-ups.
3. Seal it: `python3 scripts/audit/audit_chain.py append <file>`.
4. Add a row to `governance/DECISION_LOG.md`; if it creates/changes an ADR, update `project-management/DECISIONS.md` (current state). Never edit an old event — supersede it with a new one.
