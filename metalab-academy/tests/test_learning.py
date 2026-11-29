import pytest
from metalab import learning as LRN, lessons, curriculum

def test_glossary_links_to_valid_modules_and_has_no_empty_definitions():
    for t, v in LRN.G.items():
        assert v["definition"].strip() and (v["module"] is None or v["module"] in curriculum.BY_ID), t
    assert len(LRN.G) >= 45

def test_glossary_search():
    assert any(x["term"] == "Hedges' g" for x in LRN.glossary_search("small-sample"))
    assert LRN.glossary_search("zzzzzz") == []

def test_cards_unique_and_nonempty():
    c = LRN.cards(); keys = [x["key"] for x in c]
    assert len(keys) == len(set(keys)) and len(c) > 60 and all(x["front"] and x["back"] for x in c)

def test_sm2_scheduling_properties():
    e, i, r = 2.5, 0, 0
    e, i, r, lap = LRN.sm2(e, i, r, 5); assert (i, r, lap) == (1, 1, False)
    e, i, r, lap = LRN.sm2(e, i, r, 5); assert i == 6
    e2, i2, r2, lap = LRN.sm2(e, i, r, 5); assert i2 > 6 and e2 > e                     # intervals grow, ease rises on easy recall
    e3, i3, r3, lap = LRN.sm2(e2, i2, r2, 1); assert (i3, r3, lap) == (1, 0, True)       # lapse resets
    lo = 2.5
    for _ in range(30): lo, *_ = LRN.sm2(lo, 10, 5, 3)
    assert lo >= 1.3                                                                     # ease floor
    with pytest.raises(ValueError): LRN.sm2(2.5, 1, 1, 7)

def test_universal_search_finds_each_type():
    types = lambda q: {d["type"].split(" ")[0] for d in LRN.search(q)}
    assert "Lesson" in types("pseudoreplication") or "Glossary" in types("pseudoreplication")
    assert "Formula" in types("pooled SD") and "Reference" in types("SYRCLE")
    assert "Resource" in types("metafor") and "Calculator" in types("log response ratio")
    assert "Workflow" in types("qualitative") and "Organisation" in types("Cochrane")
    assert LRN.search("") == [] and LRN.search("qqqzzz") == []
    r = LRN.search("tau squared heterogeneity"); assert r and r[0]["where"] in ("Learning Academy", "Practice")

def test_wizard_scenarios_and_honesty():
    w = LRN.wizard("randomised experiments", "continuous ratio-scale, positive (e.g. lifespan, biomass)", 12, "none", "estimate an effect", True)
    assert "Log response ratio (lnRR)" in w["measures"] and w["models"] and 32 in w["lessons"] and w["assumptions"]
    d = LRN.wizard("randomised experiments", "continuous (same scale)", 12, "shared control", "estimate an effect", True)
    assert any("NOT implemented" in x for x in d["cautions"]) and d["not_supported"] and not d["models"]
    s = LRN.wizard("randomised experiments", "binary", 2, "none", "estimate an effect", True)
    assert any("Fewer than 3" in c for c in s["cautions"])
    n = LRN.wizard("randomised experiments", "binary", 8, "none", "estimate an effect", False)
    assert "SWiM" in n["review_types"][0]
    m = LRN.wizard("any", "binary", 8, "none", "map the evidence", True); assert "Scoping" in m["review_types"][0]
    dta = LRN.wizard("diagnostic accuracy", "binary", 8, "none", "estimate an effect", True); assert dta["not_supported"]
    t = LRN.wizard("randomised experiments", "time-to-event", 8, "none", "explore heterogeneity", True)
    assert any("not implemented" in x.lower() for x in t["not_supported"]) and any("<10" in c or "10 studies" in c for c in t["cautions"])

def test_pathways_reference_real_modules_and_report_availability():
    L = lessons.load()
    for ids in [LRN.CORE_PATH, LRN.CORE_EXTENSIONS, *LRN.SPECIALIST.values()]:
        assert all(i in curriculum.BY_ID for i in ids)
    p = LRN.pathway(LRN.CORE_PATH)
    assert all((x["minutes"] is not None) == x["available"] for x in p)
    assert sum(x["available"] for x in p) >= 11

def test_coverage_audit_is_computed_not_asserted():
    rows = LRN.coverage_table(); L = lessons.load()
    assert [r["chapter"] for r in rows] == list(range(1, 27)) == [int(k) for k in LRN._TOC["chapters"]]
    for r in rows:
        mods = LRN.COVERAGE[r["chapter"]][0]
        assert r["with_lessons"] == sum(m in L for m in mods) and r["total"] == len(mods)
        assert r["status"] == ("not covered" if not mods else "covered" if r["with_lessons"] == r["total"] else "partial")
    assert "chapter CONTENT was not read" in LRN.AUDIT_NOTE and all(len(x) == 4 for x in LRN.PROPOSED_NEW_MODULES)
    assert LRN._TOC["verified_via"].startswith("Crossref") and "Searching" in LRN._TOC["chapters"]["4"]
    assert {r["chapter"] for r in rows if r["status"] == "not covered"} == {18}               # honest gap: patient-reported outcomes
    assert all(m in curriculum.BY_ID for _, (mods, _n) in LRN.COVERAGE.items() for m in mods)

