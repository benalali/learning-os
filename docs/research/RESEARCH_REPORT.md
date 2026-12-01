# Research Report — Market, Learning Science and Technology

- **ID:** RES-001 · **Date:** 2026-12-01 · **Status:** First pass (Phase 1 will deepen it)
- **Labels:** **[V]** verified in a source read this session · **[S]** source located, headline/abstract only · **[K]** background knowledge from established literature, not re-read this session · **[A]** assumption · **[P]** our proposal

## 1. Executive conclusions

1. **Intelligence is not the bottleneck; engagement and workflow fit are.** The best-funded AI tutor in education saw thin voluntary use in a randomized study, and our own product logged ~7 real attempts against 417 exercises. A learning OS wins by sitting on the path where learning already happens (paper, tablet handwriting, past exams), not by adding another chat window. **[V]** + internal data
2. **Unguarded answer-giving AI harms learning; guarded tutoring helps.** Removing access to a plain GPT assistant left students ~17% *worse* than controls; a hint-first tutor avoided that. Hint-before-solution and "independent vs assisted" evidence are therefore core, not optional. **[V]**
3. **General assistants now ship "study modes" and quiz/flashcard generators** (ChatGPT Study Mode, Claude Learning mode, Gemini Guided Learning, NotebookLM flashcards/quizzes). Summaries, flashcards and Socratic chat are commodities. **[S]**
4. **The defensible space** is the *longitudinal learner model tied to the learner's own course*: evidence from real work (incl. handwritten), course-specific past-exam weighting, mistake memory, and an explainable "what to do next and why". **[P]**
5. **Use established, explainable models**: knowledge tracing (BKT-family / logistic models) for skill mastery, FSRS-style memory models for retention scheduling, and keep deep models out until there is data to justify them. **[K]/[S]**

## 2. Market and product landscape

### 2.1 AI tutors (Khanmigo and similar)

- Randomized study in a Tennessee district (Oreopoulos, U. Toronto; reported by Chalkbeat, 2026‑08‑25): access to Khanmigo was near universal, but students used it on about a third of practice days; many messages were off-topic or answer-seeking. Gains in the Khan Academy arm did not appear to come from the AI tutor. **[V]** <https://www.chalkbeat.org/2026/08/25/ai-tutoring-students-khanmigo-khan-academy-engagement-study/>
- Related coverage: "Students tried Khanmigo's AI tutor; most didn't want its help" (FutureEd), KQED MindShift on students rejecting Socratic questioning. **[S]** <https://www.future-ed.org/students-tried-khanmigos-ai-tutor-most-didnt-want-its-help/> · <https://www.kqed.org/mindshift/66662/students-didnt-get-answers-from-khanmigo-they-didnt-want-its-questions-either>
- **What they do well:** safe pedagogy, hint-first, teacher dashboards. **What users dislike:** friction, being questioned when they want help, irrelevance to their actual class. **Opportunity:** tutoring that is *invoked at the moment of being stuck on the learner's own exercise* and that adapts how Socratic it is.

### 2.2 Evidence on AI help and learning

- Bastani et al., "Generative AI Without Guardrails Can Harm Learning", PNAS 2025, ~1,000 high-school maths students: during access, grades +48% (GPT Base) and +127% (GPT Tutor); after removal, GPT Base students scored 17% lower than never-access controls; the guard-railed tutor largely avoided the drop. **[V]** <https://papers.ssrn.com/abstract=4895486>
- Implication **[P]**: every AI interaction is logged as *assisted*; mastery credit requires later *unassisted* success; solutions are gated behind attempts and hints.

### 2.3 General assistants with study modes

- ChatGPT Study Mode, Claude Learning mode, Gemini Guided Learning: comparisons published through 2026. **[S]** <https://www.tomsguide.com/ai/i-tested-chatgpt-5-study-mode-vs-claude-learning-mode-with-7-prompts-heres-the-winner> · <https://pearson.com/international-schools/international-schools-blog/2026/02/what-is-gemini_s-guided-learning-and-chatgpts-study-mode-.html>
- NotebookLM: source-grounded notebooks, flashcards, quizzes, audio overviews, student features. **[S]** <https://blog.google/technology/google-labs/notebooklm-student-features/> · <https://workspaceupdates.googleblog.com/2025/09/flashcards-quizzes-reports-notebook-lm-google-education.html>
- **Limitation (our analysis) [P]:** they are session-scoped. They don't maintain a calibrated, longitudinal model of *what this learner can do unassisted*, don't weight by the learner's exam history, and don't ingest handwritten work as evidence of mastery.

