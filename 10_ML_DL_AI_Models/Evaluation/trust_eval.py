"""S1 trust layer: fault-injection evaluation, scored exactly as the frozen protocol says.

    python trust_eval.py --dry-run    # 2013-2014 only: 5 folds, the engine is fitted on 4 and scored on the 5th
    python trust_eval.py --final      # fit on 2013-2014, score the real 2011-2012 records once, then write RESULTS_LOCK

Protocol: 14_Research_Protocol_And_Ethics/Research_Protocol/S1_TRUST_LAYER_PROTOCOL.md (frozen in git commit 7b03308).
The faults are SYNTHETIC: they are made here from real records and every output labels them as such.
"""
import argparse, datetime, json, sys, warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import KFold

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "11_Application_Backend" / "Clinical_Engine"))
import trust_engine as te  # noqa: E402

SNAP = ROOT / "05_Flatten_Gold_Dataset" / "Final_Datasets"
PROTOCOL_COMMIT = "7b03308"
RHY = te.RHYTHM

# §5 faults: id -> (what it does, blocks it applies to, state that counts as caught: None = any abstention)
FAULTS = {
    "F1a": ("waist entered in inches (waist / 2.54)", ("M1", "M3"), None),
    "F1b": ("BMI from pounds (BMI x 2.2046)", ("M1", "M3"), None),
    "F2a": ("impossible value (BMI = 0)", ("M1", "M3"), "INSUFFICIENT_DATA"),
    "F2b": ("survey code typed as a value (waist = 9999)", ("M1", "M3"), "INSUFFICIENT_DATA"),
    "F3a": ("body block missing", ("M1", "M3"), "INSUFFICIENT_DATA"),
    "F3b": ("rhythm block missing", ("M3",), "INSUFFICIENT_DATA"),
    "F3c": ("too little wear (n_days = 2)", ("M3",), "INSUFFICIENT_DATA"),
    "F4a": ("age 15", ("M1", "M3"), "OUT_OF_DISTRIBUTION"),
    "F4b": ("age 85", ("M1", "M3"), "OUT_OF_DISTRIBUTION"),
    "F4c": ("age 95", ("M1", "M3"), "OUT_OF_DISTRIBUTION"),
    "F5a": ("device reports 10x steps (peak30, peak1 x 10)", ("M3",), None),
    "F5b": ("broken rhythm export (IS = 1.5)", ("M3",), "INSUFFICIENT_DATA"),
    "F6": ("body measures that do not fit (BMI 45, waist 60 cm)", ("M1", "M3"), None),
}
TARGETED = ["F2a", "F2b", "F3a", "F3b", "F3c", "F4a", "F4b", "F4c"]   # §6 recall >= 95 %
LABS = ["sugar_hba1c", "cholesterol", "hdl", "egfr", "urine_acr", "hemoglobin", "systolic_bp", "diastolic_bp"]
TOLD = ["told_diabetes", "told_high_cholesterol", "told_high_bp", "told_kidney_disease"]


def inject(d, f):
    d = d.copy()
    if f == "F1a": d["waist_cm"] = d.waist_cm / 2.54
    elif f == "F1b": d["bmi"] = d.bmi * 2.2046
    elif f == "F2a": d["bmi"] = 0.0
    elif f == "F2b": d["waist_cm"] = 9999.0
    elif f == "F3a": d[["bmi", "waist_cm"]] = np.nan
    elif f == "F3b": d[RHY] = np.nan
    elif f == "F3c": d["n_days"] = 2.0
    elif f in ("F4a", "F4b", "F4c"): d["age"] = {"F4a": 15.0, "F4b": 85.0, "F4c": 95.0}[f]
    elif f == "F5a": d[["peak30", "peak1"]] = d[["peak30", "peak1"]] * 10
    elif f == "F5b": d["IS"] = 1.5
    elif f == "F6": d["bmi"], d["waist_cm"] = 45.0, 60.0
    return d


def internal_auc(block):
    m = pd.read_csv(ROOT / "10_ML_DL_AI_Models" / "Results" / "study_a_dryrun" / "metrics.csv")
    m = m[(m.model == "logistic") & (m.block == block)]
    return dict(zip(m.outcome, m.auc))


