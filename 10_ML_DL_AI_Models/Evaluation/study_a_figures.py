"""Study A figures from the saved result tables (no model is refitted).

    python study_a_figures.py   -> 10_ML_DL_AI_Models/Results/study_a/figures/*.png
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

R = Path(__file__).resolve().parents[1] / "Results"
OUT = R / "study_a" / "figures"; OUT.mkdir(parents=True, exist_ok=True)
BLUE, ORANGE, GRAY, INK, INK2 = "#257de0", "#f47230", "#8c8c8c", "#191919", "#666666"
NAME = {"t_diabetes": "Diabetes-range HbA1c", "t_high_cholesterol": "High total cholesterol", "t_low_hdl": "Low HDL",
        "t_high_bp": "Stage 2 blood pressure", "t_kidney_disease": "Sign of CKD (H1)", "t_anemia": "Anemia",
        "t_metabolic_syndrome": "Metabolic syndrome", "t_died": "Death by 2019"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": "#bdbdbd", "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False})


def forest():
    rows = []
    for tag, folder in (("2013-14, internal (out-of-fold)", "study_a_dryrun"), ("2011-12, one-shot test", "study_a")):
        c = pd.read_csv(R / folder / "contrasts.csv")
        c = c[(c.model == "logistic") & (c.contrast == "M3 - M1")].assign(run=tag); rows.append(c)
    d = pd.concat(rows); order = list(NAME)[::-1]
    fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=200)
    ax.axvline(0, color=INK2, lw=1)
    for k, (tag, col, mk, off) in enumerate((("2013-14, internal (out-of-fold)", ORANGE, "s", 0.17),
                                            ("2011-12, one-shot test", BLUE, "o", -0.17))):
        s = d[d.run == tag].set_index("outcome").loc[order]
        y = [i + off for i in range(len(order))]
        ax.hlines(y, s.ci_lo, s.ci_hi, color=col, lw=2)
        ax.plot(s.delta_auc, y, mk, ms=6.5, color=col, mec="white", mew=1.2, label=tag, zorder=3)
    t = d[d.run.str.startswith("2011")].set_index("outcome").loc[order]
    for i, (o, r) in enumerate(t.iterrows()):
        ax.text(0.062, i - 0.17, f"{r.delta_auc:+.3f} [{r.ci_lo:+.3f}, {r.ci_hi:+.3f}]", va="center", fontsize=7.5, color=INK)
    ax.set_yticks(range(len(order))); ax.set_yticklabels([NAME[o] for o in order])
    ax.set_xlim(-0.045, 0.105); ax.set_ylim(-0.6, 8.0); ax.set_xlabel("Change in ROC-AUC from adding the 12 rhythm features (M3 - M1)")
    ax.xaxis.label.set_size(8); ax.grid(axis="x", color="#ececec", lw=0.8); ax.set_axisbelow(True)
    ax.text(0.062, len(order) - 0.3, "2011-12: change [95% CI]", fontsize=7.5, color=INK2)
    ax.legend(loc="lower left", bbox_to_anchor=(-0.02, 1.01), ncol=2, frameon=False, fontsize=8)
    fig.tight_layout(); fig.savefig(OUT / "A1_forest_rhythm_gain.png", facecolor="white"); plt.close(fig)


def dca():
    d = pd.read_csv(R / "study_a" / "decision_curves.csv"); d = d[d.outcome == "t_kidney_disease"]
    fig, ax = plt.subplots(figsize=(5.2, 3.4), dpi=200)
    ax.axhline(0, color=INK2, lw=1)
    ax.plot(d.threshold, d.treat_all, color=GRAY, lw=2, ls="--")
    ax.plot(d.threshold, d.net_benefit_M1, color=BLUE, lw=2)
    ax.plot(d.threshold, d.net_benefit_M3, color=ORANGE, lw=2)
    last = d.iloc[-1]
    for y, txt in ((last.net_benefit_M1 - 0.004, "M1: age, sex, BMI, waist"), (last.net_benefit_M3 + 0.004, "M3: + rhythm")):
        ax.text(0.304, y, txt, va="center", fontsize=7.5, color=INK)
    ax.text(0.150, 0.006, "Test everyone", fontsize=7.5, color=INK)
    ax.set_xlim(0.05, 0.40); ax.set_ylim(-0.03, max(d.treat_all.max(), d.net_benefit_M3.max()) + 0.01)
    ax.set_xlabel("Risk threshold for sending to a kidney test"); ax.set_ylabel("Net benefit")
    ax.set_title("Sign of CKD, 2011-12 test cycle", loc="left", fontsize=9, color=INK)
    ax.grid(color="#ececec", lw=0.8); ax.set_axisbelow(True)
    fig.tight_layout(); fig.savefig(OUT / "A2_decision_curve_ckd.png", facecolor="white"); plt.close(fig)


forest(); dca(); print("wrote", *sorted(p.name for p in OUT.iterdir()))
