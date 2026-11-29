#!/usr/bin/env python3
"""Read-only health check for your MetaLab install. Changes nothing. Prints problems with the exact fix.
  python3 tools/doctor.py [--db data/metalab.sqlite]"""
import argparse, importlib, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))


def checks(db):
    out = []
    def add(level, name, detail, fix=""): out.append((level, name, detail + (f"  -> {fix}" if fix else "")))
    v = sys.version_info; vs = f"{v.major}.{v.minor}.{v.micro}"
    if v >= (3, 10): add("OK", "Python", vs)
    else: add("PROBLEM", "Python", vs, "install Python 3.10 or newer (macOS: `brew install python@3.12`)")
    for m in ("streamlit", "numpy", "scipy", "pandas", "plotly"):
        try: mod = importlib.import_module(m); add("OK", f"package {m}", getattr(mod, "__version__", "installed"))
        except Exception: add("PROBLEM", f"package {m}", "not installed in this Python", "run ./install_mac.sh (or: .venv/bin/pip install -r requirements.txt)")
    try:
        import metalab; add("OK", "MetaLab", f"version {metalab.__version__}")
    except Exception as e: add("PROBLEM", "MetaLab", str(e)[:80], "run from the metalab-academy folder")
    import backup_restore as BR
    p = Path(db)
    if p.exists():
        try: add("OK", "Database", f"{p} - {BR.inspect(p)}")
        except ValueError as e: add("PROBLEM", "Database", str(e), "restore a backup: ./academy restore <file>  (list: ./academy backups)")
    else: add("NOTE", "Database", f"{p} does not exist yet (it is created the first time you start the app)")
    bk = sorted(p.parent.glob("backups/metalab-*.sqlite")); add("NOTE", "Backups", f"{len(bk)} found" + (f"; latest {bk[-1].name}" if bk else "; none yet - run ./academy backup"))
    try:
        br = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True, text=True, timeout=10).stdout.strip()
        cm = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True, timeout=10).stdout.strip()
        add("OK" if cm else "NOTE", "Code", f"branch {br or '(detached)'} at {cm}" if cm else "not a git checkout (fine if you downloaded a ZIP)")
    except Exception: add("NOTE", "Code", "git not available")
    free = shutil.disk_usage(str(ROOT)).free // 2**20
    add("OK" if free > 500 else "PROBLEM", "Disk space", f"{free} MB free", "" if free > 500 else "free at least 500 MB")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--db", default=str(ROOT / "data" / "metalab.sqlite")); a = ap.parse_args(argv); res = checks(a.db)
    for lvl, n, d in res: print(f"[{lvl:7}] {n}: {d}")
    return 1 if any(l == "PROBLEM" for l, _, _ in res) else 0


if __name__ == "__main__": sys.exit(main())
