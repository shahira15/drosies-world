"""Personal learning pathway and first-paper accelerator: a week-by-week, day-by-day plan from zero knowledge to a submission-ready (never submitted-by-the-app) systematic review.
Honest by construction: effort figures are planning estimates (not measured), the timeline is derived from YOUR weekly hours, the topic is NEVER chosen (a decision gate asks you), and the
plan can be followed from day 1 without finishing any module collection. Published reference point: a registry-based study of 195 completed intervention reviews reported a mean of
67.3 weeks from registration to publication with a mean of 5 authors (Borah et al. 2017; abstract examined via PubMed) - a team figure for clinical reviews, so treat this solo plan as aspirational."""
from __future__ import annotations
import datetime, math
from . import lessons, curriculum, milestones

BORAH = "Borah et al. 2017 (BMJ Open): mean 67.3 weeks from registration to publication, mean 5 authors, 195 completed intervention reviews registered in PROSPERO (search July 2014)"
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

# modules taught alongside each of the 14 first-paper milestones (author judgement)
MILESTONE_MODULES = {1: [3], 2: [4], 3: [5, 88], 4: [7, 8], 5: [9, 10, 12], 6: [13, 14, 15, 16], 7: [17, 18, 19, 20], 8: [21, 22, 23], 9: [27, 28, 31], 10: [32, 33, 34, 35],
                     11: [36, 37, 38, 50, 51], 12: [52, 74], 13: [75, 76, 79], 14: [77, 78, 82]}
# planning estimates in hours for the DOING part of each milestone (not measured; scale them to your situation)
DO_HOURS = {1: 3, 2: 6, 3: 14, 4: 14, 5: 14, 6: 36, 7: 36, 8: 14, 9: 8, 10: 8, 11: 10, 12: 10, 13: 28, 14: 10}
FOUNDATION = [(1, "Onboarding: tell the academy about you (5 minutes, stays on this computer)", 10, "Onboarding"),
              (2, "Read the Home page, then open the Glossary (Practice > Glossary) and skim 20 terms", 30, "Practice"),
              (3, "Lesson 1 - Scientific reasoning", None, "Learning Academy"), (4, "Lesson 2 - Study designs", None, "Learning Academy"),
              (5, "Lesson 25 - Descriptive and inferential statistics (SD vs SE, CIs, p-values)", None, "Learning Academy"),
              (6, "Try the Virtual Lab (any scenario): see a whole review on FICTIONAL data before touching real data", 90, "Virtual Lab"),
              (7, "Install/check your analysis tool (Coding Lab: first Python or R tutorial)", 60, "Coding Lab")]


def _lesson_minutes(n): return int(lessons.load()[n]["time_min"]) if n in lessons.load() else 60


def work_items(profile=None):
    """Ordered queue of work items: dict(key, phase, kind in {learn, practice, do, decide, check}, title, minutes, where, module, milestone)."""
    profile = profile or {}; items = []; L = lessons.load(); k = 0
    def add(phase, kind, title, minutes, where, module=None, milestone=None):
        nonlocal k; k += 1; items.append(dict(key=f"p{k:03d}", phase=phase, kind=kind, title=title, minutes=int(minutes), where=where, module=module, milestone=milestone))
    for _, title, mins, where in FOUNDATION:
        if mins is None:
            n = int(title.split("Lesson ")[1].split(" ")[0]); add("Foundation", "learn", title, _lesson_minutes(n), where, n)
        else: add("Foundation", "practice" if "Virtual" in title or "Glossary" in title else "do", title, mins, where)
    for m in milestones.M:
        i = m["id"]; ph = f"Milestone {i}: {m['name']}"
        for n in MILESTONE_MODULES[i]:
            mins = _lesson_minutes(n)
            for part in range(math.ceil(mins / 90)): add(ph, "learn", f"Lesson {n} - {L[n]['title'][:70]}" + (f" (part {part + 1})" if mins > 90 else ""), min(90, mins - 90 * part), "Learning Academy", n, i)
        add(ph, "practice", f"Practice: flashcards (15 min) + the drills/quiz for the lessons above", 30, "Practice", None, i)
        if i == 3:
            add(ph, "decide", "DECISION GATE - YOU choose the topic. MetaLab never does. Use your Topic Explorer notes; discuss with a supervisor/mentor; write your reasons in Decisions.", 60, "First Paper Plan", None, i)
        add(ph, "do", f"DO: {m['task']}", DO_HOURS[i] * 60, "First Paper Plan / Research Workspace", None, i)
        add(ph, "check", f"Check: Research Workspace > Readiness & traceability; fix any red item before moving on", 20, "Research Workspace", None, i)
    return items


