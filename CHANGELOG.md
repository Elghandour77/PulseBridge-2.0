# Changelog

## 2026-12-14
- M0: audit of 1.0; tag `v1.0-frozen` in `warehouse` (local); 2.0 folder skeleton; feasibility decision (CONDITIONAL GO, narrowed).
- M1: Study A pre-registration and frozen feature code committed (`b1c8397`) before any 2011–12 outcome was computed; dataset registry, source links, licence notes; raw-file integrity check (48/48 OK).
- M1 closed: 3 CDC 2011-12 files downloaded with the user's permission (13.5 MB), hashed, and checked: every column used by 1.0 exists in all 16 needed 2011-12 files.
- M2: both NHANES cycles built into pb2_h and pb2_g by code generated from v1.0-frozen; pb2_h equals 1.0 (69 checks, 0 differences); 51/51 gates per cycle; 2011-12 codebook 104/104.
- M3: rhythm features in Gold for both cycles (60_rhythm.sql, gates R1-R7 pass); 6 pytest tests pass; frozen output byte-identical to the pilot; Study A sets 3,085 (2013-14) and 3,048 (2011-12).
- M4: Study A scored once on 2011-12 (script committed first, 0940aa3). H1 (CKD, M3-M1) +0.011 [-0.001, +0.025]: not confirmed. H2: 1.0 diabetes null replicated. No logistic contrast survives Holm. Upper 95% bound of any rhythm gain <= +0.033 AUC.
- M8a: paper 2.0 on Study A (IEEE Word + PDF, 9 pages) built by 12_Paper_Draft/source/build_paper.py from the locked results; supplementary tables (xlsx) and figures (zip); Gold dictionary for gold.person_rhythm and gold.vw_study_a.
- M5: trust layer S1. Six states with reasons and provenance to Bronze; rules read from meta.measure and gold.dim_level. Protocol frozen before any run (7b03308). Final run on 2011-12 with synthetic faults: false abstention 0.5 % (M1) / 1.9 % (M3); targeted faults 100 % caught; SUPPORTED records more accurate than SUPPORTED_WITH_UNCERTAINTY; risk-coverage by distance to threshold fails (negative result, reported).
- M7: app 2.0, Arabic RTL first. Local FastAPI API over the S1 trust engine plus the locked Study A and trust results; 4 screens (Check, Study, Trust, Food placeholder until M6). 31 tests pass; checked in the browser in Arabic and English, desktop and mobile, light and dark.
- M6: Egyptian meal optimizer (S2).
  - Protocol frozen before the build. Amendments A1–A11 were committed before the 300-profile run.
  - Nutrients come from USDA SR Legacy (April 2018, CC0; zip hash and row counts checked). There are 12 standardized recipes from one published Egyptian author; every line is mapped to an SR food and portion, or left out by a named rule.
  - The planner is a HiGHS MILP (scipy), used instead of OR-Tools because OR-Tools is not installed. Hard limits come from gold.dim_level 61–66 and the energy target from rules E1/E2.
  - 300 synthetic profiles: 226 plans, 0 violations in 1,582 plan-days.
  - Negative results: vegetarians 0/45 (H6 with 3 vegetarian mains), wheat allergy 8/24, targets above 3,000 kcal 0/8. Plans sit near the limits.
  - The Food screen is live, with 4 API endpoints. 78 tests pass.
- M8: delivery folders filled and final checklist.
  - Raw originals copied into `01_Raw_Datasets/Dataset_01…06` (out of git; `raw_copy_manifest.csv` tracks 110 hashes, 51 checked against earlier records).
  - Generated from the live warehouse: CSV exports and schema DDL per layer, the data-lineage and Gold descriptive Word reports, source analysis, semantic layer, join and orphan checks, business rules (`m8_fill_folders.py`).
  - EDA of the Study A cohorts (`09_EDA`). Paper requirements: references, Zotero RIS/BibTeX, figures ZIP, all research tables (`m8_paper_requirements.py`).
  - New management files: product requirements, architecture, database design, API specification (generated from the app), AI architecture, nutrition specification, UI/UX, security and privacy, roadmap, test report, final checklist. Decisions D10–D15 logged.
  - `run_final_checks.py`: 84 tests pass; every paper number traced to a file; the manuscript rebuilt from source is identical.
