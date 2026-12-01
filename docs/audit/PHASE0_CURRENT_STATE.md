# Phase 0 — Current-State Audit and Repository Map

- **Document ID:** SELF-P0-001 (self-assessment by the implementing role; **not** an audit record under AUDIT_POLICY — its claims were checked independently in AUD-TASK-0001/0002)
- **Date:** 2026-12-01
- **Author (implementing role):** Product Architect (Claude), first session
- **Status:** Draft for independent review (see `.claude/audits/phase-reviews/`). Not an approval.
- **Evidence legend:** ✔ verified by reading code/data in this session · ◐ partially verified · ⚠ taken from earlier project documents, not re-verified · ✗ known missing

## 1. What "the existing project" actually is

There was **no source repository**. The product exists as:

| Asset | Where | Evidence |
|---|---|---|
| **"צעד אחר צעד" interactive course + adaptive engine** | A single published Claude artifact (claude.ai), 3,658,861 bytes, 10,686 lines, runtime capabilities `db`, `user`, `sample`, `desktop` | ✔ read the live HTML (SHA-256 `6a9b7cf7…66b974ba`) |
| Build source for that artifact (`_mvp`, `_design`, `course-all/build.js`, Playwright e2e) | Files of a *different* Claude project | ✗ not reachable from this project; ⚠ described in prior reports |
| Older data snapshot (`courses.json`, 33 exercise banks) | Founding user's iCloud, dated 2026‑11‑13 | ✔ copied privately, stale |
| Lecture summaries (PDF), past exams, syllabi, textbooks | Founding user's iCloud (~258 files) | ✔ listed; third‑party copyrighted material |
| Manual mastery tracker (`מעקב שליטה בחומר.md`) | iCloud | ✔ read; maintained by hand by Claude |
| Planning docs: v2 plan, MVP plan, commercialization report (25.11), upgrade plan (1.12) | Claude Docs / artifacts | ✔ read the 25.11 and 1.12 documents |
| Google Calendar study blocks, weekly scheduled summary routine | Founding user's accounts | ⚠ described, not inspected |
| GitHub | `benalali/learning-os` created 2026‑12‑01, empty | ✔ |

**Consequence:** the "repository" this audit covers is mostly the built artifact plus documentation. Any statement about build scripts, tests or the content pipeline is second-hand (⚠).

## 2. Repository map (built artifact, reverse-engineered)

```
index.html (single file)
├── <style> Heebo font embedded as base64 woff2, RTL layout
├── KaTeX 0.16.11 from cdnjs (runtime math rendering → raw TeX if CDN blocked)
├── <script id="ex-data" type="application/json">  ~393 KB
│     417 exercises in 40 units: physics 147 · switching 141 · calculus 129
│     fields: c (course) · unit · lvl (1–4) · q · ans · hints · steps · trap · quiz
│     levels: L1 52 · L2 80 · L3 101 · L4 184 ; 302 with hints, 417 with worked steps,
│     115 quiz items, 75 with a "trap" (common-mistake) note
├── script 0 (~18 KB): AI tutor chat via window.claude.sample (user's own subscription)
├── script 1 (~34 KB): learner model, sync, "what now" screen
│     state in localStorage + artifact db (per-user subtree, one doc per attempt)
│     error taxonomy ERR: algebra, sign/direction, couldn't start, …
│     mastery levels LVN: not opened → exposure → recognition → application → independent → long-term
└── lesson HTML for each unit embedded inline (bulk of the 3.5 MB)
```

### Learner model as implemented (✔ read `assess()`)

- Per-unit **weighted Beta posterior**: prior A=1, B=1.5; each attempt adds weight `(0.6+0.25·level)·(quiz?1.4:1)·(legacy?0.6:1)·0.5^(age/12 days)` to A (success) or B (failure). "Solo after opening hints" is downgraded to "with hint" (outcome 0.5). Mastery = A/(A+B); confidence = n/(n+3).
- **Anti-false-mastery guard:** "solid" requires ≥3 distinct exercises solved alone, at least one level ≥3 or a quiz item.
- **Forgetting vs slip:** failure ≥3 days after a solo success counts as forgetting; sooner counts as a slip.
- **Review interval:** ×2 / ×2.5 growth on solo success, capped at 30 days and at (days-to-exam ÷ 2.5).
- **Assessment:** thoughtful heuristics, clearly labelled by its author as *uncalibrated*. Half-life 12 days, thresholds 0.72/0.45 and interval multipliers have no empirical basis yet. There is no evaluation harness in this repository.

