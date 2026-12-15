"""Build the Study A manuscript (IEEE two-column Word file) and its companion files from manuscript.md.

    python build_paper.py      (Anaconda Python; needs the pb2_h and pb2_g databases, the Study A result files and Node)

Every number in the text and the tables is read here from the locked result files of
10_ML_DL_AI_Models/Results/study_a (the one-shot 2011-12 test), study_a_dryrun (2013-14 out-of-fold),
the two analysis snapshots and the two warehouse databases. Nothing is typed in by hand.
Outputs:
    ../IEEE_Word/PulseBridge2_StudyA_Manuscript.docx   (then make_pdf.ps1 writes ../PDF/...pdf through Word)
    ../Supplementary_Material/PulseBridge2_StudyA_Tables.xlsx      one sheet per table
    ../Supplementary_Material/PulseBridge2_StudyA_Figures_PNG.zip  every figure, 300 dpi
"""
import json, re, shutil, subprocess, sys, warnings, zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pyodbc
from PIL import Image

warnings.filterwarnings("ignore")
SRC = Path(__file__).resolve().parent
V2 = SRC.parents[1]
RES = V2 / "10_ML_DL_AI_Models" / "Results"
SNAP = V2 / "05_Flatten_Gold_Dataset" / "Final_Datasets"
BUILD = SRC / "build"; BUILD.mkdir(exist_ok=True)
WORD, SUPP = SRC.parent / "IEEE_Word", SRC.parent / "Supplementary_Material"
REFS = json.loads((SRC / "refs.json").read_text(encoding="utf8"))
TEAM = V2.parent / "team" / "PulseBridge_Students.xlsx"          # outside git: personal data

LOCK = json.loads((RES / "study_a" / "RESULTS_LOCK").read_text(encoding="utf8"))
MT = pd.read_csv(RES / "study_a" / "metrics.csv")
CT = pd.read_csv(RES / "study_a" / "contrasts.csv")
MD = pd.read_csv(RES / "study_a_dryrun" / "metrics.csv")
CD = pd.read_csv(RES / "study_a_dryrun" / "contrasts.csv")
DC = pd.read_csv(RES / "study_a" / "decision_curves.csv")
SG = pd.read_csv(RES / "study_a" / "subgroups.csv")
FL = pd.read_csv(RES / "study_a" / "flow.csv")
A = pd.read_csv(SNAP / "study_a_2013_2014.csv")
B = pd.read_csv(SNAP / "study_a_2011_2012.csv")

OUTC = ["t_diabetes", "t_high_cholesterol", "t_low_hdl", "t_high_bp", "t_kidney_disease", "t_anemia", "t_metabolic_syndrome", "t_died"]
NAME = {"t_diabetes": "Diabetes-range HbA1c", "t_high_cholesterol": "High total cholesterol", "t_low_hdl": "Low HDL cholesterol",
        "t_high_bp": "Stage 2 blood pressure", "t_kidney_disease": "Sign of CKD", "t_anemia": "Anemia",
        "t_metabolic_syndrome": "Metabolic syndrome", "t_died": "Death by 2019"}
RULE = {"t_diabetes": "HbA1c ≥ 6.5 % [@ada2024]", "t_high_cholesterol": "Total cholesterol ≥ 240 mg/dL [@ncep2002]",
        "t_low_hdl": "HDL < 40 (men) or < 50 mg/dL (women) [@grundy2005]", "t_high_bp": "Mean BP ≥ 140/90 mmHg [@whelton2018]",
        "t_kidney_disease": "eGFR < 60 [@inker2021] or ACR ≥ 30 mg/g [@kdigo2013]", "t_anemia": "Hb < 13 (men) or < 12 g/dL (women) [@who2011]",
        "t_metabolic_syndrome": "≥ 3 of 5 criteria [@grundy2005]", "t_died": "Any death to 31 Dec 2019 [@nchs2019]"}
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV"]
WIDE = {"related", "auc", "contrasts", "calib", "design", "distributions"}
UNNUMBERED = {"Data and Code Availability", "Declarations", "References"}

f3 = lambda x: f"{x:.3f}"
s3 = lambda x: f"{x:+.3f}".replace("-", "−")
f0 = lambda x: f"{int(round(x)):,}"
m3 = lambda x: f"{x:.3f}".replace("-", "−")


