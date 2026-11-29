import json
from pathlib import Path
import pytest
from metalab import method_register as R, lessons, curriculum

ROOT = Path(__file__).parent.parent

def test_every_entry_is_complete_and_nothing_is_publication_ready():
    for x in R.M:
        for f in ("model", "estimator", "reference", "tolerance", "interpretation", "convergence", "known_limitations", "unsupported", "use_level"): assert x[f] not in (None, "", []), (x["id"], f) if x["benchmark"] != "none" or f in ("reference", "known_limitations", "use_level", "interpretation") else True
        assert x["publication_ready"] is False and "publication" not in x["use_level"].replace("before publication", "")
        assert x["benchmark"] in R.LEVELS and all(n in curriculum.BY_ID for n in x["lessons"])
        for t in x["tests"]: assert (ROOT / t).exists(), t

def test_benchmark_classes_are_consistent_with_features_registry_and_unavailable_packages_are_named():
    feats = {f["id"]: f for f in json.load(open(ROOT / "features.json"))["features"]}
    for x in R.M:
        if x["feature"]:
            f = feats[x["feature"]]; assert f["status"] in ("benchmarked", "tested"), x["id"]
            assert (f["status"] == "benchmarked") == (x["benchmark"] in ("specialist", "metafor")) or x["benchmark"] == "formula", x["id"]
    txt = " ".join(" ".join(x["reference"]) for x in R.M); assert "NOT available" in txt and "bayesmeta" in txt and "mada" in txt            # unbenchmarked specialists are stated, not hidden
    assert {x["id"] for x in R.M if x["benchmark"] == "none"} >= {"none_0", "none_1", "none_2"}

def test_specialist_claims_are_backed_by_a_specialist_test_file():
    for x in R.M:
        if x["benchmark"] == "specialist": assert "tests/test_vs_specialists.py" in x["tests"], x["id"]

def test_markdown_file_is_current():
    assert (ROOT / "STATISTICAL_METHODS_REGISTER.md").read_text() == R.to_markdown(), "run python3 tools/gen_docs.py"

def test_known_tolerances_are_numeric_statements():
    for x in R.M:
        if x["benchmark"] != "none": assert any(ch.isdigit() for ch in x["tolerance"]) or x["tolerance"] in ("exact", "n/a"), x["id"]