def build_plan(profile=None, start=None):
    """Distribute the queue across weeks according to hours per week. Returns dict(weeks=[...], total_hours, n_weeks, start, notes)."""
    profile = profile or {}; hpw = max(2.0, min(40.0, float(profile.get("hours_per_week") or profile.get("hours") or 6))); start = start or datetime.date.today()
    cap = int(hpw * 60); items = work_items(profile); weeks = []; cur = dict(minutes=0, items=[]); pending = [dict(i) for i in items]
    while pending:
        it = pending.pop(0); space = cap - cur["minutes"]
        if it["minutes"] <= space: cur["items"].append(it); cur["minutes"] += it["minutes"]
        else:                                                            # split so each week is filled to the weekly hours
            if space >= 15: cur["items"].append(dict(it, minutes=space)); cur["minutes"] += space
            rest = dict(it, minutes=it["minutes"] - (space if space >= 15 else 0)); rest["title"] = rest["title"] if rest["title"].endswith("(continued)") else rest["title"] + " (continued)"; pending.insert(0, rest)
        if cur["minutes"] >= cap - 14: weeks.append(cur); cur = dict(minutes=0, items=[])
    if cur["items"]: weeks.append(cur)
    sessions = _session_days(hpw); seen = {}
    for w, wk in enumerate(weeks, 1):
        wk["week"] = w; wk["start"] = (start + datetime.timedelta(weeks=w - 1)).isoformat(); wk["days"] = _daily(wk["items"], sessions)
        wk["phase"] = wk["items"][0]["phase"] if wk["items"] else ""; wk["goal"] = _goal(wk)
        for d in DAYS:                                    # every scheduled CHUNK gets its own key (an item split over days/weeks must be ticked chunk by chunk)
            for it in wk["days"].get(d, []):
                seen[it["key"]] = seen.get(it["key"], 0) + 1; it["base_key"] = it["key"]; it["key"] = f"{it['key']}.{seen[it['key']]}"
        wk["items"] = [it for d in DAYS for it in wk["days"].get(d, [])]    # single source of truth: the scheduled chunks, in order
    total = sum(i["minutes"] for i in items) / 60
    return dict(weeks=weeks, total_hours=round(total, 1), n_weeks=len(weeks), start=start.isoformat(), hours_per_week=hpw, reference=BORAH, notes=_notes(profile, total, len(weeks), hpw))


def _session_days(hpw):
    n = 2 if hpw <= 3 else 3 if hpw <= 7 else 4 if hpw <= 12 else 5 if hpw <= 20 else 6
    return {2: ["Tue", "Sat"], 3: ["Mon", "Wed", "Sat"], 4: ["Mon", "Tue", "Thu", "Sat"], 5: ["Mon", "Tue", "Wed", "Thu", "Sat"], 6: ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]}[n]


def _daily(items, days):
    """Fill session days in order with the week's items (a day gets at most ~2.5 h)."""
    out = {d: [] for d in DAYS}; di = 0; used = {d: 0 for d in days}
    for it in items:
        left = it["minutes"]
        while left > 0:
            d = days[min(di, len(days) - 1)]; room = 150 - used[d]
            if room <= 0 and di < len(days) - 1: di += 1; continue
            take = min(left, max(room, 30)); out[d].append(dict(it, minutes=take)); used[d] += take; left -= take
            if used[d] >= 150 and di < len(days) - 1: di += 1
    return {d: v for d, v in out.items() if v}


def _goal(wk):
    kinds = {i["kind"] for i in wk["items"]}
    return ("Decide your topic (you decide), then continue" if "decide" in kinds else "Do real research work" if "do" in kinds and "learn" not in kinds else "Learn, practise, then apply")


def _notes(profile, total, weeks, hpw):
    n = [f"{total:.0f} planned hours = about {weeks} weeks at {hpw:g} h/week. These are planning estimates, not measurements.", BORAH + ". A team of five working on clinical reviews is not you alone: expect your own timeline to differ, and revisit this plan every four weeks.",
         "You can start today: Week 1 only needs the first three items.", "The plan never selects your research topic; the decision gate in Milestone 3 is yours.", "If you fall behind: skip optional practice first, never skip the 'Check' items or the protocol (Milestone 4)."]
    if int(profile.get("sr_familiarity", 0) or 0) >= 2: n.append("You reported some systematic-review experience: you may test out of Foundation items using Practice > Assessments.")
    return n


def next_items(plan, done_keys, n=3):
    flat = [(wk["week"], it) for wk in plan["weeks"] for it in wk["items"]]
    return [(w, it) for w, it in flat if it["key"] not in set(done_keys)][:n]


def progress(plan, done_keys):
    keys = {it["key"] for wk in plan["weeks"] for it in wk["items"]}; d = len(keys & set(done_keys)); return dict(done=d, total=len(keys), pct=d / len(keys) if keys else 0.0)


def to_markdown(plan):
    out = [f"# My personal plan: zero knowledge to a submission-ready review", f"*Start {plan['start']} · {plan['hours_per_week']:g} h/week · {plan['n_weeks']} weeks · {plan['total_hours']} planned hours.*", "", "> Planning estimates only. MetaLab never chooses your topic, submits, registers or contacts anyone. Lessons are AI-drafted and not expert-reviewed.", "", *[f"- {n}" for n in plan["notes"]], ""]
    for wk in plan["weeks"]:
        out += [f"## Week {wk['week']} (from {wk['start']}) - {wk['phase']}", f"*{wk['goal']} · {wk['minutes'] / 60:.1f} h*", ""]
        for d, its in wk["days"].items(): out += [f"**{d}**"] + [f"- [ ] {i['minutes']} min · {i['kind'].upper()} · {i['title']}  ({i['where']})" for i in its]
        out.append("")
    return "\n".join(out)


def to_csv(plan):
    import csv, io
    b = io.StringIO(); w = csv.writer(b); w.writerow(["week", "week_start", "day", "minutes", "kind", "task", "where", "key"])
    for wk in plan["weeks"]:
        for d, its in wk["days"].items():
            for i in its: w.writerow([wk["week"], wk["start"], d, i["minutes"], i["kind"], i["title"].replace("\n", " "), i["where"], i["key"]])
    return b.getvalue()
