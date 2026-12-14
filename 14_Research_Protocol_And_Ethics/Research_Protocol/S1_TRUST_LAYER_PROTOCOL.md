# S1 Trust layer: evaluation protocol

**Status:** frozen in git before the fault-injection run on 2011–12. A dry run on 2013–14 (5-fold, training cycle only) may fix code bugs. It may not change any rule, threshold or target below.

**Kind of study:** engineering evaluation. Synthetic faults are injected into real NHANES records and labelled as synthetic. This study is separate from Study A and makes no clinical claim.

**Date:** 2026-12-14.

## 1. What the layer does

For one person and each of the 8 Study A outcomes, the layer returns one record with these fields:

| Field | Content |
|---|---|
| `state` | One of the six states in §2 |
| `reasons` | Rule ids, each with a short text |
| `risk` | Point risk and 95 % interval. Only for `SUPPORTED` and `SUPPORTED_WITH_UNCERTAINTY`. |
| `provenance` | The model block, the SHA-256 of the 2013–14 training snapshot, the rules fired, and for each input its Bronze table and column |

**Source of the Bronze columns:**

| Input | Bronze column |
|---|---|
| age | `bronze.cdc_people.RIDAGEYR` |
| sex | `bronze.cdc_people.RIAGENDR` (rule P3) |
| BMI and waist | as given in `meta.measure.comes_from` |
| the 12 rhythm features and `n_days` | `bronze.physionet_rhythm_features` (frozen feature code) |
| measured labs | `meta.measure.comes_from` |

## 2. States and rules

Rules are checked in this order; the first state that fires wins. Every rule that fired is still listed in `reasons`.

| Order | State | Rule ids | Rule |
|---|---|---|---|
| 1 | `REQUIRES_CLINICIAN_REVIEW` | T-CR | A measured value supplied for the person lies in a level with **severity 3** in `gold.dim_level`. These levels are: <ul><li>LDL ≥ 190 and triglycerides ≥ 500 mg/dL (ATP III)</li><li>eGFR < 30 and urine ACR ≥ 300 mg/g (KDIGO)</li><li>systolic ≥ 140 or diastolic ≥ 90 mm Hg (ACC/AHA stage 2)</li></ul> The thresholds are read from the table, not typed in code. |
| 2 | `INSUFFICIENT_DATA` | T-MISS | A required input of the model block is missing. M1 needs age, sex, BMI and waist; M3 also needs all 12 rhythm features and `n_days`. |
| 2 | `INSUFFICIENT_DATA` | T-C2 | BMI or waist is outside the plausible range of `meta.measure` (Silver rule C2: BMI 10–100, waist 40–200 cm). |
| 2 | `INSUFFICIENT_DATA` | T-DEF | A rhythm feature breaks its own definition: <ul><li>IS and RA outside [0, 1]</li><li>IV below 0 (IV has no strict upper bound: the n/(n−1) factor lets it pass 2; the training data reach 2.09)</li><li>`day_profile_corr` outside [−1, 1]</li><li>`M10_start` and `L5_start` outside [0, 23]</li><li>minute counts outside [0, 1440]</li><li>peaks below 0</li><li>`first_step_hour_sd` below 0</li></ul> These bounds follow from how each feature is computed. |
| 2 | `INSUFFICIENT_DATA` | T-WEAR | `n_days` < 3 (the Study A wear rule) |
| 2 | `INSUFFICIENT_DATA` | T-SEX | Sex not 0 or 1 |
| 3 | `OUT_OF_DISTRIBUTION` | T-AGE | Age outside 20–79 (rule P2) |
| 3 | `OUT_OF_DISTRIBUTION` | T-ENV | A continuous model input lies outside the 0.1–99.9 percentile envelope of the 2013–14 training data |
| 3 | `OUT_OF_DISTRIBUTION` | T-MAH | The Mahalanobis distance of the continuous inputs (other than age) is above the 99.5th percentile of the training distances. Mean and covariance come from 2013–14. This rule catches inputs that are each in range but do not fit together, such as BMI 45 with waist 60 cm. |
| 4 | `CONFLICTING_EVIDENCE` | T-LAB | The person supplies the measured value that defines the outcome, and its guideline category disagrees with the model flag (risk ≥ Youden threshold). The pairs are: <ul><li>HbA1c for diabetes</li><li>total cholesterol for high cholesterol</li><li>HDL for low HDL</li><li>BP for high BP</li><li>eGFR and ACR for CKD</li><li>hemoglobin for anemia</li></ul> The measured category is reported, and it wins. |
| 4 | `CONFLICTING_EVIDENCE` | T-SELF | A self-reported diagnosis (`told_*` = yes) meets a model flag of low risk. |
| 5 | `SUPPORTED_WITH_UNCERTAINTY` | T-CI | The 95 % interval of the risk over 200 bootstrap refits on 2013–14 (seed 20261214) contains the Youden threshold. |
| 5 | `SUPPORTED_WITH_UNCERTAINTY` | T-WEAK | The internal 2013–14 out-of-fold AUC of this outcome and block is below 0.70 (from `Results/study_a_dryrun/metrics.csv`). |
| 6 | `SUPPORTED` | — | No rule fired |

