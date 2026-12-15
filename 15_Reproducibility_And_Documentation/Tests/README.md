# Tests

| Test file | Tests | What it covers |
|---|---|---|
| `test_rhythm_features.py` (this folder) | 6 | Every rhythm-feature formula |
| `11_Application_Backend/Tests/test_trust_engine.py` | 16 | The S1 trust engine |
| `11_Application_Backend/Tests/test_api.py` | 23 | The app API, including the food endpoints |
| `11_Application_Backend/Tests/test_nutrition.py` | 39 | Dish table, energy target, warehouse limits, the checker, 30 random profiles |

Run all of them:

```powershell
python -m pytest 15_Reproducibility_And_Documentation/Tests 11_Application_Backend/Tests -q
```

Results of the last run are in `TEST_REPORT.md` at the project root. The warehouse has its own quality gates in SQL (`audit.quality_gate`), and the full 300-profile constraint test of S2 is `10_ML_DL_AI_Models/Evaluation/nutrition_eval.py`.
