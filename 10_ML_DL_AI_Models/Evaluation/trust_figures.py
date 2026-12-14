"""S1 trust-layer figures from the saved result tables (no model is refitted).

    python trust_figures.py [trust | trust_dryrun]   -> 10_ML_DL_AI_Models/Results/<folder>/figures/*.png
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

R = Path(__file__).resolve().parents[1] / "Results" / (sys.argv[1] if len(sys.argv) > 1 else "trust")
OUT = R / "figures"; OUT.mkdir(parents=True, exist_ok=True)
BLUE, ORANGE, GRAY, INK, INK2 = "#257de0", "#f47230", "#8c8c8c", "#191919", "#666666"
NAME = {"t_diabetes": "Diabetes-range HbA1c", "t_high_cholesterol": "High total cholesterol", "t_low_hdl": "Low HDL",
        "t_high_bp": "Stage 2 blood pressure", "t_kidney_disease": "Sign of CKD", "t_anemia": "Anemia",
        "t_metabolic_syndrome": "Metabolic syndrome", "t_died": "Death by 2019"}
SHORT = {"clean": "Clean records (false abstention)", "F1a": "F1a waist in inches", "F1b": "F1b BMI from pounds",
         "F2a": "F2a BMI = 0", "F2b": "F2b waist = 9999", "F3a": "F3a body block missing",
         "F3b": "F3b rhythm block missing", "F3c": "F3c only 2 days worn", "F4a": "F4a age 15", "F4b": "F4b age 85",
         "F4c": "F4c age 95", "F5a": "F5a steps x 10", "F5b": "F5b IS = 1.5", "F6": "F6 BMI 45, waist 60 cm"}
TARGETED = {"F2a", "F2b", "F3a", "F3b", "F3c", "F4a", "F4b", "F4c"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": "#bdbdbd", "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False})


def caught():
    s = pd.read_csv(R / "summary.csv")
    sets = [k for k in SHORT if k in set(s.set)][::-1]
    fig, ax = plt.subplots(figsize=(6.6, 4.6), dpi=200)
    for block, col, off in (("M1", BLUE, 0.19), ("M3", ORANGE, -0.19)):
        b = s[s.block == block].set_index("set")
        ys, xs = [], []
        for i, k in enumerate(sets):
            if k in b.index:
                v = b.loc[k, "abstain_rate"] if k == "clean" else b.loc[k, "caught_rate"]
                ys.append(i + off); xs.append(100 * v)
        ax.barh(ys, xs, height=0.36, color=col, label=f"{block}: " + ("age, sex, BMI, waist" if block == "M1" else "M1 + 12 rhythm features"),
                edgecolor="white", linewidth=1)
        for y, x in zip(ys, xs):
            ax.text(x + 1, y, f"{x:.1f}", va="center", fontsize=6.5, color=INK)
    lab = [SHORT[k] + ("  *" if k in TARGETED else "") for k in sets]
    ax.set_yticks(range(len(sets))); ax.set_yticklabels(lab, fontsize=7.5)
    ax.axvline(95, color=INK2, lw=1, ls="--"); ax.axvline(5, color=INK2, lw=1, ls=":")
    ax.text(95, len(sets) - 0.35, "95 % target (*)", fontsize=7, color=INK2, ha="right")
    ax.set_xlim(0, 112); ax.set_ylim(-0.6, len(sets) - 0.1)
    ax.set_xlabel("Records caught by the layer, % (clean row: % wrongly held back; target ≤ 5 %)", fontsize=8)
    ax.grid(axis="x", color="#ececec", lw=0.8); ax.set_axisbelow(True)
    ax.legend(loc="lower left", bbox_to_anchor=(-0.02, 1.0), ncol=2, frameon=False, fontsize=7.5)
    fig.text(0.01, 0.005, "Faults F1-F6 are synthetic, injected into real NHANES records. Pooled over 8 outcomes.",
             fontsize=6.5, color=INK2)
    fig.tight_layout(rect=(0, 0.02, 1, 1)); fig.savefig(OUT / "T1_faults_caught.png", facecolor="white"); plt.close(fig)


def coverage():
    c = pd.read_csv(R / "risk_coverage.csv")
    fig, axs = plt.subplots(2, 4, figsize=(7.2, 3.8), dpi=200, sharex=True)
    for ax, t in zip(axs.flat, NAME):
        for block, col in (("M1", BLUE), ("M3", ORANGE)):
            g = c[(c.block == block) & (c.outcome == t)]
            ax.plot(g.coverage_pct, 100 * g.accuracy, color=col, lw=2, label=block)
        ax.set_title(NAME[t], fontsize=7.5, loc="left", color=INK)
        ax.invert_xaxis(); ax.grid(color="#ececec", lw=0.8); ax.tick_params(labelsize=6.5)
    for ax in axs[1]:
        ax.set_xlabel("Coverage, %", fontsize=7)
    for ax in axs[:, 0]:
        ax.set_ylabel("Accuracy, %", fontsize=7)
    h, l = axs.flat[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper right", ncol=2, frameon=False, fontsize=7.5)
    fig.suptitle("Accuracy of the kept records as the layer holds more back (clean records; post-hoc)", fontsize=8.5,
                 x=0.01, ha="left", color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.95)); fig.savefig(OUT / "T2_risk_coverage.png", facecolor="white"); plt.close(fig)


if __name__ == "__main__":
    caught(); coverage(); print("figures in", OUT)
