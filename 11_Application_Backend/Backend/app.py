"""PulseBridge App 2.0 backend: the S1 trust layer and the S2 meal planner behind a small local API, plus the locked results.

    python -m uvicorn app:app --app-dir 11_Application_Backend/Backend --host 127.0.0.1 --port 8020

Spec: 11_Application_Backend/APP_2_SPEC.md. Nothing the user types is stored or logged.
"""
from __future__ import annotations

import json, sys, threading
from pathlib import Path
from typing import Literal, Optional

import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "Clinical_Engine"))
sys.path.insert(0, str(HERE.parent / "Nutrition_Engine"))
import trust_engine as te  # noqa: E402
import meal_planner as mp  # noqa: E402

SNAP = ROOT / "05_Flatten_Gold_Dataset" / "Final_Datasets" / "study_a_2013_2014.csv"
RES = ROOT / "10_ML_DL_AI_Models" / "Results"
FRONT = HERE.parent / "Frontend"
CACHE = HERE / ".cache"
PROTOCOL_COMMIT = "7b03308"
USER_OUTCOMES = [t for t in te.OUTCOMES if t != "t_died"]          # spec decision 2

STATE = {"engines": {}, "rules_source": None, "sha": None, "error": None}
LOCK = threading.Lock()


def rules():
    try:
        r = te.load_rules("pb2_h"); STATE["rules_source"] = "database pb2_h"; return r
    except Exception:
        snap = json.loads((HERE / "rules_snapshot.json").read_text(encoding="utf-8"))
        STATE["rules_source"] = f"rules_snapshot.json ({snap['exported_at']})"
        return te.Rules({k: tuple(v) for k, v in snap["plausible"].items()}, pd.DataFrame(snap["levels"]), snap["comes_from"], snap.get("units", {}))


def internal_auc(block):
    m = pd.read_csv(RES / "study_a_dryrun" / "metrics.csv")
    m = m[(m.model == "logistic") & (m.block == block)]
    return dict(zip(m.outcome, m.auc))


def engine(block="M1") -> te.TrustEngine:
    with LOCK:
        if block in STATE["engines"]:
            return STATE["engines"][block]
        sha = te.sha256(SNAP); STATE["sha"] = sha
        CACHE.mkdir(exist_ok=True)
        f = CACHE / f"engine_{block}_{sha[:16]}_{PROTOCOL_COMMIT}.joblib"
        r = rules()
        if f.exists():
            e = joblib.load(f); e.rules = r
        else:
            e = te.TrustEngine(r, block, internal_auc(block)).fit(pd.read_csv(SNAP), te.OUTCOMES, sha)
            joblib.dump(e, f)
        STATE["engines"][block] = e
        return e


app = FastAPI(title="PulseBridge 2.0", docs_url="/api/docs", openapi_url="/api/openapi.json")


@app.on_event("startup")
def warm():
    def go():
        try:
            engine("M1")
        except Exception as ex:                 # reported by /api/health, never hidden
            STATE["error"] = f"{type(ex).__name__}: {ex}"
    threading.Thread(target=go, daemon=True).start()


class Person(BaseModel):
    age: float = Field(..., ge=0, le=130)
    sex: Literal["male", "female"]
    weight_kg: Optional[float] = Field(None, gt=0, le=1000)
    height_cm: Optional[float] = Field(None, gt=0, le=300)
    bmi: Optional[float] = Field(None, ge=0, le=1000)
    waist_cm: Optional[float] = Field(None, ge=0, le=10000)
    labs: dict[str, Optional[float]] = Field(default_factory=dict)
    told: dict[str, Optional[Literal["yes", "no"]]] = Field(default_factory=dict)
    block: Literal["M1"] = "M1"
    include_research_outcomes: bool = False


@app.get("/api/health")
def health():
    ready = "M1" in STATE["engines"]
    return {"ready": ready, "error": STATE["error"], "rules_source": STATE["rules_source"],
            "training_snapshot_sha256": STATE["sha"], "protocol_commit": PROTOCOL_COMMIT}


@app.get("/api/meta")
def meta():
    r = engine().rules
    e_units = lambda: r.units
    return {"outcomes": USER_OUTCOMES, "research_outcomes": ["t_died"], "states": te.STATES,
            "plausible": {k: list(v) for k, v in r.plausible.items()},
            "units": e_units(), "lab_measure": te.LAB_MEASURE,
            "labs": list(te.LAB_MEASURE), "told": list(te.OUTCOME_SELF.values()),
            "levels": json.loads(r.levels.to_json(orient="records"))}


@app.post("/api/assess")
def assess(p: Person):
    e = engine(p.block)
    bmi, bmi_from = p.bmi, "entered"
    if bmi is None and p.weight_kg and p.height_cm:
        bmi, bmi_from = round(p.weight_kg / (p.height_cm / 100) ** 2, 1), "weight / height²"
    unknown = set(p.labs) - set(te.LAB_MEASURE) | set(p.told) - set(te.OUTCOME_SELF.values())
    if unknown:
        raise HTTPException(422, f"unknown fields: {sorted(unknown)}")
    rec = {"age": p.age, "male": 1.0 if p.sex == "male" else 0.0, "bmi": bmi, "waist_cm": p.waist_cm,
           **{k: v for k, v in p.labs.items() if v is not None}, **{k: v for k, v in p.told.items() if v}}
    rec = {k: (np.nan if v is None else v) for k, v in rec.items()}
    res = e.assess(rec)
    keep = te.OUTCOMES if p.include_research_outcomes else USER_OUTCOMES
    res = [r for r in res if r["outcome"] in keep]
    male = np.array([rec["male"]])
    labs = []
    for col, v in p.labs.items():
        if v is None: continue
        meas = te.LAB_MEASURE[col]
        lv = te.level_of(e.rules, meas, np.array([float(v)]), male)[0]
        row = e.rules.levels[(e.rules.levels.measure == meas) & (e.rules.levels.level == lv)]
        rng = e.rules.plausible.get(meas)
        labs.append({"lab": col, "value": v, "level": lv or None,
                     "severity": int(row.severity.iloc[0]) if len(row) else None,
                     "meaning_en": row.meaning.iloc[0] if "meaning" in row and len(row) else None,
                     "plausible": list(rng) if rng else None,
                     "implausible": bool(rng and not (rng[0] <= float(v) <= rng[1]))})
    return {"inputs": {"age": p.age, "sex": p.sex, "bmi": bmi, "bmi_from": bmi_from if bmi is not None else None,
                       "waist_cm": p.waist_cm}, "block": p.block, "results": res, "labs": labs,
            "note": "Screening estimate from NHANES 2013-2014 adults aged 20-79. Not a diagnosis."}


