"""PulseBridge 2.0 trust layer (S1).

Every model output gets one of six states, the reasons for it and its provenance back to Bronze.
The rules, thresholds and their order are fixed in
14_Research_Protocol_And_Ethics/Research_Protocol/S1_TRUST_LAYER_PROTOCOL.md (section numbers in comments: §).

Nothing clinical is typed in this file: plausible ranges come from meta.measure (Silver rule C2) and guideline
levels from gold.dim_level. Use load_rules() to read them from a warehouse database, or pass them in (tests).
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_curve
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

SEED, BOOT_SEED, N_BOOT = 42, 20261214, 200                      # Study A seed; §2 T-CI
STATES = ["REQUIRES_CLINICIAN_REVIEW", "INSUFFICIENT_DATA", "OUT_OF_DISTRIBUTION", "CONFLICTING_EVIDENCE",
          "SUPPORTED_WITH_UNCERTAINTY", "SUPPORTED"]           # §2 order: first that fires wins
ABSTAIN = set(STATES[:4])

BASE, BODY = ["age", "male"], ["bmi", "waist_cm"]
RHYTHM = ["peak30", "peak1", "min_100", "min_1_19", "active_min", "IS", "IV", "RA", "M10_start", "L5_start",
          "first_step_hour_sd", "day_profile_corr"]
BLOCKS = {"M1": BASE + BODY, "M3": BASE + BODY + RHYTHM}        # §3
OUTCOMES = ["t_diabetes", "t_high_cholesterol", "t_low_hdl", "t_high_bp", "t_kidney_disease", "t_anemia",
            "t_metabolic_syndrome", "t_died"]
AGE_RANGE = (20, 79)                                             # Silver rule P2
MIN_DAYS = 3                                                     # Study A wear rule
ENV_Q, MAH_Q, WEAK_AUC = (0.001, 0.999), 0.995, 0.70             # §2 T-ENV, T-MAH, T-WEAK

# §2 T-DEF: bounds that follow from how each rhythm feature is computed (None = no bound on that side)
DEFINITION = {"IS": (0, 1), "RA": (0, 1), "IV": (0, None), "day_profile_corr": (-1, 1), "M10_start": (0, 23),
              "L5_start": (0, 23), "min_100": (0, 1440), "min_1_19": (0, 1440), "active_min": (0, 1440),
              "peak30": (0, None), "peak1": (0, None), "first_step_hour_sd": (0, None)}

# input column -> meta.measure key (C2 ranges) and gold.dim_level measure name
INPUT_MEASURE = {"bmi": "bmi", "waist_cm": "waist"}
LAB_MEASURE = {"sugar_hba1c": "sugar_hba1c", "cholesterol": "cholesterol", "hdl": "hdl", "egfr": "egfr",
               "urine_acr": "urine_acr", "hemoglobin": "hemoglobin", "systolic_bp": "systolic_bp",
               "diastolic_bp": "diastolic_bp", "ldl": "ldl", "triglycerides": "triglycerides"}
# §2 T-LAB: outcome -> list of (lab column, dim_level levels that mean 'positive'); same as the Study A labels
OUTCOME_LABS = {
    "t_diabetes": [("sugar_hba1c", {"diabetes"})],
    "t_high_cholesterol": [("cholesterol", {"high"})],
    "t_low_hdl": [("hdl", {"low"})],
    "t_high_bp": [("systolic_bp", {"stage_2"}), ("diastolic_bp", {"stage_2"})],
    "t_kidney_disease": [("egfr", {"decreased", "severely_decreased"}),
                         ("urine_acr", {"moderately_increased", "severely_increased"})],
    "t_anemia": [("hemoglobin", {"anemia"})],
}
OUTCOME_SELF = {"t_diabetes": "told_diabetes", "t_high_cholesterol": "told_high_cholesterol",
                "t_high_bp": "told_high_bp", "t_kidney_disease": "told_kidney_disease"}
BRONZE = {"age": "bronze.cdc_people.RIDAGEYR", "male": "bronze.cdc_people.RIAGENDR (rule P3)",
          "n_days": "bronze.physionet_rhythm_features.n_days",
          **{c: f"bronze.physionet_rhythm_features.{c}" for c in RHYTHM}}


@dataclass
class Rules:
    """Warehouse rules the layer reads: C2 ranges (meta.measure) and guideline levels (gold.dim_level)."""
    plausible: dict                     # measure -> (low, high)
    levels: pd.DataFrame                # columns: measure, level, severity, sex, low, high
    comes_from: dict = field(default_factory=dict)   # measure -> Bronze column text
    units: dict = field(default_factory=dict)        # measure -> unit (meta.measure)


def load_rules(db: str = "pb2_h") -> Rules:
    import pyodbc
    cn = pyodbc.connect(rf"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER=localhost\SQLEXPRESS;DATABASE={db};Trusted_Connection=yes")
    m = pd.read_sql("SELECT measure, unit, plausible_low, plausible_high, comes_from FROM meta.measure", cn)
    lv = pd.read_sql("SELECT m.measure, l.level, l.severity, l.sex, l.low, l.high, l.age_from, l.age_to, l.meaning, l.source FROM gold.dim_level l "
                     "JOIN gold.dim_measure m ON m.measure_key = l.measure_key", cn)
    cn.close()
    rng = {r.measure: (float(r.plausible_low), float(r.plausible_high)) for r in m.itertuples() if pd.notna(r.plausible_low)}
    return Rules(rng, lv, dict(zip(m.measure, m.comes_from)), dict(zip(m.measure, m.unit)))


def _pipe():
    """The Study A logistic pipeline (1.0 copy)."""
    return make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler(),
                         LogisticRegression(max_iter=3000))


def _youden(y, p):
    fpr, tpr, thr = roc_curve(y, p)
    return float(thr[np.argmax(tpr - fpr)])


def level_of(rules: Rules, measure: str, value: np.ndarray, male: np.ndarray) -> np.ndarray:
    """dim_level category of each value ('' when the value is missing or no level matches)."""
    out = np.full(len(value), "", dtype=object)
    lv = rules.levels[rules.levels.measure == measure]
    for r in lv.itertuples():
        ok = ~np.isnan(value)
        if pd.notna(r.low): ok &= value >= float(r.low)
        if pd.notna(r.high): ok &= value < float(r.high)
        if pd.notna(r.sex): ok &= (male == 1) if r.sex == "male" else (male == 0)
        out[ok & (out == "")] = r.level
    return out


class TrustEngine:
    def __init__(self, rules: Rules, block: str = "M1", internal_auc: dict | None = None, n_boot: int = N_BOOT):
        self.rules, self.block, self.n_boot = rules, block, n_boot
        self.cols = BLOCKS[block]
        self.cont = [c for c in self.cols if c not in ("age", "male")]   # T-ENV / T-MAH inputs (age has P2)
        self.internal_auc = internal_auc or {}
        self.models, self.thr, self.boots = {}, {}, {}

    # ---------- training (2013-2014 only) ----------
    def fit(self, train: pd.DataFrame, outcomes=OUTCOMES, snapshot_sha: str = ""):
        X = train[self.cols].astype(float)
        clean = X.notna().all(axis=1)
        C = X.loc[clean, self.cont].values
        self.env = {c: tuple(np.quantile(X.loc[clean, c], ENV_Q)) for c in self.cont}
        self.mu, cov = C.mean(0), np.cov(C, rowvar=False)
        self.icov = np.linalg.pinv(np.atleast_2d(cov))
        self.mah_cut = float(np.quantile(self._mah(C), MAH_Q))
        self.snapshot_sha = snapshot_sha
        rng = np.random.default_rng(BOOT_SEED)
        for t in outcomes:
            s = train[train[t].notna()]
            Xt, y = s[self.cols].astype(float), s[t].astype(int).values
            oof = cross_val_predict(_pipe(), Xt, y, cv=StratifiedKFold(5, shuffle=True, random_state=SEED),
                                    method="predict_proba")[:, 1]
            self.thr[t] = _youden(y, oof)
            self.models[t] = _pipe().fit(Xt, y)
            bs = []
            for _ in range(self.n_boot):
                i = rng.integers(0, len(y), len(y))
                if y[i].min() == y[i].max():
                    continue
                bs.append(_pipe().fit(Xt.iloc[i], y[i]))
            self.boots[t] = bs
        return self

    def _mah(self, C):
        d = C - self.mu
        return np.sqrt(np.einsum("ij,jk,ik->i", d, self.icov, d))

    # ---------- scoring ----------
    def assess_frame(self, df: pd.DataFrame, outcomes=None) -> pd.DataFrame:
        """One row per (record, outcome): state, reasons, risk, risk_lo, risk_hi, threshold, flag."""
        outcomes = outcomes or list(self.models)
        n = len(df)
        get = lambda c: df[c].astype(float).values if c in df else np.full(n, np.nan)
        X = pd.DataFrame({c: get(c) for c in self.cols}, index=df.index)
        male = get("male")
        R = {}                                                            # rule id -> bool mask (person level)
        R["T-MISS"] = X.isna().any(axis=1).values | (np.isnan(get("n_days")) if self.block == "M3" else False)
        c2 = np.zeros(n, bool)
        for c, m in INPUT_MEASURE.items():
            if c in self.cols:
                lo, hi = self.rules.plausible[m]; v = X[c].values
                c2 |= ~np.isnan(v) & ((v < lo) | (v > hi))
        R["T-C2"] = c2
        de = np.zeros(n, bool)
        for c, (lo, hi) in DEFINITION.items():
            if c in self.cols:
                v = X[c].values
                if lo is not None: de |= ~np.isnan(v) & (v < lo)
                if hi is not None: de |= ~np.isnan(v) & (v > hi)
        R["T-DEF"] = de
        R["T-WEAR"] = (get("n_days") < MIN_DAYS) if self.block == "M3" else np.zeros(n, bool)
        R["T-SEX"] = ~np.isnan(male) & ~np.isin(male, [0, 1])
        age = X["age"].values
        R["T-AGE"] = ~np.isnan(age) & ((age < AGE_RANGE[0]) | (age > AGE_RANGE[1]))
        env = np.zeros(n, bool)
        for c, (lo, hi) in self.env.items():
            v = X[c].values; env |= ~np.isnan(v) & ((v < lo) | (v > hi))
        R["T-ENV"] = env
        C = X[self.cont].values; okc = ~np.isnan(C).any(axis=1)
        mah = np.full(n, np.nan); mah[okc] = self._mah(C[okc])
        R["T-MAH"] = okc & (mah > self.mah_cut)
        cr = np.zeros(n, bool); cr_txt = np.full(n, "", dtype=object)
        for col, meas in LAB_MEASURE.items():
            if col not in df: continue
            lv = level_of(self.rules, meas, get(col), male)
            sev3 = set(self.rules.levels[(self.rules.levels.measure == meas) & (self.rules.levels.severity == 3)].level)
            hit = np.isin(lv, list(sev3)) if sev3 else np.zeros(n, bool)
            cr |= hit
            for k in np.flatnonzero(hit):
                cr_txt[k] += f"{meas} {lv[k]}; "
        R["T-CR"] = cr

        person_state = np.full(n, "", dtype=object)
        order = [("REQUIRES_CLINICIAN_REVIEW", ["T-CR"]),
                 ("INSUFFICIENT_DATA", ["T-MISS", "T-C2", "T-DEF", "T-WEAR", "T-SEX"]),
                 ("OUT_OF_DISTRIBUTION", ["T-AGE", "T-ENV", "T-MAH"])]
        rows = []
        for t in outcomes:
            p = self.models[t].predict_proba(X)[:, 1]
            B = np.column_stack([b.predict_proba(X)[:, 1] for b in self.boots[t]])
            lo, hi = np.quantile(B, 0.025, axis=1), np.quantile(B, 0.975, axis=1)
            thr = self.thr[t]; flag = p >= thr
            Rt = dict(R)
            lab_any = np.zeros(n, bool); pos = np.zeros(n, bool)
            for col, levels in OUTCOME_LABS.get(t, []):
                if col not in df: continue
                lv = level_of(self.rules, LAB_MEASURE[col], get(col), male)
                has = lv != ""; lab_any |= has; pos |= np.isin(lv, list(levels))
            lab = lab_any & (pos != flag)
            Rt["T-LAB"] = lab
            sc = OUTCOME_SELF.get(t)
            Rt["T-SELF"] = (df[sc].astype(str).str.lower().eq("yes").values & ~flag) if sc and sc in df else np.zeros(n, bool)
            Rt["T-CI"] = (lo <= thr) & (thr <= hi)
            Rt["T-WEAK"] = np.full(n, self.internal_auc.get(t, 1.0) < WEAK_AUC)
            full = order + [("CONFLICTING_EVIDENCE", ["T-LAB", "T-SELF"]),
                            ("SUPPORTED_WITH_UNCERTAINTY", ["T-CI", "T-WEAK"])]
            state = np.full(n, "SUPPORTED", dtype=object)
            for st, ids in reversed(full):
                m = np.logical_or.reduce([Rt[i] for i in ids])
                state[m] = st
            fired = [";".join(i for i in Rt if Rt[i][k]) for k in range(n)]
            show = np.isin(state, ["SUPPORTED", "SUPPORTED_WITH_UNCERTAINTY"])
            rows.append(pd.DataFrame({"row": np.arange(n), "outcome": t, "state": state, "rules": fired,
                                      "risk": np.where(show, p, np.nan), "risk_lo": np.where(show, lo, np.nan),
                                      "risk_hi": np.where(show, hi, np.nan), "raw_risk": p, "threshold": thr,
                                      "flag": flag.astype(int), "measured_positive": np.where(lab_any, pos.astype(int), -1),
                                      "clinician_note": cr_txt, "mahalanobis": mah}))
        return pd.concat(rows, ignore_index=True)

    def assess(self, record: dict) -> list[dict]:
        """App entry point: one person in, one result per outcome out, each with provenance."""
        out = self.assess_frame(pd.DataFrame([record]))
        res = []
        for r in out.itertuples():
            inputs = {c: (BRONZE.get(c) or self.rules.comes_from.get(INPUT_MEASURE.get(c, c), "")) for c in self.cols}
            labs = {c: self.rules.comes_from.get(LAB_MEASURE[c], "") for c in LAB_MEASURE if record.get(c) is not None}
            res.append({"outcome": r.outcome, "state": r.state, "rules_fired": [x for x in r.rules.split(";") if x],
                        "risk": None if np.isnan(r.risk) else round(float(r.risk), 4),
                        "risk_interval_95": None if np.isnan(r.risk) else [round(float(r.risk_lo), 4), round(float(r.risk_hi), 4)],
                        "threshold": round(float(r.threshold), 4), "clinician_note": r.clinician_note.strip(),
                        "provenance": {"model": f"Study A logistic, block {self.block}, fitted on NHANES 2013-2014",
                                       "training_snapshot_sha256": self.snapshot_sha,
                                       "protocol": "14_Research_Protocol_And_Ethics/Research_Protocol/S1_TRUST_LAYER_PROTOCOL.md",
                                       "inputs_bronze": inputs, "labs_bronze": labs}})
        return res


def sha256(path) -> str:
    return hashlib.sha256(open(path, "rb").read()).hexdigest()
