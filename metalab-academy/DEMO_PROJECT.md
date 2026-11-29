# Demonstration project (fictional data)

Use the **Virtual Lab** to see a whole evidence-synthesis workflow without touching real data. Every number is **fictional**, generated with a fixed seed; the "verifier" in the simulation is labelled fictional and is not a person.

1. *Virtual Lab > choose a scenario* (e.g. fly lifespan and diet, a clinical drug trial, an education intervention, plant yield, microbial counts).
2. Work through: protocol decisions, searching and deduplicating the supplied records, screening with a second (simulated) reviewer and kappa, extraction with the shared-control trap, risk of bias, effect sizes, pooling with heterogeneity and a prediction interval, sensitivity analysis, PRISMA flow, a draft Results paragraph.
3. Check yourself: *Practice > Drills*, then compare with the worked answer.
4. The automated test `tests/test_pipeline_e2e.py` runs the same pipeline end to end and recomputes every number independently, which shows the software's stages connect, not that a real review will be right.

When ready, create a **real project** in the Research Workspace. The app keeps the demonstration and real projects separate and will not let simulated data into a real project.
