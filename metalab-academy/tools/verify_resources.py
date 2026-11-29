#!/usr/bin/env python3
"""MACHINE observation of registry URLs, to run on YOUR Mac (the build sandbox cannot reach most sites). It fetches each page politely and records what a machine can see:
HTTP status, the final URL after redirects, the page <title>, the site name, whether the title shares words with the registry title, and simple access hints (login/paywall words).

THIS IS NOT VERIFICATION. A machine cannot judge educational relevance, whether a page is the official source, what it costs, or whether it is any good. The output is a CSV 'queue' with a
machine_observation column that you read while you open each page yourself, then fill in the human columns and import with tools/verify_batch.py import. Nothing is written to your database here.

  python3 tools/verify_resources.py --out queue.csv [--category "Textbooks"] [--limit 40] [--delay 1.0]
Politeness: one request at a time, a delay between requests, a plain User-Agent, no cookies, no login attempts, no paywall bypass. Pages that refuse automated access are recorded as 'blocked', never as OK."""
import argparse, csv, html, io, re, sys, time, urllib.error, urllib.request
from html.parser import HTMLParser
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
from metalab import verification as VER

ACCESS_HINTS = {"login": re.compile(r"\b(log ?in|sign ?in|sign up to read|create an account)\b", re.I), "paywall": re.compile(r"\b(subscribe to read|purchase (this )?(article|chapter|book)|buy (this )?(book|chapter)|add to cart|institutional access)\b", re.I)}


class _Head(HTMLParser):
    def __init__(self): super().__init__(); self.title = ""; self.site = ""; self._t = False; self.text = []
    def handle_starttag(self, tag, a):
        a = dict(a)
        if tag == "title": self._t = True
        if tag == "meta" and a.get("property") == "og:site_name": self.site = a.get("content", "")
    def handle_endtag(self, tag):
        if tag == "title": self._t = False
    def handle_data(self, d):
        if self._t: self.title += d
        elif len(self.text) < 400: self.text.append(d)


def _tok(s): return {w for w in re.findall(r"[a-z0-9]{4,}", s.lower())}


def observe(url, registry_title="", fetch=None):
    """Return a one-line machine observation string. `fetch(url) -> (status, final_url, body_text)` is injectable for tests."""
    try: status, final, body = (fetch or _fetch)(url)
    except urllib.error.HTTPError as e: return f"HTTP {e.code}: " + ("blocked or login required (automated access refused) - open it yourself" if e.code in (401, 403, 429) else "not found" if e.code in (404, 410) else "server error")
    except Exception as e: return f"no response ({type(e).__name__}) - network, DNS or policy block; open it yourself"
    p = _Head()
    try: p.feed(body[:200000])
    except Exception: pass
    title = re.sub(r"\s+", " ", html.unescape(p.title)).strip(); text = " ".join(p.text)
    hints = [k for k, rx in ACCESS_HINTS.items() if rx.search(text)]; ov = len(_tok(title) & _tok(registry_title)) / max(1, min(len(_tok(title)), len(_tok(registry_title)))) if title and registry_title else 0
    moved = " (redirected to " + final + ")" if final.rstrip("/") != url.rstrip("/") else ""
    return f"HTTP {status}{moved}; page title: '{title[:90]}'; site: '{p.site}'; title shares words with registry title: {'yes' if ov >= 0.5 else 'little' if title else 'n/a'}; access hints: {', '.join(hints) or 'none seen'}"


def _fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "MetaLabAcademy-resource-check (research tool; contact: your own Mac)"})
    with urllib.request.urlopen(req, timeout=20) as r: return r.status, r.geturl(), r.read(250000).decode("utf-8", "replace")


def build_queue(category=None, limit=None, delay=1.0, fetch=None, sleep=time.sleep):
    obs = {}; es = [e for e in VER.entries() if not VER.is_generic(e) and (not category or e["category"] == category)][:limit]
    for e in es: obs[e["url"]] = observe(e["url"], e["name"], fetch); sleep(delay)
    return VER.export_queue(None, machine=obs)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("--out", default="verification_queue.csv"); ap.add_argument("--category"); ap.add_argument("--limit", type=int); ap.add_argument("--delay", type=float, default=1.0)
    a = ap.parse_args(argv); Path(a.out).write_text(build_queue(a.category, a.limit, a.delay)); print("written", a.out, "- now open each page yourself and fill the human columns; then: python3 tools/verify_batch.py import", a.out)


if __name__ == "__main__":
    main()
