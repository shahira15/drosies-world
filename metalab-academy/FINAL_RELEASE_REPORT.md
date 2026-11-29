# MetaLab Academy v0.5.0 - final release report (2026-11-29)

**Status: release candidate for the owner's own use. Not expert-reviewed, not publicly deployed, not merged into main.** All changes are inside `metalab-academy/` on branch `claude/gracious-keller-iihmdt`; before every push the branch diff against `origin/main` outside `metalab-academy/` was checked and was empty (`tools/safe_push.sh`). Drosie's World files, workflows, CNAME and deployment settings were not touched.

## 1. Test results
925 passed, 1 skipped, 0 failed (TESTING_REPORT.md). UI audit: 41 views, 1 minor third-party violation, no reflow problems at 390 px.

## 2. Curriculum quality audit (CURRICULUM_QUALITY_AUDIT.md)
11-dimension heuristic rubric over all 90 lessons (AI self-review, **not expert review**). Findings before fixes: quiz explanations 1-2 words in 83 lessons (404 items); 393/477 correct answers were option A; one duplicate option; plain text under 60 words in 30 lessons; worked examples under 55 words in 33; 50 lessons under 300 words of core explanation. After fixes: 90/90 meet the rubric. Mean scores (0-3): depth 2.16, beginner clarity 2.76, mathematical correctness 3.00 (44 quantitative lessons), assumptions and limits 2.46, worked example 2.52, exercises 2.09, quiz quality 2.94, citations 2.57, interdisciplinary 2.91, redundancy 3.00, coverage 2.92. A pass means no weakness was detected mechanically; it does not mean correct. Claims register: 73 claims, 45 supported (abstract level), 18 partial, 10 unverified, **0 human-reviewed**; 142 references verified bibliographically only.

## 3. Resource verification statistics
221 registry entries: 209 specific, 12 search-engine shortcuts. **Human-examined: 0.** Crossref-confirmed DOI records: 17 (title, publisher, year match; availability and cost not checked). Link-checked: 1 (earlier session). 20 specific resources added (books, tutorials, courses, societies); generic publisher pages replaced by DOIs. The build environment could reach only Crossref, PubMed and conda, so no new page could be opened. The Mac workflow (RESOURCE_VERIFICATION_GUIDE.md) records official URL, organisation, availability, access, price model, relevance and date. Networking and opportunity directories (dates, fees, eligibility) remain unverified candidates.

## 4. Statistical validation status
Benchmarked against metafor 4.4.0/5.0.1, meta 8.5.0, netmeta 3.6.1 (isolated R 4.4.3), clubSandwich 0.5.10 and base R. Register classes: specialist-benchmarked (ratio effect sizes, common and random-effects pooling, MH/Peto, small-study tests, NMA), metafor-benchmarked in part (SMD, meta-regression, multilevel, multivariate, phylogenetic, Bayesian, IPD, continuity-correction sensitivity), formula-only (hazard-ratio extraction, power), none (7 unsupported cases). **No method is labelled publication-ready.** Not benchmarked: mada, bayesmeta, dosresmeta, metasens, robumeta, mvmeta (not obtainable here). Not expert-validated.

## 5. Remaining scientific and technical limitations
KNOWN_LIMITATIONS.md (26 items). Headlines: nothing is expert-reviewed; ~65 lessons received AI-written additions and ~450 quiz explanations were rewritten, all unreviewed; the plan's hour estimates are the author's planning figures, untested on learners; the beginner walk-through was an AI persona, not real users; the macOS scripts were rehearsed on Linux, not on a real Mac; screen-reader and manual keyboard testing were impossible; several advanced methods exist only as lessons plus external workflows; single local user, unencrypted SQLite, backups are your responsibility.

## 6. Commands
Updating your Mac and backing up/restoring: MAC_INSTALL.md section B and BACKUP_RECOVERY.md (also printed in the hand-over message).

## 7. Decisions that remain yours
Research topic (Milestone 3), licence, any public deployment, registration, submission, contacting people, expert reviewers, resource verification.
