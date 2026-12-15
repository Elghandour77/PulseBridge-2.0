"""Figures of the Study A paper, drawn only from saved result files, the analysis snapshots and the build reports
(no model is refitted, no number is typed by hand).

    python make_figures.py   -> figures/*.png (600 dpi)

Every figure is drawn at its printed size (3.5 in for one column, 7.25 in for the full width), so the font sizes
below are the printed sizes: 8 pt or more everywhere.
"""
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
V2 = HERE.parents[1]
RES = V2 / "10_ML_DL_AI_Models" / "Results"
SNAP = V2 / "05_Flatten_Gold_Dataset" / "Final_Datasets"
OUT = HERE / "figures"; OUT.mkdir(exist_ok=True)
BLUE, ORANGE, GRAY, INK, INK2, GRID = "#257de0", "#f47230", "#8c8c8c", "#191919", "#555555", "#e6e6e6"
NAME = {"t_diabetes": "Diabetes-range HbA1c", "t_high_cholesterol": "High total cholesterol", "t_low_hdl": "Low HDL cholesterol",
        "t_high_bp": "Stage 2 blood pressure", "t_kidney_disease": "Sign of CKD (H1)", "t_anemia": "Anemia",
        "t_metabolic_syndrome": "Metabolic syndrome", "t_died": "Death by 2019"}
FS, FS_S = 8.5, 8                                   # printed font sizes (pt)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": FS, "axes.edgecolor": "#9e9e9e", "axes.labelcolor": INK,
                     "axes.linewidth": 0.8, "xtick.color": INK, "ytick.color": INK, "xtick.labelsize": FS_S, "ytick.labelsize": FS,
                     "axes.labelsize": FS, "axes.spines.top": False, "axes.spines.right": False, "legend.fontsize": FS_S,
                     "savefig.dpi": 600, "savefig.bbox": "tight", "savefig.pad_inches": 0.03})


def facts():
    """Numbers shown in Fig. 1, each read from the file that records it."""
    rep = (V2 / "08_Reports_About_Gold" / "SQL_Reports" / "M2_cycle_build_report.md").read_text(encoding="utf-8")
    row = lambda label: re.search(rf"\| {label} \| ([^|]+) \| ([^|]+) \|", rep).groups()
    cmp = pd.read_csv(V2 / "15_Reproducibility_And_Documentation" / "Reproduction_Scripts" / "compare_with_v1.csv")
    code = (V2 / "10_ML_DL_AI_Models" / "Evaluation" / "study_a.py").read_text(encoding="utf-8")
    tests = (V2 / "15_Reproducibility_And_Documentation" / "Tests" / "test_rhythm_features.py").read_text(encoding="utf-8")
    return {"silver": [s.strip() for s in row("Silver quality gates passed")], "gold": [s.strip() for s in row("Gold quality gates passed")],
            "codebook": [s.strip() for s in row("CDC codebook lines reproduced")],
            "same": f"{int(cmp.result.isin(['identical', 'same bytes']).sum())} / {len(cmp)}",
            "boot": f"{int(re.search(r'BOOT_SEED, B = \d+, \d+, (\d+)', code).group(1)):,}",
            "tests": len(re.findall(r"^def test_", tests, re.M)),
            "n_tr": f"{len(pd.read_csv(SNAP / 'study_a_2013_2014.csv')):,}", "n_te": f"{len(pd.read_csv(SNAP / 'study_a_2011_2012.csv')):,}"}


