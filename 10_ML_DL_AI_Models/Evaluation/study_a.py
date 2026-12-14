"""Study A: does the 24-hour wrist rhythm add to age, sex, BMI and waist? Scoring exactly as pre-registered.

    python study_a.py --dry-run     # 2013-2014 only, 5-fold out-of-fold predictions stand in for the test set; never reads 2011-2012
    python study_a.py --final       # train on 2013-2014 (pb2_h), score 2011-2012 (pb2_g) ONCE, then write RESULTS_LOCK
    python study_a.py --final --post-hoc   # any later run: allowed, but every output is labelled post-hoc

Protocol: 14_Research_Protocol_And_Ethics/Research_Protocol/STUDY_A_PREREGISTRATION.md (frozen in git commit b1c8397).
Section numbers in the comments (§) point to it.
"""
import argparse, datetime, hashlib, json, sys, warnings
from pathlib import Path

import numpy as np
import pandas as pd
import pyodbc
import pyreadstat
import statsmodels.api as sm
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, matthews_corrcoef, roc_auc_score, roc_curve
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]
INBOX = ROOT.parent / "data" / "inbox" / "cdc"
SNAP = ROOT / "05_Flatten_Gold_Dataset" / "Final_Datasets"
SEED, BOOT_SEED, B = 42, 20261214, 2000                        # 1.0 seed; §7 bootstrap seed and size
PROTOCOL_COMMIT = "b1c8397"

# §5 predictor blocks (column names as in gold.vw_study_a)
BASE, BODY = ["age", "male"], ["bmi", "waist_cm"]
WATCH = ["avg_steps", "avg_sleep_hours", "steps_sd", "weekend_ratio", "min_steps"]
RHYTHM = ["peak30", "peak1", "min_100", "min_1_19", "active_min", "IS", "IV", "RA", "M10_start", "L5_start",
          "first_step_hour_sd", "day_profile_corr"]
FOOD = ["kcal_eaten", "sodium_mg", "fiber_per_1000kcal", "sat_fat_pct", "sugar_g", "carbs_pct", "protein_pct"]
BLOCKS = {"M0": BASE, "M1": BASE + BODY, "M2": BASE + BODY + WATCH, "M3": BASE + BODY + RHYTHM,
          "M3+": BASE + BODY + WATCH + RHYTHM, "M5": BASE + BODY + RHYTHM + ["n_days"], "F": BASE + BODY + FOOD}
XGB_BLOCKS = ["M1", "M2", "M3"]                                   # §6 sensitivity model
OUTCOMES = ["t_diabetes", "t_high_cholesterol", "t_low_hdl", "t_high_bp", "t_kidney_disease", "t_anemia",
            "t_metabolic_syndrome", "t_died"]                    # §4
CONTRASTS = [("M2", "M1"), ("M3", "M1"), ("M3+", "M2"), ("M5", "M3")]   # §7 secondary
RACE = {1: "Mexican American", 2: "Other Hispanic", 3: "Non-Hispanic White", 4: "Non-Hispanic Black",
        6: "Non-Hispanic Asian", 7: "Other / multiracial"}


def make(name):
    """The 1.0 pipelines, copied from warehouse/9_paper/analysis/ieee_figures.py at v1.0-frozen (§6)."""
    imp = SimpleImputer(strategy="median", add_indicator=True)
    if name == "logistic":
        return make_pipeline(imp, StandardScaler(), LogisticRegression(max_iter=3000))
    return make_pipeline(imp, XGBClassifier(n_estimators=300, max_depth=3, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8,
                                            eval_metric="logloss", random_state=SEED, n_jobs=4))


def load(db, sfx):
    cn = pyodbc.connect(rf"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER=localhost\SQLEXPRESS;DATABASE={db};Trusted_Connection=yes")
    d = pd.read_sql("SELECT * FROM gold.vw_study_a", cn)
    d["SEQN"] = d.person_id.str.replace("NHANES-", "").astype(int)
    demo, _ = pyreadstat.read_xport(str(INBOX / f"DEMO_{sfx}.XPT"), usecols=["SEQN", "RIDRETH3", "WTMEC2YR"])
    d = d.merge(demo.astype({"SEQN": int}), on="SEQN", how="left", validate="one_to_one")
    num = sorted(set(sum(BLOCKS.values(), [])))
    d[num] = d[num].astype(float)
    return d


def youden(y, p):
    fpr, tpr, thr = roc_curve(y, p)
    return float(thr[np.argmax(tpr - fpr)])


def calibration(y, p):
    lp = np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))
    slope = sm.GLM(y, sm.add_constant(lp), family=sm.families.Binomial()).fit().params[1]
    citl = sm.GLM(y, np.ones((len(y), 1)), family=sm.families.Binomial(), offset=lp).fit().params[0]
    return float(citl), float(slope)


