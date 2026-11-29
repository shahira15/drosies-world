"""Multidimensional lesson QUALITY rubric (v0.5). Replaces the single deliberately-low word-count depth threshold as the headline measure.

WHAT THIS IS: an AI-written HEURISTIC self-review. Each dimension is scored 0-3 from mechanical signals in the lesson data. It finds lessons that are
probably weak and says why. It is NOT independent expert review, does NOT check scientific truth (only a qualified human can), and a high score never means
'correct'. Dimensions that cannot be assessed mechanically are reported as 'risk flags' for a human, not as scores.
Score meaning: 3 = no weakness detected by this heuristic, 2 = acceptable, 1 = weak, 0 = missing. A lesson 'meets the heuristic rubric' only if every applicable
dimension scores >= 2."""
from __future__ import annotations
import re, itertools
from . import lessons, claims, references, curriculum, learning

DIMENSIONS = {
    "depth": "core explanation (plain + intermediate + advanced) length, examples, decision tree, controversies",
    "beginner_clarity": "a real plain-language section, stated prerequisites/objectives, short sentences, no undefined acronyms in the plain text",
    "mathematical_correctness": "quantitative lessons only: formulas listed, worked example with numbers, a quiz answer recomputed by a test, a runnable snippet",
    "assumptions_limits": "assumptions, common mistakes, misconceptions, controversies and an integrity note are all stated",
    "worked_example": "a worked example long enough to follow; numbers when the lesson is quantitative",
    "exercises": "at least 3 exercises that are actionable (not one-liners) plus a research-application note",
    "quiz_quality": ">= 5 items, answer positions not all the same, distinct options, and EXPLANATIONS that teach (why right, why tempting wrong answers fail)",
    "citations": ">= 3 verified references, at least 2 distinct sources, and a registered claim record or a stated bibliographic-only status",
    "interdisciplinary": "examples span at least two fields (not only clinical)",
    "redundancy": "text is not near-duplicated from another lesson",
    "coverage": "the words of the module's title actually appear in the lesson text",
}
RISK_NOTES = ["Scientific accuracy cannot be established by this heuristic: every lesson needs subject-expert review.",
              "Strong absolute wording ('always', 'never', 'proves', 'guarantees') is flagged as an accuracy RISK for a human to check.",
              "Numbers in worked examples are checked by tests only where a quiz item is flagged numeric."]
_num = re.compile(r"\d+(?:\.\d+)?")
_ABS = re.compile(r"\b(always|never|proves?|guarantees?|impossible|certainly|undoubtedly)\b", re.I)
FIELDS = {"clinical": r"clinical|patient|trial|drug|disease|hospital|mortality", "preclinical": r"preclinical|animal|mouse|mice|rat |drosophila|fly|flies|lab ", "ecology": r"ecolog|species|habitat|forest|climate|conservation",
          "education": r"education|school|student|teaching|learning|classroom", "psychology": r"psycholog|cognitive|behaviou?r|mental|anxiety", "public_health": r"public health|population|epidemi|screening|vaccin",
          "social": r"social|policy|economic|labou?r|crime", "agriculture": r"crop|plant|soil|agricultur|yield|fertili", "diagnostic": r"diagnostic|sensitivity|specificity|biomarker|test accuracy", "nutrition": r"nutrition|diet|vitamin|supplement"}


def _words(s): return len(str(s).split())


def _core(L): return _words(L["plain"]) + _words(L["intermediate"]) + _words(L["advanced"])


def _sentences_len(t):
    s = [x for x in re.split(r"(?<=[.!?])\s+", t) if x.strip()]; return (sum(_words(x) for x in s) / len(s)) if s else 0


def _undefined_acronyms(L, n):
    t = L["why"] + " " + L["plain"]; gl = " ".join(k.lower() for k in learning.G)
    ok = {"MetaLab", "NOT", "IDs", "McGuinness", "RStudio", "WebPlotDigitizer", "OpenAlex", "AGRIS", "AGRICOLA", "ScR", "PICOS", "SEs", "SDs", "HRs", "RRs", "ORs", "NumPy", "SciPy", "IntHout", "VALIDATION", "ZIP", "IEEE", "ACM", "MetaXL"}
    return sorted(a for a in set(re.findall(r"\b[A-Z][A-Za-z]*[A-Z0-9][A-Za-z0-9]*\b", t)) if len(a) >= 3 and a.lower() not in gl and a not in ok and f"({a})" not in t
                  and not re.search(rf"\b{a}\b[^.]{{0,40}}\(", t))


def _shingles(L, k=6):
    t = re.sub(r"[^a-z0-9 ]", " ", " ".join([L["plain"], L["intermediate"], L["advanced"]]).lower()).split()
    return {" ".join(t[i:i + k]) for i in range(max(0, len(t) - k + 1))}


