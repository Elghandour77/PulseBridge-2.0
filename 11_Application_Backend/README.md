# PulseBridge App 2.0 (M7)

This is a local app, Arabic right-to-left first, with English as the second language. The full spec is in [APP_2_SPEC.md](APP_2_SPEC.md).

| Screen | What it shows | Wired to |
|---|---|---|
| فحصك / Check | A risk for 7 check-up outcomes. Each result has a trust state, the reasons for it, what to do next, and its provenance back to Bronze. | S1 trust engine (M5) on the Study A model M1 (M4) |
| الدراسة / Study | The pre-registered Study A result: the daily rhythm adds no confirmed gain. A ΔAUC forest plot and test AUCs. | `10_ML_DL_AI_Models/Results/study_a/` (locked) |
| الأمان / Trust | How the trust layer was tested: synthetic faults, targets met, accuracy by state, and the negative result | `10_ML_DL_AI_Models/Results/trust/` (locked) |
| الأكل / Food | A plain "still being built" notice, with no demo meals | Nothing yet: M6 is not built |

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

There are 31 tests: 16 for the trust engine and 15 for the API. The API tests reach every trust state through the API and check that bad input gets a 422.

## Checked in the browser (2026-12-15)

- Arabic right-to-left and English left-to-right, switched with the language button. Both dictionaries have the same 185 keys.
- Desktop and a mobile width (375 px): no horizontal overflow on any of the 4 screens.
- Light and dark colour schemes.
- Cases tested:
  - An ordinary person got `SUPPORTED` and `SUPPORTED_WITH_UNCERTAINTY`.
  - Age 85, with waist in inches and eGFR 25, got `REQUIRES_CLINICIAN_REVIEW` with all reasons listed.
  - In that same case, HbA1c 7.2 showed the lab-conflict reason (T-LAB). The `CONFLICTING_EVIDENCE` state on its own is reached in the API tests.

## Privacy

- Nothing typed is stored or logged.
- The page loads no external font, script or service.
- The server listens on 127.0.0.1 only.
