#!/usr/bin/env bash
# MetaLab Academy - macOS installer. Safe to run more than once. It only creates/updates the local virtual environment (.venv) and the empty data folder;
# it never touches your database, never downloads anything except Python packages from PyPI, and sends no data anywhere.
set -euo pipefail
cd "$(dirname "$0")"
[ "$(uname -s)" = "Darwin" ] || echo "NOTE: this installer is written for macOS; on $(uname -s) it should still work if Python 3.10+ is installed."
PY=""
for c in python3.13 python3.12 python3.11 python3.10 python3; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)' 2>/dev/null; then PY="$c"; break; fi
done
if [ -z "$PY" ]; then
  echo "STOPPED: Python 3.10 or newer was not found."
  echo "Install it with Homebrew:   brew install python@3.12      (Homebrew: https://brew.sh)"
  echo "or from https://www.python.org/downloads/macos/ - then run ./install_mac.sh again."
  exit 1
fi
echo "Using $($PY --version) at $(command -v $PY)"
if [ ! -d .venv ]; then "$PY" -m venv .venv; echo "Created .venv"; else echo ".venv already exists (kept)"; fi
.venv/bin/python -m pip install --quiet --upgrade pip
.venv/bin/python -m pip install --quiet -r requirements.txt
mkdir -p data data/backups
chmod +x academy "MetaLab Academy.command" run.sh install_mac.sh update_mac.sh backup.sh restore.sh 2>/dev/null || true
echo
.venv/bin/python tools/doctor.py || { echo "The health check reported a problem (see above)."; exit 1; }
echo
echo "Installed. Start the academy with:   ./academy start"
echo "Your learning progress and projects are stored ONLY in:  $(pwd)/data/metalab.sqlite   (back up with ./academy backup)"
