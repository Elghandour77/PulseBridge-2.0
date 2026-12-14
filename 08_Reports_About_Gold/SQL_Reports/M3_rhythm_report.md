# M3: 24-hour rhythm features in Gold (2026-12-14)

## Code
- Formulas: `10_ML_DL_AI_Models/Feature_Engineering/rhythm_features_frozen.py`. Frozen by the pre-registration and unchanged.
- Warehouse: `04_Gold/SQL/60_rhythm.sql` creates:
  - `bronze.physionet_rhythm_features`
  - `gold.person_rhythm`
  - `gold.vw_study_a`
  - gates R1–R7
- Runner: `15_Reproducibility_And_Documentation/Reproduction_Scripts/build_rhythm.py`.

## Tests (`15_Reproducibility_And_Documentation/Tests/test_rhythm_features.py`): 6 of 6 pass
1. One day repeated 3 times gives IS = 1, RA = 1, day correlation = 1, and the hand-computed peak and minute counts.
2. On random data, IS, IV, RA, M10 and L5 match an independent textbook implementation.
3. Valid-day rule: 1,199 minutes with data is not a valid day; 1,200 is. People need 3 valid days.
4. Missing minutes inside a valid day count as 0 steps.
5. A person with no steps at all is dropped (the rhythm is undefined).
6. The frozen file's SHA-256 is unchanged. A failure here means a protocol deviation.

## Reproduction
- The full-file output is **byte-identical to the pilot**: SHA-256 `3fe4d86a…`, 14,396 people at all ages, 6,784 from 2011–12 and 7,612 from 2013–14.
- 1.0 regression gate rerun after M3: 69 checks, 0 differences.

## Gates and the Study A analysis set

| | 2013–14 (`pb2_h`) | 2011–12 (`pb2_g`) |
|---|---|---|
| R1–R7 | 7 / 7 pass | 7 / 7 pass |
| Adults 20–79 with ≥ 3 valid rhythm days (`gold.person_rhythm`) | 4,472 | 4,312 |
| `gold.vw_ml_features` (1.0 rules) | 3,088 | 3,049 |
| **`gold.vw_study_a`** (both rules; protocol §3) | **3,085** | **3,048** |

The 2013–14 analysis set equals the pilot's matched set (3,085).

No 2011–12 outcome has been compared with any predictor.
