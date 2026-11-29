import datetime
from metalab import personal_plan as P


def test_plan_scales_with_hours():
    a = P.build_plan({"hours_per_week": 6}); b = P.build_plan({"hours_per_week": 12})
    assert b["n_weeks"] < a["n_weeks"] and 40 <= a["n_weeks"] <= 60
    assert P.build_plan({"hours": 12})["n_weeks"] == b["n_weeks"]


def test_every_item_scheduled_once_and_weeks_within_capacity():
    pl = P.build_plan({"hours_per_week": 6}, datetime.date(2026, 1, 5))
    for wk in pl["weeks"]: assert wk["minutes"] <= 6 * 60 + 14
    assert sum(w["minutes"] for w in pl["weeks"]) == sum(i["minutes"] for i in P.work_items())


def test_topic_never_chosen_and_decision_gate_present():
    items = P.work_items(); gate = [i for i in items if i["kind"] == "decide"]
    assert len(gate) == 1 and "YOU choose" in gate[0]["title"]
    assert "drosophila" not in " ".join(i["title"].lower() for i in items)


def test_can_start_without_modules_and_progress():
    pl = P.build_plan({}); n = P.next_items(pl, [], 3); assert len(n) == 3 and n[0][0] == 1
    keys = [it["key"] for _, it in n]; pg = P.progress(pl, keys); assert pg["done"] == 3 and 0 < pg["pct"] < 1
    assert P.next_items(pl, keys, 1)[0][1]["key"] not in keys


def test_exports():
    pl = P.build_plan({"hours_per_week": 8}); md = P.to_markdown(pl); assert "- [ ]" in md and "not expert-reviewed" in md
    assert P.to_csv(pl).splitlines()[0].startswith("week,")


def test_every_scheduled_chunk_has_a_unique_key_at_any_weekly_hours():
    """Found by the beginner-journey test: at 12 h/week an item split over a day produced duplicate widget keys and crashed the page."""
    for h in (2, 3, 6, 8, 12, 20, 40):
        pl = P.build_plan({"hours_per_week": h}); keys = [it["key"] for wk in pl["weeks"] for d in wk["days"].values() for it in d]
        assert len(keys) == len(set(keys)), h
        assert keys == [it["key"] for wk in pl["weeks"] for it in wk["items"]]
        assert sum(it["minutes"] for wk in pl["weeks"] for it in wk["items"]) == sum(i["minutes"] for i in P.work_items())
