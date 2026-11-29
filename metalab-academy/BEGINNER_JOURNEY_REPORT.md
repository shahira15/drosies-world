# Beginner journey report (v0.5)

**Method and honesty.** An AI played a PhD biologist with no evidence-synthesis experience and walked the app from first launch to a manuscript draft, in the order a beginner would meet things, using screenshots and the Streamlit test harness (`tests/test_beginner_journey.py` repeats the key steps in separate app sessions on one database file to prove persistence). **No real beginner has used the app**; this is a structured walk-through, not user research. The beta feedback form (BETA_FEEDBACK_FORM.md) exists to replace it with real observations.

## Friction found and fixed during v0.5
| # | Finding | Why it matters | Fix |
|---|---|---|---|
| 1 | Onboarding defaulted to "some research / basic statistics / basic coding" | A true beginner would be told they had experience they lack | Defaults are now "none" |
| 2 | A stray `[]` printed in Learning Academy | Looked like a bug; Streamlit displayed a bare list expression | Replaced by a loop |
| 3 | Home opened on four counters (modules registered, lessons written ...) | Numbers about the product, not the learner's next step | Home now opens with **Today**: the next three plan steps; counters moved into a closed expander |
| 4 | Up to the full count of new flashcards offered at once | Overwhelming on day one | "Up to 10 new today" |
| 5 | No path from zero knowledge to a first paper that did not require 90 modules first | Abandonment risk | Personal plan scaled to the learner's hours; teaches only what the next step needs; decision gate for the topic |
| 6 | At 12 h/week the plan page crashed (duplicate widget keys when one step spans a day) | Found by the persistence test, would have hit users who raise their hours | Every scheduled chunk has its own key; tested at 2-40 h/week |
| 7 | 393 of 477 quiz answers were option A | Learners could guess "A"; the quiz taught nothing about reasoning | Answer positions rebalanced deterministically; test enforces spread |
| 8 | 404 quiz explanations were 1-2 words ("Definition.") | Feedback is where learning happens | All 90 lessons' explanations rewritten (why right, why tempting wrong answers fail) |
| 9 | One quiz item had two identical options | Unanswerable | Fixed and tested |
| 10 | Plain-language text of 36-60 words in 30 lessons; 33 worked examples under 55 words | Beginners meet the plain level first | Rubric-driven additions to ~65 lessons |
| 11 | Heading levels skipped on Home and plan (h1 then h3) | Screen-reader navigation | Fixed |
| 12 | Long code lines created a scroll region keyboard users cannot reach (Statistics Lab, mobile) | Accessibility | Code blocks now wrap |
| 13 | Sidebar said v0.4 and sounded final | Honesty/version | Version read from code; status text kept explicit |

## The 13 stages
| Stage | What the beginner meets | Confusion / wrong-decision risk | Guardrail |
|---|---|---|---|
| 1 Terminology | Glossary (88 terms incl. SD, SE, CI, p-value, PICO, PROSPERO ...) | Acronyms in lessons | Test fails if a beginner lesson uses an undefined acronym |
| 2 Choosing a review type | Lesson 3, Method Wizard | Calling a narrative summary "systematic"; choosing meta-analysis when studies are not comparable | Wizard states limits; lesson 3 quiz on when pooling is inappropriate |
| 3 Forming a question | Lesson 4 (PICO/PECO/PCC) | Vague outcomes | Examples of reviewable vs unreviewable outcomes |
| 4 Novelty and feasibility | Lessons 5, 6, 88; Topic Explorer | "Zero hits means novel"; tiny pilot overgeneralised | Known-item sensitivity check; pilot uncertainty shown; **topic is never chosen for you** |
| 5 Protocol | Lessons 7, 8 | Deciding outcomes after seeing data; thinking registration = peer review | Decision log; integrity checks flag outcome switching |
| 6 Searching | Lessons 9-13 | Pasting a sentence into PubMed; unlogged searches | Search log with exact string and date; reproducibility lesson |
| 7 Screening | Lessons 14-16 | Single unrecorded screener; AI as second reviewer | App refuses AI as a reviewer; kappa and reasons recorded |
| 8 Extraction | Lessons 17-20, 85 | Fly count as n; shared control counted twice; SE read as SD | Unit-of-analysis fields; dependence flags; SD/SE lesson and checks |
| 9 Risk of bias | Lessons 21-23 | Summing domains; treating silence as low risk | Domain-based display; "unclear" kept visible |
| 10 Choosing methods | Lessons 27-50; Method register | Using an unreliable method for publication | Register labels each method's benchmark class and use level; none is "publication-ready" |
| 11 Analysis | Statistics Lab, Virtual Lab | Reading I-squared as a model-choice rule; omitting the prediction interval | Prediction interval shown with the pooled result; lessons 32-35 |
| 12 Interpretation | Lessons 74, 52 | "Non-significant = no effect"; causal wording for between-study moderators | Wording checks in Manuscript Studio; interpretation drills |
| 13 Manuscript | Manuscript Studio, lessons 75-79 | Numbers typed from memory; undisclosed AI use | Sections built from stored verified outputs; readiness and traceability tab; AI-use disclosure prompt |

## Abandonment risks still open
* The plan is long (about 48 weeks at 6 h/week for a solo beginner; the published team figure is 67 weeks for clinical reviews with about five authors). It is honest, but discouraging; supervision and a second reviewer would make it easier.
* On a narrow (phone-sized) window Streamlit keeps the sidebar open over the page after navigation; this is Streamlit's behaviour and was not changed. The app targets a Mac desktop browser.
* No real user has tested wording, pacing or the order of lessons.
