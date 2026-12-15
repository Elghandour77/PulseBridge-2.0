"""S2 Egyptian meal optimizer (protocol: 14_Research_Protocol_And_Ethics/Research_Protocol/S2_NUTRITION_PROTOCOL.md).

A 7-day plan of breakfast, lunch and dinner from the standardized dish table, as a mixed-integer linear program solved
with HiGHS (scipy.optimize.milp). Hard constraints H1-H6 hold on every day of every returned plan, or no plan is returned.
check_plan() is the independent checker: it recomputes everything from dish_lines.csv and usda_foods.csv.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import lil_matrix

TABLES = Path(__file__).resolve().parent / "tables"
DAYS, SLOTS = 7, ("breakfast", "lunch", "dinner")
MAX_HALF = 4                     # 0..4 half-servings = 0..2 servings (protocol section 4)
ENERGY_TOL = 0.10                # H1: +-10 % (our design parameter)
MAX_RECIPE_PER_WEEK = 2          # H6 (our design parameter)
ALLERGIES = {"gluten": "gluten", "milk": "milk", "egg": "egg", "fish": "fish", "sesame": "sesame",
             "tree_nut": "tree_nut", "g6pd": "fava"}
ENERGY_FREE = 0.02              # A10: deviation within +-2 % of the target costs nothing
# soft-goal weights (objective units: 1 = 1 % energy deviation on one day)
W_LIKE, W_DISLIKE = 3.0, 20.0
W_REPEAT, FREE_USES = 2.0, 4     # A10: a single food used more than 4 times a week costs 2 per extra use (variety)
NO_REPEAT_COST = {"bread_baladi", "green_salad"}
TIME_LIMIT = 10.0               # A10: seconds for the soft-goal solve; the best plan found is returned
FEAS_TIME_LIMIT = 120.0         # A11: seconds for the first, hard-constraints-only solve (proves infeasibility)


# ---- tables -------------------------------------------------------------------------------------------------------
@dataclass
class Tables:
    dishes: pd.DataFrame          # dish_nutrients.csv, indexed by dish_id
    lines: pd.DataFrame           # dish_lines.csv
    foods: pd.DataFrame           # usda_foods.csv, indexed by fdc_id
    rules: dict                   # diet_rules.json
    limits: dict = field(default_factory=dict)


def load_tables(folder: Path = TABLES) -> Tables:
    d = pd.read_csv(folder / "dish_nutrients.csv", keep_default_na=False, na_values=[""]).set_index("dish_id")
    d["tags"] = d["tags"].fillna("")
    lines = pd.read_csv(folder / "dish_lines.csv")
    foods = pd.read_csv(folder / "usda_foods.csv", keep_default_na=False, na_values=[""]).set_index("fdc_id")
    foods["tags"] = foods["tags"].fillna("")
    rules = json.loads((folder / "diet_rules.json").read_text(encoding="utf-8"))
    lv = {r["level_key"]: r for r in rules["levels"]}
    limits = {"sodium_mg_below": lv[61]["high"], "fiber_g_per_1000kcal_min": lv[64]["low"],
              "satfat_pct_below": lv[65]["high"], "lose_weight_bmi": lv[60]["low"], "lose_weight_kcal": lv[60]["factor"]}
    return Tables(d, lines, foods, rules, limits)


# ---- person -------------------------------------------------------------------------------------------------------
@dataclass
class Profile:
    age: int
    male: bool
    height_cm: float
    weight_kg: float
    steps: float                                   # average steps a day (picks the activity factor)
    allergies: frozenset = frozenset()             # keys of ALLERGIES
    vegetarian: bool = False
    likes: frozenset = frozenset()
    dislikes: frozenset = frozenset()


def energy_target(p: Profile, t: Tables) -> dict:
    """Warehouse rules E1 and E2 (Mifflin-St Jeor x activity factor of the step group; -500 kcal when BMI >= 25)."""
    bmr = 10 * p.weight_kg + 6.25 * p.height_cm - 5 * p.age + (5 if p.male else -161)
    act = [r for r in t.rules["levels"] if r["level_key"] in (55, 56, 57, 58)
           and (r["low"] is None or p.steps >= r["low"]) and (r["high"] is None or p.steps < r["high"])][0]
    need = bmr * act["factor"]
    bmi = p.weight_kg / (p.height_cm / 100) ** 2
    lose = bmi >= t.limits["lose_weight_bmi"]
    change = t.limits["lose_weight_kcal"] if lose else 0.0
    return {"bmr": bmr, "activity_level": act["level"], "factor": act["factor"], "need": need, "bmi": bmi,
            "plan": "lose_weight" if lose else "keep_weight", "change": change, "target": need + change}


def excluded_tags(p: Profile) -> set:
    tags = {ALLERGIES[a] for a in p.allergies}
    if tags:
        tags.add("unknown")                         # protocol section 3 and A9
    if p.vegetarian:
        tags |= {"meat", "fish"}
    return tags


def allowed_items(p: Profile, t: Tables) -> pd.DataFrame:
    bad = excluded_tags(p)
    ok = t.dishes.tags.map(lambda s: not (set(filter(None, s.split(";"))) & bad))
    return t.dishes[ok]


# ---- optimizer ----------------------------------------------------------------------------------------------------
def plan_week(p: Profile, t: Tables | None = None, time_limit: float = TIME_LIMIT, relax: str = "",
              feasibility_only: bool = False) -> dict:
    """Return {'status': 'ok', 'plan': ...} or {'status': 'infeasible' | 'no_solution_in_time', 'plan': None}.

    relax names one hard constraint to leave out (H1..H4, H6, PATTERN); used only by diagnose() to find the binding one."""
    t = t or load_tables()
    tgt = energy_target(p, t)
    T = tgt["target"]
    items = allowed_items(p, t)
    var = [(d, s, i) for d in range(DAYS) for s in SLOTS for i in items.index if s in items.at[i, "slots"].split(";")]
    nv = len(var)
    singles = [i for i in items.index if items.at[i, "kind"] != "recipe" and i not in NO_REPEAT_COST]
    n = 2 * nv + DAYS + len(singles)                # x (half-servings), y (chosen), u (energy deviation), z (extra uses)
    X, Y, U, Z = 0, nv, 2 * nv, 2 * nv + DAYS
    half = {c: items[c].to_numpy() / 2.0 for c in ["kcal", "sodium_mg", "satfat_g", "fiber_g"]}
    pos = {i: k for k, i in enumerate(items.index)}

    rows, lo, hi = [], [], []

    def add(coefs: dict, l: float, h: float):
        rows.append(coefs); lo.append(l); hi.append(h)

    for k in range(nv):                             # link: y <= x <= 4y
        add({X + k: 1, Y + k: -MAX_HALF}, -np.inf, 0)
        add({X + k: 1, Y + k: -1}, 0, np.inf)
    for d in range(DAYS):
        for s in SLOTS:
            ks = [k for k, v in enumerate(var) if v[0] == d and v[1] == s]
            add({Y + k: 1 for k in ks}, 1, 3)                                   # 1 to 3 items a meal
            if s == "lunch":
                add({Y + k: 1 for k in ks if bool(items.at[var[k][2], "main"])}, 1, 1)   # exactly one main dish
            if relax != "PATTERN":                                              # A10 meal pattern
                add({Y + k: 1 for k in ks if items.at[var[k][2], "role"] == "fruit"}, 0, 1)
                if s != "lunch":
                    add({Y + k: 1 for k in ks if items.at[var[k][2], "role"] in ("base", "main")}, 1, np.inf)
        kd = [k for k, v in enumerate(var) if v[0] == d]
        e = {X + k: half["kcal"][pos[var[k][2]]] for k in kd}
        if relax != "H1":
            add(e, (1 - ENERGY_TOL) * T, (1 + ENERGY_TOL) * T)                  # H1
        if relax != "H2":
            add({X + k: half["sodium_mg"][pos[var[k][2]]] for k in kd}, -np.inf, t.limits["sodium_mg_below"] - 1)   # H2 (< 2300)
        if relax != "H3":
            sf = t.limits["satfat_pct_below"] / 100
            add({X + k: 9 * half["satfat_g"][pos[var[k][2]]] - sf * half["kcal"][pos[var[k][2]]] for k in kd}, -np.inf, -0.01)  # H3
        if relax != "H4":
            fib = t.limits["fiber_g_per_1000kcal_min"] / 1000
            add({X + k: half["fiber_g"][pos[var[k][2]]] - fib * half["kcal"][pos[var[k][2]]] for k in kd}, 0, np.inf)    # H4
        add({**e, U + d: -1}, -np.inf, (1 + ENERGY_FREE) * T)                   # u >= E - 1.02 T
        add({**e, U + d: 1}, (1 - ENERGY_FREE) * T, np.inf)                     # u >= 0.98 T - E
    if relax != "H6":
        for i in items.index[items.kind == "recipe"]:                          # H6
            add({Y + k: 1 for k, v in enumerate(var) if v[2] == i}, 0, MAX_RECIPE_PER_WEEK)

    for j, i in enumerate(singles):                                            # z >= uses - 4
        add({**{Y + k: 1 for k, v in enumerate(var) if v[2] == i}, Z + j: -1}, -np.inf, FREE_USES)

    A = lil_matrix((len(rows), n))
    for r, coefs in enumerate(rows):
        for c, v in coefs.items():
            A[r, c] = v
    c = np.zeros(n)
    c[U:U + DAYS] = 100.0 / T
    c[Z:] = W_REPEAT
    for k, (_, _, i) in enumerate(var):
        c[Y + k] += (W_DISLIKE if i in p.dislikes else 0) - (W_LIKE if i in p.likes else 0)
    if feasibility_only:
        c[:] = 0.0
    integ = np.ones(n); integ[U:] = 0
    ub = np.r_[np.full(nv, MAX_HALF), np.ones(nv), np.full(DAYS + len(singles), np.inf)]
    res = milp(c, constraints=LinearConstraint(A.tocsr(), lo, hi), integrality=integ, bounds=Bounds(0, ub),
               options={"time_limit": time_limit, "mip_rel_gap": 0.01})
    out = {"target": tgt, "excluded_tags": sorted(excluded_tags(p)), "items_allowed": len(items), "solver": "HiGHS via scipy.optimize.milp"}
    if res.x is None:
        out.update(status="infeasible" if res.status == 2 else "no_solution_in_time", plan=None, solver_message=res.message)
        return out
    x = np.round(res.x[X:X + nv]).astype(int)
    days = []
    for d in range(DAYS):
        meals = {s: [{"dish_id": var[k][2], "servings": x[k] / 2} for k in range(nv) if var[k][0] == d and var[k][1] == s and x[k] > 0]
                 for s in SLOTS}
        days.append({"day": d + 1, "meals": meals})
    out.update(status="ok", plan=days, solver_message=res.message)
    return out


def plan(p: Profile, t: Tables | None = None) -> dict:
    """A11 two-stage solve. Stage 1 finds any plan that meets the hard constraints, or proves there is none.
    Stage 2 improves the soft goals; if it finds nothing in its time limit, the stage-1 plan is returned."""
    t = t or load_tables()
    first = plan_week(p, t, time_limit=FEAS_TIME_LIMIT, feasibility_only=True)
    if first["status"] != "ok":
        first["stage"] = 1
        return first
    second = plan_week(p, t)
    if second["status"] == "ok":
        second["stage"] = 2
        return second
    first["stage"] = 1
    first["solver_message"] = "soft-goal solve found no plan in time; hard-constraints-only plan returned. " + first["solver_message"]
    return first


# ---- independent checker ------------------------------------------------------------------------------------------
def dish_facts(t: Tables) -> pd.DataFrame:
    """Per-serving kcal, sodium, saturated fat, fiber and tags, recomputed from dish_lines.csv x usda_foods.csv."""
    spec = json.loads((TABLES / "dishes.json").read_text(encoding="utf-8"))
    L = t.lines.dropna(subset=["fdc_id"])
    rec = {}
    for d in spec["dishes"]:
        sub = L[L.dish_id == d["id"]]
        f = t.foods.loc[sub.fdc_id.astype(int)]
        g = sub.grams.to_numpy() / 100.0 / d.get("servings", 1)
        tags = {x for s in f.tags for x in s.split(";") if x}
        rec[d["id"]] = {"kcal": float(g @ f.kcal.to_numpy()), "sodium_mg": float(g @ f.sodium_mg.to_numpy()),
                        "satfat_g": float(g @ f.satfat_g.fillna(0).to_numpy()), "fiber_g": float(g @ f.fiber_g.fillna(0).to_numpy()),
                        "tags": tags, "kind": d["kind"], "main": d["main"], "role": d["role"], "slots": set(d["slots"])}
    return pd.DataFrame(rec).T


def check_plan(result: dict, p: Profile, t: Tables, facts: pd.DataFrame | None = None) -> list[str]:
    """Every hard-constraint violation in a returned plan (empty list = none)."""
    facts = dish_facts(t) if facts is None else facts
    T = energy_target(p, t)["target"]
    bad_tags = excluded_tags(p)
    v = []
    if result["status"] != "ok":
        return v if result["plan"] is None else ["a plan was returned with a non-ok status"]
    if len(result["plan"]) != DAYS:
        v.append(f"plan has {len(result['plan'])} days")
    uses = {}
    for day in result["plan"]:
        tot = {"kcal": 0.0, "sodium_mg": 0.0, "satfat_g": 0.0, "fiber_g": 0.0}
        for s in SLOTS:
            meal = day["meals"].get(s, [])
            if not 1 <= len(meal) <= 3:
                v.append(f"day {day['day']} {s}: {len(meal)} items")
            if s == "lunch" and sum(bool(facts.at[m["dish_id"], "main"]) for m in meal) != 1:
                v.append(f"day {day['day']} lunch: not exactly one main dish")
            roles = [facts.at[m["dish_id"], "role"] for m in meal]
            if roles.count("fruit") > 1 or (s != "lunch" and not {"base", "main"} & set(roles)):
                v.append(f"A10 day {day['day']} {s}: meal pattern {roles}")
            for m in meal:
                f = facts.loc[m["dish_id"]]
                if Fraction(m["servings"]) * 2 not in range(1, MAX_HALF + 1):
                    v.append(f"day {day['day']} {m['dish_id']}: {m['servings']} servings")
                if s not in f.slots:
                    v.append(f"day {day['day']} {m['dish_id']} not allowed at {s}")
                if f.tags & bad_tags:
                    v.append(f"H5 day {day['day']} {m['dish_id']} contains {sorted(f.tags & bad_tags)}")
                if f.kind == "recipe":
                    uses[m["dish_id"]] = uses.get(m["dish_id"], 0) + 1
                for k in tot:
                    tot[k] += f[k] * m["servings"]
        if not (1 - ENERGY_TOL) * T - 1e-6 <= tot["kcal"] <= (1 + ENERGY_TOL) * T + 1e-6:
            v.append(f"H1 day {day['day']}: {tot['kcal']:.0f} kcal vs target {T:.0f}")
        if not tot["sodium_mg"] < t.limits["sodium_mg_below"]:
            v.append(f"H2 day {day['day']}: sodium {tot['sodium_mg']:.0f} mg")
        if not 9 * tot["satfat_g"] < t.limits["satfat_pct_below"] / 100 * tot["kcal"]:
            v.append(f"H3 day {day['day']}: saturated fat {900 * tot['satfat_g'] / tot['kcal']:.1f} % of energy")
        if not tot["fiber_g"] >= t.limits["fiber_g_per_1000kcal_min"] * tot["kcal"] / 1000:
            v.append(f"H4 day {day['day']}: fiber {1000 * tot['fiber_g'] / tot['kcal']:.1f} g per 1,000 kcal")
    for i, n in uses.items():
        if n > MAX_RECIPE_PER_WEEK:
            v.append(f"H6 {i} used {n} times")
    return v


def diagnose(p: Profile, t: Tables | None = None) -> list[str]:
    """For an infeasible profile: the hard constraints whose removal alone makes a plan possible."""
    t = t or load_tables()
    return [h for h in ("H1", "H2", "H3", "H4", "H6", "PATTERN")
            if plan_week(p, t, time_limit=FEAS_TIME_LIMIT, relax=h, feasibility_only=True)["status"] == "ok"]


def day_totals(result: dict, t: Tables) -> list[dict]:
    """Per-day totals for display (from the dish table)."""
    out = []
    for day in result["plan"] or []:
        tot = {c: 0.0 for c in ["kcal", "protein_g", "fat_g", "carb_g", "fiber_g", "sugar_g", "sodium_mg", "satfat_g"]}
        for meal in day["meals"].values():
            for m in meal:
                for c in tot:
                    tot[c] += float(t.dishes.at[m["dish_id"], c]) * m["servings"]
        tot["satfat_pct"] = 900 * tot["satfat_g"] / tot["kcal"]
        tot["fiber_per_1000"] = 1000 * tot["fiber_g"] / tot["kcal"]
        out.append(tot)
    return out


# ---- synthetic test profiles (test inputs only, never used for a claim about people) ------------------------------
def synthetic_profiles(n: int = 300, seed: int = 20261215, dish_ids: list | None = None) -> list[Profile]:
    """Random adult profiles for the constraint test (protocol section 5). The ranges are test-design choices."""
    rng = np.random.default_rng(seed)
    dish_ids = sorted(dish_ids or load_tables().dishes.index)
    steps_range = [(2000, 5000), (5000, 7500), (7500, 10000), (10000, 15000)]
    out = []
    for _ in range(n):
        male = bool(rng.random() < 0.5)
        h = float(rng.uniform(160, 195) if male else rng.uniform(148, 182))
        bmi = float(rng.uniform(18.5, 40))
        lo, hi = steps_range[int(rng.integers(4))]
        allergies = frozenset(a for a in ALLERGIES if rng.random() < 0.08)
        picks = list(rng.permutation(dish_ids)[:int(rng.integers(0, 5))])
        k = int(rng.integers(0, len(picks) + 1))
        out.append(Profile(age=int(rng.integers(20, 80)), male=male, height_cm=round(h, 1),
                           weight_kg=round(bmi * (h / 100) ** 2, 1), steps=round(float(rng.uniform(lo, hi))),
                           allergies=allergies, vegetarian=bool(rng.random() < 0.15),
                           likes=frozenset(picks[:k]), dislikes=frozenset(picks[k:])))
    return out
