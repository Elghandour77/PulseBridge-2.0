# Data preparation

The modelling data is prepared in the warehouse, not in a separate script, so the same rules serve the reports, the models and the app:

| Step | Where |
|---|---|
| Cleaning and typing (Bronze to Silver) | `03_Silver/SQL/20_silver.sql`, rules C, F, K, O, P, W in `meta.cleaning_rule` |
| Per-person features and outcomes (Gold) | `04_Gold/SQL/30_gold.sql`, `04_Gold/SQL/50_ml.sql` (view `gold.vw_ml_features`) |
| Rhythm features | `04_Gold/SQL/60_rhythm.sql` + `15_Reproducibility_And_Documentation/Reproduction_Scripts/build_rhythm.py` |
| Analysis view | `gold.vw_study_a` (one row per person) |
| Frozen snapshots given to the models | `05_Flatten_Gold_Dataset/Final_Datasets/study_a_2013_2014.csv` (training) and `study_a_2011_2012.csv` (one-shot test); hashes in `Results/study_a/RESULTS_LOCK` |

Imputation and scaling happen inside each model pipeline (fitted on the training fold only), so no information from a test row reaches training.
