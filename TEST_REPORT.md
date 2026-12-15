# Test report

**Run:** 2026-12-15, by `15_Reproducibility_And_Documentation/Reproduction_Scripts/run_final_checks.py`, with Python 3.12.3.

**Result: 84 passed, 0 failed, 0 skipped** in 1397 seconds.

| Test file | What it covers | Passed | Failed | Skipped |
|---|---|---|---|---|
| `test_api.py` | App API, every trust state reachable, bad input gets 422, food endpoints (M7, M6) | 23 | 0 | 0 |
| `test_nutrition.py` | S2 dish table, energy target, warehouse limits, independent checker, 30 random profiles (M6) | 39 | 0 | 0 |
| `test_rhythm_features.py` | Every rhythm-feature formula (M3) | 6 | 0 | 0 |
| `test_trust_engine.py` | S1 trust engine (M5) | 16 | 0 | 0 |

No failures.

## Other checks that are not pytest tests

| Check | Where | Last result |
|---|---|---|
| Warehouse quality gates, both cycles | `audit.quality_gate`; `08_Reports_About_Gold/Source_Analysis/` | All passed (latest build: 7/7 per cycle) |
| 2013–14 rebuild equals 1.0 | `Reproduction_Scripts/compare_with_v1.py` | 69 of 69 equal (M2) |
| Bronze-to-Silver row balance | `audit.vw_reconciliation` | 0 rows lost in both cycles |
| Foreign-key orphans | `08_Reports_About_Gold/Join_Relationships/orphan_check.csv` | 0 |
| S1 fault injection (synthetic faults in real records) | `10_ML_DL_AI_Models/Results/trust/` | 16/16 and 112/112 cells meet their targets |
| S2 constraint test, 300 synthetic profiles | `10_ML_DL_AI_Models/Results/nutrition/` | 0 violations in 1,582 plan-days |
| App in the browser (AR/EN, desktop/375 px, light/dark) | `11_Application_Backend/README.md` | Checked 2026-12-15 |
