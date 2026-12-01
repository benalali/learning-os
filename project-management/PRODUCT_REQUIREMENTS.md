# PRODUCT_REQUIREMENTS (PRD v0.1 — draft)

**Purpose:** what the product must do and how we will know it works. Requirements have stable IDs (`PR-xx`) that tasks, tests and audits reference. Status: **draft for Phase 1**; approved items will be marked `[approved YYYY-MM-DD]`.

## 1. Users

- **U1 Founding learner:** first-year engineering student (calculus, physics, digital logic), Hebrew speaker, practises on paper and iPad, limited weekly hours, needs offline and print-friendly workflows.
- **U2 Pilot learners (later):** classmates in the same courses.
- Non-users for now: teachers, institutions, parents.

## 2. Global constraints

- **PR-00 Hebrew-only learner UI**, RTL, correctly typeset math (KaTeX or pre-rendered). Developer docs may be English. *(founder, 2026-12-01)*
- **PR-01 Trust:** never present an estimate as fact; every mastery number shows its evidence and uncertainty.
- **PR-02 Learning integrity:** solutions are not shown before an attempt or hint step unless the learner explicitly asks to "view solution", which is recorded as assisted.
- **PR-03 Privacy:** learner data is private by default, exportable, deletable; no third-party training on it.
- **PR-04 No calendar writes** without an explicit, per-change confirmation (lesson from an earlier incident).

## 3. Functional requirements

| ID | Requirement | Acceptance criteria | Pillar |
|---|---|---|---|
| PR-10 | Log an attempt in ≤2 taps after finishing an exercise | Outcome ∈ {alone, with hint, saw solution, couldn't}; optional error tag; real start/stop timer; re-mark within 60 s edits the same record | Evidence |
| PR-11 | Notebook ingestion | Upload photo(s) → system proposes per-exercise outcome + error type with confidence → learner confirms/edits → stored with `source=notebook`. Accuracy reported on a fixed test set | Evidence |
| PR-12 | Evidence precedence | notebook > timed in-app > guided in-app > self-mark, as explicit weights in the model config | Model |
| PR-20 | Per-skill mastery estimate | Mean + uncertainty; separate counts of independent vs assisted successes; forgetting over time; "solid" requires ≥3 independent successes incl. one at level ≥3 | Model |
| PR-21 | Explainability | Every state change and recommendation lists the attempts that caused it | Model |
| PR-22 | Calibration | Offline evaluation on logged data reports Brier score / log loss vs a naive baseline before parameters change | Model |
| PR-30 | Mistake book | Each tagged error creates retest items at +1, +3, +7 days (compressed near exams) using similar exercises | Mistakes |
| PR-31 | Pre-exercise checklist | Course-specific checks (e.g. calculator in DEG, sign convention) that fade after 3 clean successes | Mistakes |
| PR-40 | Exam-weighted priority | priority = exam weight × (1 − mastery) × coverage gap, with the components shown | Exams |
| PR-41 | Timed set mode | No hints, real timer, per-question time target derived from the real exam format | Exams |
| PR-42 | Exam simulation | Built only from the course's real past exams; length and count match; self-grading against the official solution | Exams |
| PR-50 | Tutor hint ladder | 3 levels (nudge → method → step) before full solution; tutor sees the exercise, the learner's last attempts and relevant course material; all use logged as assisted | Tutor |
| PR-51 | Grounding | Tutor answers cite the course material they used; when unsure, it says so | Tutor |
| PR-60 | "Now" card | One recommended block (type, duration, reason) + exam countdown; max 3 secondary items | Command center |
| PR-61 | Lesson ↔ unit linkage | Each unit shows lecture number/date and summary file | Command center |

## 4. Non-functional requirements

| ID | Requirement | Target |
|---|---|---|
| NF-01 | Mobile/iPad usability | All flows usable at 390 px and 820 px widths; touch targets ≥44 px |
| NF-02 | Offline tolerance | Math renders without CDN; attempts queue offline and sync later |
| NF-03 | Data durability | Weekly export/backup; no single point of loss |
| NF-04 | Performance | First meaningful paint < 2 s on a mid phone for the "Now" screen |
| NF-05 | Accessibility | WCAG 2.2 AA contrast; screen-reader labels in Hebrew |
| NF-06 | Cost | AI cost per active learner per month measured before any pricing |

## 5. Success metrics

- **North star:** independent-success rate on exam-weighted skills, and actual exam grades (founder consents to recording them).
- **Engagement (instrumental):** days/week with ≥1 logged attempt; % of practice captured (in-app + notebook).
- **Model quality:** calibration error of mastery predictions on next-attempt outcomes.
- **Anti-metric:** time-in-app is *not* a goal.

## 6. Open questions

- OQ1: Which device is primary for practice (iPad vs phone)? Default assumption: iPad for sets, phone for quick logging.
- OQ2: Exam formats (duration, question count, formula sheet) per course — to extract from past exams.
- OQ3: Is the founder willing to photograph every practice page nightly? (behavioural test, Phase 4)
