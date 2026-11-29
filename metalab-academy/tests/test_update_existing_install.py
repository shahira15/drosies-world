"""Update an EXISTING installation without losing data (v0.5). A throw-away 'remote' and a throw-away 'user clone' are created from this repository's own history:
the clone is put at the v0.4.0 commit (23dce34, detached HEAD - exactly the state of the real Mac checkout), filled with realistic data by the v0.4 code, then updated
with the documented commands and with update_mac.sh. Every table of the database must be unchanged afterwards (new columns may be added, nothing removed)."""
import hashlib, os, shutil, sqlite3, subprocess, sys
from pathlib import Path
import pytest

REPO = Path(subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, cwd=Path(__file__).parent).stdout.strip() or ".")
V04 = "23dce34"; BR = "test-update"


def sh(*a, cwd=None, env=None, check=True):
    r = subprocess.run(list(a), cwd=cwd, capture_output=True, text=True, env={**os.environ, **(env or {})})
    if check and r.returncode: raise AssertionError(f"{a} failed: {r.stdout}\n{r.stderr}")
    return r


def dump(db):
    c = sqlite3.connect(db); out = {}
    for (t,) in c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY 1").fetchall():
        cols = [r[1] for r in c.execute(f"PRAGMA table_info({t})")]; out[t] = (cols, c.execute(f"SELECT * FROM {t} ORDER BY 1,2").fetchall())
    c.close(); return out


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    if sh("git", "cat-file", "-e", V04, cwd=REPO, check=False).returncode: pytest.skip("v0.4.0 commit not present in this clone")
    head = sh("git", "rev-parse", "HEAD", cwd=REPO).stdout.strip(); root = tmp_path_factory.mktemp("upd")
    remote = root / "remote.git"; sh("git", "clone", "--bare", "-q", str(REPO), str(remote)); sh("git", "branch", "-f", BR, head, cwd=remote)
    user = root / "user"; sh("git", "clone", "-q", str(remote), str(user)); sh("git", "checkout", "-q", V04, cwd=user)            # detached HEAD at v0.4.0, like the real Mac checkout
    app = user / "metalab-academy"; assert (app / "metalab" / "__init__.py").read_text().count("0.4.0") == 1 and not (app / "update_mac.sh").exists()
    db = app / "data" / "metalab.sqlite"; (app / "data").mkdir(exist_ok=True)
    sh(sys.executable, "-c", """
import sys; sys.path.insert(0, '.')
from metalab.store import Store
s = Store('data/metalab.sqlite'); s.set_profile(discipline='Biology', hours=9, goal='my real goal', research_exp='some')
for m in (3, 4, 5): s.set_complete(m)
s.record_quiz(3, [0, 1, 1], [0, 1, 0]); s.add_note(3, 'my private note'); pid = s.create_project('My real project', 'Biology', 'Systematic review')
s.add_verification('https://x.example/', 'human:Me', '2026-11-20', 'Seen title', 'yes', 'free', 'v1', 'note')
s.add_note(4, 'second note')""", cwd=app)
    return dict(root=root, remote=remote, user=user, app=app, db=db, head=head, before=dump(db), sha=hashlib.sha256(db.read_bytes()).hexdigest())


def assert_data_preserved(w):
    after = dump(w["db"])
    for t, (cols, rows) in w["before"].items():
        assert t in after, f"table {t} disappeared"
        acols, arows = after[t]; assert set(cols) <= set(acols), f"{t}: columns removed"
        idx = [acols.index(c) for c in cols]; assert [tuple(r[i] for i in idx) for r in arows] == rows, f"{t}: rows changed"


def test_1_documented_first_update_commands_from_v040_detached_head(world):
    w = world; app = w["app"]
    shutil.copy(w["db"], app / "data" / "metalab-BEFORE-v0.5.sqlite")                            # step 1 of the instructions: a manual copy
    sh("git", "fetch", "origin", BR, cwd=app); sh("git", "checkout", "-b", BR, "FETCH_HEAD", cwd=app)       # step 2-3 (exact commands in MAC_INSTALL.md)
    assert sh("git", "rev-parse", "HEAD", cwd=app).stdout.strip() == w["head"] and sh("git", "status", "--porcelain", "--untracked-files=no", cwd=app).stdout == ""
    assert (app / "update_mac.sh").exists() and (app / "academy").exists() and (app / "metalab" / "__init__.py").read_text().count("0.5.0") == 1
    assert w["db"].exists() and hashlib.sha256(w["db"].read_bytes()).hexdigest() == w["sha"]                    # git did not touch the database file at all
    assert not any(l.endswith(".sqlite") and "data/" in l for l in sh("git", "ls-files", cwd=app).stdout.splitlines())    # data is not tracked by git


