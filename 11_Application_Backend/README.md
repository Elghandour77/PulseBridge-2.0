# PulseBridge App 2.0 (M7, with the M6 Food screen)

This is a local app, Arabic right-to-left first, with English as the second language. The full spec is in [APP_2_SPEC.md](APP_2_SPEC.md).

| Screen | What it shows | Wired to |
|---|---|---|
| فحصك / Check | A risk for 7 check-up outcomes. Each result has a trust state, the reasons for it, what to do next, and its provenance back to Bronze. | S1 trust engine (M5) on the Study A model M1 (M4) |
| الدراسة / Study | The pre-registered Study A result: the daily rhythm adds no confirmed gain. A ΔAUC forest plot and test AUCs. | `10_ML_DL_AI_Models/Results/study_a/` (locked) |
| الأمان / Trust | How the trust layer was tested: synthetic faults, targets met, accuracy by state, and the negative result | `10_ML_DL_AI_Models/Results/trust/` (locked) |
| الأكل / Food | A 7-day Egyptian meal plan. It shows the energy target from warehouse rules E1/E2, daily meters for the sodium, saturated-fat and fiber limits, and every dish as a standardized recipe with its source. A person with no possible plan is told so, and "What blocks it?" names the binding rule. | S2 meal planner (M6): `Nutrition_Engine/`, results in `10_ML_DL_AI_Models/Results/nutrition/` |

## Run

Requirements: Python with `fastapi`, `uvicorn`, `scikit-learn`, `pandas`, `joblib` and `pyodbc` (the Anaconda base has them all).

```powershell
cd PULSEBRIDGE_2.0
python -X utf8 -m uvicorn app:app --app-dir 11_Application_Backend/Backend --host 127.0.0.1 --port 8020
```

Then open http://127.0.0.1:8020.

- **First start.** The engine is fitted on the 2013–14 snapshot and cached in `Backend/.cache/`, which takes about a minute. Later starts load the cache.
- **Rules.** They are read from SQL Server `pb2_h` (`meta.measure`, `gold.dim_level`). If SQL Server is off, the app falls back to `Backend/rules_snapshot.json`. To refresh that file, run `python Backend/export_rules.py`.
- **API docs.** http://127.0.0.1:8020/api/docs

## Tests

```powershell
python -X utf8 -m pytest 11_Application_Backend/Tests -q
```

There are 78 tests:

| File | Tests | What they cover |
|---|---|---|
| `test_trust_engine.py` | 16 | The trust engine |
| `test_api.py` | 23 | The API, including the food endpoints. They reach every trust state through the API and check that bad input gets a 422. |
| `test_nutrition.py` | 39 | Dish table, energy target, warehouse limits, the checker, and 30 random profiles with zero violations |

The full 300-profile constraint test is `10_ML_DL_AI_Models/Evaluation/nutrition_eval.py`. It is not a pytest test.

## Checked in the browser (2026-12-15)

- Arabic right-to-left and English left-to-right, switched with the language button. Both dictionaries have the same 260 keys.
- Food screen, checked 2026-12-15:
  - A plan for a person with G6PD, with no fava dishes, independently checked with 0 violations.
  - The no-plan case and its "What blocks it?" button.
  - The recipe details.
  - The limit meters, in Arabic and English, on desktop and at 375 px, in light and dark.
- Desktop and a mobile width (375 px): no horizontal overflow on any of the 4 screens.
- Light and dark colour schemes.
- Cases tested:
  - An ordinary person got `SUPPORTED` and `SUPPORTED_WITH_UNCERTAINTY`.
  - Age 85, with waist in inches and eGFR 25, got `REQUIRES_CLINICIAN_REVIEW` with all reasons listed.
  - In that same case, HbA1c 7.2 showed the lab-conflict reason (T-LAB). The `CONFLICTING_EVIDENCE` state on its own is reached in the API tests.

## Privacy

- Nothing typed is stored or logged.
- The page loads no external font, script or service. The only external link is each recipe's source page, and it opens only when the user clicks it.
- The server listens on 127.0.0.1 only.