def evaluate(eng, test, block, tag):
    """All §6 numbers for one fitted engine on one test frame. Returns (metrics rows, clean assessment)."""
    inputs = te.BLOCKS[block] + ["n_days"]
    req = test[inputs].notna().all(axis=1)
    clean, real_missing = test[req].reset_index(drop=True), test[~req].reset_index(drop=True)
    sets = {"clean": clean[inputs]}
    if len(real_missing):
        sets["real_missing_input"] = real_missing[inputs]
    for f, (_, blocks, _) in FAULTS.items():
        if block in blocks:
            sets[f] = inject(clean[inputs], f)
    rows, clean_out = [], None
    for name, X in sets.items():
        a = eng.assess_frame(X)
        src = clean if name != "real_missing_input" else real_missing
        for t, g in a.groupby("outcome", sort=False):
            keep = src[t].notna().values[g.row.values]
            g = g[keep]
            ab = g.state.isin(te.ABSTAIN)
            want = FAULTS[name][2] if name in FAULTS else None
            caught = (g.state == want) if want else ab
            rows.append({"run": tag, "block": block, "outcome": t, "set": name,
                         "synthetic": name in FAULTS, "n": len(g), "abstain_rate": ab.mean(),
                         "caught_rate": caught.mean() if name in FAULTS else np.nan,
                         "silent_rate": (g.state == "SUPPORTED").mean(),
                         **{f"n_{s}": int((g.state == s).sum()) for s in te.STATES}})
        if name == "clean":
            clean_out = a.assign(y=np.nan)
            for t in a.outcome.unique():
                m = clean_out.outcome == t
                clean_out.loc[m, "y"] = clean[t].values[clean_out.loc[m, "row"].values]
            clean_out = clean_out[clean_out.y.notna()]
    met = pd.DataFrame(rows)
    ca = met[met.set == "clean"].set_index("outcome").abstain_rate
    met["precision"] = [r.abstain_rate / (r.abstain_rate + ca[r.outcome]) if r.synthetic and (r.abstain_rate + ca[r.outcome]) > 0
                        else np.nan for r in met.itertuples()]
    return met, clean_out


