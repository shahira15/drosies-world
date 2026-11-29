"""Research-integrity STRESS TESTS: deliberately build problematic projects for each of 13 scenarios and require the app to detect or clearly warn.
Also guards against false alarms on a clean project. Detection means a prompt for a human, not a verdict."""
import numpy as np, pytest
from metalab import integrity as I, workflow as W, manuscript as M
from metalab.store import Store

def proj(name="P", wf=None):
    s = Store(":memory:"); pid = s.create_project(name, "Bio", "Systematic review + meta-analysis")
    if wf: s.set_form(pid, wf, [])
    return s, pid

def study(s, pid, label, t=(10, 12.0, 3.0), c=(10, 10.0, 2.5), doc=None, unit="vials", exp="E1", extra=None, reviewer="human:A"):
    sid = s.new_study(pid, label); doc = doc or f"{label}.pdf"
    for f, v in dict(treat_n=t[0], treat_mean=t[1], treat_sd=t[2], ctrl_n=c[0], ctrl_mean=c[1], ctrl_sd=c[2]).items():
        s.extract(pid, sid, f, v, unit if f.endswith("_n") else "days", doc, "2", "T1", experiment_id=exp, reviewer=reviewer)
    for f, v in (extra or {}).items(): s.extract(pid, sid, f, v, "", doc, "2", "T1", experiment_id=exp, reviewer=reviewer)
    return sid

def effects(s, pid, measure="lnRR"):
    eff, _ = W.build_effects(s.current_extracted(pid), measure)
    for e in eff: s.save_effect(pid, e["study_id"], e["experiment_id"], e["measure"], e["yi"], e["vi"], e["control_group_id"], e["outcome"], e["timepoint"], e["group_label"])
    return eff

def codes(issues): return {i["code"] for i in issues}

def clean_project():
    s, pid = proj(); s.save_question(pid, dict(outcome="lifespan days"))
    for i, (m1, m2) in enumerate([(12, 10), (11.2, 10.1), (13, 9.8), (12.4, 10.6), (11.8, 9.9)]):
        study(s, pid, f"S{i}", t=(10 + i, m1, 3), c=(10 + i, m2, 2.8 + 0.1 * i), extra={"outcome_definition": "lifespan days", "experimental_unit": "vial"})
    effects(s, pid); return s, pid

def test_clean_project_has_no_errors_and_no_false_alarms():
    s, pid = clean_project(); rep = I.project_report(s, pid, "lnRR")
    assert not [i for i in rep if i["severity"] == "error"], rep
    assert not (codes(rep) & {"DUP_POPULATION", "PSEUDOREPLICATION", "DIRECTION_SUSPECT", "POOL_MIXED_MEASURES", "EXTRACTION_CONFLICT", "OUTCOME_PICKING"})

# 1 duplicate study populations
def test_01_duplicate_populations_identical_data_in_two_papers():
    s, pid = clean_project(); study(s, pid, "Dup", t=(10, 12.0, 3.0), c=(10, 10.0, 2.8)); assert "DUP_POPULATION" in codes(I.duplicate_populations(s, pid))

def test_01b_same_control_group_in_different_studies():
    s, pid = proj()
    for lab in ("A", "B"): study(s, pid, lab, extra={"control_group_id": "ctrl-cohort-7"})
    assert "SHARED_CONTROL_ACROSS_STUDIES" in codes(I.duplicate_populations(s, pid))

# 2 multiple reports of one study
def test_02_multiple_reports_with_different_numbers_and_split_into_two_studies():
    s, pid = proj(); sid = study(s, pid, "Smith 2020", doc="smith_paper.pdf"); s.extract(pid, sid, "treat_mean", 12.9, "days", "smith_abstract.pdf", "1", "abs", experiment_id="E1", reviewer="human:A")
    assert "REPORTS_DISAGREE" in codes(I.multiple_reports_disagree(s, pid))
    s2, p2 = proj(); r1 = s2.import_refs(p2, "TY  - JOUR\nTI  - Effect of drug X on fly lifespan\nAU  - Smith, J\nPY  - 2020\nER  - \n\nTY  - JOUR\nTI  - Effect of drug X on fly lifespan (conference abstract)\nAU  - Smith, J\nPY  - 2020\nER  - \n")
    refs = s2.refs(p2); a = s2.new_study(p2, "Smith A"); b = s2.new_study(p2, "Smith B"); s2.link_report(p2, a, refs[0]["id"]); s2.link_report(p2, b, refs[1]["id"])
    assert "MULTI_REPORT_AS_STUDIES" in codes(I.duplicate_populations(s2, p2))