## 3. Usage reality (⚠ from the 1.12 upgrade-plan doc, which read the live db)

- **7 real timed attempts + 7 legacy marks**, all from one evening (28.11). Against 417 exercises.
- The founding user practises mainly **on paper / Notability**; mastery evidence currently comes from Claude reading notebook photos and hand-editing the tracker.
- Timing is unreliable (measured from screen open; 10–34 min per item), and re-marking an item writes two attempt docs (double counting).

**This is the single most important finding.** The intelligence layer is running on almost no data because the product is not on the path where learning happens. Independent research points the same way (see `docs/research/RESEARCH_REPORT.md` §2.1: low voluntary engagement with AI tutors is the norm, not the exception).

## 4. Strengths worth preserving

1. **Content asset:** 417 structured exercises with levels, hints, worked steps and trap notes; 297 past-exam questions mapped to lessons (⚠); per-lesson summaries with "practice in your head" sections.
2. **Evidence-based mastery philosophy:** hint-downgrading, anti-false-mastery rule, forgetting-vs-slip distinction. These are correct instincts and map well onto established models (knowledge tracing + forgetting curves).
3. **Error taxonomy** grounded in observed mistakes (sign/direction, substitution precision, calculator mode, word-to-equation translation, couldn't start).
4. **Hebrew RTL + typeset math** done properly.
5. **Hard-won operating rules:** never give the app write access to the calendar (an earlier version overwrote blocks); notebook evidence outranks self-marking; offline and print-friendly workflow.

## 5. Weaknesses and debt

| # | Area | Finding | Severity (for the *future product*) |
|---|---|---|---|
| W1 | Engineering | No source control, no reproducible build in this project; source lives in another project | High |
| W2 | Testing | No tests available here; prior e2e (Playwright) exists elsewhere ⚠ | High |
| W3 | Architecture | Single 3.5 MB HTML, near the 16 MB artifact ceiling when KaTeX is pre-rendered; units as huge JS strings cause merge conflicts ⚠ | Medium |
| W4 | Data | Three unsynchronised sources of truth: artifact db, markdown tracker, calendar | High |
| W5 | Learner model | Uncalibrated parameters; no evaluation set; double counting bug; unreliable timer | Medium |
| W6 | Product | Practice loop is off the user's real workflow (paper); no exam simulation, no mistake book | High |
| W7 | AI | Tutor uses the user's own subscription (`sample`); sees only the open exercise, no retrieval over course material; no grounding/citation | Medium |
| W8 | Reliability | KaTeX from CDN → raw TeX offline; no db backup outside the artifact ⚠ | Medium |
| W9 | Legal | Content derived from copyrighted textbooks, lecture notes and institutional exams; fine for personal study, **not distributable** | Critical for commercialization |
| W10 | Privacy | Notebook photos, grades and weakness profiles are sensitive personal data; no policy exists | High for commercialization |
| W11 | Repo | **The new GitHub repository is public.** Personal data and course material are therefore kept out of git (see SECURITY.md) | High (process) |

## 6. Security observations

- No secrets were found in the artifact (it uses platform capabilities, not API keys). ✔ (grep for key/token patterns)
- The artifact db is per-user private subtree ✔ (per code comment and sync logic); cross-user isolation is provided by the platform, not by our code.
- Calendar write access was previously granted and abused by a bug ⚠ — policy: read-only or none.

## 7. What this means for the plan

- Do **not** rewrite the working artifact during exam season. Improve it surgically where it moves exam outcomes, and bring its source under version control first.
- Build the long-term platform as a separate, properly engineered codebase, starting with the parts that are reusable regardless of UI: content schema + validation, learner model as a tested pure library, evaluation harness, evidence ingestion from notebooks.
- Fix W11 before any personal or third-party content enters git.
