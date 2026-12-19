# Build verification record (v1.0.0, provisional; third pass, 2026-12-19)

Both archives were rebuilt locally with `python3 tools/build_archive.py` from the repository commit that precedes the commit adding this file (`release/` is excluded from the archives). **They have not been deposited anywhere. A new Zenodo deposit needs the author's explicit approval.**

| Archive | SHA-256 | Bytes | Entries |
|---|---|---|---|
| `drosies-world-v1.0.0-archival-full.zip` (original illustrations; use only after the illustrator-agreement scope check) | `b970c4cf35243c59ebdd747b2a205a8ba8a249e255b0d02f602fc4f98bc41347` | 11,399,663 | 359 |
| `drosies-world-v1.0.0-archival-placeholders.zip` (neutral placeholders; selected edition for the initial release) | `bcbc05c095a3a228ad1f1471c22538177e60edae5c8de4f4b69336117ad2e2a0` | 1,649,095 | 359 |

Checks performed (Python 3.13, Linux): `unzip -t` passed for both; `--check` rebuild in place byte-identical for both; build from a fresh `git clone` at the same commit byte-identical for both; neither archive contains a fixture file. Site suite (Chromium) on both extracted editions, Scientists page tests (105/105 each), citation validator (319/319), Genetics engine (58/58): results and remaining failures in `docs/TESTING.md`.

Contents reflect: Scientists Read Drosie as merged to `main` (PR #18), book links and citations from PR #19 (default citation version 1.1; concept DOI for general links; version 1.0 retained), `.zenodo.json` referencing the version 1.1 DOI. Not verified: other operating systems or zlib builds (compressed bytes may differ; compare `RELEASE_MANIFEST.txt`).
