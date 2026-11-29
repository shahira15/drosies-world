"""Research-integrity detectors. Each check looks for a known way a synthesis goes wrong and returns an issue (never an automatic fix):
dict(code, severity in {error, warning, info}, scenario, message, fix, lesson). Automated checks are PROMPTS for human review - they find patterns, not intent,
and cannot find everything (see LIMITS). Scenarios covered: duplicate populations, multiple reports of one study, wrong unit of analysis / pseudoreplication, selective outcome
reporting, wrong effect direction, missing variance, conflicting extractions, inappropriate pooling, inappropriate subgroup analysis, misleading publication-bias wording,
unsupported causal wording, stale manuscript results."""
from __future__ import annotations
import re
from collections import defaultdict
import numpy as np
from . import stats as S, manuscript as M

LIMITS = ["Checks use only what you recorded: an unrecorded problem cannot be detected.", "Identical-data checks find copy/duplicate patterns, not partially overlapping populations with different data.",
          "Direction checks are heuristics; a real heterogeneous literature can look like a sign error.", "Language checks catch common phrasings, not every overstatement.", "A clean report is not evidence that the review is sound."]
SUBUNIT = re.compile(r"\b(fl(y|ies)|animals?|mice|mouse|rats?|cells?|wells?|plants?|leaves|leaf|seeds?|students?|pupils?|eyes?|slices?|embryos?|larvae|worms?)\b", re.I)


def _issue(code, severity, scenario, message, fix, lesson=None): return dict(code=code, severity=severity, scenario=scenario, message=message, fix=fix, lesson=lesson)
def _all_rows(store, pid): return store.q("SELECT * FROM extracted WHERE project_id=? ORDER BY id", (pid,))


# ------------------------------------------------------------------ extraction-level checks
def duplicate_populations(store, pid):
    cur = store.current_extracted(pid); by = defaultdict(dict)
    for r in cur: by[(r["study_id"], r["experiment_id"])][r["field"]] = r["value_clean"]
    sigs = defaultdict(set); ctrl = defaultdict(set)
    for (sid, exp), f in by.items():
        v = tuple(f.get(k) for k in ("treat_n", "treat_mean", "ctrl_n", "ctrl_mean"))
        if None not in v: sigs[v].add(sid)
    for r in cur:
        if r["field"] == "control_group_id" and r["value_raw"].strip(): ctrl[r["value_raw"].strip().lower()].add(r["study_id"])
    out = [_issue("DUP_POPULATION", "error", "duplicate study populations", f"Studies {sorted(s)} report identical n and means in both groups: probably one population published twice.", "Check the reports; if they are the same study, link them as reports of ONE study and extract once (Module 14, 17).", 14)
           for s in sigs.values() if len(s) > 1]
    out += [_issue("SHARED_CONTROL_ACROSS_STUDIES", "warning", "duplicate study populations", f"Control group '{k}' appears in studies {sorted(s)}: the control population is shared, so effects are dependent.", "Treat the papers as one study or model the dependence (Module 38-40).", 38) for k, s in ctrl.items() if len(s) > 1]
    refs = {r["id"]: r for r in store.refs(pid, include_dups=True)}; rep = defaultdict(set)
    for r in store.reports(pid):
        if r["ref_id"] in refs: rep[r["study_id"]].add(r["ref_id"])
    keyed = defaultdict(set)
    for sid, ids in rep.items():
        for i in ids:
            a = refs[i]; key = ((a["authors"] or "").split(",")[0].split(";")[0].strip().lower(), re.sub(r"[^a-z ]", "", (a["title"] or "").lower())[:30])
            if key[0]: keyed[key].add(sid)
    out += [_issue("MULTI_REPORT_AS_STUDIES", "warning", "multiple reports of the same study", f"Records by the same first author with near-identical titles are linked to different studies {sorted(s)}: possibly several reports of one study counted as separate studies.", "Link all reports to a single study id before extraction (Module 14, 17).", 17) for s in keyed.values() if len(s) > 1]
    return out