def _redundancy(Ls):
    sh = {n: _shingles(L) for n, L in Ls.items()}; mx = {n: (0.0, None) for n in Ls}
    for a, b in itertools.combinations(sorted(Ls), 2):
        if not sh[a] or not sh[b]: continue
        j = len(sh[a] & sh[b]) / min(len(sh[a]), len(sh[b]))
        for x, y in ((a, b), (b, a)):
            if j > mx[x][0]: mx[x] = (j, y)
    return mx


def _band(v, t3, t2, t1): return 3 if v >= t3 else 2 if v >= t2 else 1 if v >= t1 else 0


def score_lesson(n, L, claim_ids, red):
    quant = bool(L.get("formulas")); s, why = {}, {}
    core = _core(L); ex_fields = len({f for f, p in FIELDS.items() if re.search(p, " ".join(a + " " + b for a, b in L["examples"]).lower())})
    d = _band(core, 450, 300, 180); d = min(d, 2) if len(L["examples"]) < 3 else d; d = min(d, 2) if not L["decision_tree"] else d
    s["depth"] = d; why["depth"] = f"{core} words of core explanation, {len(L['examples'])} examples, {len(L['decision_tree'])} decision steps"
    ua = _undefined_acronyms(L, n); pl = _words(L["plain"]); sl = _sentences_len(L["plain"])
    b = 3 if (pl >= 90 and sl <= 26 and not ua and L["prerequisites"] is not None and len(L["objectives"]) >= 3) else 2 if (pl >= 60 and sl <= 32 and len(ua) <= 1) else 1 if pl >= 30 else 0
    s["beginner_clarity"] = b; why["beginner_clarity"] = f"plain text {pl} words, mean sentence {sl:.0f} words, undefined acronyms: {', '.join(ua) or 'none'}"
    if quant:
        wn = len(_num.findall(L["worked_example"])); nq = sum(bool(q.get("numeric")) for q in L["quiz"]); cd = bool(L.get("coding"))
        m = (1 if wn >= 3 else 0) + (1 if nq >= 1 else 0) + (1 if cd else 0) + (0 if wn >= 3 and nq and cd else 0)
        s["mathematical_correctness"] = {3: 3, 2: 2, 1: 1, 0: 0}[m]; why["mathematical_correctness"] = f"worked-example numbers {wn}, test-recomputed quiz items {nq}, code snippet {'yes' if cd else 'no'}"
    else: s["mathematical_correctness"] = None; why["mathematical_correctness"] = "not applicable (conceptual / process lesson)"
    a = (len(L["assumptions"]) >= 2) + (len(L["mistakes"]) >= 3) + (len(L["misconceptions"]) >= 2) + (len(L["controversies"]) >= 2) + (_words(L["integrity"]) >= 15)
    s["assumptions_limits"] = 3 if a == 5 else 2 if a >= 4 else 1 if a >= 2 else 0
    why["assumptions_limits"] = f"{len(L['assumptions'])} assumptions, {len(L['mistakes'])} mistakes, {len(L['misconceptions'])} misconceptions, {len(L['controversies'])} controversies, integrity note {_words(L['integrity'])} words"
    we = _words(L["worked_example"]); wn2 = len(_num.findall(L["worked_example"]))
    s["worked_example"] = (3 if we >= 90 else 2 if we >= 55 else 1 if we >= 25 else 0) if not quant else min(3 if we >= 90 else 2 if we >= 55 else 1 if we >= 25 else 0, 3 if wn2 >= 4 else 2 if wn2 >= 3 else 1)
    why["worked_example"] = f"{we} words, {wn2} numbers"
    ex = L["exercises"]; avg = (sum(_words(e) for e in ex) / len(ex)) if ex else 0; app = _words(L.get("application", ""))
    s["exercises"] = 3 if (len(ex) >= 4 and avg >= 9 and app >= 15) else 2 if (len(ex) >= 3 and avg >= 6 and app >= 8) else 1 if ex else 0
    why["exercises"] = f"{len(ex)} exercises, mean {avg:.0f} words, application note {app} words"
    q = L["quiz"]; ew = (sum(_words(x["why"]) for x in q) / len(q)) if q else 0; pos = len({x["ans"] for x in q}); dist = all(len(set(x["opts"])) == len(x["opts"]) for x in q)
    thin = sum(_words(x["why"]) < 6 for x in q)
    qs = 3 if (len(q) >= 5 and ew >= 14 and pos >= 2 and dist) else 2 if (len(q) >= 5 and ew >= 9 and pos >= 2 and dist) else 1 if (len(q) >= 3 and ew >= 4) else 0
    s["quiz_quality"] = qs; why["quiz_quality"] = f"{len(q)} items, mean explanation {ew:.1f} words, {thin} explanations under 6 words, {pos} distinct answer positions"
    refs = [references.REFS[r] for r in L["further"] if r in references.REFS and references.REFS[r].get("verified")]; srcs = len({r["cite"].split(".")[0].split(",")[0] for r in refs})
    cc = (n in claim_ids) or all(references.REFS[r].get("verification") == "bibliographic" for r in L["further"] if r in references.REFS)
    s["citations"] = 3 if (len(refs) >= 4 and srcs >= 3 and cc) else 2 if (len(refs) >= 3 and srcs >= 2 and cc) else 1 if refs else 0
    why["citations"] = f"{len(refs)} verified references from {srcs} distinct first authors; claim record or bibliographic-only status: {'yes' if cc else 'no'} (bibliographic = title/authors/DOI confirmed, claims NOT checked against the paper)"
    s["interdisciplinary"] = 3 if ex_fields >= 3 else 2 if ex_fields == 2 else 1; why["interdisciplinary"] = f"examples touch {ex_fields} field(s) by keyword"
    r_, o = red[n]; s["redundancy"] = 3 if r_ < 0.15 else 2 if r_ < 0.35 else 1 if r_ < 0.6 else 0
    why["redundancy"] = f"max overlap {r_:.0%} with lesson {o}"
    words = [w for w in re.findall(r"[a-zA-Z]{5,}", curriculum.BY_ID[n]["title"].lower()) if w not in {"which", "their", "using", "other"}]
    txt = " ".join([L["title"], L["why"], L["plain"], L["intermediate"], L["advanced"], L["worked_example"], " ".join(L["objectives"]), " ".join(L["checklist"]), " ".join(L["mistakes"]),
                    " ".join(a + " " + b for a, b in L["examples"]), " ".join(q["q"] for q in L["quiz"])]).lower(); hit = sum(1 for w in words if w[:5] in txt)
    s["coverage"] = 3 if (not words or hit == len(words)) else 2 if hit >= len(words) / 2 else 1; why["coverage"] = f"{hit}/{len(words)} title words appear in the lesson text"
    flags = []
    ab = _ABS.findall(" ".join([L["plain"], L["intermediate"], L["advanced"]]))
    if ab: flags.append(f"absolute wording to check: {', '.join(sorted(set(w.lower() for w in ab)))}")
    if quant and not any(q.get("numeric") for q in L["quiz"]): flags.append("quantitative lesson with no test-recomputed quiz item")
    flags.append("subject-expert review pending (none done)")
    app_ = {k: v for k, v in s.items() if v is not None}; fail = sorted(k for k, v in app_.items() if v < 2)
    return dict(module=n, title=L["title"], scores=s, reasons=why, total=sum(app_.values()), max=3 * len(app_), failing=fail, risk_flags=flags, quality_tier="meets heuristic rubric" if not fail else "needs improvement",
                expert_reviewed=False)


