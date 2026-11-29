# Resource verification guide (macOS) - v0.5

**Why this exists.** MetaLab Academy lists learning resources, organisations, communities and opportunity directories. The build environment could not open most of those websites, so nearly every entry is a **candidate**. Only you, on your Mac, can verify them. Verification here has **four separate levels**; they are never mixed:

| Level | Meaning | Who/what can do it | What it does NOT show |
|---|---|---|---|
| candidate | Listed from the author's knowledge | - | anything |
| bibliographic record confirmed | A DOI exists in Crossref with a matching title, publisher and year (`tools/verify_resource_dois.py`) | a program | that the page is available, free, current or useful |
| link-checked | The URL answered on a date (`tools/check_links.py`) | a program | what the page says |
| **page examined by a human** | A person opened the official page and recorded what they saw | **you** | whether it supports a particular claim (that is the claims registry) |

Only the last level supports the word "verified". The app never records an AI or a program as a verifier.

## What you record for each resource (human)
Official URL (confirm it is the official one) · title seen · organisation/publisher named on the page · availability (available / partly available / unavailable / moved) · access requirements (none / free registration / institutional access / purchase / other) · price model (free / paid / mixed / unknown) · educational relevance for the listed modules (high / medium / low / none) · version or date seen · notes · your name · the date you looked.

## Steps
From the project folder `metalab-academy` (the one-command launcher also exposes these; see `MAC_INSTALL.md`):

```bash
# 1. (optional) record which DOIs exist in Crossref - works without opening any resource page
.venv/bin/python tools/verify_resource_dois.py

# 2. machine pre-fill: fetches each page politely (1 request/second, no logins, no paywall bypass) and writes what a machine can see into a CSV queue
.venv/bin/python tools/verify_resources.py --out queue.csv --category "Textbooks"

# 3. EITHER walk through pages interactively (opens each in your browser; nothing is recorded unless you type the page title you really saw)
.venv/bin/python tools/verify_batch.py run --verifier "human:Your Name" --batch 10 --category "Textbooks"

# 3b. OR open queue.csv in a spreadsheet, read the machine_observation column while looking at each page, fill the human columns, save, then:
.venv/bin/python tools/verify_batch.py import queue.csv
```

Search shortcuts (entries whose names start with "SEARCH:" or "Search:") open a search engine, not a resource. They are excluded from the machine queue and cannot be verified as resources.

## Networking and opportunity directories
Organisations, communities, conferences and funding directories change often (dates, fees, eligibility, deadlines). Copy any date, price or eligibility **only from what you see on the official page, with the date**. MetaLab never contacts anyone, never applies for anything on your behalf, and stores your networking notes only on your computer.

## Current statistics
The statistics shown in the app (Knowledge Universe > Verification statistics) and in `FINAL_RELEASE_REPORT.md` are computed from the registry and your local ledger. At release the number of human-examined entries is **0**: that work is yours to do and is the main reason the Knowledge Universe is labelled "candidates".
