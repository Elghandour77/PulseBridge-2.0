# System architecture

![Lineage](06_Data_Lineage/Lineage_Diagrams/01_warehouse_lineage.png)

| Layer | Technology | Where |
|---|---|---|
| Raw data | Original CDC, NCHS, PhysioNet, Zenodo and USDA files, hash-checked | `01_Raw_Datasets/` |
| Warehouse | SQL Server 2022 Express; one database per NHANES cycle (`pb2_h` 2013–14, `pb2_g` 2011–12), the same SQL for both (decision D8); Bronze → Silver → Gold with quality gates | `02_Bronze/`, `03_Silver/`, `04_Gold/` |
| Analysis | Python (pandas, scikit-learn, XGBoost, SciPy) on frozen CSV snapshots | `05_Flatten_Gold_Dataset/`, `10_ML_DL_AI_Models/` |
| Engines | S1 trust engine (logistic model + rules from the warehouse); S2 meal planner (HiGHS MILP + independent checker) | `11_Application_Backend/Clinical_Engine/`, `Nutrition_Engine/` |
| Backend | FastAPI on 127.0.0.1 | `11_Application_Backend/Backend/app.py`; endpoints in `API_SPECIFICATION.md` |
| Frontend | Static HTML, CSS and JavaScript; no build step, no CDN | `11_Application_Backend/Frontend/`; design in `UI_UX_DESIGN_SPEC.md` |
| Paper | Markdown + Python + docx (Node) → Word → PDF | `12_Paper_Draft/source/` |

**Rules flow one way.** Plausible ranges, guideline levels and diet limits are rows in the warehouse (`meta.measure`, `gold.dim_level`). The engines read them from `pb2_h`, or from exported snapshots when SQL Server is off; no clinical threshold is typed into the app code.

**Train/test separation.** Everything is fitted on 2013–14. The 2011–12 cycle was scored once per protocol (Study A, S1), after each protocol was frozen in git.