### 2.4 Spaced repetition

- Anki moved to FSRS as an optional scheduler; public benchmarks compare FSRS against SM‑2 and others on large review logs. **[S]** <https://docs.ankiweb.net/faqs/what-spaced-repetition-algorithm> · <https://expertium.github.io/Benchmark.html>
- **Limitation [K]:** flashcard schedulers model recall of atomic facts. Engineering maths/physics mastery is *procedural skill transfer*; we need per-skill models fed by problem attempts, with spacing applied to skills, not cards.

### 2.5 Knowledge tracing and intelligent tutoring

- ITS literature: step-based tutoring approaches human-tutoring effect sizes (VanLehn 2011, ≈0.76 vs ≈0.79). **[K]**
- Deep knowledge tracing vs BKT/logistic models: deep models predict slightly better on large datasets, but interpretability and small-data behaviour favour simpler models; recent work questions whether "interpretable" KT actually helps teacher decisions. **[S]** <https://arxiv.org/abs/1604.02416v2> · <https://arxiv.org/html/2511.02718>
- **Decision [P]:** a transparent per-skill model (Beta/BKT-style with explicit evidence weights + forgetting), with every recommendation carrying its evidence list. Revisit after ≥ a few thousand attempts.

### 2.6 Audit-trail tooling for agent development

- The referenced "audit-trail" listing could not be fetched directly; similar public skills exist (e.g. `audit-trail-helper`, `signed-audit-trails` recipes). **[S]** <https://tessl.io/registry/skills/github/jeremylongshore/claude-code-plugins-plus-skills/audit-trail-helper> · <https://claudemarketplaces.com/skills/wshobson/agents/signed-audit-trails-recipe>
- **Decision [P]:** build a small in-repo, append-only, hash-chained audit trail (≈150 lines, tested) instead of installing third-party skills. Recorded in `governance/AUDIT_SKILL_REGISTRY.md` as evaluated-not-installed.

## 3. Target users and positioning

| Segment | Pain | Fit now | Notes |
|---|---|---|---|
| **First-year engineering students (Hebrew, Israel)** | Calculus/physics/digital-logic failure rates, exam-driven, practise on paper | **Beachhead** | The founding user is in this segment; materials and exams known |
| University STEM students elsewhere | Same | Later | Requires localization (out of scope: Hebrew-only for now) |
| High school (bagrut) | Exam prep | Later | Different curriculum, minors' privacy rules |
| Certification candidates | Self-paced | Later | Less handwritten work |
| Institutions | Retention analytics | Later | Licensing route that also solves content rights |

**Positioning [P]:** "The study partner that remembers every mistake you've made in this course and tells you the one thing to do tonight." Not a chatbot, not a flashcard app.

## 4. Differentiators to build (ranked by value ÷ effort)

1. **Paper-first evidence loop** — photograph a solved page → AI extracts attempts, marks correct/incorrect, classifies the error type → learner confirms in two taps → mastery updates. Turns the existing manual practice (Claude reading notebooks) into the product's core loop. *Highest leverage; no competitor found that does this as mastery evidence.* **[P]**
2. **Mistake memory** — every error tagged (precision, sign, setup, concept, translation, calculator) with spaced re-tests of *similar* items; pre-exercise checklists that fade after clean successes.
3. **Exam-anchored planning** — priority = historical exam weight × (1 − mastery) × coverage gap; simulations built only from real past exams of *this* course.
4. **Assisted-vs-independent ledger** — explicit, visible distinction, so the learner sees "solved with help 4×, alone 0×".
5. **Explainable "why this now"** — each recommendation shows the evidence (dates, items, error types).

## 5. Business model notes (summary; full analysis in Phase 1)

- Subscription per student with exam-season passes; institutional licences later. **[A]** pricing unknown; must be validated with a pre-sale.
- **Blocking issue for any commercial launch:** content rights for textbooks, lecture material and past exams. Product must process *user-uploaded* material privately and only share original content. **[P]**
- AI unit cost must be measured; levers: cached generation, cheaper models for extraction, deterministic code for the learner model. **[P]**

## 6. Open research questions (Phase 1)

1. Accuracy of handwriting/maths OCR on real notebook pages (Hebrew + formulas) — measure on 20 pages.
2. Will the founding user use a two-tap confirm flow nightly? (2-week behavioural test.)
3. Willingness to pay among 10–20 classmates (pre-sale form).
4. Israeli privacy-law requirements for storing students' work and grades (counsel needed).
