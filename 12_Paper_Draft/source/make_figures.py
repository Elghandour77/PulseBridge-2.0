"""Figures of the Study A paper, drawn only from saved result files and the analysis snapshots (no model is refitted).

    python make_figures.py   -> figures/*.png (300 dpi)
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
V2 = HERE.parents[1]
RES = V2 / "10_ML_DL_AI_Models" / "Results"
SNAP = V2 / "05_Flatten_Gold_Dataset" / "Final_Datasets"
OUT = HERE / "figures"; OUT.mkdir(exist_ok=True)
BLUE, ORANGE, GRAY, INK, INK2, GRID = "#257de0", "#f47230", "#8c8c8c", "#191919", "#666666", "#ececec"
NAME = {"t_diabetes": "Diabetes-range HbA1c", "t_high_cholesterol": "High total cholesterol", "t_low_hdl": "Low HDL",
        "t_high_bp": "Stage 2 blood pressure", "t_kidney_disease": "Sign of CKD", "t_anemia": "Anemia",
        "t_metabolic_syndrome": "Metabolic syndrome", "t_died": "Death by 2019"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": "#bdbdbd", "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False,
                     "savefig.dpi": 300})


def design():
    """Fig. 1: what was built, frozen and scored, in order."""
    fig, ax = plt.subplots(figsize=(7.2, 3.7)); ax.set_xlim(0, 100); ax.set_ylim(0, 55); ax.axis("off")

    def box(x, y, w, h, title, lines, edge=INK2, fill="white", bold=False):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=0.8", fc=fill, ec=edge, lw=1))
        ax.text(x + w / 2, y + h - 1.6, title, ha="center", va="top", fontsize=7.3, color=INK, weight="bold" if bold else "normal")
        ax.text(x + w / 2, y + h - 5.0, "\n".join(lines), ha="center", va="top", fontsize=6.2, color=INK2, linespacing=1.25)

    def arrow(x0, y0, x1, y1):
        ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="-|>", color=INK2, lw=0.9, shrinkA=0, shrinkB=0))

    box(1, 35, 22, 13, "NHANES 2013–14", ["CDC files (_H), 1.0 warehouse rules", "35 + 16 quality gates pass", "= 1.0 tables: 69 checks, 0 diffs"])
    box(1, 3, 22, 13, "NHANES 2011–12", ["CDC files (_G), same SQL, own DB", "35 + 16 quality gates pass", "104 codebook counts reproduced"])
    box(27, 19, 20, 13, "Minute steps (PhysioNet)", ["1,440 minutes per day", "frozen rhythm code, 6 tests", "12 rhythm features"])
    box(51, 35, 21, 13, "Training set", ["n = 3,085 adults 20–79", "fit blocks M0 … M5, F", "logistic (primary), XGBoost"], edge=GRAY)
    box(51, 3, 21, 13, "Test set", ["n = 3,048 adults 20–79", "never seen before the run", "outcomes joined only at scoring"], edge=BLUE)
    box(76, 19, 23, 13, "One-shot scoring", ["ΔAUC, 2,000 paired bootstraps", "Holm within each contrast", "RESULTS_LOCK written"], edge=BLUE, bold=True)
    arrow(23, 41.5, 51, 41.5); arrow(23, 9.5, 51, 9.5)
    arrow(37, 32.3, 51, 38); arrow(37, 18.7, 51, 13)
    arrow(72, 41.5, 80, 32.3); arrow(72, 9.5, 80, 18.7)
    ax.text(50, 54.5, "Order:  ① protocol frozen in git   →   ② scoring script frozen in git   →   ③ test cycle scored once",
            ha="center", va="top", fontsize=6.8, color=INK)
    fig.tight_layout(pad=0.2); fig.savefig(OUT / "design.png", facecolor="white"); plt.close(fig)


def distributions():
    """Fig. 2: the rhythm features have the same distribution in both cycles."""
    a = pd.read_csv(SNAP / "study_a_2013_2014.csv"); b = pd.read_csv(SNAP / "study_a_2011_2012.csv")
    spec = [("RA", "Relative amplitude (RA)", (0.4, 1.0)), ("IS", "Interdaily stability (IS)", (0, 1)),
            ("IV", "Intradaily variability (IV)", (0, 2.0)), ("peak30", "Peak-30 cadence", (0, 140))]
    fig, axs = plt.subplots(1, 4, figsize=(7.2, 2.0))
    for ax, (c, lab, rng) in zip(axs, spec):
        bins = np.linspace(*rng, 36)
        ax.hist(a[c].clip(*rng), bins=bins, density=True, histtype="step", color=GRAY, lw=1.6, label="2013–14 training")
        ax.hist(b[c].clip(*rng), bins=bins, density=True, histtype="step", color=BLUE, lw=1.6, label="2011–12 test")
        ax.set_title(lab, fontsize=7.5, color=INK, loc="left"); ax.set_yticks([]); ax.spines["left"].set_visible(False)
        ax.tick_params(labelsize=7)
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=2, frameon=False, fontsize=7.5)
    fig.tight_layout(pad=0.3, rect=(0, 0, 1, 0.86), w_pad=1.2); fig.savefig(OUT / "distributions.png", facecolor="white"); plt.close(fig)


def ladder():
    """Fig. 3: test-cycle AUC with age and sex (M0), plus body measures (M1), plus rhythm (M3)."""
    m = pd.read_csv(RES / "study_a" / "metrics.csv"); m = m[m.model == "logistic"]
    p = m.pivot(index="outcome", columns="block", values="auc").loc[list(NAME)[::-1]]
    fig, ax = plt.subplots(figsize=(3.5, 3.0))
    y = np.arange(len(p))
    for col, c, mk, lab, off in (("M0", GRAY, "D", "M0: age, sex", 0.22), ("M1", BLUE, "o", "M1: + BMI, waist", 0), ("M3", ORANGE, "s", "M3: M1 + rhythm", -0.22)):
        ax.plot(p[col], y + off, mk, color=c, ms=5.5 if mk != "D" else 4.5, mec="white", mew=1, label=lab, zorder=3)
    ax.set_yticks(y); ax.set_yticklabels([NAME[o] for o in p.index], fontsize=7.5)
    ax.set_xlim(0.53, 0.9); ax.set_xlabel("ROC-AUC on the 2011–12 test cycle", fontsize=7.5); ax.tick_params(axis="x", labelsize=7)
    ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
    ax.legend(loc="lower left", bbox_to_anchor=(-0.55, 1.0), ncol=3, frameon=False, fontsize=6.6, handletextpad=0.2, columnspacing=0.8)
    fig.tight_layout(pad=0.3); fig.savefig(OUT / "ladder.png", facecolor="white"); plt.close(fig)


def forest():
    """Fig. 4: M3 - M1 for every outcome, internal estimate next to the one-shot test."""
    rows = []
    for tag, folder in (("internal", "study_a_dryrun"), ("test", "study_a")):
        c = pd.read_csv(RES / folder / "contrasts.csv"); rows.append(c[(c.model == "logistic") & (c.contrast == "M3 - M1")].assign(run=tag))
    d = pd.concat(rows); order = list(NAME)[::-1]
    fig, ax = plt.subplots(figsize=(3.5, 3.3))
    ax.axvline(0, color=INK2, lw=0.9)
    for tag, col, mk, off, lab in (("internal", GRAY, "s", 0.17, "2013–14 internal (out-of-fold)"), ("test", INK, "o", -0.17, "2011–12 one-shot test")):
        s = d[d.run == tag].set_index("outcome").loc[order]
        yy = np.arange(len(order)) + off
        ax.hlines(yy, s.ci_lo, s.ci_hi, color=col, lw=1.6)
        ax.plot(s.delta_auc, yy, mk, ms=5, color=col, mec="white", mew=1, label=lab, zorder=3)
    ax.set_yticks(range(len(order))); ax.set_yticklabels([NAME[o] + (" (H1)" if o == "t_kidney_disease" else "") for o in order], fontsize=7.5)
    ax.set_xlabel("ΔAUC, M3 − M1, with 95 % CI", fontsize=7.5); ax.tick_params(axis="x", labelsize=7)
    ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
    ax.legend(loc="lower left", bbox_to_anchor=(-0.6, 1.0), ncol=2, frameon=False, fontsize=6.6, handletextpad=0.2, columnspacing=0.8)
    fig.tight_layout(pad=0.3); fig.savefig(OUT / "forest.png", facecolor="white"); plt.close(fig)


def dca():
    """Fig. 5: decision curve for a sign of CKD in the test cycle."""
    d = pd.read_csv(RES / "study_a" / "decision_curves.csv"); d = d[d.outcome == "t_kidney_disease"]
    fig, ax = plt.subplots(figsize=(3.5, 2.4))
    ax.axhline(0, color=INK2, lw=0.9)
    ax.plot(d.threshold, d.treat_all, color=GRAY, lw=1.6, ls="--")
    ax.plot(d.threshold, d.net_benefit_M1, color=BLUE, lw=1.8)
    ax.plot(d.threshold, d.net_benefit_M3, color=ORANGE, lw=1.8)
    last = d.iloc[-1]
    ax.text(0.304, last.net_benefit_M3 + 0.004, "M3: + rhythm", va="center", fontsize=6.8, color=INK)
    ax.text(0.304, last.net_benefit_M1 - 0.004, "M1: age, sex,\nBMI, waist", va="top", fontsize=6.8, color=INK)
    ax.text(0.152, 0.006, "Test everyone", fontsize=6.8, color=INK)
    ax.set_xlim(0.05, 0.40); ax.set_ylim(-0.03, max(d.treat_all.max(), d.net_benefit_M3.max()) + 0.01)
    ax.set_xlabel("Risk threshold for a kidney test", fontsize=7.5); ax.set_ylabel("Net benefit", fontsize=7.5)
    ax.tick_params(labelsize=7); ax.grid(color=GRID, lw=0.8); ax.set_axisbelow(True)
    fig.tight_layout(pad=0.3); fig.savefig(OUT / "dca.png", facecolor="white"); plt.close(fig)


design(); distributions(); ladder(); forest(); dca()
print("wrote", *sorted(p.name for p in OUT.glob("*.png")))