def multiple_reports_disagree(store, pid):
    g = defaultdict(list)
    for r in _all_rows(store, pid):
        if r["value_clean"] is not None: g[(r["study_id"], r["experiment_id"], r["field"])].append(r)
    out = []
    for (sid, exp, f), rows in g.items():
        docs = {r["source_doc"] for r in rows if r["source_doc"]}; vals = {r["value_clean"] for r in rows}
        if len(docs) > 1 and len(vals) > 1:
            out.append(_issue("REPORTS_DISAGREE", "warning", "multiple reports of the same study", f"{sid}/{exp}/{f}: different values from different documents {sorted(docs)}: {sorted(vals)}.", "Decide a hierarchy in advance (e.g. full paper over abstract), record the choice and why in the decision log, and note the discrepancy.", 17))
    return out


def unit_of_analysis(store, pid):
    out = []; cur = store.current_extracted(pid); ns = [r["value_clean"] for r in cur if r["field"].endswith("_n") and r["value_clean"]]; med = float(np.median(ns)) if ns else 0
    for r in cur:
        if r["field"].endswith("_n") or r["field"] == "n":
            txt = f"{r['unit_raw']} {r['unit_clean']} {r['notes']} {r['field']}"
            if SUBUNIT.search(txt) and not re.search(r"vial|cage|pen|pot|plot|cluster|class|culture|batch|independent", txt, re.I):
                out.append(_issue("PSEUDOREPLICATION", "warning", "incorrect unit of analysis / pseudoreplication", f"{r['study_id']}/{r['experiment_id']}/{r['field']}: n appears to count sub-units ('{r['unit_raw'] or r['notes'][:30]}'), not independent experimental units.", "Extract the number of independent units (vials, cages, pots, classes) or adjust with a design effect and flag it (Module 85).", 85))
            elif med and r["value_clean"] >= 8 * med and r["value_clean"] >= 60:
                out.append(_issue("N_SUSPICIOUSLY_LARGE", "info", "incorrect unit of analysis / pseudoreplication", f"{r['study_id']}/{r['experiment_id']}/{r['field']} = {r['value_clean']:g} is far above the median n ({med:g}): is this the number of individuals rather than independent units?", "Confirm what n counts; state the unit in the extraction.", 85))
    for r in cur:
        if r["field"] == "experimental_unit" and re.fullmatch(r"\s*(individual|fly|flies|animal|animals|cell|cells)\s*", r["value_raw"], re.I):
            out.append(_issue("UNIT_DECLARED_INDIVIDUAL", "info", "incorrect unit of analysis / pseudoreplication", f"{r['study_id']}: experimental unit recorded as '{r['value_raw']}'. If animals share vials/cages/plates, the independent unit is the vial/cage/plate.", "Check housing and whether treatment was applied per container (Module 85).", 85))
    return out


def conflicting_extractions(store, pid):
    g = defaultdict(list)
    for r in _all_rows(store, pid): g[(r["study_id"], r["experiment_id"], r["field"])].append(r)
    out = []
    cur = {r["id"] for r in store.current_extracted(pid)}
    for (sid, exp, f), rows in g.items():
        by_rev = defaultdict(set)
        for r in rows:
            if r["value_clean"] is not None: by_rev[r["reviewer"]].add(r["value_clean"])
        revs = [k for k, v in by_rev.items() if v]
        if len(revs) > 1 and len({tuple(sorted(by_rev[k])[-1:]) for k in revs}) > 1:
            latest = max(rows, key=lambda r: r["id"])
            if latest["id"] in cur and latest["verification"] != "verified":
                out.append(_issue("EXTRACTION_CONFLICT", "error", "conflicting extraction decisions", f"{sid}/{exp}/{f}: reviewers {sorted(revs)} entered different values ({', '.join(f'{k}: {sorted(by_rev[k])}' for k in revs)}) and no human has verified the current value.", "Compare against the source together, record the agreed value with a note, and have the non-extractor verify it (Module 17, 20).", 20))
    out += [_issue("EXTRACTION_DISPUTED", "error", "conflicting extraction decisions", f"{r['study_id']}/{r['experiment_id']}/{r['field']} is marked disputed by {r['verifier']}.", "Resolve before analysis.", 20) for r in store.current_extracted(pid) if r["verification"] == "disputed"]
    return out