def test_2_new_code_opens_old_database_upgrades_schema_and_keeps_every_row(world):
    w = world; app = w["app"]
    out = sh(sys.executable, "-c", "import sys; sys.path.insert(0,'.'); sys.path.insert(0,'tools'); import backup_restore as b; from metalab.store import Store; Store('data/metalab.sqlite'); print(b.inspect('data/metalab.sqlite'))", cwd=app).stdout
    assert "'modules_completed': 3" in out and "'projects': 1" in out
    assert_data_preserved(w)
    cols = [r[1] for r in sqlite3.connect(w["db"]).execute("PRAGMA table_info(resource_verifications)")]; assert "price_model" in cols and "educational_relevance" in cols


def test_3_app_runs_on_the_updated_database_and_shows_old_progress(world, monkeypatch):
    import streamlit as st
    from streamlit.testing.v1 import AppTest
    w = world; monkeypatch.setenv("METALAB_DB", str(w["db"])); st.cache_resource.clear()
    at = AppTest.from_file(str(REPO / "metalab-academy" / "app.py"), default_timeout=90); at.run(); assert not at.exception, [e.value for e in at.exception]
    text = " ".join(m.value for m in at.markdown) + " ".join(e.label for e in at.expander if hasattr(e, "label"))
    assert "you completed 3" in text and "real projects: 1" in text and "Week 1" in text
    from metalab.store import Store; s = Store(str(w["db"])); assert s.profile()["hours"] == 9 and s.profile()["goal"] == "my real goal"
    st.cache_resource.clear()


def test_4_update_mac_sh_second_update_backs_up_and_fast_forwards(world):
    w = world; app = w["app"]; tmp = w["root"] / "pusher"; sh("git", "clone", "-q", "-b", BR, str(w["remote"]), str(tmp))
    (tmp / "metalab-academy" / "CHANGELOG.md").write_text((tmp / "metalab-academy" / "CHANGELOG.md").read_text() + "\n<!-- test update -->\n")
    sh("git", "-c", "user.email=t@example.invalid", "-c", "user.name=t", "commit", "-qam", "later commit", cwd=tmp); sh("git", "push", "-q", "origin", BR, cwd=tmp)
    new = sh("git", "rev-parse", "HEAD", cwd=tmp).stdout.strip()
    r = sh("bash", "./update_mac.sh", cwd=app, env={"METALAB_BRANCH": BR, "METALAB_SKIP_PIP": "1"}); assert "identical counts: OK" in r.stdout, r.stdout + r.stderr
    assert sh("git", "rev-parse", "HEAD", cwd=app).stdout.strip() == new
    backups = sorted((app / "data" / "backups").glob("metalab-*.sqlite")); assert backups and dump(backups[0])["notes"][1]
    assert_data_preserved(w)


def test_5_update_refuses_when_tracked_files_have_local_changes_and_changes_nothing(world):
    w = world; app = w["app"]; f = app / "README.md"; orig = f.read_text(); f.write_text(orig + "\nlocal edit\n"); head = sh("git", "rev-parse", "HEAD", cwd=app).stdout
    try:
        r = sh("bash", "./update_mac.sh", cwd=app, env={"METALAB_BRANCH": BR, "METALAB_SKIP_PIP": "1"}, check=False)
        assert r.returncode == 2 and "uncommitted changes" in r.stdout and sh("git", "rev-parse", "HEAD", cwd=app).stdout == head and "local edit" in f.read_text()
    finally: f.write_text(orig)


def test_6_backup_and_restore_roundtrip_with_safety_copy(world, tmp_path):
    w = world; app = w["app"]; bdir = tmp_path / "b"
    r = sh(sys.executable, "tools/backup_restore.py", "backup", "--dir", str(bdir), cwd=app); f = sorted(bdir.glob("metalab-*.sqlite"))[0]
    c = sqlite3.connect(w["db"]); c.execute("DELETE FROM notes"); c.execute("INSERT INTO profile VALUES('hours','\"99\"') ON CONFLICT(key) DO UPDATE SET val=excluded.val"); c.commit(); c.close()    # simulate damage/changes
    r = sh(sys.executable, "tools/backup_restore.py", "restore", str(f), "--dir", str(bdir), "--yes", cwd=app); assert "safety copy" in r.stdout
    assert len(list(bdir.glob("metalab-*before-restore*.sqlite"))) == 1 and dump(w["db"])["notes"][1] and "99" not in str(dump(w["db"])["profile"][1])
    bad = tmp_path / "bad.sqlite"; bad.write_bytes(b"not a database at all"); r = sh(sys.executable, "tools/backup_restore.py", "restore", str(bad), "--yes", cwd=app, check=False)
    assert r.returncode == 2 and "STOPPED" in r.stdout and dump(w["db"])["notes"][1]              # a corrupt backup is refused and the current data stays