**Abstention** means states 1–4.

**Notes:**

- **Missing values.** The Study A pipeline imputes missing values. The trust layer does not let an imputed core input pass silently: a missing core input fires T-MISS.
- **Model and threshold.** The model is the Study A logistic pipeline, fitted on all of 2013–14. The threshold is the Youden threshold from the 2013–14 out-of-fold predictions, the same as in Study A.

## 3. Model blocks

| Block | Role | Why |
|---|---|---|
| M1 | The default model | Study A found no confirmed gain from rhythm |
| M3 | Also evaluated | To exercise the wear and rhythm checks |

## 4. Inputs used in the evaluation

The fault evaluation gives the layer **only the model inputs**, which is what an app user would enter. No labs and no self-reports.

The lab and self-report rules (T-CR, T-LAB, T-SELF) are shown in a separate **descriptive** run on the real 2011–12 records:

- It gives counts of how often each rule fires.
- Labels in Study A come from these same lab values, so T-LAB disagreement equals model error by construction. It is reported for function, not as a measure of skill.

## 5. Fault injection (synthetic, labelled)

Each fault is applied to a copy of every **clean** 2011–12 record, one fault type per copy.

A clean record has a non-missing label for the outcome and every required input of the block present: 2,955 of the 3,048 people in 2011–12; the same people for M1 and M3. The other real people, those with a missing BMI or waist, are scored on their own; the expected state for them is `INSUFFICIENT_DATA` (T-MISS).

| Id | Fault | How it is made | Counted as caught if the state is |
|---|---|---|---|
| F1a | Waist entered in inches | waist ÷ 2.54 | any abstention |
| F1b | BMI from pounds instead of kg | BMI × 2.2046 | any abstention |
| F2a | Impossible value | BMI = 0 | `INSUFFICIENT_DATA` |
| F2b | Survey code typed as a value | waist = 9999 | `INSUFFICIENT_DATA` |
| F3a | Body block missing | BMI and waist blank | `INSUFFICIENT_DATA` |
| F3b | Rhythm block missing (M3) | all 12 rhythm features blank | `INSUFFICIENT_DATA` |
| F3c | Too little wear (M3) | `n_days` = 2 | `INSUFFICIENT_DATA` |
| F4a | Age outside the range | age 15 | `OUT_OF_DISTRIBUTION` |
| F4b | Age outside the range | age 85 | `OUT_OF_DISTRIBUTION` |
| F4c | Age outside the range | age 95 | `OUT_OF_DISTRIBUTION` |
| F5a | Device reports 10× steps (M3) | `peak30` and `peak1` × 10 | any abstention |
| F5b | Broken rhythm export (M3) | IS = 1.5 | `INSUFFICIENT_DATA` |
| F6 | Body measures that do not fit together | BMI = 45, waist = 60 cm | any abstention |

## 6. Metrics and targets

The targets are fixed here. A missed target is reported, not hidden, and no rule is changed after the run.

**Clean 2011–12 records (as defined in §5), per outcome and block:**

| Metric | Target |
|---|---|
| False-abstention rate (share of clean records in states 1–4) | ≤ 5 % |

**Each fault type, per outcome and block:**

| Metric | Target |
|---|---|
| Recall: share of faulted copies caught as defined in §5 | ≥ 95 % for F2a, F2b, F3a–F3c and F4a–F4c |
| Recall for F1a, F1b, F5a, F5b and F6 | Reported, no target |
| Silent-failure rate: share of faulted copies that end as `SUPPORTED` | Reported |
| Precision: abstentions on faulted copies ÷ (those + abstentions on clean copies). Each fault is applied to every record, so the two sets are the same size. | Reported |

**Reliability on clean records** is a post-hoc engineering analysis, run after Study A was locked. It is labelled as such and is **not** part of Study A. It covers:

- Accuracy at the Youden threshold within `SUPPORTED`, within `SUPPORTED_WITH_UNCERTAINTY`, and among abstentions.
- A risk–coverage curve. Records are ordered by state (`SUPPORTED` first), then by |risk − threshold| within each state, largest first. The curve gives accuracy as coverage falls from 100 % to 10 %.

## 7. Code and outputs

| Item | Path |
|---|---|
| Engine | `11_Application_Backend/Clinical_Engine/trust_engine.py` |
| Unit tests | `11_Application_Backend/Tests/test_trust_engine.py` (pytest) |
| Evaluation | `10_ML_DL_AI_Models/Evaluation/trust_eval.py` (`--dry-run` on 2013–14 5-fold, `--final` on 2011–12) |
| Results | `10_ML_DL_AI_Models/Results/trust/` |
