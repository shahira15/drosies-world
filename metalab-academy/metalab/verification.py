"""Local resource-verification workflow.

Why: the build sandbox cannot reach most hosts, so registry entries are CANDIDATES. Verification happens on YOUR machine:
  1. python3 tools/check_links.py            -> link level (URL responded on a date; says nothing about content)
  2. export the queue (CSV), open each official page yourself, fill: verifier, verified_on, page_title_seen, matches_description, access/cost/version seen, notes
  3. import the CSV (or enter results one by one in the app) -> human 'page examined' level, stored in the local ledger with date and verifier
Status levels shown to users: candidate < link-checked < page examined by a human (<- the only level that supports 'verified'). Claim-support is a separate question (claims registry).
"""
import csv, io, json
from pathlib import Path
from . import resources, claims
_bib = Path(__file__).with_name("resource_bibliographic.json")
BIBLIO = json.loads(_bib.read_text()) if _bib.exists() else {}          # DOI -> Crossref check (tools/verify_resource_dois.py); proves the RECORD exists, nothing more

LEVELS = ("candidate", "link-checked", "page examined by a human")
FIELDS = ["url", "name", "category", "type", "current_status", "machine_observation", "verifier", "verified_on", "page_title_seen", "matches_description", "official_url_seen", "organization_seen",
          "availability", "access_requirements", "price_model", "educational_relevance", "access_cost_seen", "version_or_date_seen", "notes"]
GENERIC_MARKERS = ("search:", "search ")            # search-engine shortcuts rather than specific resources: they can be link-checked but never meaningfully 'verified'


def is_generic(e): return e["name"].lower().startswith(GENERIC_MARKERS) or e["type"] in ("Video search (not a channel)", "Online course search")


def entries():
    out = []
    for d in resources.RESOURCES: out.append(dict(url=d["url"], name=d["title"], type=d["type"], category=resources.category(d), source="resource", doi=d.get("doi")))
    for d in resources.ORGS: out.append(dict(url=d["url"], name=d["name"], type="Organisation", category="Organisations", source="organisation"))
    for d in resources.COMMUNITIES: out.append(dict(url=d["url"], name=d["name"], type=d["kind"], category="Communities & forums", source="community"))
    for d in resources.OPPORTUNITY_DIRECTORIES: out.append(dict(url=d["url"], name=d["name"], type=d["kind"], category="Opportunities (directories)", source="opportunity directory"))
    seen = {}
    for e in out: seen.setdefault(e["url"], e)
    return list(seen.values())


def status(url, store=None):
    if store is not None:
        v = store.verifications(url)
        if v: return dict(level=LEVELS[2], detail=f"verified by {v[0]['verifier']} on {v[0]['verified_on']} (page: '{v[0]['page_title_seen']}'; matches description: {v[0]['matches_description']})")
    lc = resources.LINKS.get(url)
    if lc and lc["result"] == "reachable": return dict(level=LEVELS[1], detail=f"URL reachable on {lc['checked_on']} (content NOT examined)")
    b = bibliographic(url)
    if lc: return dict(level=LEVELS[0], detail=f"{lc['result']} on {lc['checked_on']}")
    if b: return dict(level=LEVELS[0], detail=b)
    return dict(level=LEVELS[0], detail="not checked")


def bibliographic(url):
    """Crossref-confirmed record for a resource with a DOI (a record check, NOT a page check). Returns a sentence or None."""
    for e in resources.RESOURCES:
        if e["url"] == url and e.get("doi") and e["doi"] in BIBLIO and BIBLIO[e["doi"]].get("found") and BIBLIO[e["doi"]].get("title_matches"):
            b = BIBLIO[e["doi"]]; return f"bibliographic record confirmed in Crossref on {b['checked_on']} ({b['publisher']}, {b['year']}); page NOT examined, cost/availability unknown"
    return None


def export_queue(store=None, only_unverified=True, machine=None):
    buf = io.StringIO(); w = csv.DictWriter(buf, fieldnames=FIELDS); w.writeheader()
    for e in entries():
        st = status(e["url"], store)
        if only_unverified and st["level"] == LEVELS[2]: continue
        if machine is not None and e["url"] not in machine: continue          # a machine-observation queue lists only the pages that were observed
        w.writerow(dict(url=e["url"], name=e["name"], category=e["category"], type=e["type"], current_status=st["level"] + ": " + st["detail"], machine_observation=(machine or {}).get(e["url"], "")))
    return buf.getvalue()


def import_results(store, text):
    """Import a filled-in queue CSV. Rows with no verifier are skipped (not an error). Invalid rows are rejected with a reason; nothing partial is silently accepted."""
    known = {e["url"] for e in entries()}; ok, skipped, errors = 0, 0, []
    for i, row in enumerate(csv.DictReader(io.StringIO(text)), start=2):
        if not (row.get("verifier") or "").strip(): skipped += 1; continue
        if row.get("url") not in known: errors.append((i, "URL is not in the registry")); continue
        try:
            store.add_verification(row["url"], row["verifier"].strip(), (row.get("verified_on") or "").strip(), row.get("page_title_seen") or "", (row.get("matches_description") or "").strip().lower(),
                                   row.get("access_cost_seen") or "", row.get("version_or_date_seen") or "", row.get("notes") or "", official_url_seen=(row.get("official_url_seen") or "").strip(),
                                   organization_seen=(row.get("organization_seen") or "").strip(), availability=(row.get("availability") or "").strip().lower(), access_requirements=(row.get("access_requirements") or "").strip().lower(),
                                   price_model=(row.get("price_model") or "").strip().lower(), educational_relevance=(row.get("educational_relevance") or "").strip().lower()); ok += 1
        except ValueError as e: errors.append((i, str(e)))
    return dict(imported=ok, skipped=skipped, errors=errors)


def summary(store=None):
    es = entries(); lv = [status(e["url"], store)["level"] for e in es]
    return {l: lv.count(l) for l in LEVELS} | {"total": len(es)}


def statistics(store=None):
    """Resource verification statistics for reports. Distinguishes: total; specific vs generic search shortcuts; DOI-bearing; Crossref-confirmed records; link-checked; human-examined; by category."""
    es = entries(); st = [status(e["url"], store) for e in es]; cats = {}
    for e, s_ in zip(es, st):
        c = cats.setdefault(e["category"], dict(total=0, human_examined=0, link_checked=0, bibliographic_confirmed=0)); c["total"] += 1
        c["human_examined"] += s_["level"] == LEVELS[2]; c["link_checked"] += s_["level"] == LEVELS[1]; c["bibliographic_confirmed"] += bool(bibliographic(e["url"]))
    return dict(total=len(es), specific=sum(not is_generic(e) for e in es), generic_search_shortcuts=sum(is_generic(e) for e in es), with_doi=sum(bool(e.get("doi")) for e in es),
                bibliographic_confirmed=sum(bool(bibliographic(e["url"])) for e in es), link_checked=sum(s_["level"] == LEVELS[1] for s_ in st), human_examined=sum(s_["level"] == LEVELS[2] for s_ in st),
                by_category=cats, note="Only 'human_examined' supports the word 'verified'. 'bibliographic_confirmed' = a Crossref record with matching title exists (page, cost and availability NOT checked).")