def missing_variance(store, pid, measure="SMD"):
    from . import workflow as W
    eff, skipped = W.build_effects(store.current_extracted(pid), measure); studies = {r["study_id"] for r in store.current_extracted(pid)}; used = {e["study_id"] for e in eff}; out = []
    if skipped and studies:
        out.append(_issue("EXCLUDED_MISSING_DATA", "warning", "missing variance information", f"{len(skipped)} experiment(s) in {len(studies - used) or len({s[0] for s in skipped})} study(ies) cannot enter the analysis ({'; '.join(f'{a}/{b}: {c}' for a, b, c in skipped[:4])}...).", "Report them, ask the authors through your own channel, and run a labelled sensitivity analysis; if missingness may depend on the result (e.g. only non-significant studies lack SDs), say so. Do not impute silently (Module 18, 19).", 19))
    if len(skipped) and len(studies) and len(skipped) / max(1, len(skipped) + len(eff)) > 0.3:
        out.append(_issue("MANY_EXCLUDED", "error", "missing variance information", f"{len(skipped)} of {len(skipped) + len(eff)} experiments are excluded for missing data: the synthesis may be dominated by studies that report variances.", "Consider a narrative synthesis or a method that can use the available information (Module 19, 53).", 53))
    return out


def selective_outcomes(store, pid):
    q = store.get_question(pid) or {}; planned = re.findall(r"[a-z]{4,}", str(q.get("outcome", "")).lower()); cur = store.current_extracted(pid)
    outs = defaultdict(set)
    for r in cur:
        if r["field"] == "outcome_definition" and r["value_raw"].strip(): outs[r["study_id"]].add(r["value_raw"].strip().lower())
    eff = store.effects(pid); used = defaultdict(set)
    for e in eff:
        if e["outcome"]: used[e["study_id"]].add(e["outcome"].strip().lower())
    out = []
    for sid, o in outs.items():
        if len(o) > 1 and len(used.get(sid, ())) < len(o):
            out.append(_issue("OUTCOME_PICKING", "warning", "selective outcome reporting", f"{sid} reports several outcomes ({sorted(o)}) but only {sorted(used.get(sid, [])) or 'none'} entered the analysis.", "Write the outcome-selection rule in the protocol/decision log BEFORE looking at results; otherwise outcomes can be picked by their effect (Module 7, 17).", 7))
        if planned and not any(w in " ".join(o) for w in planned):
            out.append(_issue("OUTCOME_DIFFERS_FROM_PROTOCOL", "warning", "selective outcome reporting", f"{sid}: extracted outcome ({sorted(o)}) shares no wording with the planned outcome '{q.get('outcome')}'.", "Confirm it is the same construct, or record it as a protocol deviation (Module 7, 8).", 8))
    miss = [r for r in cur if r["missing_reason"] and r["field"].endswith(("_mean", "_n", "_sd"))]
    if miss: out.append(_issue("OUTCOME_NOT_REPORTED", "info", "selective outcome reporting", f"{len({r['study_id'] for r in miss})} study(ies) did not report the planned outcome data ({len(miss)} values): possible selective outcome reporting.", "Assess 'selective reporting' in risk of bias; compare with protocols/registrations where they exist; do not assume the missing results were null.", 21))
    return out


