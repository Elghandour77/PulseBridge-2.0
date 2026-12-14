# Study A results: one-shot test on NHANES 2011–12

**Run:** 2026-12-14. `RESULTS_LOCK` is written, so any later run is labelled post-hoc.

**Provenance:**
- Protocol frozen in commit `b1c8397`.
- Scoring script committed **before** the run, in commit `0940aa3` (SHA-256 `592a43c4…`).
- Training: NHANES 2013–14, `pb2_h`, n = 3,085.
- Test: NHANES 2011–12, `pb2_g`, n = 3,048. These people were never used before.

## Headline

**Seven days of wrist-activity rhythm did not add a confirmed gain over age, sex, BMI and waist for any of the 8 check-up outcomes in an independent NHANES cycle.**

- The pilot's kidney signal kept almost the same size: +0.011 against +0.013 internally. But its 95 % CI now touches zero, so by the pre-registered rule **H1 is not confirmed.**
- The PulseBridge 1.0 null for diabetes **replicated.**
- **Upper bound on the benefit:** across all 8 outcomes, the largest gain the data still allow is **+0.033 AUC** (the anemia upper bound). For CKD it is +0.025.

## Pre-registered hypotheses (§7)

| | Contrast | ΔAUC | 95 % CI | Pre-registered rule | Result |
|---|---|---|---|---|---|
| **H1** | CKD sign, M3 − M1 | +0.011 | [−0.001, +0.025] | Supported if lower bound > 0 | **Not confirmed** |
| **H2** | Diabetes, M2 − M1 | +0.003 | [−0.001, +0.007] | Null if CI includes 0 | **1.0 null replicated** |
| **H2** | Diabetes, M3 − M1 | +0.004 | [−0.004, +0.013] | Null if CI includes 0 | **1.0 null replicated** |

## Rhythm gain for every outcome (logistic, M3 − M1, 2011–12)

| Outcome | Test n (events) | AUC M1 | AUC M3 | ΔAUC [95 % CI] | Holm p |
|---|---|---|---|---|---|
| Diabetes-range HbA1c | 2,939 (303) | 0.770 | 0.775 | +0.004 [−0.004, +0.013] | 1.00 |
| High total cholesterol | 2,875 (388) | 0.608 | 0.604 | −0.005 [−0.022, +0.013] | 1.00 |
| Low HDL | 2,875 (862) | 0.682 | 0.683 | +0.001 [−0.008, +0.009] | 1.00 |
| Stage 2 blood pressure | 2,946 (481) | 0.748 | 0.748 | +0.001 [−0.006, +0.007] | 1.00 |
| Sign of CKD | 2,874 (413) | 0.696 | 0.707 | +0.011 [−0.001, +0.025] | 0.66 |
| Anemia | 2,944 (328) | 0.618 | 0.632 | +0.014 [−0.004, +0.033] | 0.77 |
| Metabolic syndrome | 1,898 (535) | 0.860 | 0.862 | +0.001 [−0.002, +0.005] | 1.00 |
| Death by 2019 (secondary; longer follow-up) | 3,041 (176) | 0.782 | 0.797 | +0.015 [−0.002, +0.031] | 0.69 |

Figure: `figures/A1_forest_rhythm_gain.png`. It shows the 2013–14 internal estimate next to the 2011–12 test for every outcome.

## Secondary contrasts (exploratory; full table in `contrasts.csv`)

- No logistic contrast survives Holm correction: not M2 − M1, M3 − M1, M3+ − M2 or M5 − M3.
- Before correction, rhythm added to the 1.0 watch block (M3+ − M2) gave:
  - CKD: +0.011 [+0.001, +0.020], raw p 0.018, Holm 0.14.
  - Death: +0.015 [+0.002, +0.030], raw p 0.029, Holm 0.20.
- The XGBoost sensitivity model gave one contrast that passes Holm within its own family: **high cholesterol, M2 − M1, +0.032 [+0.009, +0.055], Holm p 0.048.**
  - Logistic regression does not show it: +0.003 [−0.002, +0.008].
  - XGBoost's own M1 baseline for cholesterol is weak.
  - It was not a pre-registered hypothesis. It is reported, not claimed.
- The food block (F) is a sensitivity block with no pre-registered contrast. Its AUCs are in `metrics.csv` (diabetes F 0.786 against M1 0.770). No claim is made.

## Transport from 2013–14 to 2011–12

- **Discrimination held close.**
  - Diabetes M1: 0.788 internal, 0.770 test.
  - CKD M1: 0.719 internal, 0.696 test.
  - Metabolic syndrome M1: 0.872 internal, 0.860 test.
  - Death M1: 0.761 internal, 0.782 test.
- **Calibration slopes in the test cycle** for M1 range from 0.81 (anemia) to 1.13 (high cholesterol), with CKD at 0.84 and diabetes at 0.84. So risks need recalibration before any use in a new population. `metrics.csv` has the intercept and slope for every block.
- **Weighted prevalence** (MEC weights) was similar across cycles except high cholesterol: 11.8 % in 2013–14 against 14.9 % in 2011–12. See `flow.csv`.

## Decision curve (CKD)

Between thresholds of 10 % and 30 %, M3's net benefit is at most about 0.006 above M1's (`decision_curves.csv`, `figures/A2_decision_curve_ckd.png`). That is about 6 more correctly flagged people per 1,000 at equal harm. The AUC test did not confirm the gain, so this is not a claim.

## What this means

1. **Answer to RQ1:** in people never used for model building, 24-hour rhythm features do not add a gain large enough to detect at this sample size. The estimates are small, and positive for CKD, anemia and death.
2. **The data now set a ceiling:** if any gain exists, the upper 95 % bounds rule out more than about +0.03 AUC for any of these outcomes.
3. **Body measures remain the useful step**, as in 1.0. A scale and a tape measure did more than a week of wrist data.
4. A larger, longer cohort could test the small CKD, anemia and death estimates, using months of wear rather than 7 days. That is a question for future work. **It is not a result of this study.**

## Deviations from the protocol (§10)

None that change a decision. Implementation details the protocol left open, fixed in the committed script before the run:

- **Bootstrap p-value:** p = min(1, 2 × (min(#Δ≤0, #Δ≥0) + 1) / (B + 1)).
- **Youden thresholds:** from 5-fold out-of-fold predictions with the 1.0 seed, 42.
- **Subgroup AUCs:** reported only when a subgroup has at least 10 events and 10 non-events.
- **Race/ethnicity and MEC weights:** read directly from the DEMO files, because the 1.0 warehouse does not carry them.

## Files

- `metrics.csv`: every block, model and outcome. ROC-AUC with CI, weighted AUC, PR-AUC, Brier, calibration, MCC, sensitivity and specificity.
- `contrasts.csv`: ΔAUC, CI, bootstrap p and Holm p.
- `decision_curves.csv`, `subgroups.csv`, `flow.csv`.
- `hypotheses.json` and `RESULTS_LOCK`: the machine-written verdicts.
- Analysis-ready datasets: `05_Flatten_Gold_Dataset/Final_Datasets/study_a_*.csv`. These are outside git; their SHA-256 values are in `RESULTS_LOCK`.