@app.get("/api/study-a")
def study_a():
    lock = json.loads((RES / "study_a" / "RESULTS_LOCK").read_text())
    c = pd.read_csv(RES / "study_a" / "contrasts.csv")
    c = c[c.model == "logistic"]
    m = pd.read_csv(RES / "study_a" / "metrics.csv")
    m = m[(m.model == "logistic") & (m.block.isin(["M1", "M3"]))][["outcome", "block", "auc", "n", "events"]]
    return {"lock": {k: lock[k] for k in ("label", "protocol_commit", "run_at", "train", "test", "H1", "H2") if k in lock},
            "contrasts": json.loads(c.to_json(orient="records")), "auc": json.loads(m.to_json(orient="records"))}


@app.get("/api/trust-report")
def trust_report():
    lock = json.loads((RES / "trust" / "RESULTS_LOCK").read_text())
    s = pd.read_csv(RES / "trust" / "summary.csv")
    rel = pd.read_csv(RES / "trust" / "reliability_by_state.csv")
    return {"lock": {k: lock[k] for k in ("label", "protocol_commit", "run_at", "targets", "faults_are_synthetic")},
            "summary": json.loads(s.to_json(orient="records")), "reliability": json.loads(rel.to_json(orient="records"))}


# ---------- S2 Egyptian meal planner ----------
FOOD = {"tables": None, "facts": None}
FOOD_LOCK = threading.Lock()            # separate from LOCK, so food never waits for the model warm-up


def food_tables():
    with FOOD_LOCK:
        if FOOD["tables"] is None:
            FOOD["tables"] = mp.load_tables()
            FOOD["facts"] = mp.dish_facts(FOOD["tables"])
    return FOOD["tables"], FOOD["facts"]


class FoodRequest(BaseModel):
    age: int = Field(..., ge=20, le=79)              # the planner was tested on adults aged 20-79 only
    sex: Literal["male", "female"]
    weight_kg: float = Field(..., ge=25, le=300)
    height_cm: float = Field(..., ge=120, le=230)
    steps: float = Field(..., ge=0, le=60000)
    allergies: list[Literal["gluten", "milk", "egg", "fish", "sesame", "tree_nut", "g6pd"]] = Field(default_factory=list)
    vegetarian: bool = False
    likes: list[str] = Field(default_factory=list)
    dislikes: list[str] = Field(default_factory=list)


def _profile(r: FoodRequest) -> mp.Profile:
    t, _ = food_tables()
    unknown = (set(r.likes) | set(r.dislikes)) - set(t.dishes.index)
    if unknown:
        raise HTTPException(422, f"unknown dishes: {sorted(unknown)}")
    return mp.Profile(r.age, r.sex == "male", r.height_cm, r.weight_kg, r.steps, frozenset(r.allergies), r.vegetarian,
                      frozenset(r.likes), frozenset(r.dislikes) - set(r.likes))


@app.get("/api/food/dishes")
def food_dishes():
    t, _ = food_tables()
    d = t.dishes.reset_index()
    lines = t.lines.copy()
    lines["omitted"] = lines.fdc_id.isna()
    out = []
    for r in json.loads(d.to_json(orient="records")):
        L = lines[lines.dish_id == r["dish_id"]]
        r["lines"] = json.loads(L[["src_text", "description", "grams", "rule", "omitted"]].to_json(orient="records"))
        out.append(r)
    return {"dishes": out, "limits": t.limits, "sr_legacy": "USDA FoodData Central, SR Legacy (April 2018), CC0",
            "recipe_site": "The Mediterranean Dish (Suzy Karadsheh)"}


@app.post("/api/food/plan")
def food_plan(r: FoodRequest):
    import time
    t, facts = food_tables()
    p = _profile(r)
    s = time.perf_counter()
    res = mp.plan(p, t)
    sec = time.perf_counter() - s
    viol = mp.check_plan(res, p, t, facts)
    return {"status": res["status"], "stage": res.get("stage"), "seconds": round(sec, 2), "target": res["target"],
            "limits": t.limits, "excluded_tags": res["excluded_tags"], "items_allowed": res["items_allowed"],
            "plan": res["plan"], "day_totals": mp.day_totals(res, t), "check": {"violations": viol, "checker": "independent recomputation"},
            "solver": res["solver"]}


@app.post("/api/food/why")
def food_why(r: FoodRequest):
    t, _ = food_tables()
    return {"binding": mp.diagnose(_profile(r), t)}


@app.get("/api/food/report")
def food_report():
    f = RES / "nutrition" / "RESULTS_LOCK"
    if not f.exists():
        return {"ready": False}
    return {"ready": True, **json.loads(f.read_text())}


@app.get("/")
def index():
    return FileResponse(FRONT / "index.html")


app.mount("/", StaticFiles(directory=FRONT), name="front")