def direction_check(effects, hi_better=None):
    """Heuristic: if flipping the sign of the minority-sign effects removes most of the heterogeneity, a direction-coding error is plausible."""
    y = np.array([e["yi"] for e in effects], float); v = np.array([e["vi"] for e in effects], float); out = []
    if hi_better:
        vals = {x for x in hi_better.values() if x}
        if len(vals) > 1: out.append(_issue("DIRECTION_MIXED_SCALES", "warning", "incorrect effect-size direction", "Studies code the outcome in opposite directions (higher = better vs higher = worse) but effects are pooled on one scale.", "Reverse the sign (or the scale) of one group before pooling and document it (Module 31).", 31))
    if len(y) >= 4 and (y > 0).any() and (y < 0).any():
        pos = (y > 0).sum(); neg = (y < 0).sum(); mino = y > 0 if pos <= neg else y < 0
        if mino.sum() <= max(1, int(0.3 * len(y))):
            q0 = S.meta_analyze(y, v, "common").Q; y2 = y.copy(); y2[mino] *= -1; q1 = S.meta_analyze(y2, v, "common").Q
            if q1 < 0.4 * q0 and q0 > len(y) * 2: out.append(_issue("DIRECTION_SUSPECT", "warning", "incorrect effect-size direction", f"Reversing the sign of {int(mino.sum())} of {len(y)} effects cuts Cochran's Q from {q0:.1f} to {q1:.1f}: a direction-coding error is plausible.", "Check how each of those studies defines group order and outcome direction against the paper (Module 31).", 31))
    return out


def pooling_check(effects, model="random", k_min=2):
    out = []
    if not effects: return out
    ms = {e["measure"] for e in effects}
    if len(ms) > 1: out.append(_issue("POOL_MIXED_MEASURES", "error", "inappropriate pooling", f"Effects of different types ({sorted(ms)}) cannot be pooled.", "Convert to one measure with a stated assumption or analyse separately (Module 31).", 31))
    oc = {e["outcome"].strip().lower() for e in effects if e["outcome"]}
    if len(oc) > 1: out.append(_issue("POOL_MIXED_OUTCOMES", "warning", "inappropriate pooling", f"Effects come from different outcome definitions ({sorted(oc)[:4]}): pooling averages unlike things.", "Pool only comparable outcomes (pre-specified), or use a subgroup/moderator or narrative synthesis (Module 53).", 53))
    tp = {e["timepoint"].strip().lower() for e in effects if e["timepoint"]}
    if len(tp) > 1: out.append(_issue("POOL_MIXED_TIMEPOINTS", "info", "inappropriate pooling", f"Several time points ({sorted(tp)[:4]}) are pooled together.", "Pre-specify one primary time point or analyse separately.", 17))
    ctl = defaultdict(int)
    for e in effects:
        if e["control_group_id"]: ctl[(e["study_id"], e["control_group_id"])] += 1
    if any(c > 1 for c in ctl.values()): out.append(_issue("POOL_DEPENDENT", "warning", "inappropriate pooling", "Several effects share a control group: they are not independent and a plain pooled model overstates precision.", "Split/combine the control or use a multilevel/multivariate model (Module 38-40).", 38))
    if len({e["study_id"] for e in effects}) < len(effects) and model in ("random", "common"): out.append(_issue("POOL_SAME_STUDY_REPEATED", "warning", "inappropriate pooling", "Several effects come from the same study but are pooled as independent.", "Use a multilevel model with cluster-robust inference, or one effect per study by a pre-specified rule.", 39))
    if len(effects) >= k_min:
        r = S.meta_analyze([e["yi"] for e in effects], [e["vi"] for e in effects], "common")
        if model == "common" and r.I2 > 75: out.append(_issue("COMMON_EFFECT_HIGH_HETEROGENEITY", "warning", "inappropriate pooling", f"A common-effect model is used although I² = {r.I2:.0f}%: the interval is far too narrow if effects differ.", "Use random effects (pre-specified) and report the prediction interval (Module 34, 35).", 34))
        if r.I2 > 90 and model == "random": out.append(_issue("EXTREME_HETEROGENEITY", "info", "inappropriate pooling", f"I² = {r.I2:.0f}%: a single pooled mean may not describe any real setting.", "Report the prediction interval, explore pre-specified moderators or present studies individually (Module 35).", 35))
    return out


