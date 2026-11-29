# Guide for expert reviewers

Thank you for considering a review. **No part of MetaLab Academy has yet been reviewed by a qualified human expert.** Everything is AI-drafted and checked only by automated tests, benchmarks against R packages and a heuristic quality rubric. Please do not describe any content as expert-reviewed unless you have reviewed it and said so in writing.

## How to get material
In the app: **Quality & Expert Review > Expert review packages** lists packages by area (statistics, search and screening, risk of bias and appraisal, education, disciplines, integrity and ethics, and more). Each package lists what to check, the files involved, specific questions and the relevant lesson text, and can be downloaded as Markdown. Nothing is sent anywhere by the app: you choose whether and how to share a package.

## What most needs expert eyes (in priority order)
1. **Statistics** (STATISTICAL_METHODS_REGISTER.md): estimators, assumptions, tolerances, the cases marked "not available" and "exploratory". Benchmarked against metafor 4.4.0/5.0.1, meta 8.5.0, netmeta 3.6.1, clubSandwich 0.5.10; mada, bayesmeta, dosresmeta and metasens were not available for comparison.
2. **Lessons with numbers** (CURRICULUM_QUALITY_AUDIT.md lists scores; the quantitative lessons 24-50 and 57-70 matter most).
3. **Quiz questions**: one best answer? plausible distractors? Please sample 20 or more. All quiz explanations were rewritten in v0.5 and have not been reviewed.
4. **Research-integrity detectors** (RESEARCH_INTEGRITY.md): are the patterns and stated limits appropriate?
5. **Learning plan estimates** (First Paper Plan): are the hours realistic for a biologist new to evidence synthesis?

## How to record a review
For each item write: reviewer name and qualification, date, what you examined (lesson number, function name, file), verdict (accurate / needs change / wrong), and the change requested. Send it to the project owner. The owner records it in the claims register (`metalab/claims.json`, field `human_review`) and in `RESEARCH_DECISIONS.md`. Reviews must never be entered under an AI's name.

## What the quality rubric is and is not
CURRICULUM_QUALITY_AUDIT.md scores each lesson 0-3 on 11 dimensions from mechanical signals (length, structure, numbers, explanation quality, citations...). It is a triage tool written by the same AI that drafted the lessons. A high score never means correct.