def design():
    """Fig. 1: what was built, what was frozen, and in which order the test cycle was scored."""
    f = facts()
    fig, ax = plt.subplots(figsize=(7.25, 3.4)); ax.set_xlim(0, 100); ax.set_ylim(0, 47); ax.axis("off")

    def box(x, y, w, h, title, lines, edge=INK2, lw=1.0, fill="white"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2", fc=fill, ec=edge, lw=lw))
        ax.text(x + w / 2, y + h - 1.3, title, ha="center", va="top", fontsize=FS, color=INK, weight="bold")
        ax.text(x + w / 2, y + h - 4.6, "\n".join(lines), ha="center", va="top", fontsize=FS_S, color=INK2, linespacing=1.3)

    def arrow(x0, y0, x1, y1):
        ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="-|>,head_length=0.5,head_width=0.25", color=INK2, lw=1.0,
                                                            shrinkA=0, shrinkB=0))

    W, H = 34, 13
    gates = lambda k: f"Quality gates {f['silver'][k].replace(' ', '')} and {f['gold'][k].replace(' ', '')}"
    box(0, 34, W, H, "NHANES 2013–2014", ["Training cycle", gates(0), f"Same as 1.0 in {f['same'].replace(' ', '')} checks"])
    box(0, 17, W, H, "Minute step counts", ["PhysioNet, 1,440 minutes/day", "One frozen code module", f"12 features, {f['tests']} unit tests"])
    box(0, 0, W, H, "NHANES 2011–2012", ["Test cycle, same SQL code", gates(1), f"Codebook counts {f['codebook'][1].replace(' ', '')}"])
    box(41, 34, 26, H, "Training set", [f"{f['n_tr']} adults, 20–79 y", "Models fitted here only", "Logistic and XGBoost"])
    box(41, 0, 26, H, "Test set", [f"{f['n_te']} adults, 20–79 y", "Never used for fitting", "Scored once"], edge=BLUE, lw=1.4)
    box(74, 15.5, 26, 16, "One scoring run", ["AUC change, M3 − M1", f"{f['boot']} paired bootstraps", "Holm correction",
                                              "Results locked by hash"], edge=BLUE, lw=1.4)
    arrow(W, 40.5, 41, 40.5); arrow(W, 6.5, 41, 6.5)
    arrow(W, 26, 41, 36); arrow(W, 21, 41, 11)
    arrow(67, 40.5, 74, 29); arrow(67, 6.5, 74, 18)
    fig.savefig(OUT / "design.png", facecolor="white"); plt.close(fig)


def distributions():
    """Fig. 2: the rhythm features have the same distribution in both cycles."""
    a = pd.read_csv(SNAP / "study_a_2013_2014.csv"); b = pd.read_csv(SNAP / "study_a_2011_2012.csv")
    spec = [("RA", "Relative amplitude", (0.4, 1.0)), ("IS", "Interdaily stability", (0, 1)),
            ("IV", "Intradaily variability", (0, 2.0)), ("peak30", "Peak-30 cadence, steps/min", (0, 140))]
    fig, axs = plt.subplots(1, 4, figsize=(7.25, 2.15))
    for i, (ax, (c, lab, rng)) in enumerate(zip(axs, spec)):
        bins = np.linspace(*rng, 31)
        ax.hist(a[c].clip(*rng), bins=bins, weights=np.full(len(a), 1 / len(a)), histtype="step", color=GRAY, lw=1.5, label="2013–2014 training")
        ax.hist(b[c].clip(*rng), bins=bins, weights=np.full(len(b), 1 / len(b)), histtype="step", color=BLUE, lw=1.5, label="2011–2012 test")
        ax.set_title(lab, fontsize=FS, color=INK, loc="left", pad=4)
        ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0)); ax.locator_params(axis="y", nbins=3)
        if i == 0:
            ax.set_ylabel("Share of adults per bin")
    h, l = axs[0].get_legend_handles_labels()
    h = [Line2D([], [], color=x.get_edgecolor(), lw=2) for x in h]
    fig.legend(h, l, loc="upper center", ncol=2, frameon=False, fontsize=FS, bbox_to_anchor=(0.5, 1.1))
    fig.tight_layout(w_pad=1.6); fig.savefig(OUT / "distributions.png", facecolor="white"); plt.close(fig)


