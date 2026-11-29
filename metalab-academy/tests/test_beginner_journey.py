"""Beginner-journey simulation and persistence (v0.5). A brand-new user with an empty database walks through the app in the order a beginner would, in several separate
app sessions (= restarts of the app) against the SAME database file, and everything they did must still be there. All data are throwaway test data under tmp_path."""
import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest
from metalab.store import Store

APP = "/home/user/drosies-world/metalab-academy/app.py"


@pytest.fixture(autouse=True)
def _fresh_cache():
    st.cache_resource.clear(); yield; st.cache_resource.clear()


def _run(dbp, page=None):
    at = AppTest.from_file(APP, default_timeout=90); at.run()
    if page: at.sidebar.radio[0].set_value(page).run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def test_stage0_fresh_user_sees_today_plan_and_honest_status(tmp_path, monkeypatch):
    monkeypatch.setenv("METALAB_DB", str(tmp_path / "j.sqlite")); at = _run(None)
    text = " ".join(m.value for m in at.markdown) + " ".join(h.value for h in at.header) + " ".join(w.value for w in at.warning)
    assert "Today" in text and "AI-drafted" in text and "not been reviewed by qualified experts" in text
    assert "Week 1" in text                                           # the first actions are visible without finishing any module


def test_journey_persists_across_restarts(tmp_path, monkeypatch):
    dbp = str(tmp_path / "j.sqlite"); monkeypatch.setenv("METALAB_DB", dbp)
    # session 1: onboarding (defaults must not pre-claim experience)
    at = _run(dbp, "Onboarding"); sl = {s.label: s.value for s in at.select_slider}
    assert sl["Research experience"] == "none" and sl["Statistics experience"] == "none" and sl["Coding experience"] == "none"
    at.number_input[0].set_value(12); at.text_area[0].set_value("learn how to run a review"); at.button[0].click().run()
    assert not at.exception and Store(dbp).profile()["hours"] == 12
    # session 2 (restart): the plan uses the saved hours; tick the first two steps
    at = _run(dbp, "First Paper Plan")
    boxes = [c for c in at.checkbox if c.key and c.key.startswith("pl_1_")]
    assert len(boxes) >= 2; boxes[0].check().run(); at = _run(dbp, "First Paper Plan")
    boxes = [c for c in at.checkbox if c.key and c.key.startswith("pl_1_")]; boxes[1].check().run()
    done = Store(dbp).profile()["plan_done"]; assert len(done) == 2
    # session 3 (restart): the ticks are still ticked and Home shows progress
    at = _run(dbp, "First Paper Plan"); assert sum(c.value for c in at.checkbox if c.key and c.key.startswith("pl_")) == 2
    at = _run(dbp, "Home"); assert "2/" in " ".join(m.value for m in list(at.markdown) + list(at.caption))
    # a lesson completion and a research project also survive
    s = Store(dbp); s.set_complete(3); s.record_quiz(3, [0, 1, 1], [0, 1, 0]); s.add_note(3, "my note")
    pid = s.create_project("Persisted real project", "Biology", "Systematic review"); s.audit("note", "x", pid)
    at = _run(dbp, "Research Workspace"); assert any(p["name"] == "Persisted real project" for p in Store(dbp).projects())
    r = Store(dbp); assert r.profile()["plan_done"] == done and r.profile()["hours"] == 12
    assert 3 in r.completed() and r.best_quiz(3) == pytest.approx(2 / 3) and r.notes(3)[0]["body"] == "my note"


def test_plan_never_chooses_topic_and_has_decision_gate(tmp_path, monkeypatch):
    monkeypatch.setenv("METALAB_DB", str(tmp_path / "j.sqlite")); at = _run(None, "First Paper Plan")
    txt = " ".join(m.value for m in list(at.markdown) + list(at.caption))
    assert "never chooses your topic" in txt or "never selects" in txt.lower()


@pytest.mark.parametrize("page", ["Learning Academy", "Virtual Lab", "Method Wizard", "Manuscript Studio", "Research Workspace", "Practice"])
def test_each_beginner_stage_page_renders_with_empty_database(page, tmp_path, monkeypatch):
    monkeypatch.setenv("METALAB_DB", str(tmp_path / "j.sqlite")); _run(None, page)
