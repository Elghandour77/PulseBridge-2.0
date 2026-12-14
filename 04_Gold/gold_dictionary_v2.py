"""Describe every column of the Gold objects that PulseBridge 2.0 adds (gold.person_rhythm, gold.vw_study_a).

    python gold_dictionary_v2.py   -> Gold_Dictionary/<object>.md and Gold_Dictionary/README.md

Statistics are read live from both cycle databases (pb2_h = NHANES 2013-14, pb2_g = NHANES 2011-12).
The columns that vw_study_a inherits from gold.vw_ml_features are produced by the frozen 1.0 code and are
described in the 1.0 Gold dictionary; they are listed here with their statistics and a short meaning.
"""
from pathlib import Path
import pandas as pd
import pyodbc

OUT = Path(__file__).resolve().parent / "Gold_Dictionary"; OUT.mkdir(exist_ok=True)
DB = {"2013–14 (pb2_h)": "pb2_h", "2011–12 (pb2_g)": "pb2_g"}
RHYTHM = {
    "person_key": ("—", "Surrogate key of the person in gold.dim_person"),
    "person_id": ("—", "Business key, 'NHANES-' + SEQN; joins to gold.dim_person"),
    "n_days": ("days", "Valid days: days with ≥ 1,200 of 1,440 minutes recorded (people need ≥ 3)"),
    "steps_mean": ("steps/day", "Mean daily steps over valid days (missing minutes count as 0)"),
    "peak30": ("steps/min", "Mean over days of the mean of the 30 highest minutes"),
    "peak1": ("steps/min", "Mean over days of the single highest minute"),
    "min_100": ("min/day", "Minutes with ≥ 100 steps"),
    "min_1_19": ("min/day", "Minutes with 1–19 steps"),
    "active_min": ("min/day", "Minutes with any step"),
    "IS": ("0–1", "Interdaily stability of the 24 hourly sums (Van Someren 1999); 1 = every day identical"),
    "IV": ("≥ 0", "Intradaily variability; higher = more fragmented hour to hour"),
    "RA": ("0–1", "Relative amplitude (M10 − L5)/(M10 + L5) of the mean day"),
    "M10_start": ("clock hour", "Start hour of the most active 10 h of the mean day (circular)"),
    "L5_start": ("clock hour", "Start hour of the least active 5 h of the mean day (circular)"),
    "first_step_hour_sd": ("hours", "SD across days of the first clock hour with a step"),
    "day_profile_corr": ("−1–1", "Mean pairwise correlation of the days' hourly profiles"),
}
INHERITED = {
    "cycle": ("—", "Survey cycle of the row ('2013-2014' or '2011-2012'), set by the build"),
    "person_id": ("—", "Business key, 'NHANES-' + SEQN"),
    "age": ("years", "Age at the exam (20–79)"), "male": ("0/1", "1 = male"),
    "bmi": ("kg/m²", "Body mass index from the exam"), "waist_cm": ("cm", "Waist circumference from the exam"),
    "avg_steps": ("steps/day", "1.0 watch block: mean steps over full wear days"), "avg_sleep_hours": ("h", "1.0 watch block: mean sleep"),
    "steps_sd": ("steps/day", "1.0 watch block: SD of daily steps"), "weekend_ratio": ("ratio", "1.0 watch block: weekend / weekday steps"),
    "min_steps": ("steps/day", "1.0 watch block: lowest daily steps"),
    "kcal_eaten": ("kcal", "1.0 food block: energy, day 1 recall"), "sodium_mg": ("mg", "1.0 food block: sodium"),
    "fiber_per_1000kcal": ("g/1000 kcal", "1.0 food block: fiber density"), "sat_fat_pct": ("% kcal", "1.0 food block: saturated fat"),
    "sugar_g": ("g", "1.0 food block: total sugars"), "carbs_pct": ("% kcal", "1.0 food block: carbohydrate"), "protein_pct": ("% kcal", "1.0 food block: protein"),
    "sugar_hba1c": ("%", "Laboratory HbA1c (outcome source, not a predictor)"), "cholesterol": ("mg/dL", "Total cholesterol (outcome source)"),
    "hdl": ("mg/dL", "HDL cholesterol (outcome source)"), "egfr": ("mL/min/1.73 m²", "CKD-EPI 2021 eGFR (outcome source)"),
    "urine_acr": ("mg/g", "Urine albumin-to-creatinine ratio (outcome source)"), "hemoglobin": ("g/dL", "Hemoglobin (outcome source)"),
    "systolic_bp": ("mmHg", "Mean systolic BP (outcome source)"), "diastolic_bp": ("mmHg", "Mean diastolic BP (outcome source)"),
    "told_diabetes": ("yes / no / unknown", "Self-report: did a doctor say diabetes? (not a predictor)"), "told_high_cholesterol": ("yes / no / unknown", "Self-report: high cholesterol (not a predictor)"),
    "told_high_bp": ("yes / no / unknown", "Self-report: high blood pressure (not a predictor)"), "told_kidney_disease": ("yes / no / unknown", "Self-report: weak or failing kidneys (not a predictor)"),
    "t_diabetes": ("0/1", "Target: HbA1c ≥ 6.5 %"), "t_high_cholesterol": ("0/1", "Target: total cholesterol ≥ 240 mg/dL"),
    "t_low_hdl": ("0/1", "Target: HDL < 40 (men) / < 50 (women) mg/dL"), "t_high_bp": ("0/1", "Target: stage 2 BP level (≥ 140/90 mmHg)"),
    "t_kidney_disease": ("0/1", "Target: eGFR < 60 or ACR ≥ 30 mg/g; 0 only if both measured and normal"),
    "t_anemia": ("0/1", "Target: Hb < 13 (men) / < 12 (women) g/dL"), "t_metabolic_syndrome": ("0/1", "Target: ≥ 3 of 5 AHA/NHLBI criteria"),
    "t_died": ("0/1", "Target: death to 31 Dec 2019 (NCHS linked mortality)"),
}