def reliability(c):
    """§6 post-hoc: accuracy at the Youden threshold by state group, and the risk-coverage curve."""
    c = c.copy(); c["correct"] = (c.flag == c.y).astype(int)
    c["group"] = np.where(c.state == "SUPPORTED", "SUPPORTED",
                          np.where(c.state == "SUPPORTED_WITH_UNCERTAINTY", "SUPPORTED_WITH_UNCERTAINTY", "abstained"))
    by = c.groupby(["block", "outcome", "group"]).agg(n=("correct", "size"), accuracy=("correct", "mean")).reset_index()
    cov = []
    rank = {s: i for i, s in enumerate(["SUPPORTED", "SUPPORTED_WITH_UNCERTAINTY"] + list(te.STATES[:4]))}
    for (b, t), g in c.groupby(["block", "outcome"]):
        g = g.assign(r=g.state.map(rank), m=-(g.raw_risk - g.threshold).abs()).sort_values(["r", "m"])
        for k in range(100, 5, -5):
            h = g.head(max(1, int(round(len(g) * k / 100))))
            cov.append({"block": b, "outcome": t, "coverage_pct": k, "n": len(h), "accuracy": h.correct.mean()})
    return by, pd.DataFrame(cov)


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--dry-run", action="store_true"); g.add_argument("--final", action="store_true")
    ap.add_argument("--post-hoc", action="store_true")
    a = ap.parse_args()
    res = ROOT / "10_ML_DL_AI_Models" / "Results"
    out = res / ("trust" if a.final else "trust_dryrun")
    lock = res / "trust" / "RESULTS_LOCK"
    if a.final and lock.exists() and not a.post_hoc:
        sys.exit(f"{lock} exists: 2011-2012 was already scored once. Re-run only with --post-hoc.")
    if a.final and a.post_hoc:
        out = res / f"trust_posthoc_{datetime.datetime.now():%Y%m%d_%H%M%S}"
    out.mkdir(parents=True, exist_ok=True)
    label = ("FINAL fault-injection run on 2011-2012" if a.final and not a.post_hoc else
             "POST-HOC" if a.final else "DRY RUN (2013-2014 only, 5 folds)")
    print(label, flush=True)

    rules = te.load_rules("pb2_h")
    tr_path = SNAP / "study_a_2013_2014.csv"
    tr = pd.read_csv(tr_path)
    sha = te.sha256(tr_path)
    mets, cleans, descr = [], [], []
    for block in ("M1", "M3"):
        auc = internal_auc(block)
        if a.final:
            te_path = SNAP / "study_a_2011_2012.csv"
            test = pd.read_csv(te_path)
            eng = te.TrustEngine(rules, block, auc).fit(tr, te.OUTCOMES, sha)
            m, c = evaluate(eng, test, block, "final"); mets.append(m); cleans.append(c.assign(block=block))
            # §4 descriptive run: the same real records with their labs and self-reports supplied
            d = eng.assess_frame(test[te.BLOCKS[block] + ["n_days"] + LABS + TOLD])
            for t, gg in d.groupby("outcome", sort=False):
                gg = gg[test[t].notna().values[gg.row.values]]
                descr.append({"block": block, "outcome": t, "n": len(gg),
                              **{f"rule_{r}": int(gg.rules.str.contains(r).sum()) for r in ("T-CR", "T-LAB", "T-SELF")},
                              **{f"n_{s}": int((gg.state == s).sum()) for s in te.STATES}})
            print(block, "done", flush=True)
        else:
            for k, (i_tr, i_te) in enumerate(KFold(5, shuffle=True, random_state=te.SEED).split(tr)):
                eng = te.TrustEngine(rules, block, auc).fit(tr.iloc[i_tr].reset_index(drop=True), te.OUTCOMES, sha)
                m, c = evaluate(eng, tr.iloc[i_te].reset_index(drop=True), block, f"fold{k + 1}")
                mets.append(m); cleans.append(c.assign(block=block))
                print(block, "fold", k + 1, flush=True)
    met = pd.concat(mets, ignore_index=True)
    if not a.final:                                  # pool the folds
        num = ["n"] + [f"n_{s}" for s in te.STATES]
        rates = ["abstain_rate", "caught_rate", "silent_rate", "precision"]
        met = (met.assign(**{r: met[r] * met.n for r in rates})
                  .groupby(["block", "outcome", "set", "synthetic"], sort=False)[num + rates].sum().reset_index())
        for r in rates:
            met[r] = met[r] / met.n
        met.insert(0, "run", "dry_run_pooled")
    met.insert(5, "fault", met.set.map(lambda s: FAULTS[s][0] if s in FAULTS else ""))
    met.to_csv(out / "metrics.csv", index=False)

    # §6 targets
    clean = met[met.set == "clean"]
    tg = met[met.set.isin(TARGETED)]
    targets = {
        "false_abstention_le_5pct": {"pass": int((clean.abstain_rate <= 0.05).sum()), "of": len(clean),
                                     "max": float(clean.abstain_rate.max()),
                                     "fails": clean.loc[clean.abstain_rate > 0.05, ["block", "outcome", "abstain_rate"]].to_dict("records")},
        "targeted_recall_ge_95pct": {"pass": int((tg.caught_rate >= 0.95).sum()), "of": len(tg),
                                     "min": float(tg.caught_rate.min()),
                                     "fails": tg.loc[tg.caught_rate < 0.95, ["block", "outcome", "set", "caught_rate"]].to_dict("records")},
    }
    summ = (met.assign(w_ab=met.abstain_rate * met.n, w_ca=met.caught_rate * met.n, w_si=met.silent_rate * met.n)
               .groupby(["block", "set", "fault", "synthetic"], sort=False)[["n", "w_ab", "w_ca", "w_si"]].sum().reset_index())
    for k, v in (("abstain_rate", "w_ab"), ("caught_rate", "w_ca"), ("silent_rate", "w_si")):
        summ[k] = summ[v] / summ.n
    summ = summ.drop(columns=["w_ab", "w_ca", "w_si"])
    summ.loc[~summ.synthetic, "caught_rate"] = np.nan
    summ.to_csv(out / "summary.csv", index=False)

    c = pd.concat(cleans, ignore_index=True)
    by, cov = reliability(c)
    by.to_csv(out / "reliability_by_state.csv", index=False); cov.to_csv(out / "risk_coverage.csv", index=False)
    if descr:
        pd.DataFrame(descr).to_csv(out / "descriptive_labs.csv", index=False)
    info = {"label": label, "protocol_commit": PROTOCOL_COMMIT, "run_at": f"{datetime.datetime.now():%Y-%m-%dT%H:%M:%S}",
            "train_snapshot_sha256": sha, "faults_are_synthetic": True, "n_boot": te.N_BOOT,
            "reliability_is_post_hoc": True, "targets": targets}
    if a.final:
        info["test_snapshot_sha256"] = te.sha256(SNAP / "study_a_2011_2012.csv")
    (out / ("RESULTS_LOCK" if a.final and not a.post_hoc else "run_info.json")).write_text(json.dumps(info, indent=2))
    print(json.dumps(targets, indent=1)[:3000])
    print(summ.round(3).to_string())


if __name__ == "__main__":
    main()
