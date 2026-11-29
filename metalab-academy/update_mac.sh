#!/usr/bin/env bash
# Safely update an existing MetaLab checkout (cloned with git) to the latest commit of the development branch, WITHOUT touching your data.
# Order of operations: (1) refuse if you have uncommitted changes to tracked files, (2) back up your database, (3) fetch, (4) fast-forward only (never discards local commits),
# (5) update Python packages, (6) re-open the database and compare counts before/after, (7) print how to roll back. It never merges into main and never uses --force.
# Environment: METALAB_BRANCH (default claude/gracious-keller-iihmdt), METALAB_REMOTE (default origin), METALAB_SKIP_PIP=1 (skip package install).
set -euo pipefail
cd "$(dirname "$0")"
BRANCH="${METALAB_BRANCH:-claude/gracious-keller-iihmdt}"; REMOTE="${METALAB_REMOTE:-origin}"
command -v git >/dev/null || { echo "STOPPED: git is not installed (macOS: run 'xcode-select --install')."; exit 2; }
git rev-parse --is-inside-work-tree >/dev/null 2>&1 || { echo "STOPPED: this folder is not a git checkout (downloaded as a ZIP?). Re-download or clone again; your data/ folder can be copied over."; exit 2; }
if [ -n "$(git status --porcelain --untracked-files=no)" ]; then echo "STOPPED: you have uncommitted changes to tracked files:"; git status --short --untracked-files=no; echo "Nothing was changed. Save or discard them yourself, then run this again."; exit 2; fi
PYBIN=".venv/bin/python"; [ -x "$PYBIN" ] || PYBIN="python3"
DB="data/metalab.sqlite"; BEFORE="none"
if [ -f "$DB" ]; then
  echo "1/6 Backing up your database first..."; "$PYBIN" tools/backup_restore.py backup >/dev/null || { echo "STOPPED: backup failed; nothing was changed."; exit 2; }
  LATEST=$(ls -1t data/backups/metalab-*.sqlite | head -1); echo "    backup: $LATEST"
  BEFORE=$("$PYBIN" -c "import sys; sys.path.insert(0,'tools'); import backup_restore as b; print(b.inspect('$DB'))")
else echo "1/6 No database yet - nothing to back up."; fi
OLD=$(git rev-parse --short HEAD)
echo "2/6 Fetching $BRANCH from $REMOTE..."; git fetch "$REMOTE" "$BRANCH"
NEW=$(git rev-parse --short FETCH_HEAD)
if git merge-base --is-ancestor HEAD FETCH_HEAD; then :; else echo "STOPPED: your checkout has commits that are not in $BRANCH, so a fast-forward is impossible. Nothing was changed."; exit 2; fi
echo "3/6 Updating code $OLD -> $NEW (fast-forward only)..."
if git show-ref --verify --quiet "refs/heads/$BRANCH"; then git checkout "$BRANCH"; git merge --ff-only FETCH_HEAD; else git checkout -b "$BRANCH" FETCH_HEAD; fi
if [ "${METALAB_SKIP_PIP:-0}" != "1" ]; then echo "4/6 Updating Python packages..."; "$PYBIN" -m pip install --quiet -r requirements.txt; else echo "4/6 Skipping package install (METALAB_SKIP_PIP=1)."; fi
mkdir -p data data/backups; chmod +x academy "MetaLab Academy.command" run.sh install_mac.sh update_mac.sh backup.sh restore.sh 2>/dev/null || true
echo "5/6 Checking your data is intact..."
if [ -f "$DB" ]; then
  "$PYBIN" -c "
import sys; sys.path.insert(0,'.'); sys.path.insert(0,'tools')
import backup_restore as b; from metalab.store import Store
Store('$DB')                      # opens and upgrades the schema in place (adds columns/tables, never removes data)
print('after :', b.inspect('$DB'))"
  echo "before: $BEFORE"
  AFTER=$("$PYBIN" -c "import sys; sys.path.insert(0,'tools'); import backup_restore as b; print(b.inspect('$DB'))")
  [ "$BEFORE" = "$AFTER" ] || { echo "WARNING: the counts differ. Your pre-update backup is $LATEST - restore it with ./restore.sh $LATEST"; exit 3; }
  echo "    identical counts: OK"
fi
echo "6/6 Done. Version: $("$PYBIN" -c 'import metalab; print(metalab.__version__)')   commit $NEW"
echo "To roll the code back:   git checkout $OLD     (your data is unaffected; to restore data: ./restore.sh <backup>)"