def subgroup_check(groups, n_tests=1, prespecified=None, store=None, pid=None, moderator=None):
    """groups: dict name -> k. Flags tiny subgroups, many tests without correction, and moderators not pre-specified in the protocol/decision log."""
    out = []; small = {g: k for g, k in groups.items() if k < 3}
    if small: out.append(_issue("SUBGROUP_TINY", "warning", "inappropriate subgroup analysis", f"Subgroups with fewer than 3 studies ({small}): within-subgroup estimates and τ² are not meaningful.", "Merge categories, or report as descriptive only (Module 36).", 36))
    if sum(groups.values()) < 10 * max(1, len(groups) - 1): out.append(_issue("SUBGROUP_UNDERPOWERED", "info", "inappropriate subgroup analysis", f"{sum(groups.values())} studies across {len(groups)} subgroups: low power; a non-significant test does not show no difference, and a 'significant' one may be chance.", "Label as exploratory; compare the difference between subgroups, not significant vs non-significant (Module 36).", 36))
    if n_tests > 3: out.append(_issue("SUBGROUP_MULTIPLICITY", "warning", "inappropriate subgroup analysis", f"{n_tests} moderator/subgroup tests: some will be 'significant' by chance.", "Pre-specify a small number of moderators or adjust/describe the multiplicity (Module 36, 37).", 37))
    if store is not None and moderator:
        txt = " ".join(d["text"].lower() for d in store.decisions(pid))
        if moderator.lower() not in txt and not (prespecified and moderator in prespecified):
            out.append(_issue("SUBGROUP_NOT_PRESPECIFIED", "warning", "inappropriate subgroup analysis", f"Moderator '{moderator}' is not mentioned in the protocol/decision log: it looks post hoc.", "Report it as exploratory, or log when and why it was added (Module 8, 36).", 36))
    return out


# ------------------------------------------------------------------ manuscript language
CAUSAL = re.compile(r"\b(causes?|caused|causing|leads? to|led to|prevents?|prevented|proves?|proved|demonstrates? that|results? in|is responsible for|produces?|induces?)\b", re.I)
PUBBIAS = re.compile(r"\b(no (evidence of )?publication bias|publication bias (was|is) (absent|not present|ruled out)|free (of|from) publication bias|rules? out publication bias|bias[- ]free)\b", re.I)
SIGNIF = re.compile(r"\b(significant(ly)?)\b(?![^.]{0,60}\b(CI|confidence|interval|p\s*[=<>]))", re.I)
NOEFFECT = re.compile(r"\b(no effect|no difference|does not (work|affect)|ineffective|equivalent)\b", re.I)