def describe(obj, meaning, title, intro):
    stats = {}
    for lab, db in DB.items():
        cn = pyodbc.connect(f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER=localhost\\SQLEXPRESS;DATABASE={db};Trusted_Connection=yes")
        cols = pd.read_sql(f"""SELECT c.name, t.name typ FROM sys.columns c JOIN sys.types t ON t.user_type_id = c.user_type_id
                               WHERE c.object_id = OBJECT_ID('{obj}') ORDER BY c.column_id""", cn)
        d = pd.read_sql(f"SELECT * FROM {obj}", cn); cn.close()
        stats[lab] = (cols, d)
    cols = stats[next(iter(DB))][0]
    md = [f"# {title}", "", intro, "", "| Cycle | Rows |", "|---|---|"]
    md += [f"| {lab} | {len(d):,} |" for lab, (_, d) in stats.items()]
    md += ["", "| # | Column | SQL type | Unit | Meaning | " + " | ".join(f"{lab}: non-null; min / mean / max" for lab in DB) + " |",
           "|---|---|---|---|---|" + "---|" * len(DB)]
    for i, r in cols.iterrows():
        unit, mean_ = meaning.get(r["name"], ("—", "(see the 1.0 Gold dictionary)"))
        cells = []
        for lab, (_, d) in stats.items():
            x = d[r["name"]]
            if pd.api.types.is_numeric_dtype(x):
                cells.append(f"{x.notna().sum():,}; {x.min():.4g} / {x.mean():.4g} / {x.max():.4g}")
            else:
                cells.append(f"{x.notna().sum():,}; {x.nunique():,} distinct")
        md.append(f"| {i + 1} | `{r['name']}` | {r['typ']} | {unit} | {mean_} | " + " | ".join(cells) + " |")
    missing = [c for c in cols.name if c not in meaning]
    assert not missing, f"undescribed columns in {obj}: {missing}"
    name = obj.split(".")[1]
    (OUT / f"{name}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return name, len(cols)


rows = [describe("gold.person_rhythm", RHYTHM, "gold.person_rhythm",
                 "One row per adult aged 20–79 with at least 3 valid days of minute-level steps. Built by `04_Gold/SQL/60_rhythm.sql` from the output of the frozen feature code `10_ML_DL_AI_Models/Feature_Engineering/rhythm_features_frozen.py` (Study A protocol §5). Gates R1–R7 check it on every build."),
        describe("gold.vw_study_a", {**INHERITED, **RHYTHM}, "gold.vw_study_a",
                 "The Study A analysis view: `gold.vw_ml_features` (the frozen 1.0 modelling table) inner-joined to `gold.person_rhythm`, one row per person. The scoring script `10_ML_DL_AI_Models/Evaluation/study_a.py` reads it and adds race/ethnicity (`RIDRETH3`) and the exam weight (`WTMEC2YR`) from the DEMO files.")]
(OUT / "README.md").write_text("\n".join([
    "# Gold dictionary: objects added in PulseBridge 2.0", "",
    "Generated by `04_Gold/gold_dictionary_v2.py` from the live databases of both cycles. The Gold tables that 2.0 rebuilds unchanged from 1.0 are described in the 1.0 Gold dictionary (`warehouse/reports/gold_dictionary`).", "",
    "| Object | Columns |", "|---|---|"] + [f"| [gold.{n}]({n}.md) | {k} |" for n, k in rows]) + "\n", encoding="utf-8")
print("wrote", [n for n, _ in rows])
