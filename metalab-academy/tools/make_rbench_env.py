#!/usr/bin/env python3
"""Create the benchmark R environment WITHOUT conda installed, using py-rattler (pip install py-rattler). This is how the developer built /opt/rbench in a sandbox where only conda-forge was reachable.
usage: python3 tools/make_rbench_env.py [target_prefix]   -> then:  <prefix>/bin/Rscript validation/make_reference_v05.R"""
import asyncio, sys
from rattler import solve, install, Platform, VirtualPackage
SPECS = ["r-base=4.4", "r-metafor", "r-metadat", "r-meta", "r-netmeta", "r-lme4", "r-ape", "r-metaplus", "r-weightr", "r-puniform", "r-jsonlite"]
async def main(prefix):
    vp = VirtualPackage.detect(); recs = await solve(["conda-forge"], SPECS, platforms=[Platform.current(), Platform("noarch")], virtual_packages=vp)
    await install(recs, target_prefix=prefix); print("installed", len(recs), "packages into", prefix)
if __name__ == "__main__": asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "/opt/rbench"))
