# Installing and updating MetaLab Academy on a Mac (v0.5)

Everything runs **on your Mac only**. No account, no cloud, no data leaves the computer. Your learning progress, plan ticks, research projects and notes live in one file: `metalab-academy/data/metalab.sqlite`. Git never tracks that file, so updating the code never overwrites it.

## A. First-time install (new computer, or no checkout yet)
```bash
cd ~/Desktop
git clone https://github.com/shahira15/drosies-world.git
cd drosies-world
git fetch origin claude/gracious-keller-iihmdt
git checkout -b claude/gracious-keller-iihmdt FETCH_HEAD
cd metalab-academy
./install_mac.sh
./academy start
```
`install_mac.sh` finds Python 3.10 or newer (if none: `brew install python@3.12`), creates `.venv`, installs the packages and runs a health check. `./academy start` opens http://localhost:8501 (bound to your own computer only). You can also double-click **MetaLab Academy.command** in Finder (macOS may ask you to allow it once: right-click, Open).

## B. Update an EXISTING installation (your current checkout at commit 23dce34) without losing data
Your checkout was made with `git checkout 23dce34` (a "detached HEAD"). These commands move it to the development branch. They were rehearsed in an automated test (`tests/test_update_existing_install.py`) against a copy of your exact starting state: every table and row of the database was identical afterwards.

```bash
cd ~/Desktop/drosies-world/metalab-academy
mkdir -p data/backups
cp data/metalab.sqlite "data/backups/BEFORE-v0.5-$(date +%Y%m%d-%H%M%S).sqlite"
```
(If `data/metalab.sqlite` does not exist yet, the `cp` line prints an error; that is fine, you have no data to protect.)

```bash
git status --short --untracked-files=no
```
This must print nothing. If it lists files, you changed tracked files; stop and ask for help rather than continuing.

```bash
git fetch origin claude/gracious-keller-iihmdt
git checkout -b claude/gracious-keller-iihmdt FETCH_HEAD
.venv/bin/pip install -r requirements.txt
chmod +x academy install_mac.sh update_mac.sh backup.sh restore.sh "MetaLab Academy.command"
./academy doctor
./academy start
```
`./academy doctor` must show `[OK] Database` with the counts you expect (modules completed, projects). The first start upgrades the database in place: it adds new columns and never removes data. The commit you receive is named in the final report.

If something looks wrong, do not delete anything; follow BACKUP_RECOVERY.md (restore the `BEFORE-v0.5` copy).

If `.venv` does not exist in your checkout (it should, from v0.4), run `./install_mac.sh` instead of the pip line.

## C. Every later update (one command)
```bash
cd ~/Desktop/drosies-world/metalab-academy
./academy update
```
It refuses if you have uncommitted changes to tracked files, backs up the database, fetches the branch, fast-forwards only (never discards commits, never merges into main, never forces), reinstalls packages, re-opens the database and compares counts before and after, and prints the one command that rolls the code back.

## D. Daily use
`./academy start` · `./academy backup` · `./academy doctor` · `./academy help`
