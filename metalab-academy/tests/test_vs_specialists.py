"""Benchmarks against SPECIALIST R packages (netmeta 3.6.1, meta 8.5.0) and metafor 5.0.1, from an isolated conda-forge R 4.4.3 environment (validation/env/).
Reference: validation/make_reference_v05.R -> validation/reference/reference_v05.json. mada, bayesmeta, dosresmeta, metasens are NOT available even there and are not benchmarked."""
import json
from pathlib import Path
import numpy as np, pytest
from metalab import advanced as A, advanced2 as B, stats as S, datasets as DS

ROOT = Path(__file__).parent.parent / "validation" / "reference"
R5 = json.loads((ROOT / "reference_v05.json").read_text()); R4 = json.loads((ROOT / "reference.json").read_text())
def close(a, b, rtol=1e-6, atol=1e-8, what=""): np.testing.assert_allclose(np.atleast_1d(np.asarray(a, float)), np.atleast_1d(np.asarray(b, float)), rtol=rtol, atol=atol, err_msg=what)
def cols(d): return [[r[k] for r in d] for k in ("ai", "bi", "ci", "di")]

def test_environment_versions_are_recorded():
    m = R5["meta"]; assert m["netmeta"] == "3.6.1" and m["meta"] == "8.5.0" and m["metafor"] == "5.0.1" and m["R"].startswith("R version 4.4")

# ---------------------------------------------------------------- network meta-analysis vs netmeta
def _nma(model):
    a = DS.HASSELBLAD; x = np.array([t[2] for t in a], float); n = np.array([t[3] for t in a], float)
    return B.nma([t[0] for t in a], [t[1] for t in a], np.log((x + .5) / (n - x + .5)), 1 / (x + .5) + 1 / (n - x + .5), reference="no_contact", model=model, higher_is_better=True)

def test_nma_random_effects_matches_netmeta_REML():
    r = _nma("random"); ref = R5["netmeta"]["REML"]; ix = {t: i for i, t in enumerate(ref["trts"])}; ts = r["treatments"][1:]
    close(r["beta"], [ref["TE_random"][ix[t]] for t in ts], rtol=1e-6, atol=1e-7, what="TE"); close(r["se"], [ref["se_random"][ix[t]] for t in ts], rtol=1e-6, atol=1e-7, what="SE")
    close(r["tau2"], ref["tau2"], rtol=1e-5, atol=1e-7); close(r["Q"], ref["Q"], rtol=1e-9); assert r["Q_df"] == ref["df_Q"]
    close([r["pscore"][t] for t in r["treatments"]], [ref["pscore_random"][ix[t]] for t in r["treatments"]], rtol=1e-5, atol=1e-6, what="P-scores")
    L = r["league"]; names = r["treatments"]
    for i, ti in enumerate(names):
        for j, tj in enumerate(names): close(L[i, j], ref["league_random"][ix[ti]][ix[tj]], rtol=1e-6, atol=1e-7, what=f"league {ti} vs {tj}")

def test_nma_common_effect_matches_netmeta():
    r = _nma("common"); ref = R5["netmeta"]["REML"]; ix = {t: i for i, t in enumerate(ref["trts"])}; ts = r["treatments"][1:]
    close(r["beta"], [ref["TE_common"][ix[t]] for t in ts], rtol=1e-9, atol=1e-10); close(r["se"], [ref["se_common"][ix[t]] for t in ts], rtol=1e-9, atol=1e-10); close([r["pscore"][t] for t in r["treatments"]], [ref["pscore_common"][ix[t]] for t in r["treatments"]], rtol=1e-8)

def test_netmeta_documents_what_metalab_does_not_test():
    d = R5["netmeta"]["decomp_design_Q"]; assert d["between_designs"] > 0 and abs(d["total"] - d["between_designs"] - d["within"]) < 1e-6    # design-by-treatment decomposition exists in netmeta only

# ---------------------------------------------------------------- meta::metabin / metaprop / metacor / metabias
@pytest.mark.parametrize("ds", ["bcg", "nielweise"])
@pytest.mark.parametrize("sm", ["OR", "RR"])
def test_mantel_haenszel_estimate_and_se_match_meta_uncorrected(ds, sm):
    a, b, c, d = cols(R5["metabin"][ds]["data"]); r = A.mantel_haenszel(a, b, c, d, sm); ref = R5["metabin"][ds]["MHexact_" + sm]
    close(r["est"], ref["TE"], rtol=1e-9); close(r["se"], ref["se"], rtol=1e-9)           # Q is NOT compared: packages treat zero cells differently in the per-study effects behind Q

def test_meta_default_MH_applies_a_correction_metalab_and_metafor_do_not():
    a, b, c, d = cols(R5["metabin"]["nielweise"]["data"]); r = A.mantel_haenszel(a, b, c, d, "OR"); dflt = R5["metabin"]["nielweise"]["MH_OR"]["TE"]
    assert abs(r["est"] - dflt) > 0.05 and abs(r["est"] - R5["metabin"]["nielweise"]["MHexact_OR"]["TE"]) < 1e-9            # documented default difference (MH.exact = FALSE in meta)

@pytest.mark.parametrize("ds", ["bcg", "nielweise"])
def test_peto_matches_meta(ds):
    a, b, c, d = cols(R5["metabin"][ds]["data"]); r = A.peto_or(a, b, c, d); ref = R5["metabin"][ds]["Peto_OR"]; close(r["est"], ref["TE"], rtol=1e-9); close(r["se"], ref["se"], rtol=1e-9)