# 3 incorrect unit of analysis + 4 pseudoreplication
def test_03_04_subunits_counted_as_n():
    s, pid = proj(); study(s, pid, "Flies", t=(200, 50, 11), c=(200, 45, 12), unit="flies"); study(s, pid, "Mice", t=(24, 5, 2), c=(24, 4, 2), unit="animals (5 per cage)")
    r = I.unit_of_analysis(s, pid); assert "PSEUDOREPLICATION" in codes(r) and sum(i["code"] == "PSEUDOREPLICATION" for i in r) == 2
    s2, p2 = clean_project(); study(s2, p2, "Huge", t=(400, 50, 11), c=(400, 45, 12), unit="n"); assert "N_SUSPICIOUSLY_LARGE" in codes(I.unit_of_analysis(s2, p2))
    s3, p3 = proj(); study(s3, p3, "Decl", extra={"experimental_unit": "flies"}); assert "UNIT_DECLARED_INDIVIDUAL" in codes(I.unit_of_analysis(s3, p3))

# 5 selective outcome reporting
def test_05_selective_outcome_reporting():
    s, pid = proj(); s.save_question(pid, dict(outcome="median lifespan"))
    a = study(s, pid, "Multi", extra={"outcome_definition": "median lifespan"}); study(s, pid, "Multi2", exp="E2", extra={"outcome_definition": "fecundity"})
    sid = s.new_study(pid, "Picker")
    for exp, od in (("E1", "median lifespan"), ("E2", "climbing ability")):
        for f, v in dict(treat_n=10, treat_mean=12, treat_sd=3, ctrl_n=10, ctrl_mean=10, ctrl_sd=2.5).items(): s.extract(pid, sid, f, v, "", "p.pdf", "1", "t", experiment_id=exp)
        s.extract(pid, sid, "outcome_definition", od, "", "p.pdf", "1", "t", experiment_id=exp)
    s.save_effect(pid, sid, "E1", "lnRR", .1, .01, outcome="median lifespan")
    r = I.selective_outcomes(s, pid); assert "OUTCOME_PICKING" in codes(r) and "OUTCOME_DIFFERS_FROM_PROTOCOL" in codes(r)
    sid2 = s.new_study(pid, "Silent"); s.extract(pid, sid2, "treat_mean", "", "", "", experiment_id="E1", missing_reason="outcome not reported"); assert "OUTCOME_NOT_REPORTED" in codes(I.selective_outcomes(s, pid))

# 6 incorrect effect-size direction
def test_06_effect_direction_sign_error_detected():
    rng = np.random.default_rng(3); y = list(rng.normal(0.5, 0.05, 8)); v = [0.01] * 8; y[2] = -y[2]; y[5] = -y[5]
    eff = [dict(yi=a, vi=b) for a, b in zip(y, v)]; r = I.direction_check(eff); assert "DIRECTION_SUSPECT" in codes(r)
    assert "DIRECTION_MIXED_SCALES" in codes(I.direction_check(eff, {"S1": "higher = better", "S2": "higher = worse"})) and not I.direction_check([dict(yi=.5, vi=.01)] * 6)

# 7 missing variance information
def test_07_missing_variance_is_reported_not_silently_dropped():
    s, pid = clean_project(); sid = s.new_study(pid, "NoSD")
    for f, v in dict(treat_n=10, treat_mean=12, ctrl_n=10, ctrl_mean=10).items(): s.extract(pid, sid, f, v, "", "x.pdf", "1", "t")
    assert "EXCLUDED_MISSING_DATA" in codes(I.missing_variance(s, pid, "lnRR"))
    s2, p2 = proj()
    for i in range(3): sid = s2.new_study(p2, f"N{i}"); [s2.extract(p2, sid, f, v, "", "x.pdf", "1", "t") for f, v in dict(treat_n=10, treat_mean=12, ctrl_n=10, ctrl_mean=10).items()]
    study(s2, p2, "OK"); assert "MANY_EXCLUDED" in codes(I.missing_variance(s2, p2, "lnRR"))
    assert any(i["severity"] == "error" for i in W.validate_extraction(s.current_extracted(pid)))        # the extraction validator also errors on mean-without-SD

