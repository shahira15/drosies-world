# Troubleshooting (macOS)

First run `./academy doctor`: it is read-only and prints each problem with the fix.

| Symptom | Likely cause | Fix |
|---|---|---|
| `python3: command not found` or "Python 3.10 or newer was not found" | No modern Python | `brew install python@3.12` (Homebrew: brew.sh) or python.org installer, then `./install_mac.sh` |
| `xcode-select: error` / `git: command not found` | Command line tools missing | `xcode-select --install` |
| `./academy: Permission denied` | Script not executable after download | `chmod +x academy install_mac.sh update_mac.sh backup.sh restore.sh` |
| "MetaLab Academy.command cannot be opened because it is from an unidentified developer" | macOS Gatekeeper | Right-click the file > Open > Open (once). Or just use `./academy start` in Terminal |
| Browser shows "This site can't be reached" | App not running, or another program uses port 8501 | Look at the Terminal for errors; try `METALAB_PORT=8600 ./academy start` |
| `ModuleNotFoundError: streamlit` | Packages not installed in `.venv` | `./install_mac.sh` |
| `git checkout` complains about local changes | You edited tracked files | `git status`; save or discard your edits deliberately; your database is unaffected |
| Update refuses: "commits that are not in the branch" | Your checkout has its own commits | Nothing was changed. Ask for help; do not force |
| After update the app shows an error page | Cached old state or a packages mismatch | Stop the app, `.venv/bin/pip install -r requirements.txt`, start again. If it persists, `git checkout <old commit>` (printed by the updater) and restore your backup |
| Home shows 0 completed modules after an update | Wrong database file in use | `./academy doctor` shows the path; make sure you start from the same folder that holds `data/metalab.sqlite` |
| "database is locked" | Two copies of the app are running | Close the other Terminal window / browser tab session, or reboot |
| R tutorials do nothing | R / metafor not installed | Optional: `brew install r`, then in R `install.packages("metafor")`. The academy works without R |
| Resource verification says "blocked" | Site refuses automated access | Open the page yourself; that is what verification needs anyway |
| Slow first load | Streamlit warming the lesson registry | Wait ~10 seconds; later pages are faster |

When reporting a problem, include: the output of `./academy doctor`, the Terminal error text, and what you clicked. Do not send your database; it contains your private notes.
