#!/usr/bin/env python3
"""Backup and restore of YOUR local MetaLab database (learning progress, plan ticks, research projects, networking notes, audit log).

  python3 tools/backup_restore.py backup  [--db data/metalab.sqlite] [--dir data/backups]
  python3 tools/backup_restore.py verify  <backup.sqlite>
  python3 tools/backup_restore.py restore <backup.sqlite> [--db data/metalab.sqlite] [--yes]
  python3 tools/backup_restore.py list    [--dir data/backups]

Safety rules: backups use SQLite's online-backup API (consistent even while the app is open); every backup gets a SHA-256 manifest line and an integrity check; restore verifies the backup
first and ALWAYS makes a safety copy of the current database before replacing it; nothing is ever deleted automatically. Data never leaves your computer."""
import argparse, datetime, hashlib, json, shutil, sqlite3, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = ROOT / "data" / "metalab.sqlite"; DEFAULT_DIR = ROOT / "data" / "backups"
REQUIRED_TABLES = {"profile", "progress", "projects"}          # a MetaLab database always has these


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def inspect(path):
    """Open read-only; return dict(integrity, tables, counts). Raises ValueError if it is not a usable MetaLab database."""
    try: c = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    except sqlite3.Error as e: raise ValueError(f"cannot open: {e}")
    try:
        integ = c.execute("PRAGMA integrity_check").fetchone()[0]; tables = {r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if integ != "ok": raise ValueError(f"integrity check failed: {integ}")
        if not REQUIRED_TABLES <= tables: raise ValueError("not a MetaLab database (missing " + ", ".join(sorted(REQUIRED_TABLES - tables)) + ")")
        cnt = lambda sql: c.execute(sql).fetchone()[0]
        return dict(integrity=integ, tables=len(tables), profile_keys=cnt("SELECT COUNT(*) FROM profile"), modules_completed=cnt("SELECT COUNT(*) FROM progress WHERE completed=1"), projects=cnt("SELECT COUNT(*) FROM projects"),
                    quiz_attempts=cnt("SELECT COUNT(*) FROM quiz_attempts") if "quiz_attempts" in tables else 0, notes=cnt("SELECT COUNT(*) FROM notes") if "notes" in tables else 0)
    except sqlite3.Error as e: raise ValueError(f"unreadable: {e}")
    finally: c.close()


def backup(db=DEFAULT_DB, dest=DEFAULT_DIR, stamp=None):
    db, dest = Path(db), Path(dest)
    if not db.exists(): raise FileNotFoundError(f"no database at {db} (nothing to back up yet)")
    dest.mkdir(parents=True, exist_ok=True); stamp = stamp or datetime.datetime.now().strftime("%Y%m%d-%H%M%S"); out = dest / f"metalab-{stamp}.sqlite"; n = 1
    while out.exists(): out = dest / f"metalab-{stamp}-{n}.sqlite"; n += 1
    src = sqlite3.connect(str(db)); dst = sqlite3.connect(str(out))
    try: src.backup(dst)
    finally: dst.close(); src.close()
    info = inspect(out)
    with open(dest / "MANIFEST.txt", "a") as m: m.write(f"{sha256(out)}  {out.name}  {json.dumps(info)}\n")
    return out, info


def restore(backup_file, db=DEFAULT_DB, dest=DEFAULT_DIR, stamp=None):
    backup_file, db = Path(backup_file), Path(db); info = inspect(backup_file)                          # refuses a damaged or foreign file BEFORE touching anything
    safety = None
    if db.exists(): safety, _ = backup(db, dest, stamp=(stamp or datetime.datetime.now().strftime("%Y%m%d-%H%M%S")) + "-before-restore")
    db.parent.mkdir(parents=True, exist_ok=True)
    for ext in ("-wal", "-shm"):                                                                         # stale journal files belong to the OLD database
        j = Path(str(db) + ext)
        if j.exists(): j.unlink()
    tmp = Path(str(db) + ".restoring"); shutil.copyfile(backup_file, tmp); tmp.replace(db)
    return dict(restored=inspect(db), backup=info, safety_copy=str(safety) if safety else None)


def listing(dest=DEFAULT_DIR):
    out = []
    for p in sorted(Path(dest).glob("metalab-*.sqlite")):
        try: out.append((p.name, p.stat().st_size, inspect(p)))
        except ValueError as e: out.append((p.name, p.stat().st_size, {"error": str(e)}))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("cmd", choices=["backup", "verify", "restore", "list"]); ap.add_argument("file", nargs="?")
    ap.add_argument("--db", default=str(DEFAULT_DB)); ap.add_argument("--dir", default=str(DEFAULT_DIR)); ap.add_argument("--yes", action="store_true"); a = ap.parse_args(argv)
    try:
        if a.cmd == "backup": o, i = backup(a.db, a.dir); print("backup written:", o); print("contents:", i)
        elif a.cmd == "verify": print("OK:", inspect(a.file or ap.error("verify needs a file")))
        elif a.cmd == "list":
            for n, sz, i in listing(a.dir): print(f"{n}  {sz // 1024} KB  {i}")
        else:
            if not a.file: ap.error("restore needs a backup file")
            print("backup contents:", inspect(a.file))
            if not a.yes and input("Replace the current database with this backup? A safety copy of the current one is made first. Type YES: ").strip() != "YES": print("cancelled; nothing changed"); return 1
            r = restore(a.file, a.db, a.dir); print("restored:", r["restored"]); print("safety copy of the previous database:", r["safety_copy"])
    except (ValueError, FileNotFoundError) as e: print("STOPPED:", e); return 2
    return 0


if __name__ == "__main__": sys.exit(main())