# 8 conflicting extraction decisions
def test_08_conflicting_extractions_between_reviewers():
    s, pid = proj(); sid = study(s, pid, "Conf", reviewer="human:A"); s.extract(pid, sid, "treat_mean", 14.2, "days", "Conf.pdf", "2", "T1", experiment_id="E1", reviewer="human:B")
    r = I.conflicting_extractions(s, pid); assert "EXTRACTION_CONFLICT" in codes(r)
    eid = [x for x in s.current_extracted(pid) if x["field"] == "treat_mean"][0]["id"]; s.verify_extraction(pid, eid, "human:C", False, "source says 12.0"); assert "EXTRACTION_DISPUTED" in codes(I.conflicting_extractions(s, pid))
    s.extract(pid, sid, "treat_mean", 12.0, "days", "Conf.pdf", "2", "T1", experiment_id="E1", reviewer="human:B", notes="agreed after checking source")
    eid = [x for x in s.current_extracted(pid) if x["field"] == "treat_mean"][0]["id"]; s.verify_extraction(pid, eid, "human:A", True, "ok"); assert "EXTRACTION_CONFLICT" not in codes(I.conflicting_extractions(s, pid))

# 9 inappropriate pooling
def test_09_inappropriate_pooling():
    e = [dict(study_id=f"S{i}", measure=m, yi=.3, vi=.02, outcome=o, timepoint=t, control_group_id=c) for i, (m, o, t, c) in enumerate([("lnRR", "lifespan", "d30", "c1"), ("SMD", "fecundity", "d60", "c1"), ("lnRR", "lifespan", "d30", "")])]
    r = codes(I.pooling_check(e)); assert {"POOL_MIXED_MEASURES", "POOL_MIXED_OUTCOMES", "POOL_MIXED_TIMEPOINTS"} <= r
    dep = [dict(study_id="A", measure="lnRR", yi=.2, vi=.02, outcome="x", timepoint="", control_group_id="c") for _ in range(2)] + [dict(study_id="B", measure="lnRR", yi=.3, vi=.02, outcome="x", timepoint="", control_group_id="")]
    assert {"POOL_DEPENDENT", "POOL_SAME_STUDY_REPEATED"} <= codes(I.pooling_check(dep))
    het = [dict(study_id=f"S{i}", measure="lnRR", yi=y, vi=.01, outcome="x", timepoint="", control_group_id="") for i, y in enumerate([-.9, .8, -.7, .9, 0.0, -.8])]
    assert "COMMON_EFFECT_HIGH_HETEROGENEITY" in codes(I.pooling_check(het, "common")) and "EXTREME_HETEROGENEITY" in codes(I.pooling_check(het, "random"))

# 10 inappropriate subgroup analysis
def test_10_inappropriate_subgroup_analysis():
    s, pid = proj(); s.add_decision(pid, "Protocol: moderators sex and strain", "protocol")
    r = codes(I.subgroup_check({"a": 2, "b": 7}, n_tests=6, store=s, pid=pid, moderator="latitude")); assert {"SUBGROUP_TINY", "SUBGROUP_MULTIPLICITY", "SUBGROUP_NOT_PRESPECIFIED", "SUBGROUP_UNDERPOWERED"} <= r
    assert "SUBGROUP_NOT_PRESPECIFIED" not in codes(I.subgroup_check({"a": 12, "b": 14}, store=s, pid=pid, moderator="sex")) and not (codes(I.subgroup_check({"a": 12, "b": 14}, store=s, pid=pid, moderator="sex")) & {"SUBGROUP_TINY", "SUBGROUP_MULTIPLICITY"})