def boot_p(d):
    """Two-sided bootstrap p-value for 'difference = 0' from the bootstrap distribution d."""
    return float(min(1.0, 2 * (min((d <= 0).sum(), (d >= 0).sum()) + 1) / (len(d) + 1)))


def holm(ps):
    ps = np.asarray(ps, float); order = np.argsort(ps); adj = np.empty_like(ps); run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i])); adj[i] = run
    return adj


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--dry-run", action="store_true"); g.add_argument("--final", action="store_true")
    ap.add_argument("--post-hoc", action="store_true")
    a = ap.parse_args()
    out = ROOT / "10_ML_DL_AI_Models" / "Results" / ("study_a" if a.final else "study_a_dryrun")
    lock = ROOT / "10_ML_DL_AI_Models" / "Results" / "study_a" / "RESULTS_LOCK"
    if a.final and lock.exists() and not a.post_hoc:
        sys.exit(f"{lock} exists: 2011-2012 was already scored once (§9). Re-run only with --post-hoc.")
    if a.final and a.post_hoc:
        out = out.parent / f"study_a_posthoc_{datetime.datetime.now():%Y%m%d_%H%M%S}"
    out.mkdir(parents=True, exist_ok=True)
    label = "FINAL one-shot test on 2011-2012" if a.final and not a.post_hoc else ("POST-HOC" if a.final else "DRY RUN (2013-2014 only)")
    print(label)

    tr = load("pb2_h", "H")
    te = load("pb2_g", "G") if a.final else tr                     # the dry run never reads 2011-2012
    SNAP.mkdir(parents=True, exist_ok=True)
    snaps = {}
    for name, df in (("study_a_2013_2014.csv", tr),) + ((("study_a_2011_2012.csv", te),) if a.final else ()):
        df.to_csv(SNAP / name, index=False); snaps[name] = hashlib.sha256((SNAP / name).read_bytes()).hexdigest()

    rows, contr, cal, dca, sub, flow, boots = [], [], [], [], [], [], {}
    for t in OUTCOMES:
        s_tr = tr[tr[t].notna()].reset_index(drop=True); y_tr = s_tr[t].astype(int).values
        s_te = te[te[t].notna()].reset_index(drop=True); y_te = s_te[t].astype(int).values
        flow.append([t, len(s_tr), int(y_tr.sum()), len(s_te), int(y_te.sum()),
                     float(np.average(y_tr, weights=s_tr.WTMEC2YR)) if s_tr.WTMEC2YR.gt(0).all() else np.nan,
                     float(np.average(y_te, weights=s_te.WTMEC2YR)) if s_te.WTMEC2YR.gt(0).all() else np.nan])
        cv = StratifiedKFold(5, shuffle=True, random_state=SEED)
        P = {}
        for model, blocks in (("logistic", list(BLOCKS)), ("xgboost", XGB_BLOCKS)):
            for b in blocks:
                cols = BLOCKS[b]
                oof = cross_val_predict(make(model), s_tr[cols], y_tr, cv=cv, method="predict_proba")[:, 1]
                thr = youden(y_tr, oof)                             # §8: threshold chosen on 2013-2014 out-of-fold
                p = oof if not a.final else make(model).fit(s_tr[cols], y_tr).predict_proba(s_te[cols])[:, 1]
                P[(model, b)] = p
                yhat = (p >= thr).astype(int)
                citl, slope = calibration(y_te, p)
                rows.append(dict(outcome=t, model=model, block=b, n=len(y_te), events=int(y_te.sum()),
                                 auc=roc_auc_score(y_te, p), auc_weighted=roc_auc_score(y_te, p, sample_weight=s_te.WTMEC2YR),
                                 pr_auc=average_precision_score(y_te, p), brier=brier_score_loss(y_te, p),
                                 cal_intercept=citl, cal_slope=slope, threshold=thr, mcc=matthews_corrcoef(y_te, yhat),
                                 sensitivity=yhat[y_te == 1].mean(), specificity=1 - yhat[y_te == 0].mean()))
        # §7 paired bootstrap of the test set, same resamples for every block and model
        rng = np.random.default_rng(BOOT_SEED); A = {k: [] for k in P}
        while len(A[("logistic", "M1")]) < B:
            i = rng.integers(0, len(y_te), len(y_te))
            if y_te[i].min() == y_te[i].max():
                continue
            for k, p in P.items():
                A[k].append(roc_auc_score(y_te[i], p[i]))
        A = {k: np.array(v) for k, v in A.items()}; boots[t] = A
        for r in rows:
            if r["outcome"] == t:
                r["auc_lo"], r["auc_hi"] = np.percentile(A[(r["model"], r["block"])], [2.5, 97.5])
        for model, pairs in (("logistic", CONTRASTS), ("xgboost", [("M2", "M1"), ("M3", "M1")])):
            for hi, lo in pairs:
                d = A[(model, hi)] - A[(model, lo)]
                contr.append(dict(outcome=t, model=model, contrast=f"{hi} - {lo}",
                                  delta_auc=roc_auc_score(y_te, P[(model, hi)]) - roc_auc_score(y_te, P[(model, lo)]),
                                  ci_lo=np.percentile(d, 2.5), ci_hi=np.percentile(d, 97.5), p_boot=boot_p(d)))
        if t in ("t_kidney_disease", "t_diabetes"):                 # §8 decision curves
            for pt in np.round(np.arange(0.05, 0.301, 0.01), 2):
                row = dict(outcome=t, threshold=pt, treat_all=y_te.mean() - (1 - y_te.mean()) * pt / (1 - pt), treat_none=0.0)
                for b in ("M1", "M3"):
                    yhat = P[("logistic", b)] >= pt
                    row[f"net_benefit_{b}"] = ((yhat & (y_te == 1)).sum() - (yhat & (y_te == 0)).sum() * pt / (1 - pt)) / len(y_te)
                dca.append(row)
        groups = {"sex": np.where(s_te.male == 1, "male", "female"),
                  "age band": pd.cut(s_te.age, [19, 39, 59, 79], labels=["20-39", "40-59", "60-79"]).astype(str),
                  "race/ethnicity": s_te.RIDRETH3.map(RACE).fillna("unknown").values}
        for gname, gv in groups.items():                            # §8 subgroups, descriptive
            for level in sorted(set(gv)):
                m = gv == level; yy = y_te[m]; ok = yy.sum() >= 10 and (len(yy) - yy.sum()) >= 10
                sub.append(dict(outcome=t, group=gname, level=level, n=int(m.sum()), events=int(yy.sum()),
                                auc_M1=roc_auc_score(yy, P[("logistic", "M1")][m]) if ok else np.nan,
                                auc_M3=roc_auc_score(yy, P[("logistic", "M3")][m]) if ok else np.nan))
        print(f"  {t:22s} test n={len(y_te):5d} events={int(y_te.sum()):4d}  AUC M1 {roc_auc_score(y_te, P[('logistic','M1')]):.3f}"
              f"  M3 {roc_auc_score(y_te, P[('logistic','M3')]):.3f}")

    C = pd.DataFrame(contr)
    for (model, c), idx in C.groupby(["model", "contrast"]).groups.items():
        C.loc[idx, "p_holm"] = holm(C.loc[idx, "p_boot"])
    M = pd.DataFrame(rows)
    M.to_csv(out / "metrics.csv", index=False); C.to_csv(out / "contrasts.csv", index=False)
    pd.DataFrame(dca).to_csv(out / "decision_curves.csv", index=False); pd.DataFrame(sub).to_csv(out / "subgroups.csv", index=False)
    pd.DataFrame(flow, columns=["outcome", "train_n", "train_events", "test_n", "test_events", "train_weighted_prev",
                                "test_weighted_prev"]).to_csv(out / "flow.csv", index=False)

    # §7 hypotheses, decided by the pre-registered rules
    lr = C[C.model == "logistic"].set_index(["outcome", "contrast"])
    h1 = lr.loc[("t_kidney_disease", "M3 - M1")]
    h2a, h2b = lr.loc[("t_diabetes", "M2 - M1")], lr.loc[("t_diabetes", "M3 - M1")]
    verdict = {
        "label": label, "protocol_commit": PROTOCOL_COMMIT, "run_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "train": "NHANES 2013-2014 (pb2_h)", "test": "NHANES 2011-2012 (pb2_g)" if a.final else "2013-2014 out-of-fold (dry run)",
        "H1": {"delta_auc": h1.delta_auc, "ci": [h1.ci_lo, h1.ci_hi],
               "result": "SUPPORTED" if h1.ci_lo > 0 else "NOT CONFIRMED"},
        "H2": {"M2-M1": {"delta_auc": h2a.delta_auc, "ci": [h2a.ci_lo, h2a.ci_hi]},
               "M3-M1": {"delta_auc": h2b.delta_auc, "ci": [h2b.ci_lo, h2b.ci_hi]},
               "result": "1.0 NULL REPLICATED" if h2a.ci_lo <= 0 <= h2a.ci_hi and h2b.ci_lo <= 0 <= h2b.ci_hi
               else "CONTRADICTS 1.0" if max(h2a.ci_lo, h2b.ci_lo) > 0 else "MIXED (a CI below 0)"},
        "snapshots_sha256": snaps,
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
    }
    (out / "hypotheses.json").write_text(json.dumps(verdict, indent=2, default=float), encoding="utf-8")
    print(json.dumps({k: verdict[k] for k in ("label", "H1", "H2")}, indent=2, default=float))
    if a.final and not a.post_hoc:
        lock.write_text(json.dumps(verdict, indent=2, default=float), encoding="utf-8")
        print("wrote", lock)


if __name__ == "__main__":
    main()