def test_proposed_modules_match_curriculum():
    ids = {x[0] for x in LRN.PROPOSED_NEW_MODULES}; assert ids == {m["id"] for m in curriculum.MODULES if m.get("proposed")} == set(range(85, 91))

def test_study_notes_and_cheat_sheet():
    assert "Objectives" in LRN.lesson_notes(32) and "Hedges" in LRN.cheat_sheet()


def test_srs_persistence_and_due_logic():
    import datetime
    from metalab.store import Store
    s = Store(":memory:"); d0 = datetime.date(2026, 1, 1); keys = ["a", "b", "c"]
    assert s.cards_due(keys, d0) == ([], keys)
    due = s.card_review("a", 5, d0); assert due == "2026-01-02"
    s.card_review("b", 1, d0)                                           # lapse -> due next day
    due_now, new = s.cards_due(keys, d0); assert due_now == [] and new == ["c"]
    due_tom, _ = s.cards_due(keys, d0 + datetime.timedelta(days=1)); assert set(due_tom) == {"a", "b"}
    s.card_review("a", 5, d0 + datetime.timedelta(days=1)); assert s.q("SELECT interval FROM cards WHERE card_key='a'")[0]["interval"] == 6
    assert s.toggle_bookmark("lesson", 32) is True and s.toggle_bookmark("lesson", 32) is False
    s2 = Store(":memory:"); s.toggle_bookmark("lesson", 5); s2.restore_json(s.backup_json())
    assert len(s2.bookmarks()) == 1 and s2.q("SELECT COUNT(*) c FROM cards")[0]["c"] == 2


def test_search_covers_every_content_type_and_every_item():
    from metalab import resources, coding, scenarios, milestones, templates_lib, rob_tools, curriculum, claims, references
    docs = LRN._index(); titles = {d["title"] for d in docs}
    assert all(any(r["title"] == d["title"] for d in docs) for r in resources.RESOURCES)
    assert all(any(o["name"] == d["title"] for d in docs) for o in resources.ORGS + resources.COMMUNITIES + resources.OPPORTUNITY_DIRECTORIES)
    assert all(any(f"Module {m['id']}:" in d["title"] and d["type"].startswith("Module") for d in docs) for m in curriculum.MODULES)
    assert all(any(f"Module {n}:" in d["title"] and d["type"] == "Lesson" for d in docs) for n in lessons.load())
    assert all(any(m["name"] in d["title"] and d["type"] == "First-paper milestone" for d in docs) for m in milestones.M)
    assert all(any(t["title"] in d["title"] and d["type"] == "Coding tutorial" for d in docs) for t in coding.T)
    assert all(any(name == d["title"] for d in docs) for name in templates_lib.T) and all(any(k == d["title"] for d in docs) for k in templates_lib.CREDIT_ROLES)
    assert all(any(sc.title in d["title"] and d["type"] == "Virtual Lab scenario" for d in docs) for sc in scenarios.ALL.values())
    assert all(any(tl["name"] == d["title"] for d in docs) for tl in rob_tools.TOOLS.values()) and all(any(nm == d["title"] for d in docs) for nm, _, _ in LRN.METHODS)
    kinds = {d["type"].split(" (")[0] for d in docs}
    assert {"Lesson", "Module", "Formula", "Glossary", "Resource", "Organisation", "Community", "Opportunity directory", "Reference", "Claim", "Workflow", "Calculator", "Coding tutorial", "Virtual Lab scenario", "First-paper milestone", "Template", "CRediT role", "Appraisal tool", "Statistical method"} <= kinds

def test_search_finds_new_items_by_natural_queries():
    where = lambda q: {d["title"] for d in LRN.search(q, 10)}
    assert any("Mantel" in t for t in where("sparse zero cells MH")) and any("Egger" in t for t in where("funnel asymmetry"))
    assert any("Coding" in d["type"] for d in LRN.search("hedges g by hand", 10)) and any("scenario" in d["type"] for d in LRN.search("split-plot pots", 10))
    assert any(d["type"].startswith("Opportunity") for d in LRN.search("conference colloquium", 10)) and any(d["type"].startswith("Template") for d in LRN.search("independent reviewer recruitment", 10))


def test_beginner_lessons_do_not_use_undefined_jargon():
    """Acronyms in the 'why' and 'plain' text of beginner lessons (levels 0-2) must be in the glossary, defined in the same lesson, or be a plain proper name."""
    import re
    from metalab import curriculum
    ok_names = {"MetaLab", "NOT", "IDs", "McGuinness", "RStudio", "WebPlotDigitizer", "OpenAlex", "AGRIS", "AGRICOLA", "ScR", "PICOS", "SEs", "SDs"}
    gl = " ".join(k.lower() for k in LRN.G); bad = {}
    for n, l in lessons.load().items():
        if curriculum.BY_ID[n]["level"] > 2: continue
        t = l["why"] + " " + l["plain"]
        for a in set(re.findall(r"\b[A-Z][A-Za-z]*[A-Z0-9][A-Za-z0-9]*\b", t)):
            if len(a) >= 3 and a.lower() not in gl and a not in ok_names and f"({a})" not in t and not re.search(rf"\b{a}\b[^.]{{0,40}}\(", t) and not re.search(rf"\(\s*{a}\s*\)", t): bad.setdefault(a, []).append(n)
    assert not bad, bad
