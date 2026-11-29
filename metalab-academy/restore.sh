#!/usr/bin/env bash
# Restore a backup made by ./backup.sh.   Usage: ./restore.sh data/backups/metalab-YYYYMMDD-HHMMSS.sqlite
# The backup is verified first; a safety copy of your CURRENT database is made before anything is replaced. Close the app first.
set -euo pipefail
cd "$(dirname "$0")"
[ $# -ge 1 ] || { echo "Usage: ./restore.sh <backup file>   (list them: ./academy backups)"; exit 2; }
PYBIN=".venv/bin/python"; [ -x "$PYBIN" ] || PYBIN="python3"
if pgrep -f "streamlit run app.py" >/dev/null 2>&1; then echo "STOPPED: the app seems to be running. Close it (Ctrl+C in its Terminal window) and try again."; exit 2; fi
"$PYBIN" tools/backup_restore.py restore "$@"
