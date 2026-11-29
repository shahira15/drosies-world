#!/usr/bin/env bash
# Push the MetaLab development branch ONLY if the branch contains no change outside metalab-academy/ (relative to origin/main).
# Never merges, never touches main, never pushes any other branch.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
BRANCH="claude/gracious-keller-iihmdt"
[ "$(git branch --show-current)" = "$BRANCH" ] || { echo "REFUSING: current branch is not $BRANCH"; exit 1; }
git fetch -q origin main
OUT=$(git diff --name-only origin/main HEAD | grep -v '^metalab-academy/' || true)
if [ -n "$OUT" ]; then echo "REFUSING TO PUSH: changes outside metalab-academy/ vs origin/main:"; echo "$OUT"; exit 2; fi
git ls-tree -r --name-only HEAD | grep -q '^\.github/' && { echo "REFUSING: .github/ exists on this branch"; exit 3; }
git push -q origin "$BRANCH"; echo "pushed $(git rev-parse --short HEAD); diff vs origin/main outside metalab-academy/: none"