def ci(r):
    return f"{s3(r.delta_auc)} [{s3(r.ci_lo)}, {s3(r.ci_hi)}]"


def pv(x):
    return "<0.001" if x < 0.001 else f"{x:.3f}" if x < 0.1 else f"{x:.2f}"


def get(df, **kw):
    q = df
    for k, v in kw.items():
        q = q[q[k] == v]
    assert len(q) == 1, kw
    return q.iloc[0]


def auc(o, b, model="logistic", df=None):
    return get(MT if df is None else df, outcome=o, block=b, model=model).auc


def con(o, c, model="logistic", df=None):
    return get(CT if df is None else df, outcome=o, contrast=c, model=model)


# ---------------------------------------------------------------- warehouse facts
def warehouse():
    out = {}
    for db, cyc in (("pb2_h", "h"), ("pb2_g", "g")):
        cn = pyodbc.connect(f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER=localhost\\SQLEXPRESS;DATABASE={db};Trusted_Connection=yes")
        q = lambda s: pd.read_sql(s, cn)
        rows = q("""SELECT s.name sch, SUM(p.rows) n FROM sys.tables t JOIN sys.schemas s ON s.schema_id=t.schema_id
                    JOIN sys.partitions p ON p.object_id=t.object_id AND p.index_id IN (0,1) GROUP BY s.name""").set_index("sch").n
        g = q("""SELECT layer, LEFT(gate_id, 1) fam, COUNT(DISTINCT CONCAT(gate_id, '|', check_text)) checks,
                        COUNT(DISTINCT CASE WHEN passed = 1 THEN CONCAT(gate_id, '|', check_text) END) ok
                 FROM audit.quality_gate GROUP BY layer, LEFT(gate_id, 1)""").set_index("fam")
        gate = lambda f: f"{g.loc[f, 'ok']} / {g.loc[f, 'checks']}"
        pc = q("SELECT COUNT(*) n, SUM(CAST(matched AS int)) m FROM audit.publisher_check")
        out[cyc] = {
            "bronze": rows["bronze"], "silver": rows["silver"], "gold": rows["gold"],
            "persons": q("SELECT COUNT(*) n FROM silver.person WHERE dataset = 'NHANES' AND age BETWEEN 20 AND 79").n[0],
            "rhythm": q("SELECT COUNT(*) n FROM gold.person_rhythm").n[0],
            "ml": q("SELECT COUNT(*) n FROM gold.vw_ml_features").n[0],
            "study": q("SELECT COUNT(*) n FROM gold.vw_study_a").n[0],
            "silver_gates": gate("S"), "gold_gates": gate("G"), "rhythm_gates": gate("R"),
            "codebook": f"{pc.m[0]} / {pc.n[0]}",
        }
        cn.close()
    return out


W = warehouse()
assert W["h"]["study"] == len(A) and W["g"]["study"] == len(B), "snapshots differ from the warehouse views"


# ---------------------------------------------------------------- numbers used in the text
def numbers():
    h1 = con("t_kidney_disease", "M3 - M1")
    hd = con("t_kidney_disease", "M3 - M1", df=CD)
    d21, d31 = con("t_diabetes", "M2 - M1"), con("t_diabetes", "M3 - M1")
    lg = CT[CT.model == "logistic"]
    m31 = lg[lg.contrast == "M3 - M1"]
    xg = CT[CT.model == "xgboost"]
    xchol = con("t_high_cholesterol", "M2 - M1", "xgboost")
    ckd_p = con("t_kidney_disease", "M3+ - M2"); died_p = con("t_died", "M3+ - M2"); died31 = con("t_died", "M3 - M1")
    dk = DC[(DC.outcome == "t_kidney_disease") & DC.threshold.between(0.10, 0.30)]
    nbd = (dk.net_benefit_M3 - dk.net_benefit_M1)
    m1 = MT[(MT.model == "logistic") & (MT.block == "M1")].set_index("outcome")
    fk = FL.set_index("outcome")
    sk = SG[(SG.outcome == "t_kidney_disease") & (SG.group == "age band")]
    sk = sk.auc_M3 - sk.auc_M1
    s1 = MT[(MT.model == "logistic") & MT.block.isin(["M1", "M3"])].pivot(index="outcome", columns="block", values="cal_slope")
    sl = (s1.M3 - s1.M1).abs()
    dk2 = DC[DC.outcome == "t_kidney_disease"].sort_values("threshold")
    above = dk2[(dk2.net_benefit_M1 > dk2.treat_all) & (dk2.net_benefit_M3 > dk2.treat_all)]
    smds = [abs(smd(A[c], B[c])) for c in ["male", "age", "bmi", "waist_cm", "avg_steps", "n_days", "peak30", "active_min", "IS", "IV", "RA"] + OUTC]
    assert max(smds) < 0.1, "the text says every SMD is below 0.1"
    N = {
        "n_train": f0(len(A)), "n_test": f0(len(B)),
        "hdl_lift": f"{auc('t_low_hdl', 'M1') - auc('t_low_hdl', 'M0'):.2f}", "mets_lift": f"{auc('t_metabolic_syndrome', 'M1') - auc('t_metabolic_syndrome', 'M0'):.2f}",
        "sub_lo": s3(sk.min()), "sub_hi": s3(sk.max()),
        "slope_chg": f"{sl.max():.2f}", "slope_chg_o": NAME[sl.idxmax()].lower(),
        "dca_cross": f"{100 * above.threshold.iloc[0]:.0f}",
        "died_m0": f3(auc("t_died", "M0")), "died_m3": f3(auc("t_died", "M3")), "died_events": f0(FL.set_index("outcome").loc["t_died", "test_events"]),
        "h1": ci(h1), "h1_d": s3(h1.delta_auc), "h1_lo": s3(h1.ci_lo), "h1_hi": s3(h1.ci_hi), "h1_p": pv(h1.p_boot), "h1_holm": pv(h1.p_holm),
        "h1_dry": ci(hd), "h1_dry_d": s3(hd.delta_auc),
        "h2a": ci(d21), "h2b": ci(d31),
        "ckd_m1": f3(auc("t_kidney_disease", "M1")), "ckd_m3": f3(auc("t_kidney_disease", "M3")),
        "dia_m0": f3(auc("t_diabetes", "M0")), "dia_m1": f3(auc("t_diabetes", "M1")), "dia_m3": f3(auc("t_diabetes", "M3")),
        "dia_f": f3(auc("t_diabetes", "F")),
        "dia_m1_dry": f3(auc("t_diabetes", "M1", df=MD)), "mets_m1_dry": f3(auc("t_metabolic_syndrome", "M1", df=MD)),
        "mets_m1": f3(auc("t_metabolic_syndrome", "M1")), "hdl_m0": f3(auc("t_low_hdl", "M0")), "hdl_m1": f3(auc("t_low_hdl", "M1")),
        "mets_m0": f3(auc("t_metabolic_syndrome", "M0")),
        "ckd_m1_dry": f3(auc("t_kidney_disease", "M1", df=MD)),
        "max_hi": s3(m31.ci_hi.max()), "max_hi_o": NAME[m31.loc[m31.ci_hi.idxmax(), "outcome"]].lower(),
        "n_holm": str(int((lg.p_holm < 0.05).sum())), "n_lg": str(len(lg)),
        "xchol": ci(xchol), "xchol_holm": pv(xchol.p_holm), "xchol_lg": ci(con("t_high_cholesterol", "M2 - M1")),
        "xg_n": str(len(xg)), "xg_holm": ["none", "one", "two", "three"][int((xg.p_holm < 0.05).sum())],
        "ckd_plus": ci(ckd_p), "ckd_plus_p": pv(ckd_p.p_boot), "ckd_plus_holm": pv(ckd_p.p_holm),
        "died_plus": ci(died_p), "died_plus_p": pv(died_p.p_boot), "died_plus_holm": pv(died_p.p_holm), "died31": ci(died31),
        "nb_max": f"{nbd.max():.3f}", "nb_per1000": f0(1000 * nbd.max()),
        "slope_lo": f"{m1.cal_slope.min():.2f}", "slope_hi": f"{m1.cal_slope.max():.2f}",
        "slope_lo_o": NAME[m1.cal_slope.idxmin()].lower(), "slope_hi_o": NAME[m1.cal_slope.idxmax()].lower(),
        "dia_citl": f"{m1.loc['t_diabetes', 'cal_intercept']:.3f}", "dia_slope": f"{m1.loc['t_diabetes', 'cal_slope']:.2f}",
        "ckd_slope": f"{m1.loc['t_kidney_disease', 'cal_slope']:.2f}",
        "chol_prev_tr": f"{100 * fk.loc['t_high_cholesterol', 'train_weighted_prev']:.1f}", "chol_prev_te": f"{100 * fk.loc['t_high_cholesterol', 'test_weighted_prev']:.1f}",
        "ckd_events": f0(fk.loc["t_kidney_disease", "test_events"]), "ckd_n": f0(fk.loc["t_kidney_disease", "test_n"]),
        "dia_events": f0(fk.loc["t_diabetes", "test_events"]),
        "persons_h": f0(W["h"]["persons"]), "persons_g": f0(W["g"]["persons"]), "rhythm_h": f0(W["h"]["rhythm"]), "rhythm_g": f0(W["g"]["rhythm"]),
        "codebook_g": W["g"]["codebook"], "codebook_h": W["h"]["codebook"],
        "script_sha": LOCK["script_sha256"][:12], "protocol_commit": LOCK["protocol_commit"], "run_at": LOCK["run_at"][:10],
        "seeds": "20261214",
    }
    return N


# ---------------------------------------------------------------- tables
def c(*keys):
    return f"[@{'; '.join(keys)}]"


def t_related():
    h = ["Study", "Data", "Wrist or activity features", "Outcome", "Reported result", "Added value over body measures tested?", "Validation"]
    r = [
        [c("cichosz2025"), "NHANES 2011–14, 7,532 adults", "Activity-monitor features and age (XGBoost)", "HbA1c ≥ 6.5 %",
         "AUC 0.74 activity only; 0.79 with age", "No", "Test split of the same cycles"],
        [c("xu2022igt"), "NHANES 2011–14, 2,760 adults without diabetes", "Nonparametric rhythm (RA, IV)", "Impaired glucose tolerance",
         "OR 0.75 per RA quantile", "No", "Association only"],
        [c("xu2022mort"), "NHANES 2011–14, 7,252 adults", "Nonparametric rhythm (RA)", "Death to 2019", "HR 0.61–0.79 by RA quartile",
         "No", "Association only"],
        [c("lee2020"), "Framingham Offspring, 1,268 adults", "Hip accelerometer activity time", "CKD", "OR 0.86 per 30 min/day of activity",
         "No", "Association only"],
        [c("master2022"), "All of Us, 6,042 Fitbit users", "Daily steps over years", "Chronic disease incidence", "Lower risk with more steps",
         "No", "Association only"],
        [c("smirnova2020"), "NHANES 2003–06, 2,978 adults 50–85 y, hip device", "20 activity measures", "5-year death",
         "AUC 0.798 without, 0.838 with activity", "Over 9 established predictors", "10-fold CV, forward selection"],
        ["This study", "NHANES 2013–14 → 2011–12, {{N:n_train}} → {{N:n_test}} adults", "12 rhythm and intensity features (wrist, minute steps)",
         "8 check-up outcomes and death", "ΔAUC over age, sex, BMI, waist", "Yes: the baseline", "Pre-registered one-shot, independent cycle"],
    ]
    return h, r, [9, 16, 17, 13, 16, 11, 14]


def t_path():
    h = ["Step", "2013–14 (training)", "2011–12 (test)"]
    H, G = W["h"], W["g"]
    r = [["Bronze / Silver / Gold rows", f"{f0(H['bronze'])} / {f0(H['silver'])} / {f0(H['gold'])}", f"{f0(G['bronze'])} / {f0(G['silver'])} / {f0(G['gold'])}"],
         ["CDC codebook counts reproduced", H["codebook"], G["codebook"]],
         ["Silver quality gates passed", H["silver_gates"], G["silver_gates"]], ["Gold quality gates passed", H["gold_gates"], G["gold_gates"]],
         ["Rhythm gates (R1–R7) passed", H["rhythm_gates"], G["rhythm_gates"]],
         ["Adults 20–79 in silver.person", f0(H["persons"]), f0(G["persons"])],
         ["≥ 3 valid rhythm days", f0(H["rhythm"]), f0(G["rhythm"])],
         ["≥ 3 full wear days (1.0 rule)", f0(H["ml"]), f0(G["ml"])],
         ["Analysis set (both rules)", f0(H["study"]), f0(G["study"])]]
    return h, r, [16, 11, 11]


def t_features():
    h = ["Feature", "Definition (per person, over valid days)"]
    r = [["peak30, peak1", "Mean of the 30 highest minutes; highest minute (steps/min)"],
         ["min_100", "Minutes per day with ≥ 100 steps"],
         ["min_1_19", "Minutes per day with 1–19 steps"],
         ["active_min", "Minutes per day with any step"],
         ["IS", "Interdaily stability of the hourly profile, Eq. (1)"],
         ["IV", "Intradaily variability, Eq. (2)"],
         ["RA", "(M10 − L5) / (M10 + L5) of the mean day"],
         ["M10_start, L5_start", "Clock hour starting the most active 10 h and least active 5 h"],
         ["first_step_hour_sd", "SD across days of the first hour with a step"],
         ["day_profile_corr", "Mean correlation between the hourly profiles of two days"]]
    return h, r, [8, 22]


def t_blocks():
    h = ["Block", "Predictors"]
    r = [["M0", "Age, sex"], ["M1", "M0 + BMI, waist"], ["M2", "M1 + 1.0 watch block: mean steps, mean sleep hours, SD of steps, weekend ratio, minimum steps"],
         ["M3", "M1 + the 12 rhythm features"], ["M3+", "M2 + the 12 rhythm features"], ["M5", "M3 + number of valid days"],
         ["F (sensitivity)", "M1 + 1.0 food block (energy, sodium, fiber, saturated fat, sugar, carbohydrate and protein share)"]]
    return h, r, [6, 24]


def t_outcomes():
    h = ["Outcome", "Rule", "Test n (events)"]
    fk = FL.set_index("outcome")
    r = [[NAME[o], RULE[o], f"{f0(fk.loc[o, 'test_n'])} ({f0(fk.loc[o, 'test_events'])})"] for o in OUTC]
    return h, r, [10, 15, 8]


def smd(a, b):
    s = np.sqrt((a.var() + b.var()) / 2)
    return (b.mean() - a.mean()) / s if s else 0


def t_cohort():
    h = ["Characteristic", "2013–14 (n = {{N:n_train}})", "2011–12 (n = {{N:n_test}})", "SMD"]
    rows = [("Age, years", "age"), ("BMI, kg/m²", "bmi"), ("Waist, cm", "waist_cm"), ("Mean steps per day", "avg_steps"),
            ("Valid days", "n_days"), ("Peak-30 cadence, steps/min", "peak30"), ("Active minutes per day", "active_min"),
            ("Interdaily stability (IS)", "IS"), ("Intradaily variability (IV)", "IV"), ("Relative amplitude (RA)", "RA")]
    r = [["Men, %", f"{100 * A.male.mean():.1f}", f"{100 * B.male.mean():.1f}", m3(smd(A.male, B.male))]]
    for lab, col in rows:
        a, b = A[col].dropna(), B[col].dropna()
        dig = 0 if a.mean() > 100 else 1 if a.mean() > 5 else 2
        fm = lambda x, s: f"{x:,.{dig}f} ({s:,.{dig}f})"
        r.append([lab + ", mean (SD)", fm(a.mean(), a.std()), fm(b.mean(), b.std()), m3(smd(a, b))])
    for o in OUTC:
        a, b = A[o].dropna(), B[o].dropna()
        r.append([NAME[o] + ", %", f"{100 * a.mean():.1f}", f"{100 * b.mean():.1f}", m3(smd(a, b))])
    return h, r, [16, 10, 10, 5]


def t_auc():
    h = ["Outcome", "M0", "M1", "M2", "M3", "M3+", "M5", "F", "XGB M1", "XGB M3", "M1 internal"]
    r = []
    for o in OUTC:
        r.append([NAME[o]] + [f3(auc(o, b)) for b in ["M0", "M1", "M2", "M3", "M3+", "M5", "F"]] +
                 [f3(auc(o, "M1", "xgboost")), f3(auc(o, "M3", "xgboost")), f3(auc(o, "M1", df=MD))])
    return h, r, [15, 6, 6, 6, 6, 6, 6, 6, 7, 7, 8]


def t_hyp():
    h = ["Hypothesis", "Contrast", "ΔAUC [95 % CI]", "Verdict"]
    r = [["H1 (primary)", "CKD, M3 − M1", "{{N:h1}}", "Not confirmed"],
         ["H2", "Diabetes, M2 − M1", "{{N:h2a}}", "1.0 null replicated"],
         ["H2", "Diabetes, M3 − M1", "{{N:h2b}}", "1.0 null replicated"]]
    assert LOCK["H1"]["result"] == "NOT CONFIRMED" and LOCK["H2"]["result"] == "1.0 NULL REPLICATED"
    return h, r, [6, 10, 14, 9]


def t_contrasts():
    h = ["Outcome", "M2 − M1", "M3 − M1", "M3+ − M2", "M5 − M3"]
    r = []
    for o in OUTC:
        row = [NAME[o]]
        for cc in ["M2 - M1", "M3 - M1", "M3+ - M2", "M5 - M3"]:
            x = con(o, cc)
            row.append(f"{ci(x)}; {pv(x.p_holm)}")
        r.append(row)
    return h, r, [12, 15, 15, 15, 15]


def t_calib():
    h = ["Outcome", "Block", "PR-AUC", "Brier", "CITL", "Slope", "MCC", "Sens.", "Spec.", "Weighted AUC"]
    r = []
    for o in OUTC:
        for b in ["M1", "M3"]:
            x = get(MT, outcome=o, block=b, model="logistic")
            r.append([NAME[o] if b == "M1" else "", b, f3(x.pr_auc), f3(x.brier), m3(x.cal_intercept), f"{x.cal_slope:.2f}", f3(x.mcc),
                      f3(x.sensitivity), f3(x.specificity), f3(x.auc_weighted)])
    return h, r, [14, 5, 6, 6, 6, 6, 6, 6, 6, 7]


def t_subgroups():
    h = ["Subgroup", "CKD n (events)", "CKD M1 / M3", "Diabetes M1 / M3"]
    r = []
    for g in ["sex", "age band"]:
        for lv in SG[(SG.group == g) & (SG.outcome == "t_kidney_disease")].level:
            k = get(SG, outcome="t_kidney_disease", group=g, level=lv); d = get(SG, outcome="t_diabetes", group=g, level=lv)
            fm = lambda x: "—" if pd.isna(x.auc_M1) else f"{x.auc_M1:.3f} / {x.auc_M3:.3f}"
            r.append([f"{lv.capitalize()}", f"{f0(k.n)} ({f0(k.events)})", fm(k), fm(d)])
    return h, r, [8, 9, 9, 9]


TABLES = {k[2:]: v for k, v in list(globals().items()) if k.startswith("t_")}


# ---------------------------------------------------------------- citations, numbered by first use
def order_refs(md):
    seen = []
    for k in re.findall(r"\[@([^\]]+)\]", md):
        for key in [s.strip().lstrip("@") for s in k.split(";")]:
            if key not in REFS:
                raise SystemExit(f"citation not in the bibliography: {key}")
            if key not in seen:
                seen.append(key)
    unused = set(REFS) - set(seen)
    if unused:
        print("note: references not cited and left out:", sorted(unused))
    return {k: i + 1 for i, k in enumerate(seen)}


def cite(keys, NUM):
    nums = sorted({NUM[k] for k in keys})
    out, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        out += [f"[{nums[i]}]–[{nums[j]}]"] if j - i >= 2 else [f"[{n}]" for n in nums[i:j + 1]]
        i = j + 1
    return ", ".join(out)


def resolve(text, N, labels, NUM):
    text = re.sub(r"\{\{N:([a-z_0-9]+)\}\}", lambda m: N[m.group(1)], text)
    for k in re.findall(r"\[@([^\]]+)\]", text):
        text = text.replace(f"[@{k}]", cite([s.strip().lstrip("@") for s in k.split(";")], NUM))
    text = re.sub(r"\{\{T:([a-z]+)\}\}", lambda m: f"Table {labels['T'][m.group(1)]}", text)
    text = re.sub(r"\{\{F:([a-z]+)\}\}", lambda m: f"Fig. {labels['F'][m.group(1)]}", text)
    if "{{" in text:
        raise SystemExit("unresolved directive: " + text[text.index("{{"):][:80])
    return text


def runs(text):
    out = []
    for p in re.split(r"(\*\*[^*]+\*\*|_\{[^}]+\})", text):
        if p.startswith("**"):
            out.append({"t": p[2:-2], "b": True})
        elif p.startswith("_{"):
            out.append({"t": p[2:-1], "sub": True})
        elif p:
            out.append({"t": p})
    return out


def eq_runs(text):
    out = []
    for p in re.split(r"(\^\{[^}]*\}|_\{[^}]*\})", text):
        if p.startswith("^{"):
            out.append({"t": p[2:-1], "sup": True})
        elif p.startswith("_{"):
            out.append({"t": p[2:-1], "sub": True})
        elif p:
            out.append({"t": p})
    return out


def team_meta(meta):
    """Author line from the students file once names are filled in (the supervisor placeholder is kept)."""
    if not TEAM.exists():
        return {}
    from openpyxl import load_workbook
    ws = load_workbook(TEAM).active
    head = [c.value for c in ws[2]]
    rows = [dict(zip(head, r)) for r in ws.iter_rows(min_row=3, values_only=True)]
    rows = [r for r in rows if r.get("First name (English)") and r.get("Last name (English)")]
    if not rows:
        return {}
    rows.sort(key=lambda r: str(r.get("Role (Leader / Member)", "")).lower() != "leader")
    def name(r):                                   # IEEE style: first name, middle initials, last name
        parts = (r.get("Full name (English)") or f'{r["First name (English)"]} {r["Last name (English)"]}').split()
        return " ".join([parts[0], *[p[0] + "." for p in parts[1:-1]], parts[-1]]) if len(parts) > 2 else " ".join(parts)
    keep = [a.strip() for a in meta.get("AUTHORS", "").split(",") if not a.strip().startswith("[Author")]
    lead = rows[0]
    return {"AUTHORS": ", ".join([f"{name(r)}¹" for r in rows] + keep),
            "CORRESPONDING": f"Corresponding author: {lead.get('University e-mail') or '[university e-mail]'}"}


def build():
    md = (SRC / "manuscript.md").read_text(encoding="utf8")
    N = numbers()
    tabs = re.findall(r"\{\{TAB:([a-z]+)\|", md)
    figs = re.findall(r"\{\{FIG:([a-z]+)\|", md)
    labels = {"T": {t: ROMAN[i] for i, t in enumerate(tabs)}, "F": {f: i + 1 for i, f in enumerate(figs)}}
    # tables carry citations too: render them first so numbering follows the order of first use in the whole paper
    table_cache = {t: TABLES[t]() for t in tabs}
    full = md
    for t in tabs:
        full = full.replace(f"{{{{TAB:{t}|", f"{{{{TAB:{t}|" + " ".join(" ".join(map(str, row)) for row in table_cache[t][1]) + " ", 1)
    NUM = order_refs(full)
    sec = {"h1": 0, "h2": 0}
    after_abstract = False
    meta, blocks, built_tables, fig_files = {}, [], [], []
    for para in re.split(r"\n\s*\n", md.strip()):
        para = para.strip()
        if para.startswith("% "):
            for line in para.splitlines():
                k, v = line[2:].split(":", 1); meta[k.strip()] = v.strip()
            meta.update(team_meta(meta))
            continue
        if para.startswith("{{FIG:"):
            fid, path, cap = re.match(r"\{\{FIG:([a-z]+)\|([^|]+)\|(.*)\}\}$", para, re.S).groups()
            src = SRC / path; w, h = Image.open(src).size; n = labels["F"][fid]
            dst = BUILD / f"Fig{n:02d}_{fid}.png"; shutil.copy(src, dst); fig_files.append(dst)
            blocks.append({"k": "fig", "path": str(dst), "w": w, "h": h, "n": n, "cap": runs(resolve(" ".join(cap.split()), N, labels, NUM)), "wide": fid in WIDE})
            continue
        if para.startswith("{{TAB:"):
            tid, cap = re.match(r"\{\{TAB:([a-z]+)\|(.*)\}\}$", para, re.S).groups()
            h, rows, widths = table_cache[tid]
            h = [resolve(x, N, labels, NUM) for x in h]
            rows = [[resolve(str(x), N, labels, NUM) for x in row] for row in rows]
            n = labels["T"][tid]; capt = resolve(" ".join(cap.split()), N, labels, NUM)
            built_tables.append((n, tid, capt, h, rows))
            blocks.append({"k": "table", "n": n, "cap": runs(capt), "head": h, "rows": rows, "widths": widths, "wide": tid in WIDE})
            continue
        if para.startswith("{{EQ:"):
            body, n = re.match(r"\{\{EQ:(.*)\|(\d+)\}\}$", para, re.S).groups()
            blocks.append({"k": "eq", "n": n, "lines": [eq_runs(l.strip()) for l in body.split("||")]})
            continue
        if para.startswith("### "):
            blocks.append({"k": "h2", "t": f"{chr(65 + sec['h2'])}. {para[4:]}"}); sec["h2"] += 1
            continue
        if para.startswith("## "):
            title = para[3:]
            if title == "Abstract":
                after_abstract = True; continue
            blocks.append({"k": "h1", "t": title if title in UNNUMBERED else f"{ROMAN[sec['h1']]}. {title}"})
            if title not in UNNUMBERED:
                sec["h1"] += 1
            sec["h2"] = 0
            continue
        if after_abstract:
            after_abstract = False
            blocks.append({"k": "abstract", "runs": runs(resolve(" ".join(para.splitlines()), N, labels, NUM))}); continue
        if para.startswith("**Index Terms**"):
            blocks.append({"k": "keywords", "t": para.split("—", 1)[1].strip()}); continue
        if all(l.startswith("- ") for l in para.splitlines()):
            for l in para.splitlines():
                blocks.append({"k": "bullet", "runs": runs(resolve(l[2:], N, labels, NUM))})
            continue
        blocks.append({"k": "p", "runs": runs(resolve(" ".join(para.splitlines()), N, labels, NUM))})
    refs = [f"[{n}] {REFS[k]}" for k, n in sorted(NUM.items(), key=lambda kv: kv[1])]
    spec = {"meta": meta, "blocks": blocks, "refs": refs}
    (BUILD / "spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf8")
    (BUILD / "numbers.json").write_text(json.dumps(N, ensure_ascii=False, indent=1), encoding="utf8")
    return spec, built_tables, fig_files


def write_excel(built_tables, path):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    wb = Workbook(); wb.remove(wb.active)
    for n, tid, cap, h, rows in built_tables:
        ws = wb.create_sheet(f"Table {n}")
        ws.append([f"Table {n}. {cap}"]); ws["A1"].font = Font(bold=True)
        ws.append(h)
        for cell in ws[2]:
            cell.font = Font(bold=True); cell.fill = PatternFill("solid", fgColor="D9E2F3"); cell.alignment = Alignment(wrap_text=True, vertical="top")
        for row in rows:
            ws.append(row)
        for i, col in enumerate(ws.iter_cols(min_row=2), 1):
            ws.column_dimensions[ws.cell(2, i).column_letter].width = min(max(10, max(len(str(c.value or "")) for c in col) + 2), 60)
    wb.save(path)


def main():
    WORD.mkdir(exist_ok=True); SUPP.mkdir(exist_ok=True)
    spec, built_tables, fig_files = build()
    write_excel(built_tables, SUPP / "PulseBridge2_StudyA_Tables.xlsx")
    with zipfile.ZipFile(SUPP / "PulseBridge2_StudyA_Figures_PNG.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in fig_files:
            z.write(f, f.name)
    words = sum(len(" ".join(r["t"] for r in b.get("runs", [])).split()) for b in spec["blocks"])
    print(f"{len(spec['blocks'])} blocks, {len(built_tables)} tables, {len(fig_files)} figures, {len(spec['refs'])} references, ~{words:,} words of body text")
    out = WORD / "PulseBridge2_StudyA_Manuscript.docx"
    r = subprocess.run(["node", str(SRC / "build_docx.js"), str(BUILD / "spec.json"), str(out)], cwd=SRC, capture_output=True, text=True)
    print(r.stdout, r.stderr)
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
