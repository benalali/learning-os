---
name: phase-gate
description: Run Gate C before declaring a project phase complete: all relevant specialist reviews plus the Chief Auditor's formal phase decision. Use only at phase completion.
---

# Gate C — phase completion

1. List the phase's acceptance criteria from EXECUTION_PLAN and PRD; list every task in the phase with its audit IDs.
2. Run all automated checks on the exact SHA; record output.
3. Spawn every relevant specialist auditor (at least architecture, code-quality, security-privacy, learning-science; UX and performance if UI/ops are in scope) with the criteria, SHA and evidence.
4. Spawn `chief-auditor` with all specialist reports and the raw evidence. It issues `AUD-PHASE-NNNN` with PASS / CONDITIONAL PASS / FAIL / INCOMPLETE.
5. Save and seal all records; update MASTER_PLAN phase status only on PASS/CONDITIONAL PASS. Founder is informed of the verdict.
