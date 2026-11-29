#!/usr/bin/env python3
"""BIBLIOGRAPHIC check of registry resources that carry a DOI, against the Crossref registry (https://api.crossref.org).
Records, per DOI: the title Crossref holds, publisher, year, type, whether the registry title matches it, and the date checked, in metalab/resource_bibliographic.json.

WHAT THIS PROVES: a record with this DOI exists and has this title/publisher/year. It does NOT prove: that the page at the URL is available or free, that the content is good or
current, or that it suits your need (those need a human who opened the page: tools/verify_batch.py). Works from any machine with internet access; polite to Crossref (1 request/second).

  python3 tools/verify_resource_dois.py [YYYY-MM-DD]"""
import datetime, json, re, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
from metalab import resources
OUT = ROOT / "metalab" / "resource_bibliographic.json"


def _tok(s): return {w for w in re.findall(r"[a-z0-9]{4,}", re.sub(r"<[^>]+>", " ", s).lower())}


def title_match(registry_title, crossref_title):
    a, b = _tok(registry_title), _tok(crossref_title)
    return bool(a and b) and len(a & b) / min(len(a), len(b)) >= 0.5


def fetch(doi, retries=4):
    for k in range(retries):
        try:
            req = urllib.request.Request("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/()[];:"), headers={"User-Agent": "MetaLabAcademy-resource-check (research-tool)"})
            with urllib.request.urlopen(req, timeout=20) as r: return json.load(r)["message"]
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(2 * (k + 1))
        except Exception: time.sleep(2 * (k + 1))
    raise RuntimeError("Crossref unreachable for " + doi)


def run(today=None, fetcher=fetch, sleep=1.0):
    today = today or datetime.date.today().isoformat(); out = {}
    for d in resources.RESOURCES:
        doi = d.get("doi")
        if not doi or doi in out: continue
        m = fetcher(doi)
        if m is None: out[doi] = dict(found=False, checked_on=today, registry_title=d["title"]); continue
        ct = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", (m.get("title") or [""])[0])).strip(); yr = ((m.get("issued") or {}).get("date-parts") or [[None]])[0][0]
        out[doi] = dict(found=True, checked_on=today, registry_title=d["title"], crossref_title=ct, publisher=m.get("publisher", ""), year=yr, type=m.get("type", ""), title_matches=title_match(d["title"], ct), via="Crossref REST API")
        time.sleep(sleep)
    return out


if __name__ == "__main__":
    res = run(sys.argv[1] if len(sys.argv) > 1 else None); OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    for k, v in res.items(): print(("OK   " if v.get("found") and v.get("title_matches") else "CHECK"), k, "|", v.get("crossref_title", "NOT FOUND")[:70])
