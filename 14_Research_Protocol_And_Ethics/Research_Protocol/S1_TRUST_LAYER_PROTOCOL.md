# S1 Trust layer: protocol (draft, not yet frozen)

**Status:** Draft, written 2026-12-14 before any trust-layer code exists. It is frozen in git **before** the fault-injection run, in the same way as the Study A protocol.

**Scope:** Engineering. The trust layer is evaluated with **synthetic faults injected into real NHANES records**, labelled as synthetic. It makes no clinical claim.

## 1. What the layer does

For each person and each of the 8 outcomes, the layer returns:

- one **state**
- the reasons for that state
- the risk, when one is given
- **provenance**: model, training data hash, rules fired, and the Bronze column behind each input

## 2. States

States are checked in this order; the first one that applies wins.

| # | State | When it applies | Source of the rule |
|---|---|---|---|
| 1 | `REQUIRES_CLINICIAN_REVIEW` | A measured value the person supplies is in the most severe guideline level: eGFR < 30 (KDIGO G4–G5), urine ACR ≥ 300 mg/g (KDIGO A3), LDL ≥ 190 or triglycerides ≥ 500 mg/dL (ATP III "very high") | `gold.dim_level`, severity 3 |
| 2 | `INSUFFICIENT_DATA` | A required input of the model block is missing, or is outside the plausible range of `meta.measure` (Silver rule C2: BMI 10–100, waist 40–200 cm, and so on). For rhythm blocks, also fewer than 3 valid days. | `meta.measure`, rule C2, protocol §3 |
| 3 | `OUT_OF_DISTRIBUTION` | Age outside 20–79 (rule P2), **or** any model input outside the 0.5–99.5 percentile envelope of the 2013–14 training data, **or** the Mahalanobis distance of the standardized inputs above the 99.5th percentile of the training distances | Training cycle only |
| 4 | `CONFLICTING_EVIDENCE` | A measured value that defines the outcome (for example HbA1c for diabetes) disagrees with the model's flag. Or a self-reported diagnosis (`told_*` = yes) meets a low-risk flag. The measured value wins and is shown. | 1.0 rules H1–H4, `gold.dim_level` |
| 5 | `SUPPORTED_WITH_UNCERTAINTY` | The 95 % interval of the risk from 200 bootstrap refits on 2013–14 contains the Youden threshold. Or the model's internal (2013–14 out-of-fold) AUC is below 0.70: high cholesterol, anemia and low HDL. | Study A dry run (`study_a_dryrun/metrics.csv`) |
| 6 | `SUPPORTED` | None of the above | |

**Abstention** means one of the states 1–4.

## 3. Models

- **Default block: M1** (age, sex, BMI, waist). This follows Study A: rhythm added no confirmed gain.
- **M3** is also evaluated, to exercise the rhythm and wear-quality checks.
- Each model is the 1.0 logistic pipeline, fitted on 2013–14 only.

## 4. Fault injection (synthetic, labelled)

Each fault is applied to a copy of every 2011–12 test record, one fault type per copy. The expected state is fixed here, before the run.

| Fault | Example | Expected state |
|---|---|---|
| F1a, wrong unit: waist in inches | waist ÷ 2.54 | `INSUFFICIENT_DATA` or `OUT_OF_DISTRIBUTION` |
| F1b, wrong unit: BMI computed from pounds | BMI × 2.2046 | `INSUFFICIENT_DATA` or `OUT_OF_DISTRIBUTION` |
| F2, impossible value or survey code | BMI = 0; waist = 7777 or 9999 | `INSUFFICIENT_DATA` |
| F3, missing block | BMI and waist blank; for M3, rhythm blank or n_days = 2 | `INSUFFICIENT_DATA` |
| F4, age outside range | 15, 85, 95 | `OUT_OF_DISTRIBUTION` |
| F5, device shift (rhythm, M3 only) | steps × 10; IS > 1 | `OUT_OF_DISTRIBUTION` or `INSUFFICIENT_DATA` |
| F6, inconsistent body measures | BMI 45 with waist 60 cm | `OUT_OF_DISTRIBUTION` |

**Real checks (no injection):**

- 2011–12 people whose real measured values are severe go to `REQUIRES_CLINICIAN_REVIEW`.
- Real HbA1c that disagrees with the flag goes to `CONFLICTING_EVIDENCE`.

## 5. Metrics and targets

The targets are fixed now. Misses are reported, not hidden.

**Clean records:**

- False abstention rate: target ≤ 5 %.

**Faulted records, per fault type:**

- Abstention recall: target ≥ 95 % for F2, F3 and F4.
- For F1, F5 and F6: reported, no target.

**Mixed set (clean plus faulted):**

- Abstention precision.
- Silent failures: faulted records that receive `SUPPORTED`.
- Risk–coverage curve on the clean test records: accuracy at the Youden threshold among the people kept, as coverage falls.
  - This reuses the 2011–12 labels after Study A is locked. It is a post-hoc engineering analysis, labelled as such, and **not** part of Study A.

## 6. Planned code (not written yet)

- `11_Application_Backend/Clinical_Engine/trust/trust_engine.py`
- tests in `11_Application_Backend/Tests/`
- the evaluation script in `10_ML_DL_AI_Models/Evaluation/trust_eval.py`
- results in `10_ML_DL_AI_Models/Results/trust/`
