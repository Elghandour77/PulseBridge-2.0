# Model artifacts

| File | What it is | In git? |
|---|---|---|
| `engine_M1_98a2674cd4db6f42_7b03308.joblib` | The fitted S1 trust engine used by the app (block M1, fitted on the 2013–14 snapshot whose SHA-256 starts `98a2674cd4db6f42`, protocol commit `7b03308`). SHA-256 of the file: `8629c0cb83a4697a7be9f337aed0fdb5553fd3ffa93b875717052da05c920562` | No (binary, rebuilt automatically) |

The app rebuilds this file on a cold start if it is missing (`11_Application_Backend/Backend/app.py`, about 1 minute). Study A does not save its fitted models: `../Evaluation/study_a.py` refits them from the frozen snapshots with fixed seeds, and the locked results are in `../Results/study_a/`. A joblib file only loads with the same scikit-learn version (`15_Reproducibility_And_Documentation/Requirements/requirements.txt`).
