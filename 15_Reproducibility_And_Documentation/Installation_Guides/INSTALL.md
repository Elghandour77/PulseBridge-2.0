# Install and reproduce PulseBridge 2.0

Tested on Windows 11 with the versions in `../Environment/ENVIRONMENT.md`. Run every command from the `PULSEBRIDGE_2.0` folder unless a step says otherwise.

## 1. Software

| Software | Why | Admin rights? |
|---|---|---|
| SQL Server 2022 Express, instance `SQLEXPRESS` | The warehouse | Yes |
| ODBC Driver 17 for SQL Server and `sqlcmd` | Python and the build scripts talk to SQL Server | Yes |
| Anaconda (Python 3.11 or later) | All Python code | No |
| Node.js | Builds the Word files (paper and reports) | Yes, for the installer |
| Microsoft Word | Only to turn the manuscript into PDF | — |

```powershell
python -m pip install -r 15_Reproducibility_And_Documentation/Requirements/requirements.txt
cd 12_Paper_Draft/source; npm install; cd ../..
```

## 2. Data

The original files are in `01_Raw_Datasets/Dataset_01…06` when you receive the full folder; they are not in git. To get them again, use the links in `01_Raw_Datasets/Source_Links/SOURCES.md`, then compare every file with its SHA-256 in `01_Raw_Datasets/Data_Manifests/raw_copy_manifest.csv`. The build scripts read the files from the project inbox (`../data/inbox/`) and the landing area (`C:\PulseBridgeData`).

## 3. Rebuild, in order

| Step | Command | Check |
|---|---|---|
| Warehouse, 2013–14 | `python -X utf8 15_Reproducibility_And_Documentation/Reproduction_Scripts/build_cycle.py --cycle H` | Quality gates pass |
| Same as 1.0? | `python -X utf8 15_Reproducibility_And_Documentation/Reproduction_Scripts/compare_with_v1.py` | 69 of 69 checks equal (needs the 1.0 database) |
| Warehouse, 2011–12 | `python -X utf8 15_Reproducibility_And_Documentation/Reproduction_Scripts/build_cycle.py --cycle G` | Quality gates pass |
| Rhythm features | `python -X utf8 15_Reproducibility_And_Documentation/Reproduction_Scripts/build_rhythm.py` | Output hash matches |
| Study A | `python -X utf8 10_ML_DL_AI_Models/Evaluation/study_a.py --dry-run` (2013–14 only); `--final --post-hoc` to re-score 2011–12 | `--final` alone refuses to run because `RESULTS_LOCK` exists; a re-run is labelled post-hoc. Compare with `Results/study_a/` |
| S1 trust layer | `python -X utf8 10_ML_DL_AI_Models/Evaluation/trust_eval.py --dry-run`; `--final --post-hoc` to re-score | Same lock rule as Study A |
| S2 tables and test | `python -X utf8 11_Application_Backend/Nutrition_Engine/build_tables.py`, then `python -X utf8 10_ML_DL_AI_Models/Evaluation/nutrition_eval.py` | 0 violations |
| Paper | `python 12_Paper_Draft/source/build_paper.py`, then `powershell -File 12_Paper_Draft/source/make_pdf.ps1` | Needs the private students file for the author block |
| Delivery folders | `python -X utf8 15_Reproducibility_And_Documentation/Reproduction_Scripts/m8_collect_raw.py`, `m8_fill_folders.py`, `m8_paper_requirements.py`, `make_api_spec.py`, `python 09_EDA/Source_Code/eda.py` | — |
| All checks | `python -X utf8 15_Reproducibility_And_Documentation/Reproduction_Scripts/run_final_checks.py` | Writes `TEST_REPORT.md` and `Final_Checklists/final_check_report.md` |

## 4. Run the app

```powershell
python -X utf8 -m uvicorn app:app --app-dir 11_Application_Backend/Backend --host 127.0.0.1 --port 8020
```

Open http://127.0.0.1:8020. The first start fits the trust engine (about a minute). Without SQL Server the app reads `Backend/rules_snapshot.json` instead.

## 5. Tests

```powershell
python -X utf8 -m pytest 15_Reproducibility_And_Documentation/Tests 11_Application_Backend/Tests -q
```