# 11 misleading publication bias interpretation
@pytest.mark.parametrize("txt", ["Egger's test was non-significant, so there is no publication bias.", "We conclude the literature is free of publication bias.", "These findings rule out publication bias."])
def test_11_publication_bias_overclaims_flagged(txt):
    assert "PUBBIAS_WORDING" in codes(I.language_check(txt, k=13))
def test_11b_small_k_funnel_discussion_flagged():
    assert "PUBBIAS_FEW_STUDIES" in codes(I.language_check("The funnel plot looked symmetric and Egger p = 0.4.", k=6)) and "PUBBIAS_FEW_STUDIES" not in codes(I.language_check("The funnel plot was inspected.", k=14))
def test_11c_honest_wording_is_not_flagged():
    assert not (codes(I.language_check("No evidence of small-study effects was detected, but the tests have low power with 13 studies.", k=13)) & {"PUBBIAS_WORDING"})

# 12 unsupported causal conclusions
def test_12_causal_language_in_observational_review_and_overclaims_everywhere():
    assert "CAUSAL_WORDING" in codes(I.language_check("Exposure to X causes lower lifespan and leads to disease.", design="observational"))
    assert "OVERSTATED_CERTAINTY" in codes(I.language_check("This meta-analysis proves that the drug works.", design="randomised"))
    assert "MODERATOR_CAUSAL" in codes(I.language_check("Latitude explains because it drives vaccine efficacy and causes differences.", design="randomised"))
    assert "ABSENCE_AS_EVIDENCE" in codes(I.language_check("There was no effect of the treatment.")) and not (codes(I.language_check("Exposure was associated with lower lifespan (RR 0.8, 95% CI 0.7 to 0.9).", design="observational")) & {"CAUSAL_WORDING"})

# 13 stale manuscript results (and unverified / missing)
def test_13_stale_missing_and_unverified_results_flagged_in_project_report():
    s, pid = clean_project(); M.compute_results(s, pid, back_transform="exp"); s.save_section(pid, "results", "Pooled {{analysis.est}} (CI {{analysis.ci_lo}} to {{analysis.ci_hi}}); {{analysis.nothing}}.")
    c = codes(I.project_report(s, pid, "lnRR")); assert {"UNVERIFIED_RESULT", "MISSING_RESULT"} <= c
    for k in ("analysis.est", "analysis.ci_lo", "analysis.ci_hi"): s.verify_result(pid, k, "human:V", "reproduced in R")
    e = s.effects(pid)[0]; s.x("UPDATE effect_sizes SET yi=yi+1 WHERE effect_id=?", (e["effect_id"],)); assert "STALE_RESULT" in codes(I.project_report(s, pid, "lnRR"))

def test_report_is_sorted_by_severity_and_every_issue_has_a_fix_and_lesson():
    s, pid = clean_project(); study(s, pid, "Dup", t=(10, 12.0, 3.0), c=(10, 10.0, 2.8)); study(s, pid, "Flies", t=(200, 50, 11), c=(200, 45, 12), unit="flies"); s.save_section(pid, "discussion", "There is no publication bias and the drug proves its effect.")
    rep = I.project_report(s, pid, "lnRR"); sev = [{"error": 0, "warning": 1, "info": 2}[i["severity"]] for i in rep]; assert sev == sorted(sev) and len(rep) >= 4
    assert all(i["fix"] and i["scenario"] and i["message"] for i in rep) and all(i["lesson"] for i in rep)

def test_limits_are_stated_and_cover_all_thirteen_scenarios():
    assert len(I.LIMITS) >= 4 and "clean report is not evidence" in " ".join(I.LIMITS)
    scen = {"duplicate study populations", "multiple reports of the same study", "incorrect unit of analysis / pseudoreplication", "selective outcome reporting", "incorrect effect-size direction", "missing variance information", "conflicting extraction decisions",
            "inappropriate pooling", "inappropriate subgroup analysis", "misleading publication bias interpretation", "unsupported causal conclusions", "stale manuscript results"}
    s, pid = clean_project(); study(s, pid, "Dup", t=(10, 12.0, 3.0), c=(10, 10.0, 2.8)); got = {i["scenario"] for i in I.duplicate_populations(s, pid)}; assert "duplicate study populations" in got and scen >= got
