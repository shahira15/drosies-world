# Backup and recovery

**What to protect:** `metalab-academy/data/metalab.sqlite` (learning progress, plan ticks, research projects, decisions, audit log, networking notes). Code can always be re-downloaded; this file cannot.

## Back up
```bash
cd ~/Desktop/drosies-world/metalab-academy
./academy backup          # writes data/backups/metalab-YYYYMMDD-HHMMSS.sqlite (safe while the app is open)
./academy backups         # lists backups with their contents (modules completed, projects, notes)
```
A backup on the same disk does not protect you from a lost or damaged laptop: **copy the newest file to another drive or a cloud folder you control** (Time Machine also works; it copies the whole folder).
Inside the app, *Research Workspace* offers a JSON export of a project for sharing with a mentor (optionally without personal data).

## Restore
1. Close the app (Ctrl+C in the Terminal window that runs it).
2. `./academy restore data/backups/metalab-YYYYMMDD-HHMMSS.sqlite`
3. The tool verifies the backup (integrity check, must look like a MetaLab database), **makes a safety copy of your current database** (`...-before-restore.sqlite`), then replaces it. A damaged or foreign file is refused and nothing changes.
4. `./academy doctor`, then `./academy start`.

## If the database is damaged ("database disk image is malformed")
`./academy doctor` reports it. Restore the most recent backup. If there is none, copy `data/metalab.sqlite` somewhere safe first, then try `sqlite3 data/metalab.sqlite ".recover"` (a command-line tool included with macOS) into a new file, and check it with `./academy doctor`.

## Moving to a new Mac
Install (MAC_INSTALL.md section A), start once, close, then copy your backup file over `data/metalab.sqlite` using the restore command.

## What a backup does not contain
Python packages (re-installed by `./install_mac.sh`), downloaded PDFs (the app never stores copyrighted PDFs) and anything outside `data/`.
