"""S2 meal optimizer tests (protocol section 5). Run from 11_Application_Backend: python -m pytest Tests -q"""
import json
import sys
from fractions import Fraction
from pathlib import Path

import pandas as pd
import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Nutrition_Engine"))
import meal_planner as mp  # noqa: E402

T = mp.load_tables()
FACTS = mp.dish_facts(T)
SPEC = json.loads((mp.TABLES / "dishes.json").read_text(encoding="utf-8"))
SRC = {r["slug"]: r for r in json.loads((mp.TABLES / "recipe_sources.json").read_text(encoding="utf-8"))["recipes"]}


# ---- unit tests: the dish table -------------------------------------------------------------------------------------
def test_every_source_line_is_mapped_or_left_out_once():
    for d in SPEC["dishes"]:
        if d["kind"] != "recipe":
            continue
        n = len(SRC[d["source"]]["ingredients"])
        assert sorted(ln["src"] for ln in d["lines"]) == list(range(n)), d["id"]
        for ln in d["lines"]:
            assert ("omit" in ln) != ("fdc" in ln), (d["id"], ln)


def test_used_sources_are_marked_used_and_unused_have_a_reason():
    used = {d["source"] for d in SPEC["dishes"] if d["kind"] == "recipe"}
    for slug, r in SRC.items():
        assert r["used"] == (slug in used), slug
        if not r["used"]:
            assert r.get("why"), slug


def test_grams_match_the_stated_portion():
    L = T.lines.dropna(subset=["fdc_id"])
    for d in SPEC["dishes"]:
        for ln in (x for x in d["lines"] if "fdc" in x):
            row = L[(L.dish_id == d["id"]) & (L.fdc_id == ln["fdc"]) & ((L.src == ln.get("src")) if "src" in ln else True)].iloc[0]
            amt = Fraction(ln["amount"])
            if "unit" in ln:
                want = amt * {"oz": Fraction("28.3495"), "lb": Fraction("453.592"), "g": 1}[ln["unit"]]
            else:
                txt = row.portion_text                       # "<amount> <modifier> = <grams> g (SR food ...)"
                p_amt, p_g = Fraction(txt.split()[0]), Fraction(txt.split(" = ")[1].split(" g")[0])
                want = amt / p_amt * p_g
            assert abs(row.grams - float(want)) < 0.01, (d["id"], ln)


def test_every_food_has_tags_and_allergen_foods_are_tagged():
    assert T.foods.index.isin([int(k) for k in SPEC["food_tags"]["tags"]]).all()
    desc = T.foods.description.str.lower()
    for word, tag in [("wheat", "gluten"), ("pasta", "gluten"), ("pita", "gluten"), ("cheese", "milk"), ("yogurt", "milk"),
                      ("butter", "milk"), ("egg,", "egg"), ("fish", "fish"), ("broadbeans", "fava"), ("beef", "meat"),
                      ("chicken", "meat"), ("falafel", "unknown"), ("broth", "unknown")]:
        for f in T.foods.index[desc.str.contains(word, regex=False)]:
            assert tag in T.foods.at[f, "tags"].split(";"), (f, word)


def test_checker_nutrients_match_the_build_table():
    for i in T.dishes.index:
        for c in ["kcal", "sodium_mg", "satfat_g", "fiber_g"]:
            assert abs(FACTS.at[i, c] - T.dishes.at[i, c]) < 0.01, (i, c)


def test_energy_target_follows_rules_e1_e2():
    p = mp.Profile(40, True, 180, 90, 8000)              # BMI 27.8 -> lose weight; 8,000 steps -> somewhat active
    e = mp.energy_target(p, T)
    assert e["bmr"] == pytest.approx(10 * 90 + 6.25 * 180 - 5 * 40 + 5)
    assert e["factor"] == 1.55 and e["plan"] == "lose_weight"
    assert e["target"] == pytest.approx(e["bmr"] * 1.55 - 500)
    q = mp.Profile(40, False, 165, 55, 4999)
    assert mp.energy_target(q, T)["factor"] == 1.2 and mp.energy_target(q, T)["change"] == 0


def test_limits_come_from_the_warehouse_rows():
    assert T.limits == {"sodium_mg_below": 2300.0, "fiber_g_per_1000kcal_min": 14.0, "satfat_pct_below": 10.0,
                        "lose_weight_bmi": 25.0, "lose_weight_kcal": -500.0}


# ---- the checker catches violations ---------------------------------------------------------------------------------
def _ok_plan():
    p = mp.Profile(35, True, 175, 80, 8000)
    r = mp.plan(p, T)
    assert r["status"] == "ok" and mp.check_plan(r, p, T, FACTS) == []
    return p, r


def test_checker_flags_an_allergen_and_extra_sodium():
    p, r = _ok_plan()
    bad = json.loads(json.dumps(r))
    bad["plan"][0]["meals"]["breakfast"] = [{"dish_id": "white_cheese", "servings": 2.0}] * 3
    v = mp.check_plan(bad, mp.Profile(35, True, 175, 80, 8000, allergies=frozenset({"milk"})), T, FACTS)
    assert any(x.startswith("H5") for x in v) and any(x.startswith("H2") or x.startswith("H3") for x in v)


def test_checker_flags_a_plan_with_a_non_ok_status():
    p, r = _ok_plan()
    assert mp.check_plan({**r, "status": "infeasible"}, p, T, FACTS)


# ---- property test: zero hard-constraint violations ------------------------------------------------------------------
@pytest.mark.parametrize("k", range(30))
def test_random_profiles_have_zero_violations(k):
    p = PROFILES[k]
    r = mp.plan(p, T)
    assert r["status"] in ("ok", "infeasible", "no_solution_in_time")
    assert (r["plan"] is None) == (r["status"] != "ok")
    assert mp.check_plan(r, p, T, FACTS) == []


PROFILES = mp.synthetic_profiles(30, seed=20261215, dish_ids=list(T.dishes.index))   # the full 300 run: nutrition_eval.py
