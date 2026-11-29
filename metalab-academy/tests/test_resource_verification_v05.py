"""v0.5 resource verification: extended ledger (backward compatible), DOI/Crossref bibliographic level kept separate from human verification, machine observation never counted as verification."""
import csv, io, json, sqlite3, sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).parent.parent / "tools"))
import verify_resources as VR, verify_resource_dois as VD
from metalab.store import Store
from metalab import verification as VER, resources


def test_old_ledger_database_is_upgraded_in_place_and_keeps_rows(tmp_path):
    p = str(tmp_path / "old.sqlite"); c = sqlite3.connect(p); c.executescript((Path(__file__).parent / "fixtures" / "schema_v0_4_0.sql").read_text())
    c.execute("INSERT INTO resource_verifications(url,verifier,verified_on,page_title_seen,matches_description,access_cost_seen,version_or_date_seen,notes,ts) VALUES('https://x','human:Old','2026-11-01','Old title','yes','free','v1','n',1.0)")
    c.execute("INSERT INTO profile VALUES('hours','7')"); c.commit(); c.close()
    s = Store(p); r = s.verifications("https://x")[0]
    assert r["page_title_seen"] == "Old title" and r["availability"] is None and s.profile()["hours"] == 7          # old row intact, new columns present and empty
    s.add_verification("https://y", "human:New", "2026-11-29", "T", "yes", official_url_seen="https://y", organization_seen="Org", availability="available", access_requirements="none", price_model="free", educational_relevance="high")
    assert Store(p).verifications("https://y")[0]["organization_seen"] == "Org"


def test_enumerated_fields_are_validated_and_ai_cannot_verify():
    s = Store(":memory:")
    with pytest.raises(ValueError): s.add_verification("https://y", "human:T", "2026-11-29", "T", "yes", price_model="cheap-ish")
    with pytest.raises(ValueError): s.add_verification("https://y", "AI model", "2026-11-29", "T", "yes")


def test_machine_observation_is_not_verification_and_blocks_are_reported_honestly():
    page = "<html><head><title>Cochrane Handbook for Systematic Reviews of Interventions</title><meta property='og:site_name' content='Cochrane Training'></head><body>Please log in to read more</body></html>"
    o = VR.observe("https://a", "Cochrane Handbook for Systematic Reviews", fetch=lambda u: (200, "https://b/handbook", page))
    assert "HTTP 200" in o and "redirected to https://b/handbook" in o and "Cochrane Training" in o and "login" in o and "shares words with registry title: yes" in o
    import urllib.error
    def blocked(u): raise urllib.error.HTTPError(u, 403, "no", {}, None)
    assert "blocked" in VR.observe("https://a", "x", fetch=blocked) and "not found" in VR.observe("https://a", "x", fetch=lambda u: (_ for _ in ()).throw(urllib.error.HTTPError(u, 404, "n", {}, None)))
    q = VR.build_queue(limit=3, delay=0, fetch=lambda u: (200, u, "<title>T</title>"), sleep=lambda s: None); rows = list(csv.DictReader(io.StringIO(q)))
    assert len(rows) <= 3 and all(r["machine_observation"] and not r["verifier"] for r in rows)
    s = Store(":memory:"); assert VER.statistics(s)["human_examined"] == 0               # building a queue changes nothing


def test_generic_search_shortcuts_are_flagged_and_excluded_from_machine_queue():
    st = VER.statistics(); assert st["generic_search_shortcuts"] >= 10 and st["specific"] == st["total"] - st["generic_search_shortcuts"]
    q = list(csv.DictReader(io.StringIO(VR.build_queue(limit=500, delay=0, fetch=lambda u: (200, u, "<title>t</title>"), sleep=lambda s: None))))
    assert all(not r["name"].lower().startswith("search") for r in q)


def test_new_resources_are_specific_candidates_with_checked_dois():
    new = [r for r in resources.RESOURCES if r["url"].startswith("https://doi.org/")]
    assert len(new) >= 12 and all(r["doi"] and r["verified_on"] in (None, "") or r.get("doi") for r in new)
    for r in resources.RESOURCES:
        if r.get("doi"): assert r["url"].startswith("https://doi.org/") or r["doi"] in VER.BIBLIO, r["title"]
    ok = [d for d, b in VER.BIBLIO.items() if b["found"] and b["title_matches"]]; assert len(ok) >= 17
    assert not any(r.get("verified_on") for r in resources.RESOURCES)                   # nothing is claimed as human-verified by the build
    u = new[0]["url"]; assert "Crossref" in VER.status(u)["detail"] and VER.status(u)["level"] == VER.LEVELS[0] and "NOT examined" in VER.status(u)["detail"]
    assert "Borenstein" in " ".join(r["title"] for r in new) and not any(r["url"] == "https://www.wiley.com/" for r in resources.RESOURCES)


def test_crossref_tool_mismatch_detection():
    assert VD.title_match("Cochrane Handbook for Systematic Reviews of Interventions", "Cochrane Handbook for Systematic Reviews of Interventions")
    assert not VD.title_match("Doing Meta-Analysis with R", "The trace metal economy of the coral holobiont")
    out = VD.run("2026-11-29", fetcher=lambda d: None if d.endswith("0") else {"title": ["Other title entirely"], "publisher": "P", "issued": {"date-parts": [[2020]]}, "type": "book"}, sleep=0)
    assert all(not v.get("title_matches", False) for v in out.values())


def test_export_import_roundtrip_with_new_columns():
    s = Store(":memory:"); q = list(csv.DictReader(io.StringIO(VER.export_queue(s)))); assert {"official_url_seen", "price_model", "machine_observation"} <= set(q[0])
    q[0].update(verifier="human:T", verified_on="2026-11-29", page_title_seen="Seen", matches_description="yes", organization_seen="Org", price_model="free", availability="available", educational_relevance="high")
    b = io.StringIO(); w = csv.DictWriter(b, fieldnames=list(q[0])); w.writeheader(); w.writerow(q[0])
    r = VER.import_results(s, b.getvalue()); assert r["imported"] == 1 and not r["errors"] and s.verifications(q[0]["url"])[0]["price_model"] == "free"
