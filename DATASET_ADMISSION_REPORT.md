# Dataset Admission Report

**Date:** 2026-12-14. The full catalog is in `DATASET_CATALOG.xlsx`.

**Scores** run from 0 to 5 on each of these:

- authenticity and provenance
- clinical value
- longitudinal value
- same-person linkage
- access
- relevance to RQ1

**Rule:** a dataset with an authenticity score below 3 can never support a research claim.

**Goal:** the smallest set of data that answers RQ1 rigorously.

| Dataset | Auth. | Clinical | Longit. | Linkage | Access | RQ1 | Decision |
|---|---|---|---|---|---|---|---|
| NHANES 2013–14 (CDC), already in the warehouse | 5 | 5 | 1 | 5 (SEQN) | 5 (public) | 5 | **Core: training cohort** |
| NHANES 2011–12 (CDC); 22 of 25 needed files on disk | 5 | 5 | 1 | 5 (SEQN) | 5 | 5 | **Core: independent test cohort.** Missing: `DR1TOT_G`, `ALB_CR_G`, `KIQ_U_G` |
| PhysioNet minute-level step counts, NHANES 2011–14, v1.0.2 (on disk, 31 MB `.xz`, both cycles) | 5 | 3 | 1 (7 days) | 5 (SEQN) | 5 (open) | 5 | **Core: rhythm features** |
| NCHS linked mortality to 2019, both cycles (on disk) | 5 | 5 | 4 | 5 (SEQN) | 5 (public-use file) | 4 | **Core: death outcome.** Follow-up differs by cycle, so this is reported. |
| Fitbit, Zenodo record 53894 (in the 1.0 warehouse) | 4 | 1 | 2 | 0 with NHANES | 5 | 1 | **Engineering test set.** Never linked to NHANES. |
| BIG IDEAs Lab Glycemic Variability and Wearable, PhysioNet v1.1.3 (not downloaded; ODC-By) | 5 | 3 | 2 (8–10 days) | 5 within the dataset | 5 | 0 | **Exploratory or engineering only** (n = 16). Download later, only if a product feature needs CGM test data. |
| USDA FoodData Central (CC0) | 5 | n/a | n/a | n/a | 5 | 0 | **Core for S2** (ingredient nutrients) |
| Open Food Facts (ODbL, share-alike) | 3 (crowd-sourced) | n/a | n/a | n/a | 5 | 0 | **Optional for S2**, packaged Egyptian products only. Values are tagged "label-reported". |
| Egypt NNI Food Composition Tables 1996 (via FAO INFOODS) | 5 | n/a | n/a | n/a | 1 (printed; no open digital copy found) | 0 | **Wanted for S2.** Ask NNI or the university library. Do not re-type it without permission. |
| Nutrition5k (Google, CVPR 2021) | 5 | n/a | n/a | n/a | 5 | 0 | **Deferred** (scanner is out of scope; US food) |
| Human Phenotype Project | 5 | 5 | 5 | 5 | 1 (application) | 2 | **Not available now** |
| All of Us | 5 | 5 | 5 | 5 | 1 (needs institutional DURA) | 3 | **Not available now** |
| UK Biobank | 5 | 5 | 5 | 5 | 1 (paid application) | 3 | **Not available now** |
| WESAD, PPG-DaLiA, PAMAP2 | 5 | 1 | 1 | within each set | 5 | 0 | **Not needed.** No check-up outcomes. |
| Kaggle `archive (6)` "WHOOP 100k" | 1 | 0 | 0 | 0 | 5 | 0 | **Rejected.** See note 1. |
| Kaggle `archive (4)` "wearable devices performance" | 1 | 0 | 0 | 0 | 5 | 0 | **Rejected.** See note 2. |
| Kaggle `archive (8)` "Diabetes Classification" | 2 | 2 | 0 | 0 | 5 | 0 | **Rejected.** See note 3. |
| Kaggle `archive (5)` health-dataset catalog | n/a | n/a | n/a | n/a | 5 | 0 | **Not a dataset.** Used only as a list of leads. |

**Rejection notes.** These checks were done earlier in this project:

1. **`archive (6)`, "WHOOP 100k":** `sleep_performance` is always 100. corr(age, HRV) is 0.04, while real cohorts show a clear fall with age. Sleep stages sum exactly to sleep hours. Values are constant per user. Conclusion: synthetic.
2. **`archive (4)`, "wearable devices performance":** the same model, Apple Watch SE 3, is priced anywhere from $202 to $844. Conclusion: synthetic.
3. **`archive (8)`, "Diabetes Classification":** 5,132 rows with lab values and a Diagnosis column at 38.8 %. No source is named, and the gender field contains a stray "f" value. Conclusion: provenance unknown.

## Linkage statement

The only same-person links used for research are NHANES SEQN links: exam, lab, diet, minute steps and mortality, within the same cycle.

- No person is linked across cycles. The 2011–12 and 2013–14 samples are different people.
- No person is linked across datasets: Fitbit, BIG IDEAs and NHANES are never joined at person level.

## Preservation rules (to be applied in M1)

- Raw files stay in `C:\PulseBridgeData\landing`. They are never overwritten and never copied into this folder.
- `01_Raw_Datasets/Data_Manifests/` gets, for each file: source URL, download date, licence, SHA-256, and row and column counts. The existing `_manifest.csv` already holds SHA-256 values for 49 files and will be reused.
