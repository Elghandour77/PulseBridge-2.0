# PulseBridge 2.0: Research Blueprint and Feasibility Decision

**Date:** 2026-12-14
**Status:** Phase 1 output. Nothing here is a result. Every claim about other work links to the page it was checked against on this date. Where a detail could not be confirmed, it says so.

---

## 1. Where PulseBridge 1.0 stands (the honest starting point)

On 3,088 US adults from NHANES 2013–14, wrist step and sleep features gave **no statistically confirmed gain** over age, sex, BMI and waist for any of 8 check-up outcomes.

- Body measures moved diabetes-range HbA1c from AUC 0.725 to 0.788.
- Logistic regression was best or tied in 5 of 8 outcomes. The MLP overfitted.

This negative result is the project's strongest asset. 2.0 must build on it, not hide it.

## 2. Literature check: what is already solved

These items were checked on 2026-12-14. A full systematic review is still to do; this is a feasibility scan.

| # | Work | Population / data | What it shows | What it means for us |
|---|---|---|---|---|
| L1 | Saint-Maurice et al., *JAMA* 2020;323(12):1151–60 ([PubMed](https://pubmed.ncbi.nlm.nih.gov/32207799/)) | NHANES, hip accelerometer, mortality | Step intensity (peak-30 cadence) not linked to mortality **after adjusting for total steps**: HR 0.90 (0.65–1.27) | Richer step features may add nothing beyond volume. This supports our null. |
| L2 | Master et al., *Nat Med* 2022;28:2301–08 ([PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC9671804/)) | All of Us, 6,042 with own Fitbit plus health records, median about 4 years | Steps are associated with lower incidence of obesity, sleep apnea and other conditions. Diabetes and hypertension curves flatten above about 8–9k steps. | The closest **longitudinal** design. It is association, not incremental prediction over body measures. |
| L3 | NHANES 2011–14 rest-activity rhythm and diabetes ([PMC9013003](https://pmc.ncbi.nlm.nih.gov/articles/PMC9013003)); authors not yet confirmed | NHANES 2011–14 wrist | A weaker 24-h rhythm is associated with diabetes in all race/ethnic groups | Association only. No test of added discrimination over BMI and waist. |
| L4 | Rest-activity rhythm and mortality, *Sci Rep* 2022 ([PMC9712599](https://pmc.ncbi.nlm.nih.gov/articles/PMC9712599)) | 7,252 adults, NHANES 2011–14, deaths to 2019 | Lower relative amplitude is associated with all-cause, CVD and cancer mortality | Same data family as ours. Association, adjusted hazard ratios, not ΔAUC. |
| L5 | Cichosz et al., *BioMedInformatics* 2025;5(1):1 ([MDPI](https://www.mdpi.com/2673-7426/5/1/1)) | NHANES 2011–14 activity monitor; undiagnosed T2D and prediabetes | Explainable ML from activity data. **BMI, waist and blood pressure were deliberately left out.** | **Closest prior work.** It leaves open exactly our question: does wrist data add anything once body measures are known? |
| L6 | Framingham, *PLoS ONE* 2020 ([PMC7295223](https://pmc.ncbi.nlm.nih.gov/articles/PMC7295223/)); Maastricht ([PMC5884554](https://pmc.ncbi.nlm.nih.gov/articles/PMC5884554/)) | 1,268 older adults (hip Actical); Maastricht cohort | Activity is associated with CKD markers | No wrist, NHANES 2011–14, incremental-prediction study of CKD was found in this scan. |
| L7 | Wearable deviation from a personal baseline for COVID-19: *Nat Biomed Eng* 2020 ([link](https://www.nature.com/articles/s41551-020-00640-6)), 5,262 people; *Nat Med* follow-up ([link](https://www.nature.com/articles/s41591-021-01593-2)) | Fitbit and Apple Watch resting heart rate | A streaming median of overnight resting heart rate as the personal baseline, with deviation alerts | **Personal baseline is already established.** It needs weeks of heart-rate data, which NHANES does not have. |
| L8 | Resting heart rate varies by up to about 70 bpm between people, *PLoS ONE* 2020, about 92k Fitbit users (seen in search; to read in full) | Fitbit | Strong case for per-person norms | Motivates the product, not our research data. |
| L9 | Zeevi et al., *Cell* 2015 ([PubMed](https://pubmed.ncbi.nlm.nih.gov/26590418/)); Berry et al. *Nat Med* 2020, PREDICT 1, n=1,002 ([link](https://www.nature.com/articles/s41591-020-0934-0)) | CGM plus meals plus microbiome | Personal post-meal glucose prediction; glycemic r = 0.77 | **CGM meal-response prediction is solved at a scale we cannot reach.** |
| L10 | Human Phenotype Project, *Nat Med* 2025 ([PubMed](https://pubmed.ncbi.nlm.nih.gov/40665053/)) | About 28k enrolled, more than 13k first visits, CGM, sleep, diet | Deep phenotyping plus a diet and CGM foundation model | Access by application only, through humanphenotypeproject.org. Not available to us now. |
| L11 | BIG IDEAs Lab dataset, PhysioNet v1.1.3 ([link](https://www.physionet.org/content/big-ideas-glycemic-wearable/)) | **16 people**, 8–10 days, Dexcom G6 plus Empatica E4, food logs; ODC-By licence | Open, real, linked within each person | Too small for any population claim. Good only for engineering and an exploratory case series. |
| L12 | Linear programming for diets, review of 52 papers, *Front Nutr* 2018 ([PMC6021504](https://pmc.ncbi.nlm.nih.gov/articles/PMC6021504)) | Diet optimization | Nutrient and cost constraints are standard; **acceptability is the open problem** | Meal optimization is not new. A culture-specific, preference-aware version is a modest but real gap. |
| L13 | Wearable accuracy reviews: *JMIR mHealth* 2020, 158 publications ([link](https://mhealth.jmir.org/2020/9/e18694)); JMIR 2022 ([link](https://www.jmir.org/2022/1/e30791)); *Sports Med* 2024 umbrella review of 249 validation studies ([link](https://link.springer.com/article/10.1007/s40279-024-02077-2)) | Consumer devices | Steps are good in the lab; heart rate varies by brand; energy expenditure is poor. Heterogeneity blocks meta-analysis. | **Device-agnostic claims cannot be validated without paired-device data.** |
| L14 | IEEE 1752.1-2021, Open mHealth schemas ([IEEE](https://standards.ieee.org/ieee/1752.1/6982/)) | Standard | JSON schemas for sleep and physical activity, plus metadata | Use for the canonical data model. Do not invent one. |
| L15 | Nutrition5k, CVPR 2021 ([paper](https://openaccess.thecvf.com/content/CVPR2021/html/Thames_Nutrition5k_Towards_Automatic_Nutritional_Understanding_of_Generic_Food_CVPR_2021_paper.html)) | About 5k US cafeteria plates | Nutrient estimation from images | No Egyptian dishes. A scanner trained on it would not know koshari. |
| L16 | Egypt food composition: NNI 1996 table, listed by FAO INFOODS ([link](https://www.fao.org/infoods/infoods/tables-and-databases/egypt/en)) | 115 pages, printed | The national reference | **No open digital copy found.** A newer edition was not found. |

**Access facts checked:**

- **Fitbit Web API:** being replaced by the Google Health API. Google's page gives a shut-off of 30 Oct or 2 Nov 2026, so it is probably **already off** today. The new scopes are "Restricted" and need a security review.
- **WHOOP API:** OAuth 2.0. Needs a paid WHOOP membership and device.
- **All of Us:** a non-US researcher needs an institutional Data Use and Registration Agreement (DURA), which takes months.
- **Licences:** USDA FoodData Central is CC0 (public domain). Open Food Facts is ODbL (share-alike).

## 3. Research gap matrix (summary; the full sheet is `RESEARCH_GAP_MATRIX.xlsx`)

| Question | Already answered? | Gap left |
|---|---|---|
| Is wrist activity associated with diabetes, CKD or mortality? | Yes (L2–L4, L6) | None worth a paper |
| Does wrist activity **add discrimination beyond age, sex, BMI and waist**, across many check-up outcomes? | Not found (L5 left body measures out) | **Yes.** PulseBridge 1.0 answered it on one cycle, with a null. |
| Does that answer **hold in an independent sample**, tested once, after pre-registration? | Not found | **Yes. This is the strongest, most feasible contribution.** |
| Personal-baseline deviation detection | Yes (L7) | Only with longitudinal heart-rate data that we cannot access |
| CGM meal-response prediction | Yes (L9, L10) | Not at our data scale |
| Device-agnostic health models | Accuracy differs by brand (L13) | Not testable without paired devices |
| Culture-specific, preference-aware meal optimization with hard medical constraints | LP diets are standard; acceptability is open (L12); no open Egyptian recipe composition data (L16) | **Modest gap.** It can be tested computationally. |

**We found no prior study that does what §6 proposes.** That is not proof that none exists. The paper must say "we found no" and never "first".

## 4. The three directions, scored

Scale: 1 = poor, 5 = strong. Scores are judgments made on the evidence above.

| | A. Quality-aware, device-agnostic modeling | B. Personal-baseline multimodal | C. Evidence-grounded, preference-aware nutrition | A′. **Cross-cycle, pre-registered test of 24-h rhythm beyond body measures** |
|---|---|---|---|---|
| Novelty | 3 | 2 (L7 exists) | 3 | 3 |
| Feasibility for 2 students | 2 | 1 | 3 | **5** (data on disk, warehouse ready) |
| Data available | 1 (no paired-device cohort with labels) | 1 (NHANES ≈ 7 days; BIG IDEAs n=16; AoU/HPP closed to us) | 2 (USDA CC0 yes; Egyptian data no) | **5** |
| Technical difficulty | 4 | 4 | 3 | 2 |
| Validation difficulty | 5 | 5 | 3 (constraints: computational; adherence: needs people) | 2 |
| Publication potential | 2 | 1 | 3 | **4** |
| Main risk | Claims we cannot test | Must fake longitudinal data | Invented nutrient values | The holdout confirms the null. **That is still publishable.** |

**Combining all five engines into one paper:** novelty sounds high, but feasibility is 1. A paper that claims everything proves nothing. **Rejected as a research claim.** It is kept as a product vision.

## 5. Why not the full vision now

- **Personal baseline (Engine 2):** no dataset we can access has weeks of heart rate plus clinical outcomes. Building it on synthetic data would break rule 12.
- **CGM and meal response (Engine 3, §3.6):** solved at scale by L9 and L10. Our 16 people cannot add to that.
- **Food scanner (§3.4):** no Egyptian food image set exists, and Nutrition5k is US cafeteria food. It would need our own photo collection with weighed portions, which is a separate study with ethics approval.
- **Device integrations (Engine 1, Phase 9):**
  - HealthKit needs an Apple developer account, an iPhone and a Mac.
  - WHOOP needs a membership.
  - Fitbit's old API is being shut down.
  - These can be built as **clearly labelled demo connectors**, not research.
- **LLM coach (Part 8):** possible as a product feature. It is never evidence.

## 6. DECISION: **CONDITIONAL GO**, on a narrowed scope

### Primary research contribution (one focused question)

> **RQ1.** In an independent NHANES cycle (2011–12), never used for model building, does a pre-registered set of 24-hour wrist-activity rhythm features improve discrimination of eight check-up outcomes beyond age, sex, BMI and waist, and beyond the static wrist features of PulseBridge 1.0?

The models are trained only on 2013–14 and tested **once** on 2011–12.

**Honesty note:** both cycles use the same survey and the same wrist device. This is a temporal, independent-sample validation, not a different population. The paper must say so.

### Secondary contributions (limited)

- **S1. Trust layer (engineering, measured).** Every output gets one of these states: `SUPPORTED`, `SUPPORTED_WITH_UNCERTAINTY`, `INSUFFICIENT_DATA`, `CONFLICTING_EVIDENCE`, `OUT_OF_DISTRIBUTION`, `REQUIRES_CLINICIAN_REVIEW`. Each state carries provenance back to Bronze. It is tested by injecting labelled faults into real NHANES records: wrong units, impossible values, missing blocks, ages outside the training range. Measures: abstention precision and recall, and coverage against reliability. The faults are synthetic and are labelled as such.
- **S2. Egyptian meal optimizer (product, checked computationally).** Allergies and medical limits are hard constraints. Preferences are soft. Ingredient nutrients come from USDA FoodData Central (CC0). Egyptian dishes are built as recipes: ingredient, grams, method.
  - Every cooked-dish value is flagged `UNVERIFIED` until a documented yield or retention source is chosen. No invented values.
  - Plans N0, N1 and N2 are compared on constraint violations, nutrient-target error, cost and variety, using **synthetic demo personas, labelled as such**.
  - N3 (adaptive) and adherence need a real user study with ethics approval. Deferred.

### Conditions (all must hold before M2)

1. The user and the supervisor (Dr. Omar M. Elzeki) agree to this narrowed scope.
2. **Defend 1.0 first.** 1.0 stays frozen. 2.0 can be one "next step" slide at the defense.
3. The pre-registration (§7) is committed to git, with its hash, **before** any 2011–12 outcome is computed.
4. Permission to download 3 CDC files: `DR1TOT_G`, `ALB_CR_G` and `KIQ_U_G`. Sizes will be shown before downloading.

### NO-GO for now (moved to the product roadmap, never claimed as research)

- Personal baselines with clinical meaning
- CGM meal response
- The food scanner
- Device-agnostic claims
- LLM explanations as evidence
- Lab OCR as research

Lab OCR can be built as a product feature with mandatory human confirmation.

## 7. Study A protocol outline (to be frozen as the pre-registration in M1)

**Data**

- **Train:** NHANES 2013–14 adults aged 20 or over, the 1.0 cohort (n = 3,088).
- **Test:** NHANES 2011–12 adults aged 20 or over, with the same inclusion rules. The exact n is known only after the build.
- **Valid wrist data:** days with at least 1,200 worn minutes; at least 3 valid days. These are the rules used in the pilot, and they are fixed now.

**Outcomes**

The same 8 definitions as 1.0 (codebook and guidelines tables), computed identically per cycle. Death uses the linked NDI file to 2019. Follow-up is shorter for the later cycle, so this is reported, not hidden.

**Feature blocks (nested)**

| Block | Contents |
|---|---|
| M0 | Age, sex |
| M1 | + BMI, waist |
| M2 | + the 1.0 static wrist step and sleep features |
| M3 | + 12 rhythm features: peak-30, peak-1, minutes at 1–19 and ≥100 steps/min, active minutes, IS, IV, RA, M10 onset, L5 onset, SD of first-step hour, day-profile correlation |
| M5 | M3 + wear-quality indicators (valid days, worn minutes) |

M4 (personal baseline) is **dropped**: 7 days is not a baseline. This is stated in the paper.

**Models**

- Primary: standardized logistic regression, the 1.0 winner.
- Sensitivity: XGBoost with 1.0 settings.
- Every scaler, imputer and model is fitted on 2013–14 only.

**Hypotheses** (fixed before testing)

- **H1 (primary, from the pilot):** CKD AUC(M3) − AUC(M1) > 0 in 2011–12. Tested with a 2,000-sample paired bootstrap 95% CI.
- **H2 (replication of the 1.0 null):** diabetes-range HbA1c ΔAUC(M3 − M1) does not differ from 0.
- **Secondary:** the other outcomes and contrasts (M2 − M1, M3 − M2, M5 − M3). Holm-adjusted. Labelled exploratory.

**Metrics**

ROC-AUC, PR-AUC, Brier score, calibration intercept and slope **in 2011–12** (this measures transport), MCC, sensitivity and specificity at the 1.0 thresholds, and decision curves for CKD and diabetes. Subgroups by sex, age band and race/ethnicity, reported descriptively.

**Survey design**

The primary analysis is unweighted (it is about discrimination). A weighted sensitivity analysis uses the MEC weights. Weighted prevalence is reported.

**Leakage rules**

- No 2011–12 outcome is looked at before the protocol hash is in git.
- The test set is scored once.
- Any later change is labelled post-hoc.

**Precision, stated in advance**

The pilot's ΔAUC intervals were about ±0.012 wide. A test set of similar size cannot separate effects smaller than about 0.01 from zero. The paper says so.

**Pre-registered expectation**

L1, the 1.0 null and the multiple looks in the pilot all point the same way: **the most likely result is that rhythm adds little or nothing.** A confirmed null in an independent sample is the deliverable. It is not a failure.

## 8. Roadmap (milestones; each one ends with PROJECT_STATE updated)

| M | Content | Done when | Rough effort |
|---|---|---|---|
| M1 | Pre-registration frozen; dataset registry; manifests; 3 downloads with permission | Protocol hash in git; manifests have SHA-256 | 2–3 days |
| M2 | 2011–12 cycle through Bronze, Silver and Gold, with a `cycle` key; reuse the 51 gates; reproduce the 2011–12 codebook counts | All gates pass for both cycles; 2013–14 numbers unchanged (regression check against v1.0) | 1–2 weeks |
| M3 | Minute steps in Bronze; rhythm Gold table; `pytest` for every feature formula | Tests pass; features match the pilot on 2013–14 | 1 week |
| M4 | Study A: train on 2013–14, score 2011–12 once | Results tables plus figures, null or not | 1 week |
| M5 | S1 trust layer plus fault-injection evaluation | Abstention metrics | 1–2 weeks |
| M6 | S2 nutrition: USDA ingredients, Egyptian recipe base with sources, OR-Tools optimizer, constraint tests | Zero hard-constraint violations in tests | 2–3 weeks |
| M7 | App 2.0 design system and screens (Arabic RTL first), wired to M4–M6 | Runs locally; RTL tested | 3–4 weeks |
| M8 | Paper 2.0 (IEEE Word plus PDF), folders filled, final checklist | Every number traced to a file | 2 weeks |

Device connectors, lab OCR, the LLM coach and the scanner come **after M8**, as labelled product work.