def ladder():
    """Fig. 3: test-cycle AUC with age and sex (M0), plus body measures (M1), plus rhythm (M3)."""
    m = pd.read_csv(RES / "study_a" / "metrics.csv"); m = m[m.model == "logistic"]
    p = m.pivot(index="outcome", columns="block", values="auc").loc[list(NAME)[::-1]]
    fig, ax = plt.subplots(figsize=(3.5, 3.4))
    y = np.arange(len(p))
    for col, c, mk, lab, ms, off in (("M0", GRAY, "D", "M0: age, sex", 5, 0.22), ("M1", BLUE, "o", "M1: + BMI, waist", 6, 0),
                                     ("M3", ORANGE, "s", "M3: M1 + rhythm", 5.5, -0.22)):
        ax.plot(p[col], y + off, mk, color=c, ms=ms, mew=0.8, mec="white", label=lab, zorder=3)
    ax.set_yticks(y); ax.set_yticklabels([NAME[o] for o in p.index])
    ax.set_xlim(0.5, 0.9); ax.set_xticks([0.5, 0.6, 0.7, 0.8, 0.9]); ax.set_xlabel("ROC-AUC on the 2011–2012 test cycle")
    ax.set_ylim(-0.6, len(p) - 0.4)
    ax.grid(axis="x", color=GRID, lw=0.7); ax.set_axisbelow(True)
    fig.legend(loc="upper center", ncol=3, frameon=False, fontsize=FS_S - 0.5, handletextpad=0.2, columnspacing=0.9,
               bbox_to_anchor=(0.55, 1.06))
    fig.tight_layout(); fig.savefig(OUT / "ladder.png", facecolor="white"); plt.close(fig)


def forest():
    """Fig. 4: M3 - M1 for every outcome, internal estimate next to the one-shot test."""
    rows = []
    for tag, folder in (("internal", "study_a_dryrun"), ("test", "study_a")):
        c = pd.read_csv(RES / folder / "contrasts.csv"); rows.append(c[(c.model == "logistic") & (c.contrast == "M3 - M1")].assign(run=tag))
    d = pd.concat(rows); order = list(NAME)[::-1]
    fig, ax = plt.subplots(figsize=(3.5, 3.5))
    ax.axvline(0, color=INK, lw=0.9)
    for tag, col, mk, off, lab in (("internal", GRAY, "s", 0.17, "2013–2014 internal (5-fold)"), ("test", BLUE, "o", -0.17, "2011–2012 one-shot test")):
        s = d[d.run == tag].set_index("outcome").loc[order]
        yy = np.arange(len(order)) + off
        ax.hlines(yy, s.ci_lo, s.ci_hi, color=col, lw=1.8)
        ax.plot(s.delta_auc, yy, mk, ms=5.5, color=col, mec="white", mew=0.8, label=lab, zorder=3)
    ax.set_yticks(range(len(order))); ax.set_yticklabels([NAME[o] for o in order])
    ax.get_yticklabels()[order.index("t_kidney_disease")].set_weight("bold")
    ax.set_xlabel("AUC change, M3 − M1"); ax.set_xlim(-0.035, 0.04); ax.set_xticks([-0.02, 0, 0.02, 0.04]); ax.set_ylim(-0.6, len(order) - 0.4)
    ax.grid(axis="x", color=GRID, lw=0.7); ax.set_axisbelow(True)
    fig.legend(loc="upper center", ncol=1, frameon=False, fontsize=FS_S, bbox_to_anchor=(0.6, 1.09), handletextpad=0.3)
    fig.tight_layout(); fig.savefig(OUT / "forest.png", facecolor="white"); plt.close(fig)


def dca():
    """Fig. 5: decision curve for a sign of CKD in the test cycle."""
    d = pd.read_csv(RES / "study_a" / "decision_curves.csv"); d = d[d.outcome == "t_kidney_disease"]
    fig, ax = plt.subplots(figsize=(3.5, 2.6))
    ax.plot(d.threshold, d.net_benefit_M3, color=ORANGE, lw=1.8, label="M3: M1 + rhythm")
    ax.plot(d.threshold, d.net_benefit_M1, color=BLUE, lw=1.8, label="M1: age, sex, BMI, waist")
    ax.plot(d.threshold, d.treat_all, color=GRAY, lw=1.5, ls="--", label="Test everyone")
    ax.axhline(0, color=INK, lw=0.9, label="Test no one")
    ax.set_xlim(d.threshold.min(), d.threshold.max()); ax.set_ylim(-0.02, max(d.treat_all.max(), d.net_benefit_M3.max()) + 0.005)
    ax.set_xlabel("Risk threshold for a kidney test"); ax.set_ylabel("Net benefit")
    ax.grid(color=GRID, lw=0.7); ax.set_axisbelow(True)
    ax.legend(loc="upper right", frameon=False, fontsize=FS_S, handlelength=1.8)
    fig.tight_layout(); fig.savefig(OUT / "dca.png", facecolor="white"); plt.close(fig)


design(); distributions(); ladder(); forest(); dca()
print("wrote", *sorted(p.name for p in OUT.glob("*.png")))