def language_check(text, k=None, design="randomised", has_pi=None):
    out = []; t = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    for m in PUBBIAS.finditer(t):
        out.append(_issue("PUBBIAS_WORDING", "error", "misleading publication bias interpretation", f"'{m.group(0)}': funnel/Egger/Begg results cannot show that publication bias is absent" + (f" (k = {k}: low power)" if k else "") + ".", "Say 'no evidence of small-study effects was detected, but the tests have low power', and report asymmetry as a sensitivity analysis (Module 36, 49, 50).", 50))
    if k is not None and k < 10 and re.search(r"\b(egger|begg|funnel|trim[- ]and[- ]fill)\b", t, re.I):
        out.append(_issue("PUBBIAS_FEW_STUDIES", "warning", "misleading publication bias interpretation", f"Small-study tests/funnel plots are discussed with k = {k} (< 10): they are unreliable at this size.", "State that no formal assessment was possible or that it is exploratory (Module 50).", 50))
    if design != "randomised":
        for m in CAUSAL.finditer(t): out.append(_issue("CAUSAL_WORDING", "warning", "unsupported causal conclusions", f"'{m.group(0)}' implies causation, but the evidence ({design}) supports association.", "Use 'was associated with' unless design and analysis support causal inference (Module 1, 58).", 1))
    else:
        for m in re.finditer(r"\b(proves?|proved|demonstrates? that|definitively|conclusively)\b", t, re.I): out.append(_issue("OVERSTATED_CERTAINTY", "warning", "unsupported causal conclusions", f"'{m.group(0)}' overstates what a synthesis can show.", "Use language that matches the certainty of evidence (Module 52, 74).", 74))
    if re.search(r"\b(moderator|subgroup|latitude|dose|sex|strain|age)\b[^.]{0,80}\b(caus|drives?|explains because)", t, re.I): out.append(_issue("MODERATOR_CAUSAL", "warning", "unsupported causal conclusions", "A between-study moderator is described as causing differences in effect.", "Moderator associations across studies are observational and may be confounded (Module 37).", 37))
    for m in NOEFFECT.finditer(t): out.append(_issue("ABSENCE_AS_EVIDENCE", "info", "unsupported causal conclusions", f"'{m.group(0)}': absence of significance is not evidence of no effect unless the CI excludes effects of importance.", "Report the estimate and CI, and what effects they exclude (Module 25).", 25))
    if has_pi is False and re.search(r"heterogene", t, re.I): out.append(_issue("NO_PREDICTION_INTERVAL", "info", "unsupported causal conclusions", "Heterogeneity is discussed but no prediction interval is reported.", "Report the prediction interval (Module 35).", 35))
    return out


# ------------------------------------------------------------------ aggregate report
def project_report(store, pid, measure="SMD", model="random"):
    wf, _ = store.get_form(pid); design = "randomised" if (wf or "") in ("preclinical", "clinical", "plant", "microbiology") else "observational" if (wf or "") in ("observational", "ecological") else "randomised"
    eff = store.effects(pid); issues = []
    for fn in (duplicate_populations, multiple_reports_disagree, unit_of_analysis, conflicting_extractions, selective_outcomes): issues += fn(store, pid)
    issues += missing_variance(store, pid, measure) + pooling_check(eff, model)
    cur = store.current_extracted(pid); hb = {}
    for r in cur:
        if r["field"] == "outcome_direction": hb[r["study_id"]] = r["value_raw"].strip().lower()
    if eff: issues += direction_check(eff, hb)
    secs = [(k, store.section(pid, k) or "") for k, _ in M.SECTIONS]
    for k, t in secs: issues += [dict(i, where=k) for i in language_check(t, len({e["study_id"] for e in eff}) or None, design)]
    problems = []
    for k, t in secs:
        if t.strip(): problems += M.render(store, pid, t, True)[1]                      # only sections the user actually wrote (unwritten templates are not 'results')
    for kind, key in problems:
        if kind == "stale": issues.append(_issue("STALE_RESULT", "error", "stale manuscript results", f"Manuscript number '{key}' was computed from effect sizes that have since changed.", "Recompute, re-verify, re-render (Manuscript Studio > Results store) (Module 72).", 72))
        elif kind == "missing": issues.append(_issue("MISSING_RESULT", "error", "stale manuscript results", f"Manuscript refers to '{key}' which has no stored value.", "Compute it or remove the token.", 72))
        elif kind == "unverified": issues.append(_issue("UNVERIFIED_RESULT", "warning", "stale manuscript results", f"Manuscript number '{key}' is not human-verified.", "Reproduce independently and verify with a note (Module 72).", 72))
    order = {"error": 0, "warning": 1, "info": 2}; issues.sort(key=lambda i: (order[i["severity"]], i["code"]))
    return issues
