# RISKS

**Purpose:** risk register. Each risk has likelihood (L/M/H), impact (L/M/H), owner, mitigation and trigger. Reviewed at every daily audit; closed risks stay listed with a closing note.

| ID | Risk | L | I | Owner | Mitigation | Trigger / status |
|---|---|---|---|---|---|---|
| R-01 | Learner doesn't use the product (current: ~7 attempts) | H | H | product-researcher | Paper-first ingestion; 2-tap logging; one "Now" card; measure weekly | Open |
| R-02 | Development work competes with exam preparation | H | H | project-manager | Old artifact used as is through exams (ADR-011); no founder time asked except approvals | Open |
| R-03 | Public repo exposes personal data or copyrighted material | M | H | security-engineer | ADR-007; secret scan; reviewer check on every PR | **Open — repo currently public** |
| R-04 | Copyright on textbooks, lecture notes, past exams blocks commercialization | H | H | product-researcher | Process only user-uploaded material privately; original content for shared bank; counsel before pilot | Open |
| R-05 | Learner model gives confident wrong estimates | M | H | learning-science auditor | Uncertainty shown; eval harness; parameter changes gated | Open |
| R-06 | AI makes mathematical errors in hints/solutions | H | H | ai-engineer | SymPy checks; "not sure" path; error-report button | Open |
| R-07 | Artifact source unavailable / diverges from live version | M | M | backend-engineer | Accepted: artifact kept as is, no further changes (ADR-011, DE-0012) | Closed – superseded |
| R-08 | Artifact platform limits (16 MB, CDN, capability changes) | M | M | software-architect | Pre-render math; split files spike; keep core portable | Open |
| R-09 | AI cost too high for a subscription price | M | H | ai-engineer | Measure per-learner cost; cache; cheaper models for extraction | Open |
| R-10 | Privacy/regulatory non-compliance with student data | M | H | security-engineer | Data inventory; counsel; deletion/export from day one | Open |
| R-11 | Process overhead (audits, docs) exceeds delivered value | M | M | chief-auditor | Gate effort proportional to risk; measure in AUDIT_METRICS | Open |
| R-12 | Scheduled/autonomous runs make unreviewed changes | L | H | project-manager | Scheduled runs only open PRs; never merge; never touch calendar/data | Open |
