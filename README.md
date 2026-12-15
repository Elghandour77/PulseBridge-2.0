# PulseBridge 2.0

PulseBridge 2.0 is a public-health data warehouse with three pieces of work built on it, and a local Arabic-first app that shows them. It is a student project for the Data Mining and Data Warehousing course at New Mansoura University. PulseBridge 1.0 is frozen (git tag `v1.0-frozen` in `../warehouse`) and nothing here changes it.

**It is not a medical device.** No part has been validated in a clinical study or reviewed by a clinician.

## What was done, and what came out

| Work | Question | Result (locked) | Report |
|---|---|---|---|
| **Study A** (the research question, pre-registered) | Does a week of wrist-activity rhythm improve risk prediction for 8 check-up outcomes beyond age, sex, BMI and waist, in people never used to build the models? Trained on NHANES 2013–14 (n = 3,085), tested once on 2011–12 (n = 3,048). | **No confirmed gain.** CKD sign ΔAUC +0.011 [−0.001, +0.025] (H1 not confirmed); the 1.0 null for diabetes replicated; the largest gain the data allow for any outcome is +0.033 AUC. | `10_ML_DL_AI_Models/Results/study_a/STUDY_A_RESULTS.md`, paper in `12_Paper_Draft/` |
| **S1 trust layer** (engineering) | Can the model refuse to answer when the input is wrong or missing? | Clean records: false abstention ≤ 2.1 % in 16/16 cells. Targeted synthetic faults caught in 112/112 cells. Ordering by distance to the threshold did **not** work (negative result). | `10_ML_DL_AI_Models/Results/trust/TRUST_RESULTS.md` |
| **S2 Egyptian meal planner** (engineering) | Can a 7-day Egyptian plan meet sodium, saturated-fat and fiber limits from the warehouse, with allergies? | **0 hard-constraint violations** in 1,582 plan-days (300 synthetic profiles). Vegetarians got **no** plan (0/45) with the current dishes; wheat allergy 8/24. | `10_ML_DL_AI_Models/Results/nutrition/NUTRITION_RESULTS.md` |
| **App 2.0** | Show all of this to a person, honestly | Runs locally; Arabic RTL and English; 4 screens; nothing stored | `11_Application_Backend/README.md` |

Synthetic data is used only to test S1 and S2, and it is always labelled synthetic. Every claim about people comes from real public data.

## The data path

```
CDC NHANES 2013-14 + 2011-12, NCHS mortality, PhysioNet minute steps, guideline table
   -> 01 Raw (originals, hashed) -> 02 Bronze (as delivered) -> 03 Silver (cleaned, rejects logged)
   -> 04 Gold (star schema, quality gates) -> 05 frozen analysis snapshots
   -> 10 Study A, S1, S2 -> 11 App   |   12 Paper
```

Same SQL for both cycles, one database each (`pb2_h`, `pb2_g`). The 2013–14 rebuild matched 1.0 in 69 of 69 checks. Lineage of every feature: `06_Data_Lineage/`.

## Folders

| Folder | What is in it |
|---|---|
| `01_Raw_Datasets` | Original files of 6 datasets (out of git), sources, licences, manifests with SHA-256 |
| `02_Bronze`, `03_Silver`, `04_Gold` | SQL, generated schema, CSV exports (out of git) with a manifest; Gold dictionary |
| `05_Flatten_Gold_Dataset` | The exact files the models used, with a dictionary of targets and predictors |
| `06_Data_Lineage` | Word lineage report, diagrams, source-to-Gold mapping |
| `07_Descriptive_Reports` | Word report on every Gold table, column, unit and definition |
| `08_Reports_About_Gold` | Source analysis, semantic layer, joins, business rules |
| `09_EDA` | Code, notebook, figures, report, Excel, text summary |
| `10_ML_DL_AI_Models` | Feature code, evaluation scripts, locked results, model artifact |
| `11_Application_Backend` | Trust engine, meal planner, FastAPI backend, Arabic-first frontend, tests |
| `12_Paper_Draft` | IEEE Word and PDF manuscript (Study A), its source, supplementary tables and figures |
| `13_Requirements_Related_To_Paper` | Reference PDFs held, Zotero export, all figures, all research tables in one workbook |
| `14_Research_Protocol_And_Ethics` | The three frozen protocols, consent, ethics, data access, privacy |
| `15_Reproducibility_And_Documentation` | Environment, requirements, install guide, reproduction scripts, tests, final checks |

Each folder has a README. Large or private files are kept out of git and listed with their hashes instead.

## Project files

| File | Purpose |
|---|---|
| `PROJECT_STATE.md` | What exists, what was verified, milestone log |
| `RESEARCH_BLUEPRINT.md` | Literature check, gap, decision, Study A outline, roadmap |
| `RESEARCH_GAP_MATRIX.xlsx` | Prior work compared with PulseBridge |
| `DATASET_CATALOG.xlsx`, `DATASET_ADMISSION_REPORT.md` | Which data was admitted or rejected, and why |
| `PRODUCT_REQUIREMENTS.md` | Users, needs, what is built and what is not |
| `SYSTEM_ARCHITECTURE.md`, `DATABASE_DESIGN.md`, `API_SPECIFICATION.md` | How it is built |
| `AI_ARCHITECTURE.md`, `NUTRITION_ENGINE_SPECIFICATION.md`, `UI_UX_DESIGN_SPEC.md` | The models, the meal planner, the app design |
| `SECURITY_AND_PRIVACY.md` | What is stored (nothing) and what is sent (nothing) |
| `IMPLEMENTATION_ROADMAP.md` | Milestones done and the work after M8 |
| `TEST_REPORT.md` | Every automated test and its result |
| `DECISION_LOG.md`, `CHANGELOG.md` | Decisions with rejected alternatives; changes |
| `FINAL_DELIVERY_CHECKLIST.md` | The final check, item by item, with open items |

## Reproduce

Install: `15_Reproducibility_And_Documentation/Installation_Guides/INSTALL.md`. Run the app:

```powershell
python -X utf8 -m uvicorn app:app --app-dir 11_Application_Backend/Backend --host 127.0.0.1 --port 8020
```

## Not built (and not claimed)

Wearable connections, lab-report upload, a food scanner, a chat coach, user accounts, a mobile app, and any clinical validation. See `IMPLEMENTATION_ROADMAP.md`.
