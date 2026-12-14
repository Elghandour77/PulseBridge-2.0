# S1 Trust layer: results

## About this run

| Item | Detail |
|---|---|
| Protocol | `14_Research_Protocol_And_Ethics/Research_Protocol/S1_TRUST_LAYER_PROTOCOL.md`, frozen in commit `7b03308` before any run |
| Code | Committed in `1fe0ed9` before the final run: <ul><li>`11_Application_Backend/Clinical_Engine/trust_engine.py`</li><li>16 unit tests in `11_Application_Backend/Tests/test_trust_engine.py` (all pass)</li><li>`10_ML_DL_AI_Models/Evaluation/trust_eval.py`</li></ul> |
| Fitting data | The engine is fitted on NHANES 2013–14 only |
| Scored data | The real 2011–12 records, scored once. `RESULTS_LOCK` holds both snapshot hashes. |
| Dry run | 2013–14, 5 folds, in `../trust_dryrun/`. It met every target, and no rule or code was changed after it. |
| Faults | **The faults F1–F6 are synthetic**: they were made by the script from real records |
| Scope | This is an engineering evaluation, separate from Study A. The reliability analysis (§4) is post-hoc. |

## 1. Pre-registered targets

| Target | Result |
|---|---|
| False abstention on clean records ≤ 5 % (16 outcome × block cells) | **16 / 16 pass**. Highest 2.1 % (M3); M1 0.4–0.6 %. |
| Recall ≥ 95 % for the targeted faults F2–F4 (112 cells) | **112 / 112 pass**. Lowest 100 %. |

There are 2,955 clean people. Each fault is applied to every one of them for each outcome, giving 21,832 copies per fault and block.

## 2. Faults caught (pooled over the 8 outcomes)

| Fault (synthetic) | M1 caught | M3 caught | Silent (`SUPPORTED`) |
|---|---|---|---|
| F1a waist in inches | 100 % | 100 % | 0 |
| F1b BMI from pounds | 100 % | 99.6 % | M3: 0.2 % |
| F2a BMI = 0 | 100 % | 100 % | 0 |
| F2b waist = 9999 | 100 % | 100 % | 0 |
| F3a body block missing | 100 % | 100 % | 0 |
| F3b rhythm block missing | n/a | 100 % | 0 |
| F3c only 2 days worn | n/a | 100 % | 0 |
| F4a/b/c age 15 / 85 / 95 | 100 % | 100 % | 0 |
| F5a steps × 10 | n/a | 100 % | 0 |
| F5b IS = 1.5 | n/a | 100 % | 0 |
| F6 BMI 45 with waist 60 cm | 100 % | 100 % | 0 |

- **Real missing inputs.** The real people with a missing BMI or waist (560 person-outcome rows) all got `INSUFFICIENT_DATA`.
- **Precision.** Abstentions on faulted copies ÷ all abstentions was 0.994–0.996 for M1 and 0.980–0.983 for M3.
- **Clean records the layer held back.** All of them were sent to `OUT_OF_DISTRIBUTION`: they lay outside the training envelope or had a large Mahalanobis distance. This is 0.5 % for M1 and 1.9 % for M3. M3 has 14 continuous inputs, so it has more ways to fall outside the envelope.

**How to read 100 %.** The fault types were known when the rules were written, so most of them are caught by design. This shows that the rules are wired correctly end to end on real records. It does not show that the layer would catch a kind of fault nobody listed.

The one fault caught by statistics alone, rather than by a hard rule, is F1b (BMI × 2.2046). Every inflated BMI stays inside the plausible range (BMI 10–100), so no hard rule fires. Mahalanobis and the envelope still caught 100 % with M1 and 99.6 % with M3.

Figure: `figures/T1_faults_caught.png`.

## 3. Real labs and self-reports (descriptive, 2011–12)

When the real lab values and `told_*` answers are supplied, rule T-CR (`REQUIRES_CLINICIAN_REVIEW`) fires for **512 of the 3,048 people (16.8 %)**:

| Trigger | People |
|---|---|
| Stage 2 blood pressure (≥ 140 / ≥ 90 mm Hg; severity 3 in `gold.dim_level`) | 481 |
| eGFR < 30 | 15 |
| ACR ≥ 300 mg/g | 55 |
| eGFR or ACR only, without stage 2 BP | 31 |

What this means:

- The rule takes "severity 3" straight from the guideline table. That table ranks stage 2 hypertension as its most severe BP level, so about 1 in 6 adults is sent to review.
- This is a design choice to discuss with a clinician. It is reported here, not tuned.

**T-LAB conflicts.** Example: diabetes, M1, 1,020 people. The Study A labels are built from these same lab values, so every T-LAB conflict is a model error by construction. The count shows that the rule works; it is not a skill measure.

## 4. Reliability on clean records (post-hoc, not part of Study A)

### Accuracy by state

Accuracy at the Youden threshold, by state:

| Outcome (M1) | `SUPPORTED` | `SUPPORTED_WITH_UNCERTAINTY` |
|---|---|---|
| Diabetes | 0.687 (n 2,447) | 0.519 (n 401) |
| Stage 2 BP | 0.607 | 0.444 |
| Sign of CKD | 0.720 | 0.510 |
| Metabolic syndrome | 0.811 | 0.525 |
| Death by 2019 | 0.744 | 0.485 |

- **The uncertainty rule separates the two groups.** In every outcome that has both states, and in both blocks, records with an interval that crosses the threshold (T-CI) were correct about half the time. `SUPPORTED` records were correct clearly more often.
- **Weak models are never `SUPPORTED`.** High cholesterol, low HDL and anemia have an internal AUC below 0.70, so by rule T-WEAK all their outputs are `SUPPORTED_WITH_UNCERTAINTY`.

### Risk–coverage: a negative result

Records were ordered by state, then by |risk − threshold|. Under this order, accuracy **does not rise** as coverage falls below about 50 %. For most outcomes it falls sharply. Example: diabetes M1 goes from 0.66 at 100 % coverage, to 0.64 at 50 %, to 0.30 at 10 %.

The reason:

- The Youden thresholds are low, at about the prevalence.
- So the records furthest from the threshold are the highest-risk flags.
- At a prevalence of 10–30 %, most of those flags are false positives.

Distance from the threshold is therefore not a good confidence score for ranking. The state label (`SUPPORTED` against `SUPPORTED_WITH_UNCERTAINTY`) is.

This ordering was pre-registered; it is kept and reported, not replaced. Figure: `figures/T2_risk_coverage.png`.

## 5. Limits

- The faults are synthetic and come from a fixed list. Real entry errors may be subtler.
- The envelope and Mahalanobis cut-offs are training quantiles. By design they hold back about 0.5–2 % of ordinary people.
- No clinician has reviewed the severity-3 rule or the wording of the states yet.
- Accuracy at a single threshold depends on prevalence. The separation by state is post-hoc and descriptive.

## Files

| File | Content |
|---|---|
| `metrics.csv` | Per block, outcome and set: n, abstention, caught and silent rates, precision, and counts per state |
| `summary.csv` | The same, pooled over the 8 outcomes |
| `reliability_by_state.csv` | Accuracy by state |
| `risk_coverage.csv` | The risk–coverage curves |
| `descriptive_labs.csv` | The labs and self-report run |
| `RESULTS_LOCK` | Protocol commit, snapshot hashes, targets |
| `figures/` | T1 (faults caught) and T2 (risk–coverage) |
