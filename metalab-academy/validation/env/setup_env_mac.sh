#!/usr/bin/env bash
# One-time setup of the benchmark environment on a Mac (no root needed). Takes ~10 minutes.
set -euo pipefail
cd "$(dirname "$0")/../.."
if ! command -v micromamba >/dev/null; then echo "Installing micromamba via Homebrew (brew install micromamba) ..."; brew install micromamba; fi
micromamba create -y -f validation/env/environment.yml
eval "$(micromamba shell hook -s bash)"; micromamba activate metalab-bench
Rscript -e 'install.packages(c("mada","bayesmeta","dosresmeta","metasens","clubSandwich","robumeta","mvmeta"), repos = "https://cloud.r-project.org")'
Rscript -e 'for (p in c("metafor","meta","netmeta","mada","bayesmeta","dosresmeta","metasens","clubSandwich")) cat(sprintf("%-14s %s\n", p, tryCatch(as.character(packageVersion(p)), error = function(e) "MISSING")))'
echo "Activate later with:  eval \"\$(micromamba shell hook -s bash)\" && micromamba activate metalab-bench   then   RSCRIPT=\$(which Rscript) ./validation/run_validation.sh"
