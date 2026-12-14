"""Unit tests for the S1 trust layer. They read the real rules from pb2_h and train on the real 2013-2014 snapshot.

    python -m pytest 11_Application_Backend/Tests -q
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "11_Application_Backend" / "Clinical_Engine"))
import trust_engine as te  # noqa: E402

SNAP = ROOT / "05_Flatten_Gold_Dataset" / "Final_Datasets" / "study_a_2013_2014.csv"
OUTS = ["t_diabetes", "t_high_cholesterol", "t_kidney_disease"]


@pytest.fixture(scope="module")
def rules():
    try:
        return te.load_rules("pb2_h")
    except Exception as e:                       # no SQL Server on this machine
        pytest.skip(f"warehouse not reachable: {e}")


@pytest.fixture(scope="module")
def train():
    return pd.read_csv(SNAP)


@pytest.fixture(scope="module")
def m1(rules, train):
    return te.TrustEngine(rules, "M1", internal_auc={"t_high_cholesterol": 0.567}, n_boot=20).fit(train, OUTS, te.sha256(SNAP))


@pytest.fixture(scope="module")
def m3(rules, train):
    return te.TrustEngine(rules, "M3", n_boot=10).fit(train, ["t_diabetes"])


@pytest.fixture(scope="module")
def typical(train):
    """The training person closest to the median on every M1 and M3 input: an ordinary, complete record."""
    cols = te.BLOCKS["M3"][2:]
    d = train.dropna(subset=te.BLOCKS["M3"])
    z = ((d[cols] - d[cols].median()) / d[cols].std()).abs().sum(axis=1)
    return d.loc[z.idxmin(), te.BLOCKS["M3"] + ["n_days"]].to_dict()      # model inputs only: no labs, no self-reports


def state(engine, rec, outcome="t_diabetes"):
    return next(r for r in engine.assess(rec) if r["outcome"] == outcome)


def test_rules_come_from_warehouse(rules):
    assert rules.plausible["bmi"][0] < rules.plausible["bmi"][1]
    assert (rules.levels.severity == 3).any()
    assert rules.comes_from["waist"].startswith("bronze.")


def test_typical_record_is_supported_with_provenance(m1, typical):
    r = state(m1, typical)
    assert r["state"] in ("SUPPORTED", "SUPPORTED_WITH_UNCERTAINTY")
    assert r["risk"] is not None and r["risk_interval_95"][0] <= r["risk"] <= r["risk_interval_95"][1]
    p = r["provenance"]
    assert p["inputs_bronze"]["age"] == "bronze.cdc_people.RIDAGEYR"
    assert p["inputs_bronze"]["waist_cm"].startswith("bronze.cdc_body")
    assert len(p["training_snapshot_sha256"]) == 64


def test_impossible_bmi_is_insufficient(m1, typical):
    r = state(m1, {**typical, "bmi": 0})
    assert r["state"] == "INSUFFICIENT_DATA" and "T-C2" in r["rules_fired"] and r["risk"] is None


def test_survey_code_is_insufficient(m1, typical):
    assert state(m1, {**typical, "waist_cm": 9999})["state"] == "INSUFFICIENT_DATA"


def test_missing_waist_is_insufficient(m1, typical):
    r = state(m1, {**typical, "waist_cm": np.nan})
    assert r["state"] == "INSUFFICIENT_DATA" and "T-MISS" in r["rules_fired"]


@pytest.mark.parametrize("age", [15, 85, 95])
def test_age_outside_range_is_ood(m1, typical, age):
    r = state(m1, {**typical, "age": age})
    assert r["state"] == "OUT_OF_DISTRIBUTION" and "T-AGE" in r["rules_fired"]


def test_body_measures_that_do_not_fit_are_ood(m1, typical):
    r = state(m1, {**typical, "bmi": 45, "waist_cm": 60})
    assert r["state"] == "OUT_OF_DISTRIBUTION" and ({"T-MAH", "T-ENV"} & set(r["rules_fired"]))


def test_severe_egfr_needs_clinician_and_wins_over_missing_data(m1, typical):
    r = state(m1, {**typical, "egfr": 25, "waist_cm": np.nan})
    assert r["state"] == "REQUIRES_CLINICIAN_REVIEW" and "egfr severely_decreased" in r["clinician_note"]


def test_measured_hba1c_against_low_flag_conflicts(m1, typical):
    rec = {**typical, "age": 25, "bmi": 21, "waist_cm": 75}
    assert state(m1, rec)["state"] != "CONFLICTING_EVIDENCE"
    r = state(m1, {**rec, "sugar_hba1c": 7.5})
    assert r["state"] == "CONFLICTING_EVIDENCE" and "T-LAB" in r["rules_fired"]


def test_self_report_against_low_flag_conflicts(m1, typical):
    r = state(m1, {**typical, "age": 25, "bmi": 21, "waist_cm": 75, "told_diabetes": "yes"})
    assert r["state"] == "CONFLICTING_EVIDENCE" and "T-SELF" in r["rules_fired"]


def test_weak_model_is_flagged_uncertain(m1, typical):
    r = state(m1, typical, "t_high_cholesterol")
    assert r["state"] == "SUPPORTED_WITH_UNCERTAINTY" and "T-WEAK" in r["rules_fired"]


def test_m3_wear_and_definition_rules(m3, typical):
    assert state(m3, typical)["state"] in ("SUPPORTED", "SUPPORTED_WITH_UNCERTAINTY")
    assert "T-WEAR" in state(m3, {**typical, "n_days": 2})["rules_fired"]
    r = state(m3, {**typical, "IS": 1.5})
    assert r["state"] == "INSUFFICIENT_DATA" and "T-DEF" in r["rules_fired"]
    assert state(m3, {**typical, "IS": np.nan})["state"] == "INSUFFICIENT_DATA"


def test_hdl_levels_are_sex_specific(rules):
    v = np.array([45.0, 45.0]); sex = np.array([1.0, 0.0])
    assert list(te.level_of(rules, "hdl", v, sex)) == ["normal", "low"]


def test_state_order_is_the_protocol_order():
    assert te.STATES == ["REQUIRES_CLINICIAN_REVIEW", "INSUFFICIENT_DATA", "OUT_OF_DISTRIBUTION",
                         "CONFLICTING_EVIDENCE", "SUPPORTED_WITH_UNCERTAINTY", "SUPPORTED"]
