"""Exploratory data analysis of the Study A cohorts (NHANES 2013-14 = training, 2011-12 = one-shot test).

    python eda.py      (Anaconda Python; reads the frozen snapshots in 05_Flatten_Gold_Dataset/Final_Datasets
                        and gold.vw_weekday_steps from the databases pb2_h and pb2_g)

Descriptive only: no model is fitted and nothing here changes a result. Outputs go to ../PNG, ../Markdown, ../Excel and ../TXT.
Two series are compared everywhere (the two cycles); the colours are the first two slots of a colour-blind-checked
categorical palette (blue #257de0, orange #f47230), and every chart also has a legend or direct labels.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pyodbc

EDA = Path(__file__).resolve().parents[1]
ROOT = EDA.parent
SNAP = ROOT / "05_Flatten_Gold_Dataset" / "Final_Datasets"
CYC = {"2013-14 (train)": ("study_a_2013_2014.csv", "pb2_h", "#257de0"), "2011-12 (test)": ("study_a_2011_2012.csv", "pb2_g", "#f47230")}
INK, GRID = "#333333", "#dddddd"
KEY = {"age": "Age (years)", "bmi": "BMI (kg/m2)", "avg_steps": "Mean daily steps", "avg_sleep_hours": "Sleep (hours)",
       "sugar_hba1c": "HbA1c (%)", "systolic_bp": "Systolic BP (mm Hg)", "egfr": "eGFR (mL/min/1.73m2)", "sodium_mg": "Sodium (mg/day)",
       "peak30": "Peak-30 cadence (steps/min)", "IS": "Interdaily stability", "RA": "Relative amplitude", "active_min": "Active minutes/day"}
OUT = ["t_diabetes", "t_high_cholesterol", "t_low_hdl", "t_high_bp", "t_kidney_disease", "t_anemia", "t_metabolic_syndrome", "t_died"]


def style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#999999")
    ax.tick_params(colors=INK, labelsize=8)
    ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True)


def load():
    return {k: pd.read_csv(SNAP / f) for k, (f, _, _) in CYC.items()}


def main():
    for d in ("PNG", "Markdown", "Excel", "TXT"):
        (EDA / d).mkdir(exist_ok=True)
    D = load()
    tables = {}

    # 1. cohort size and key summaries
    summ = []
    for c, x in D.items():
        for col, lab in KEY.items():
            v = x[col].dropna()
            summ.append(dict(cycle=c, variable=col, label=lab, n=len(v), missing=int(x[col].isna().sum()), mean=round(v.mean(), 2),
                             sd=round(v.std(), 2), p25=round(v.quantile(.25), 2), median=round(v.median(), 2), p75=round(v.quantile(.75), 2)))
    tables["summary"] = pd.DataFrame(summ)

    # 2. distributions, small multiples
    fig, axs = plt.subplots(3, 4, figsize=(13, 8.5))
    for ax, (col, lab) in zip(axs.flat, KEY.items()):
        allv = pd.concat([x[col] for x in D.values()]).dropna()
        lo, hi = allv.quantile(.005), allv.quantile(.995)
        bins = np.linspace(lo, hi, 31)
        for c, x in D.items():
            ax.hist(x[col].dropna().clip(lo, hi), bins=bins, density=True, histtype="step", lw=1.6, color=CYC[c][2], label=c)
        ax.set_title(lab, fontsize=9, color=INK); ax.set_yticks([]); style(ax)
    fig.legend(*axs.flat[0].get_legend_handles_labels(), loc="upper right", ncol=2, fontsize=9, frameon=False)
    fig.suptitle("Distributions of key variables by cycle (density; values clipped to the 0.5-99.5 percentile range)", fontsize=11, color=INK, x=0.02, ha="left")
    fig.tight_layout(); fig.savefig(EDA / "PNG" / "01_distributions_by_cycle.png", dpi=200); plt.close(fig)

    # 3. outcome prevalence
    prev = pd.DataFrame([dict(outcome=t, cycle=c, n=int(x[t].notna().sum()), events=int(x[t].sum()),
                              prevalence_pct=round(100 * x[t].mean(), 1)) for t in OUT for c, x in D.items()])
    tables["outcome_prevalence"] = prev
    fig, ax = plt.subplots(figsize=(11, 4.6)); w = 0.38; xs = np.arange(len(OUT))
    for i, c in enumerate(D):
        p = prev[prev.cycle == c].set_index("outcome").loc[OUT]
        bars = ax.bar(xs + (i - .5) * w, p.prevalence_pct, w - 0.03, color=CYC[c][2], label=c)
        for b, v in zip(bars, p.prevalence_pct):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.6, f"{v:.1f}", ha="center", fontsize=7, color=INK)
    ax.set_xticks(xs, [t.replace("t_", "").replace("_", " ") for t in OUT], fontsize=8)
    ax.set_ylabel("% of people with the outcome measured", fontsize=9, color=INK); style(ax)
    ax.legend(frameon=False, fontsize=8); ax.set_title("Outcome prevalence by cycle", fontsize=11, color=INK)
    fig.tight_layout(); fig.savefig(EDA / "PNG" / "02_outcome_prevalence.png", dpi=200); plt.close(fig)

    # 4. missingness
    cols = [c for c in D["2013-14 (train)"].columns if c not in ("cycle", "person_id", "SEQN")]
    miss = pd.DataFrame({c: (100 * x[cols].isna().mean()).round(1) for c, x in D.items()})
    miss = miss[(miss > 0).any(axis=1)].sort_values("2013-14 (train)")
    tables["missingness_pct"] = miss.reset_index().rename(columns={"index": "column"})
    fig, ax = plt.subplots(figsize=(9, 0.28 * len(miss) + 1.2)); ys = np.arange(len(miss)); h = 0.4
    for i, c in enumerate(D):
        ax.barh(ys + (i - .5) * h, miss[c], h - 0.04, color=CYC[c][2], label=c)
    ax.set_yticks(ys, miss.index, fontsize=7.5); ax.set_xlabel("% missing", fontsize=9, color=INK)
    ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8, loc="lower right"); ax.set_title("Missing values per column (columns with any missing value)", fontsize=10, color=INK)
    fig.tight_layout(); fig.savefig(EDA / "PNG" / "03_missingness.png", dpi=200); plt.close(fig)

    # 5. steps by weekday (warehouse view)
    wk = []
    for c, (_, db, _) in CYC.items():
        with pyodbc.connect(f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER=localhost\\SQLEXPRESS;DATABASE={db};Trusted_Connection=yes") as cn:
            w = pd.read_sql("SELECT * FROM gold.vw_weekday_steps", cn)
        w.insert(0, "cycle", c); wk.append(w)
    wk = pd.concat(wk); tables["weekday_steps"] = wk
    days = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]   # the view has one column per weekday
    wk_n = wk[wk.dataset == "NHANES"]
    fig, ax = plt.subplots(figsize=(9, 4.2))
    for c in D:
        z = wk_n[wk_n.cycle == c].iloc[0]
        ax.plot([d[:3] for d in days], [z[d] for d in days], marker="o", ms=6, lw=2, color=CYC[c][2], label=c)
    ax.set_ylabel("Mean steps per full day", fontsize=9, color=INK); style(ax); ax.legend(frameon=False, fontsize=8)
    ax.set_title("Steps by day of the week, NHANES (gold.vw_weekday_steps); the axis does not start at 0", fontsize=10, color=INK)
    fig.tight_layout(); fig.savefig(EDA / "PNG" / "04_weekday_steps.png", dpi=200); plt.close(fig)

    # 6. correlation of the predictors (training cycle only)
    feats = ["age", "bmi", "waist_cm", "avg_steps", "avg_sleep_hours", "steps_sd", "min_steps", "peak30", "peak1", "min_100",
             "active_min", "IS", "IV", "RA", "M10_start", "L5_start", "first_step_hour_sd", "day_profile_corr"]
    cor = D["2013-14 (train)"][feats].corr(method="spearman").round(2)
    tables["spearman_2013_14"] = cor.reset_index().rename(columns={"index": "variable"})
    fig, ax = plt.subplots(figsize=(9.5, 8))
    im = ax.imshow(cor, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(feats)), feats, rotation=60, ha="right", fontsize=7.5); ax.set_yticks(range(len(feats)), feats, fontsize=7.5)
    for i in range(len(feats)):
        for j in range(len(feats)):
            ax.text(j, i, f"{cor.iloc[i, j]:.1f}", ha="center", va="center", fontsize=5.5, color="#111111" if abs(cor.iloc[i, j]) < .6 else "white")
    fig.colorbar(im, ax=ax, shrink=.75, label="Spearman correlation")
    ax.set_title("Spearman correlation of the predictors, 2013-14 training cycle", fontsize=10, color=INK)
    fig.tight_layout(); fig.savefig(EDA / "PNG" / "05_predictor_correlation.png", dpi=200); plt.close(fig)
    strong = [(a, b, cor.loc[a, b]) for i, a in enumerate(feats) for b in feats[i + 1:] if abs(cor.loc[a, b]) >= 0.7]

    # outputs: Excel, TXT, Markdown
    with pd.ExcelWriter(EDA / "Excel" / "PulseBridge2_EDA_Tables.xlsx") as xw:
        for k, v in tables.items():
            v.to_excel(xw, sheet_name=k[:31], index=False)
    n = {c: len(x) for c, x in D.items()}
    lines = [f"PulseBridge 2.0 EDA, Study A cohorts", f"People: " + ", ".join(f"{c} = {v:,}" for c, v in n.items()), ""]
    for c in D:
        lines.append(f"[{c}]")
        for r in tables["summary"][tables["summary"].cycle == c].itertuples():
            lines.append(f"  {r.label:32s} n={r.n:5d} missing={r.missing:5d} mean={r.mean:9.2f} sd={r.sd:8.2f} median={r.median:9.2f}")
    lines += ["", "Outcome prevalence (%):"] + [f"  {r.outcome:22s} {r.cycle:16s} {r.events:5d}/{r.n:5d} = {r.prevalence_pct:5.1f}" for r in prev.itertuples()]
    lines += ["", "Predictor pairs with |Spearman| >= 0.7 (2013-14):"] + [f"  {a} ~ {b}: {v:.2f}" for a, b, v in strong]
    (EDA / "TXT" / "eda_summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    def mdt(df):
        return "\n".join(["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * df.shape[1]] +
                         ["| " + " | ".join("" if pd.isna(v) else str(v) for v in r) + " |" for r in df.itertuples(index=False)])
    pv = prev.pivot(index="outcome", columns="cycle", values="prevalence_pct").loc[OUT].reset_index()
    sm = tables["summary"].pivot(index="label", columns="cycle", values="median").reset_index()
    md = ["# Exploratory data analysis: Study A cohorts",
          "Generated by `09_EDA/Source_Code/eda.py` from the frozen snapshots in `05_Flatten_Gold_Dataset/Final_Datasets` "
          "(exactly the files the models used) and `gold.vw_weekday_steps`. Descriptive only; the survey weights are not applied here.",
          "## People", mdt(pd.DataFrame([dict(cycle=c, people=v) for c, v in n.items()])),
          "## Medians of key variables", mdt(sm),
          "![Distributions](../PNG/01_distributions_by_cycle.png)",
          "## Outcome prevalence (%)", mdt(pv), "![Outcomes](../PNG/02_outcome_prevalence.png)",
          "## Missing values", f"{len(miss)} columns have missing values in at least one cycle. Full table: `../Excel/PulseBridge2_EDA_Tables.xlsx`, sheet `missingness_pct`.",
          "![Missingness](../PNG/03_missingness.png)",
          "## Steps by weekday", "![Weekday](../PNG/04_weekday_steps.png)",
          "## Correlation of the predictors", f"{len(strong)} predictor pairs have |Spearman| of 0.7 or more in 2013-14: " +
          ("; ".join(f"{a} ~ {b} ({v:.2f})" for a, b, v in strong) or "none") + ". Strongly related predictors mean single coefficients should not be read one by one; "
          "Study A compares whole predictor blocks instead.",
          "![Correlation](../PNG/05_predictor_correlation.png)"]
    (EDA / "Markdown" / "EDA_REPORT.md").write_text("\n\n".join(md) + "\n", encoding="utf-8")
    print("EDA done:", n, "strong pairs:", len(strong))


if __name__ == "__main__":
    main()
