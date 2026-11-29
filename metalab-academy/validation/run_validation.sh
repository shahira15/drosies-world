#!/usr/bin/env bash
# Re-generate the R/metafor reference on THIS machine and run the benchmark suite.
# Mac:  brew install --cask r   (or install R from https://cran.r-project.org/)
#       Rscript -e 'install.packages(c("metafor","metadat","jsonlite","clubSandwich","ape","lme4"))'
# Ubuntu: sudo apt-get install r-base-core r-cran-metafor r-cran-metadat r-cran-jsonlite
set -euo pipefail
cd "$(dirname "$0")/.."
RS="${RSCRIPT:-Rscript}"   # set RSCRIPT to an isolated env's Rscript (see validation/env/)
$RS validation/make_reference.R
$RS validation/make_reference_v04.R     # advanced methods II (needs clubSandwich, ape, lme4 too)
if $RS -e 'quit(status = !all(sapply(c("netmeta","meta"), requireNamespace, quietly = TRUE)))'; then $RS validation/make_reference_v05.R; else echo "netmeta/meta missing: skipping specialist benchmarks (see validation/env/)"; fi
python3 -m pytest -q tests/test_validation_r.py tests/test_advanced_r.py tests/test_advanced2_r.py tests/test_vs_specialists.py
echo "Reference provenance:"; python3 - <<'PY'
import json; print(json.load(open("validation/reference/reference.json"))["meta"]); print(json.load(open("validation/reference/reference_v04.json"))["meta"])
PY
