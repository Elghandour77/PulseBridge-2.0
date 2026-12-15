"""S2 constraint test (protocol section 5): 300 synthetic adult profiles, seed 20261215.

    python nutrition_eval.py

Writes 10_ML_DL_AI_Models/Results/nutrition/: profiles.csv (synthetic test inputs), runs.csv, summary.csv,
binding.csv, day_totals.csv, example_plan.json, RESULTS_LOCK. Every returned plan goes through the independent checker.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "11_Application_Backend" / "Nutrition_Engine"))
import meal_planner as mp  # noqa: E402

OUT = ROOT / "10_ML_DL_AI_Models" / "Results" / "nutrition"
N, SEED = 300, 20261215


_T = {}


def run_one(k: int) -> dict:
    """One profile: plan, independent check, and (when infeasible) the binding constraints. Runs in a worker process."""
    if not _T:
        _T["t"] = mp.load_tables(); _T["f"] = mp.dish_facts(_T["t"])
        _T["p"] = mp.synthetic_profiles(N, SEED, list(_T["t"].dishes.index))
    t, facts, p = _T["t"], _T["f"], _T["p"][k]
    s = time.perf_counter()
    r = mp.plan(p, t)
    sec = time.perf_counter() - s
    v = mp.check_plan(r, p, t, facts)
    b = mp.diagnose(p, t) if r["status"] == "infeasible" else []
    tg = r["target"]
    run = {"profile": k, "status": r["status"], "stage": r["stage"], "violations": len(v), "violation_text": " | ".join(v),
           "seconds": round(sec, 3), "solver_message": r["solver_message"], "target_kcal": round(tg["target"], 1),
           "activity": tg["activity_level"], "plan": tg["plan"], "excluded": ";".join(r["excluded_tags"]),
           "items_allowed": r["items_allowed"], "binding": ";".join(b)}
    days = []
    if r["status"] == "ok":
        for d, tot in enumerate(mp.day_totals(r, t)):
            days.append({"profile": k, "day": d + 1, **{c: round(x, 3) for c, x in tot.items()}, "target_kcal": round(tg["target"], 1)})
        uses = [m["dish_id"] for day in r["plan"] for meal in day["meals"].values() for m in meal]
        run.update(liked_uses=sum(u in p.likes for u in uses), disliked_uses=sum(u in p.dislikes for u in uses))
    example = {"profile": k, "target": tg, "plan": r["plan"]} if r["status"] == "ok" and not p.allergies and not p.vegetarian else None
    return {"run": run, "days": days, "binding": [{"profile": k, "constraint": h} for h in b], "example": example}


def main():
    from concurrent.futures import ProcessPoolExecutor
    OUT.mkdir(parents=True, exist_ok=True)
    t = mp.load_tables()
    profiles = mp.synthetic_profiles(N, SEED, list(t.dishes.index))
    workers = max(1, (os.cpu_count() or 2) - 4)
    with ProcessPoolExecutor(workers) as ex:
        res = []
        for out in ex.map(run_one, range(N)):
            r = out["run"]; res.append(out)
            print(f"{r['profile']:3d} {r['status']:20s} {r['seconds']:6.2f}s viol={r['violations']} {r['binding']}", flush=True)
    runs = [o["run"] for o in res]
    days = [d for o in res for d in o["days"]]
    binding = [b for o in res for b in o["binding"]]
    example = next((o["example"] for o in res if o["example"]), None)

    prof = pd.DataFrame([{"profile": k, "age": p.age, "sex": "male" if p.male else "female", "height_cm": p.height_cm,
                          "weight_kg": p.weight_kg, "steps": p.steps, "allergies": ";".join(sorted(p.allergies)),
                          "vegetarian": p.vegetarian, "likes": ";".join(sorted(p.likes)), "dislikes": ";".join(sorted(p.dislikes))}
                         for k, p in enumerate(profiles)])
    prof.insert(0, "note", "synthetic test input")
    runs = pd.DataFrame(runs)
    days = pd.DataFrame(days)
    ok = runs[runs.status == "ok"]
    summary = {
        "profiles": N, "seed": SEED, "parallel_workers": workers,
        "plans_returned": int((runs.status == "ok").sum()),
        "infeasible": int((runs.status == "infeasible").sum()),
        "no_solution_in_time": int((runs.status == "no_solution_in_time").sum()),
        "plans_with_any_violation": int((ok.violations > 0).sum()),
        "violations_total": int(runs.violations.sum()),
        "plan_days_checked": int(len(days)),
        "stage2_solved_within_gap": int(((ok.stage == 2) & ok.solver_message.str.contains("Optimization terminated successfully")).sum()),
        "stage2_stopped_at_time_limit": int(((ok.stage == 2) & ~ok.solver_message.str.contains("Optimization terminated successfully")).sum()),
        "stage1_plan_returned": int((ok.stage == 1).sum()),
        "median_seconds": round(float(runs.seconds.median()), 3), "max_seconds": round(float(runs.seconds.max()), 3),
        "max_day_sodium_mg": round(float(days.sodium_mg.max()), 1),
        "max_day_satfat_pct": round(float(days.satfat_pct.max()), 3),
        "min_day_fiber_per_1000": round(float(days.fiber_per_1000.min()), 3),
        "max_abs_energy_dev_pct": round(float((100 * (days.kcal - days.target_kcal).abs() / days.target_kcal).max()), 3),
        "median_abs_energy_dev_pct": round(float((100 * (days.kcal - days.target_kcal).abs() / days.target_kcal).median()), 3),
        "min_target_kcal": round(float(runs.target_kcal.min()), 1), "max_target_kcal": round(float(runs.target_kcal.max()), 1),
        "liked_uses_mean": round(float(ok.liked_uses.mean()), 3), "disliked_uses_total": int(ok.disliked_uses.sum()),
    }
    prof.to_csv(OUT / "profiles.csv", index=False)
    runs.to_csv(OUT / "runs.csv", index=False)
    days.to_csv(OUT / "day_totals.csv", index=False)
    bind = pd.DataFrame(binding, columns=["profile", "constraint"])
    bind.to_csv(OUT / "binding.csv", index=False)
    pd.DataFrame([summary]).T.rename(columns={0: "value"}).to_csv(OUT / "summary.csv")
    (OUT / "example_plan.json").write_text(json.dumps(example, indent=1, ensure_ascii=False), encoding="utf-8")
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    tables_sha = {f.name: hashlib.sha256(f.read_bytes()).hexdigest()[:16] for f in sorted(mp.TABLES.glob("*.csv"))}
    (OUT / "RESULTS_LOCK").write_text(json.dumps({"run_at": f"{datetime.datetime.now():%Y-%m-%dT%H:%M:%S}", "code_commit": commit,
                                                  "tables_sha256_16": tables_sha, **summary}, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1))
    print("binding constraints among infeasible profiles:", bind.constraint.value_counts().to_dict())


if __name__ == "__main__":
    main()
