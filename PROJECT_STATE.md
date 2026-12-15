# PulseBridge 2.0: Project State

**Last update:** 2026-12-15
**Stage:** M1–M4 done. **Study A is scored, once.** H1 (CKD) is not confirmed: ΔAUC +0.011 [−0.001, +0.025]. H2: the 1.0 diabetes null replicated. Results: `10_ML_DL_AI_Models/Results/study_a/STUDY_A_RESULTS.md`.
**Decision:** CONDITIONAL GO on a narrowed scope. See `RESEARCH_BLUEPRINT.md` §6.
**Scope approved by the user on 2026-12-14** ("يلا نبدأ"). **Paper 2.0 on Study A is built** (IEEE Word + PDF, 9 pages): `12_Paper_Draft/`. **Trust layer S1 (M5) is built and tested**: `11_Application_Backend/Clinical_Engine/trust_engine.py`, results in `10_ML_DL_AI_Models/Results/trust/TRUST_RESULTS.md`. **App 2.0 (M7) runs locally**, Arabic RTL first: `11_Application_Backend/README.md`. **Egyptian nutrition S2 (M6) is built and tested**: 0 hard-constraint violations in 1,582 checked plan-days. Vegetarians get no plan with the current dish table (a negative result). Results: `10_ML_DL_AI_Models/Results/nutrition/NUTRITION_RESULTS.md`. The Food screen is live. **M8 is done (2026-12-15):** all 15 folders are filled, the 18 management files exist, and the final check passes (`FINAL_DELIVERY_CHECKLIST.md`): 84 tests, every paper number traced to a file, and a paper rebuild that is identical. **Open items** for the team leader or supervisor are listed in the checklist (ethics confirmation, students workbook in the handed-in copy, 26 reference PDFs not held). Nothing is pushed.

---

## 1. Preservation of PulseBridge 1.0

| Item | State |
|---|---|
| Git tag `v1.0-frozen` on `warehouse` `main` | Created 2026-12-14. Local only, not pushed. |
| Commits not pushed to `origin/main` | 8 |
| Untracked in git | `9_paper.zip`, which by rule stays out of git |
| Manuscript `.docx` SHA-256 (first 16 characters) | `c1c5507e24e235ce` |
| Manuscript `.pdf` SHA-256 (first 16 characters) | `31f89b1f333b369f` |
| App `app/PulseBridge.html` SHA-256 (first 16 characters) | `c27a1f05c559a252` |
| `PulseBridge_Submission.zip` SHA-256 (first 16 characters) | `23bc2b547fd57604` |
| Defense of 1.0 | **Not held yet.** 1.0 must not change before it is held. |

PulseBridge 2.0 lives in this separate folder, `PULSEBRIDGE_2.0/`. Nothing in `warehouse/`, `SUBMISSION/` or `app/` was modified.

## 2. Inventory: what really exists

"Verified" means it was checked on 2026-12-14 by running a command against the real file or database. It does not mean "read in a report".