def test_inverse_variance_REML_HK_matches_meta_metabin():
    ref = R5["metabin"]["bcg"]["IV_RR_REML_HK"]; ys, vs = zip(*[S.log_risk_ratio(a, a + b, c, c + d) for a, b, c, d in DS.BCG]); r = S.meta_analyze(ys, vs, "random", "REML", hksj=True)
    close(r.est, ref["TE"], rtol=1e-7); close(r.se, ref["se"], rtol=1e-6); close(r.ci, [ref["lo"], ref["hi"]], rtol=1e-6); close(r.tau2, ref["tau2"], rtol=1e-6); close(r.I2, ref["I2"], rtol=1e-6); close(r.Q, ref["Q"], rtol=1e-9)

@pytest.mark.parametrize("sm", ["PLO", "PFT"])
def test_prevalence_transforms_and_pooling_match_metaprop(sm):
    pv = R5["prev"]["data"]; xi, ni = [r["xi"] for r in pv], [r["ni"] for r in pv]; ys = [A.proportion_es(x, n, sm) for x, n in zip(xi, ni)]
    close([y[0] for y in ys], R5["prev"][sm]["yi"], rtol=1e-9); close([y[1] for y in ys], R5["prev"][sm]["vi"], rtol=1e-9)
    r = S.meta_analyze([y[0] for y in ys], [y[1] for y in ys], "random", "REML"); close(r.est, R5["prev"][sm]["TE"], rtol=1e-6); close(r.se, R5["prev"][sm]["se"], rtol=1e-4); close(r.tau2, R5["prev"][sm]["tau2"], atol=2e-6)

def test_logit_pooling_differs_from_binomial_GLMM_and_that_is_documented():
    ref = R5["prev"]; pv = ref["data"]; ys = [A.proportion_es(r["xi"], r["ni"], "PLO") for r in pv]; r = S.meta_analyze([y[0] for y in ys], [y[1] for y in ys], "random", "REML")
    if "GLMM" in ref: assert abs(r.est - ref["GLMM"]["TE"]) > 0.02            # a real difference (zero counts): MetaLab implements the transformation approach, NOT the GLMM

def test_fisher_z_pooling_matches_metacor():
    cr = R5["metacor"]["data"]; z = [S.fisher_z(r["r"], r["n"]) for r in cr]; r = S.meta_analyze([a for a, _ in z], [b for _, b in z], "random", "REML")
    close(r.est, R5["metacor"]["TE"], rtol=1e-5); close(r.se, R5["metacor"]["se"], rtol=1e-4); close(r.tau2, R5["metacor"]["tau2"], rtol=1e-3, atol=1e-6); close(r.ci, [R5["metacor"]["lo"], R5["metacor"]["hi"]], rtol=1e-4)

def test_egger_matches_meta_metabias():
    ys, vs = zip(*[S.log_risk_ratio(a, a + b, c, c + d) for a, b, c, d in DS.BCG]); e = A.egger_test(ys, vs); ref = R5["egger"]
    close(e["intercept"], ref["bias"], rtol=1e-8); close(e["se"], ref["se_bias"], rtol=1e-8); close(e["p"], ref["p"], rtol=1e-8); close(e["t"], ref["statistic"], rtol=1e-8)

def test_trimfill_implementations_differ_between_packages_and_metalab_follows_metafor():
    ys, vs = zip(*[S.log_risk_ratio(a, a + b, c, c + d) for a, b, c, d in DS.BCG]); tf = B.trim_fill(ys, vs, "L0")
    assert tf["k0"] == R5["metafor5"]["trimfill"][0] == 1 and R5["trimfill_meta"]["k0"] != tf["k0"]            # meta::trimfill uses different defaults (documented, not a bug here)
    close(tf["est"], R5["metafor5"]["trimfill"][1], rtol=3e-4)

# ---------------------------------------------------------------- metafor 5.0.1 vs the 4.4.0 reference vs MetaLab
def test_metafor_5_agrees_with_4_4_and_metalab_on_core_methods():
    ys, vs = zip(*[S.log_risk_ratio(a, a + b, c, c + d) for a, b, c, d in DS.BCG]); f = R5["metafor5"]
    for m in ("REML", "DL", "PM"):
        r = S.meta_analyze(ys, vs, "random", m); close([r.est, r.se, r.tau2], f[m], rtol=2e-6, atol=1e-8, what=m)
        ref4 = R4["pool"]["bcg_RR"][m]; close([ref4["est"], ref4["se"], ref4["tau2"]], f[m], rtol=2e-6, atol=1e-8, what="4.4.0 vs 5.0.1 " + m)
    h = S.meta_analyze(ys, vs, "random", "REML", hksj=True); close([h.est, h.se, h.ci[0], h.ci[1]], f["knha"], rtol=2e-6)
    X = np.column_stack([np.ones(13), DS.BCG_ABLAT]); mr = S.meta_regression(ys, vs, X, method="REML"); close([mr.beta[0], mr.beta[1], mr.tau2], f["metareg"], rtol=2e-5, atol=1e-7)
    from metalab.datasets import KON_YI, KON_VI, KON_DISTRICT
    k = A.multilevel_meta(KON_YI, KON_VI, KON_DISTRICT); close(k["beta"][0], f["kon"][0], rtol=1e-3)                 # 3-level with school nested in district is checked in test_advanced2_r; here only the mean