def audit():
    L = lessons.load(); cid = {c["lesson"] for c in claims.CLAIMS}; red = _redundancy(L)
    return [score_lesson(n, L[n], cid, red) for n in sorted(L)]


def summary(rows=None):
    rows = rows or audit(); per = {}
    for d in DIMENSIONS:
        v = [r["scores"][d] for r in rows if r["scores"].get(d) is not None]; per[d] = dict(mean=round(sum(v) / len(v), 2), below2=sum(x < 2 for x in v), n=len(v))
    return dict(total=len(rows), meets=sum(r["quality_tier"] == "meets heuristic rubric" for r in rows), needs_improvement=sum(r["quality_tier"] == "needs improvement" for r in rows),
                per_dimension=per, expert_reviewed=0, label="AI heuristic self-review - NOT independent expert review; says nothing about scientific truth.")


def to_markdown(rows=None):
    rows = rows or audit(); s = summary(rows)
    out = ["# Curriculum quality audit (v0.5)", "", f"> {s['label']}", "", f"- Lessons: {s['total']} · meet the heuristic rubric: **{s['meets']}** · need improvement: **{s['needs_improvement']}** · expert-reviewed: **0**", "",
           "## Dimensions", "", "| Dimension | What is checked | Mean (0-3) | Lessons < 2 |", "|---|---|---|---|"]
    out += [f"| {d} | {DIMENSIONS[d]} | {v['mean']} | {v['below2']} / {v['n']} |" for d, v in s["per_dimension"].items()]
    out += ["", "## Risks this heuristic cannot remove", ""] + [f"- {x}" for x in RISK_NOTES] + ["", "## Per lesson", "", "| # | Title | " + " | ".join(d[:6] for d in DIMENSIONS) + " | Total | Tier | Failing |", "|---|---|" + "---|" * (len(DIMENSIONS) + 3)]
    for r in rows: out.append(f"| {r['module']} | {r['title'][:50]} | " + " | ".join("n/a" if r["scores"][d] is None else str(r["scores"][d]) for d in DIMENSIONS) + f" | {r['total']}/{r['max']} | {r['quality_tier']} | {', '.join(r['failing']) or '-'} |")
    return "\n".join(out) + "\n"
