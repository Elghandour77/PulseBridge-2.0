"""API tests for App 2.0: every trust state can be reached through the API; bad input gets 422.

    python -m pytest 11_Application_Backend/Tests -q
"""
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "11_Application_Backend" / "Backend"))
import app as backend  # noqa: E402

BASE = {"age": 45, "sex": "female", "weight_kg": 70, "height_cm": 165, "waist_cm": 88}


@pytest.fixture(scope="module")
def client():
    backend.engine("M1")                       # fit once, or load the cache
    with TestClient(backend.app) as c:
        yield c


def states(r):
    assert r.status_code == 200, r.text
    return {x["outcome"]: x for x in r.json()["results"]}


def test_health_and_meta(client):
    h = client.get("/api/health").json()
    assert h["ready"] and len(h["training_snapshot_sha256"]) == 64 and h["rules_source"]
    m = client.get("/api/meta").json()
    assert "t_died" not in m["outcomes"] and m["states"][0] == "REQUIRES_CLINICIAN_REVIEW"
    assert m["plausible"]["waist"][0] < m["plausible"]["waist"][1]


def test_bmi_from_weight_and_height(client):
    r = client.post("/api/assess", json=BASE).json()
    assert r["inputs"]["bmi"] == round(70 / 1.65 ** 2, 1) and r["inputs"]["bmi_from"] == "weight / height²"


def test_ordinary_person_gets_a_risk_and_no_death_model(client):
    s = states(client.post("/api/assess", json=BASE))
    assert "t_died" not in s and len(s) == 7
    d = s["t_diabetes"]
    assert d["state"] in ("SUPPORTED", "SUPPORTED_WITH_UNCERTAINTY") and d["risk"] is not None
    assert d["provenance"]["inputs_bronze"]["age"].startswith("bronze.")


def test_research_outcomes_on_request(client):
    assert "t_died" in states(client.post("/api/assess", json={**BASE, "include_research_outcomes": True}))


def test_missing_waist_is_insufficient(client):
    s = states(client.post("/api/assess", json={**BASE, "waist_cm": None}))
    assert all(x["state"] == "INSUFFICIENT_DATA" and x["risk"] is None for x in s.values())


def test_age_85_is_out_of_distribution(client):
    assert states(client.post("/api/assess", json={**BASE, "age": 85}))["t_diabetes"]["state"] == "OUT_OF_DISTRIBUTION"


def test_waist_in_inches_is_caught(client):
    assert states(client.post("/api/assess", json={**BASE, "waist_cm": 34.6}))["t_diabetes"]["state"] == "INSUFFICIENT_DATA"


def test_severe_kidney_value_needs_clinician(client):
    r = client.post("/api/assess", json={**BASE, "labs": {"egfr": 25}})
    s = states(r)
    assert s["t_kidney_disease"]["state"] == "REQUIRES_CLINICIAN_REVIEW"
    lab = r.json()["labs"][0]
    assert lab["level"] == "severely_decreased" and lab["severity"] == 3 and "KDIGO" in lab["meaning_en"]


def test_measured_hba1c_conflicts_with_low_flag(client):
    young = {**BASE, "age": 25, "weight_kg": 55, "height_cm": 165, "waist_cm": 72}
    assert states(client.post("/api/assess", json={**young, "labs": {"sugar_hba1c": 7.5}}))["t_diabetes"]["state"] == "CONFLICTING_EVIDENCE"


def test_weak_model_is_uncertain(client):
    assert states(client.post("/api/assess", json=BASE))["t_anemia"]["state"] == "SUPPORTED_WITH_UNCERTAINTY"


@pytest.mark.parametrize("bad", [{"sex": "x"}, {"age": -1}, {"labs": {"glucose_meter": 5}}, {"told": {"told_cancer": "yes"}}])
def test_bad_input_is_422(client, bad):
    assert client.post("/api/assess", json={**BASE, **bad}).status_code == 422


def test_study_and_trust_reports(client):
    a = client.get("/api/study-a").json()
    assert a["lock"]["H1"]["result"] == "NOT CONFIRMED" and a["contrasts"] and a["auc"]
    t = client.get("/api/trust-report").json()
    assert t["lock"]["faults_are_synthetic"] is True and t["lock"]["targets"]["targeted_recall_ge_95pct"]["pass"] == 112


# ---- S2 food endpoints ----------------------------------------------------------------------------------------------
FOOD_OK = {"age": 35, "sex": "male", "weight_kg": 80, "height_cm": 175, "steps": 8000}


def test_food_dishes_have_sources_and_lines(client):
    d = client.get("/api/food/dishes").json()
    assert len(d["dishes"]) == 24 and d["limits"]["sodium_mg_below"] == 2300
    for x in d["dishes"]:
        assert x["lines"]
        if x["kind"] == "recipe":
            assert x["source_url"].startswith("https://www.themediterraneandish.com/")


def test_food_plan_has_zero_violations(client):
    r = client.post("/api/food/plan", json={**FOOD_OK, "allergies": ["g6pd"], "likes": ["koshari"]}).json()
    assert r["status"] == "ok" and r["check"]["violations"] == [] and len(r["plan"]) == 7
    ids = {m["dish_id"] for d in r["plan"] for meal in d["meals"].values() for m in meal}
    assert not ids & {"foul", "bissara", "taameya", "molokhia", "peas_stew", "lentil_soup"}   # fava + unknown removed
    assert all(t["sodium_mg"] < 2300 for t in r["day_totals"])


@pytest.mark.parametrize("bad", [{"age": 15}, {"age": 85}, {"steps": -1}, {"allergies": ["peanut"]}, {"likes": ["pizza"]}])
def test_food_bad_input_is_422(client, bad):
    assert client.post("/api/food/plan", json={**FOOD_OK, **bad}).status_code == 422


def test_food_report(client):
    r = client.get("/api/food/report").json()
    assert "ready" in r