| Component | Existing state | Verified? | Weakness | Recommended action |
|---|---|---|---|---|
| SQL Server warehouse | SQL Server 2022 Express (16.0.1000.6, RTM). Schemas: `bronze` 21 tables; `silver` 7 tables, 1 view; `gold` 10 tables, 9 views; `audit` 6 tables, 2 views; `meta` 4; `ml` 4 | Yes, by querying `sys.objects` | Express edition caps memory and database size. RTM build has had no cumulative update. | Keep it. Extend with a `cycle` key (2011–12 and 2013–14) instead of making a new database. |
| Quality gates | `audit.quality_gate`: Silver 70 rows (2 batches × 35), Gold 16. All pass. | Yes | Gates are checked per load, but there is no test runner outside SQL. | Reuse the same 51 gates per cycle. Add a cycle-equality gate. |
| Raw landing area `C:\PulseBridgeData\landing` | 49 files. Includes 22 NHANES 2011–12 (`_G`) files and the 2011–12 mortality file. `_manifest.csv` holds source and landing SHA-256 values. | Yes, listed | `DR1TOT_G` (diet), `ALB_CR_G` (urine albumin) and `KIQ_U_G` (kidney questions) are **missing** for 2011–12. | Download the 3 files, with permission. Record them in the manifest. |
| Minute-level steps (PhysioNet) | `data/inbox/nhanes_steps_2011_2014/csv/nhanes_1440_scsslsteps.csv.xz`, 31 MB. Both cycles. | Yes | Not loaded into SQL. Used only by a scratch pilot. | Load to Bronze as a cycle-aware table. |
| Python pipeline | About 5,600 lines: extract, reports, ML, paper analysis, delivery | Yes, line count | **No automated test suite** (no `tests/` directory, no `test_*.py`). | Add `pytest` checks for every new 2.0 module. |
| ML results 1.0 | `ml_outputs/` holds metrics, models compared, SHAP, calibration and screening figures; `ml.importance` in SQL | Yes, file list | Fixed to 2013–14. No external sample. | Frozen. 2.0 tests them once on 2011–12 (Study A). |
| App | `app/PulseBridge.html`, a single 180 KB file. Arabic and English (`lang`/`dir` switches), `localStorage`, print stylesheet, model coefficients embedded. | Partly: static inspection only | Loads Google Fonts from the internet, so it is not fully offline in its look. No device data, no lab import, no tests. Nutrition is basic. | Treat as the 1.0 prototype. The 2.0 app is new work (Phase 3+). |
| `product/` | `build_dataset.py`, `train_models.py`, `fetch_steps.py`, `model/model.json`, `results/validation.*` | Yes, file list | Separate from `warehouse/`, so there are two pipelines. | Document it. Merge into `10_ML_DL_AI_Models` later. |
| Paper 1.0 | `SUBMISSION/12_Paper_Latest`: 14 pages, IEEE style | Yes, earlier in this session | None blocking | Frozen. |
| Fitbit (Zenodo 53894) | In the warehouse as `fitbit_daily_steps` and `fitbit_sleep` | Yes, the files exist | Separate people from NHANES, never linked | Keep as an engineering test set only. |
| Rhythm pilot (12 features) | Scratch folder only. On 2013–14: CKD ΔAUC +0.014 [+0.001, +0.025]; diabetes +0.003, CI through 0 | Run once, earlier in this session | One look at 8 outcomes without correction, so it may be a false positive. | **Not a finding.** It only sets the pre-registered hypothesis for the 2011–12 test. |
| Downloaded Kaggle zips (`archive (4)/(5)/(6)/(8)`) | Examined earlier in this session | Yes | (6) and (4) look synthetic. (8) has unknown provenance. (5) is a catalog, not data. | Rejected. See `DATASET_ADMISSION_REPORT.md`. |
| Old copies `old_version/` (945 MB), `backups/` (249 MB) | Present | Sizes only | Large duplicates | Leave them. Do not copy into 2.0. |

## 3. What 1.0 does not have (so it must not be claimed)

- Any device API connection: HealthKit, WHOOP, Fitbit or Health Connect.
- Personal baselines over time. NHANES gives about 7 days per person, once.
- A lab report upload or OCR.
- A food database, recipe database, meal optimizer or food scanner.
- Any language-model feature.
- A user study. Only an SUS pilot exists, kept outside git.

## 4. Folder skeleton

The 15 required folders and their subfolders were created empty, matching the structure in the prompt. They will be filled milestone by milestone. Raw data is **not** copied in. `01_Raw_Datasets/Data_Manifests` will point to `C:\PulseBridgeData` by path and SHA-256.

## 5. M1 status

| Item | State |
|---|---|
| Pre-registration `STUDY_A_PREREGISTRATION.md` | Frozen in git commit `b1c8397`; SHA-256 `5671ebcf348d9571…` |
| Feature code `rhythm_features_frozen.py` | Frozen in the same commit; SHA-256 `ea04458173bd055d…` |
| 2011–12 outcomes looked at? | **No** |
| Raw-file integrity | 48 of 48 landing files match the recorded SHA-256; minute-steps file hashed (`348d7be60203dbae…`) |
| Dataset registry, source links, licences | `01_Raw_Datasets/` |
| 3 CDC files | Sizes read from server headers; **not downloaded** |

The original M1 plan:

1. Freeze the Study A pre-registration (`14_Research_Protocol_And_Ethics/Research_Protocol/`). Record its hash in git **before** any 2011–12 outcome is computed.
2. Download 3 CDC files, after explicit permission: `DR1TOT_G`, `ALB_CR_G`, `KIQ_U_G`. Then hash them.
3. Build the dataset registry and the manifests.

## 6. Milestone log

| Date | Milestone | Done | Tested | Open issues |
|---|---|---|---|---|
| 2026-12-14 | M0: audit and feasibility | Inventory; v1.0 tag; folder skeleton; literature check; dataset check; decision | DB queries, file lists, hashes | Approved |
| 2026-12-14 | M1: protocol and registry | Pre-registration frozen; 2.0 git repo; registry; integrity check | SHA-256 of 48 raw files against the manifest: 48 OK | 3 downloads wait for permission |

