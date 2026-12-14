# Study A: Pre-registration

**Title:** Does the 24-hour rhythm of wrist activity add to age, sex, BMI and waist? A one-shot test in an independent NHANES cycle.

**Version:** 1.0
**Frozen:** 2026-12-14, before any NHANES 2011–12 outcome is computed. This file and the feature code are committed to git, and their SHA-256 values are recorded in `PROJECT_STATE.md`. Any later change is listed in §10 as a deviation.

---

## 1. Background

PulseBridge 1.0 (git tag `v1.0-frozen`, commit `83d3423`) found no statistically confirmed gain from wrist step and sleep features beyond age, sex, BMI and waist. It used NHANES 2013–14 adults aged 20–79 (n = 3,088).

A pilot on the same 2013–14 data tested 12 rhythm and intensity features. It found:

- CKD sign: ΔAUC +0.014, 95 % CI [+0.001, +0.025].
- Every other outcome: an interval that includes 0.

The pilot looked at 8 outcomes without correction, so its CKD signal may be a false positive. This study tests it once, in people never used before.

## 2. Data

| Role | Cycle | Source |
|---|---|---|
| Training | NHANES 2013–14 (`_H` files) | CDC; the 1.0 warehouse |
| Test (scored **once**) | NHANES 2011–12 (`_G` files) | CDC |
| Minute steps | Both cycles | PhysioNet "Minute-level step count, NHANES" v1.0.2, `nhanes_1440_scsslsteps.csv.xz` |
| Death | Both cycles | NCHS public-use linked mortality, follow-up to 31 Dec 2019 |

- Both cycles use the same wrist ActiGraph protocol and the same survey design.
- This is therefore an **independent-sample, temporal** validation. It is not a different population.
- No person appears in both cycles. SEQN ranges do not overlap.

## 3. People

Rules are applied identically to each cycle:

1. Age 20–79 at the exam (1.0 rule P1).
2. At least 3 full wear days for the 1.0 static watch features (1.0 rule A1, as in `gold.vw_ml_features`).
3. At least 3 valid days for the rhythm features. A valid day has at least 1,200 non-missing minutes. This is coded in `rhythm_features_frozen.py`.
4. Analysis set = people meeting 1–3. Each outcome uses the people with that outcome measured.

The flow (counts excluded at each step) is reported for both cycles.

## 4. Outcomes

These are the 8 targets of `gold.vw_ml_features` at `v1.0-frozen`, produced by the same SQL rules and guideline thresholds and run on the 2011–12 files:

`t_diabetes`, `t_high_cholesterol`, `t_low_hdl`, `t_high_bp`, `t_kidney_disease`, `t_anemia`, `t_metabolic_syndrome`, `t_died`.

`t_kidney_disease` = eGFR < 60 (CKD-EPI 2021) **or** urine ACR ≥ 30 mg/g. It is 0 only when both are measured and normal.

**Death caveat:** follow-up to 2019 is about 2 years longer for 2011–12. Death is therefore secondary only, and this is reported.

## 5. Predictors (nested blocks)

| Block | Columns |
|---|---|
| M0 | `age`, `male` |
| M1 | M0 + `bmi`, `waist_cm` |
| M2 | M1 + 1.0 watch block: `avg_steps`, `avg_sleep_hours`, `steps_sd`, `weekend_ratio`, `min_steps` |
| M3 | M1 + rhythm block: `peak30`, `peak1`, `min_100`, `min_1_19`, `active_min`, `IS`, `IV`, `RA`, `M10_start`, `L5_start`, `first_step_hour_sd`, `day_profile_corr` |
| M3+ | M2 + rhythm block |
| M5 | M3 + wear quality: `n_days` (valid days) |
| F (sensitivity) | M1 + 1.0 food block |

- **Exact formulas:** `10_ML_DL_AI_Models/Feature_Engineering/rhythm_features_frozen.py`. It is the pilot code, unchanged except for the docstring.
- **No personal-baseline block.** Seven days is not a baseline.

## 6. Models

- **Primary:** the 1.0 `make("logistic")` pipeline. Median imputation with missing indicators, then StandardScaler, then LogisticRegression(max_iter=3000).
- **Sensitivity:** the 1.0 `make("xgboost")` settings.
- Each model is fitted on **all** 2013–14 rows with the outcome measured.
- No tuning on 2011–12. Nothing is refitted after seeing test results.

## 7. Hypotheses and decision rules

Every interval is a percentile 95 % CI from 2,000 paired bootstrap resamples of the 2011–12 test set, with seed 20261214.

**H1 (primary).** For `t_kidney_disease`, AUC(M3) − AUC(M1) > 0.
- Supported if the lower bound is above 0.
- Otherwise the pilot signal is **not confirmed**.

**H2 (replication of the 1.0 null).** For `t_diabetes`, AUC(M2) − AUC(M1) and AUC(M3) − AUC(M1).
- The 1.0 null is replicated if both CIs include 0.
- If a lower bound is above 0, the result is reported as contradicting 1.0.

**Secondary (exploratory).**
- Contrasts: M2 − M1, M3 − M1, M3+ − M2 and M5 − M3, for all 8 outcomes.
- Two-sided bootstrap p-values, Holm-adjusted across the 8 outcomes within each contrast.

**Pre-stated precision.** The pilot's CIs were about ±0.012 wide. Gains below about 0.01 cannot be told apart from 0. A null result means "no gain large enough to detect". It does not mean "proven zero".

## 8. Metrics reported on 2011–12

For every block and outcome:

- ROC-AUC, PR-AUC and Brier score.
- Calibration intercept and slope, by logistic recalibration of the transported model.
- MCC, sensitivity and specificity at the Youden threshold **chosen on 2013–14 out-of-fold predictions**.
- Decision curves (net benefit at thresholds 5–30 %) for CKD and diabetes.

Also reported:

- Subgroups by sex, by age band (20–39, 40–59, 60–79) and by race/ethnicity. Descriptive only.
- Weighted prevalence, using MEC exam weights. Discrimination is unweighted (primary); a weighted-AUC sensitivity analysis is included.

## 9. Leakage and one-shot rules

1. Until this file is committed, no 2011–12 outcome is joined to any predictor.
2. Scalers, imputers, thresholds and models see only 2013–14.
3. The scoring script writes `RESULTS_LOCK` after its first full run. A second run must carry the label `post-hoc` and is reported as such.
4. 1.0 numbers for 2013–14 must reproduce exactly when the new pipeline rebuilds that cycle. This is a regression gate.

## 10. Deviations

| Date | Change | Reason | Effect on conclusions |
|---|---|---|---|
| (none yet) | | | |
