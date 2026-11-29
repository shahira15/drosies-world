"""v0.5 multidimensional lesson-quality rubric + checks of the arithmetic added to lessons by the rubric-driven additions (content/extensions_v05.py)."""
import math, numpy as np, pytest
from scipy import stats as st
from metalab import lesson_quality as Q, lessons, stats as S


def test_rubric_covers_all_lessons_and_is_honest():
    rows = Q.audit(); s = Q.summary(rows)
    assert len(rows) == 90 and s["expert_reviewed"] == 0 and "NOT independent expert review" in s["label"]
    assert all(r["expert_reviewed"] is False and any("expert review pending" in f for f in r["risk_flags"]) for r in rows)
    assert set(Q.DIMENSIONS) == set(s["per_dimension"])
    md = Q.to_markdown(rows); assert "heuristic" in md.lower() and "Risks this heuristic cannot remove" in md


def test_rubric_detects_weak_lessons():
    """The rubric must be able to fail a lesson (otherwise it measures nothing)."""
    L = dict(lessons.load()[11]); L = {**L, "plain": "Short.", "quiz": [dict(q="a", opts=["x", "y", "z", "w"], ans=0, why="Yes.")] * 5, "exercises": ["Do it."] * 3, "worked_example": "Brief."}
    r = Q.score_lesson(11, L, set(), {11: (0.0, None)})
    assert {"beginner_clarity", "quiz_quality", "worked_example", "exercises"} <= set(r["failing"]) and r["quality_tier"] == "needs improvement"


def test_current_state_all_pass_but_not_called_correct():
    s = Q.summary(); assert s["meets"] == 90 and s["needs_improvement"] == 0   # heuristic pass only; see label


def test_arithmetic_in_v05_lesson_additions():
    assert 260 - 40 - 20 == 200 and 40 + 20 == 60                       # lesson 14
    assert (450 - 150, 300 - 260, 40 - 3, 37 - 29, 12 + 10 + 7) == (300, 40, 37, 8, 29)   # lesson 16
    lo, hi = 22 / 100 - 1.96 * math.sqrt(.22 * .78 / 100), 22 / 100 + 1.96 * math.sqrt(.22 * .78 / 100); assert 0.13 < lo < 0.15 and 0.30 < hi < 0.32 and 120 < 900 * lo < 130 and 265 < 900 * hi < 275   # lesson 6
    assert math.isclose(1.1 / 3, 0.3667, abs_tol=1e-3) and math.isclose(st.t.ppf(.975, 8) * 1.1 / 3, 0.85, abs_tol=0.01)   # lesson 25 (t with df 8)
    assert math.isclose(3 / 3.92, 0.765, abs_tol=1e-3) and math.isclose(3 / (2 * st.t.ppf(.975, 22)), 0.725, abs_tol=2e-3)   # lesson 31
    assert math.isclose(math.log10(8e5) - math.log10(2e3), 2.602, abs_tol=1e-3) and 380 < 10 ** 2.602 < 420       # lesson 62
    assert math.isclose(1 + 19 * .05, 1.95) and math.isclose(200 / 1.95, 102.6, abs_tol=.1) and math.isclose(1 + 19 * .15, 3.85) and math.isclose(200 / 3.85, 51.9, abs_tol=.1)   # lesson 65
    assert math.isclose(.04 / .06, .667, abs_tol=1e-3)                                                      # lesson 63
    assert math.isclose(math.log10(5e6) - math.log10(1e4), 2.699, abs_tol=1e-3)


def test_lesson_47_pooled_prevalence_example():
    x = np.array([12, 30, 5]); n = np.array([80, 150, 60]); y = np.log(x / (n - x)); v = 1 / x + 1 / (n - x)
    assert np.allclose(v, [0.098, 0.0417, 0.218], atol=1e-3)
    r = S.meta_analyze(y, v, "random", "REML"); assert r.est == pytest.approx(-1.713, abs=1e-3) and 1 / (1 + math.exp(-r.est)) == pytest.approx(0.153, abs=1e-3)
    lo, hi = r.est - 1.96 * r.se, r.est + 1.96 * r.se; assert 1 / (1 + math.exp(-lo)) == pytest.approx(0.098, abs=2e-3) and 1 / (1 + math.exp(-hi)) == pytest.approx(0.231, abs=2e-3)
