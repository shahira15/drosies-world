# Container with EVERY package used by the benchmarks and external workflows, from CRAN (needs network at build time). NOT built or run by the developer (no Docker daemon available).
#   docker build -t metalab-bench validation/env && docker run --rm -v "$PWD":/work -w /work metalab-bench ./validation/run_validation.sh
FROM rocker/r-ver:4.4.3
RUN R -q -e 'options(repos = c(CRAN = "https://packagemanager.posit.co/cran/2025-03-01")); install.packages(c("metafor","metadat","meta","netmeta","mada","bayesmeta","dosresmeta","metasens","clubSandwich","robumeta","mvmeta","lme4","ape","jsonlite","weightr","puniform","metaplus"))'
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-pip && pip3 install --break-system-packages numpy scipy pandas pytest
ENV RSCRIPT=Rscript