| 2026-12-14 | M1 closed | 3 data files and 3 codebook pages downloaded with permission, hashed | All 1.0 columns present in the 16 needed 2011–12 files | none |
| 2026-12-14 | M2: both cycles | `pb2_h` and `pb2_g` built by generated code (`make_cycle_code.py`, `build_cycle.py`) | `compare_with_v1.py`: 69 checks, 0 differences; 51/51 gates per cycle; 2011–12 codebook 104/104 | none |

| 2026-12-14 | M3: rhythm in Gold | `60_rhythm.sql`, `build_rhythm.py`, `gold.vw_study_a` per cycle; 6 pytest tests | 6/6 tests; output byte-identical to the pilot; R1–R7 pass in both cycles; 1.0 gate still 69/69 | none |

| 2026-12-14 | M4: Study A | `study_a.py` committed before the run (`0940aa3`); dry run on 2013–14 reproduced 1.0 AUCs (diabetes 0.788, MetS 0.872); one-shot 2011–12 run; `RESULTS_LOCK` written; 2 figures; results report | Numbers in the report checked against the CSV files | XGBoost cholesterol M2 − M1 passes Holm in its own family; reported as exploratory only |
| 2026-12-14 | M8a: paper 2.0 | `12_Paper_Draft/source/` builds the IEEE manuscript from the locked results and both databases (no number typed by hand); 5 figures, 11 tables, 47 references (12 new ones checked on PubMed/Crossref, journal articles); Gold dictionary for `gold.person_rhythm` and `gold.vw_study_a` (`04_Gold/Gold_Dictionary/`) | PDF text checked: no unresolved placeholders, key numbers match `RESULTS_LOCK`; 0 AI-name hits | Built `.docx`/`.pdf` are kept out of git because the author block is read from the private students file |
| 2026-12-14 | M5: trust layer (S1) | Protocol frozen first (`7b03308`), then engine + 16 pytest tests + evaluation (`1fe0ed9`); dry run on 2013-14, one final run on 2011-12 with synthetic faults injected into real records | False abstention 0.5 % (M1) / 1.9 % (M3), 16/16 cells <= 5 %; targeted faults caught 112/112 cells (100 %); the risk-coverage order by distance to threshold does not work (reported as a negative result) | Faults come from a fixed list; severity-3 rule sends 16.8 % to clinician review (mostly stage 2 BP), not yet reviewed by a clinician |
| 2026-12-15 | M7: app 2.0 | FastAPI backend on the trust engine (`11_Application_Backend/Backend/app.py`), static Arabic-first front end (`Frontend/`), 4 screens: Check, Study, Trust, Food (Food says M6 is not built, no demo data); rules from pb2_h or `rules_snapshot.json` | 31 pytest tests pass (16 engine, 15 API); checked in the browser: AR RTL and EN LTR, desktop and 375 px, light and dark, no overflow | Death model hidden from users (research only); M1 only in the UI (Study A: rhythm adds nothing); not yet reviewed by a clinician or tested with users |
| 2026-12-15 | M6: Egyptian nutrition (S2) | Protocol frozen first (`1cfa54f`), then:<ul><li>Dish table: 12 sourced recipes and 12 single foods from USDA SR Legacy (CC0), amendments A1–A9 (`b707c8a`)</li><li>HiGHS MILP and an independent checker, amendments A10–A11 (`298d6f9`)</li></ul>Constraint test on 300 synthetic profiles: 226 plans, **0 violations**, 70 proven infeasible, 4 with no plan found in time. Vegetarians 0/45, bound by H6: only 3 vegetarian mains. OR-Tools was replaced by HiGHS, because OR-Tools is not installed. |
| 2026-12-15 | M8: folders and final checklist | <ul><li>Original files of 6 datasets copied into `01_Raw_Datasets` (out of git, 110 hashes tracked)</li><li>Warehouse exports, generated schemas, lineage and Gold descriptive Word reports, source/semantic/join/rule reports</li><li>EDA (code, notebook, 5 figures, report, Excel, text)</li><li>Reference PDFs held, Zotero export, all figures, all research tables in one workbook</li><li>11 new management files; READMEs for every folder; install guide; `run_final_checks.py`</li></ul> | `run_final_checks.py --rebuild-paper`: all checks pass; 84/84 tests; 64 computed and 143 typed paper numbers traced; paper rebuild identical; 0 orphans; reconciliation balance 0 | EDA notebook saved without outputs (Jupyter kernel failed here); ethics confirmation and the students workbook are for the team leader; 26 reference PDFs not held |

(The earlier one-database plan was replaced by decision D8: one database per cycle, the same code for both.)
