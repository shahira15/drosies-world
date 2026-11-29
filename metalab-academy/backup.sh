#!/usr/bin/env bash
# Back up your local MetaLab database (learning progress, plan ticks, projects, notes). Safe while the app is running. Nothing is deleted.
set -euo pipefail
cd "$(dirname "$0")"
PYBIN=".venv/bin/python"; [ -x "$PYBIN" ] || PYBIN="python3"
"$PYBIN" tools/backup_restore.py backup "$@"
echo "Tip: copy the newest file in data/backups/ to another drive or cloud folder you control; a backup on the same disk does not protect against a lost laptop."
