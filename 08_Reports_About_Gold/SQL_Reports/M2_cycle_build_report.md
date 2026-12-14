# M2: Two NHANES cycles built with the same 1.0 rules (2026-12-14)

## How
- `15_Reproducibility_And_Documentation/Reproduction_Scripts/make_cycle_code.py` writes the 2.0 extract and SQL from the frozen 1.0 code (`v1.0-frozen`).
  - It uses counted, exact substitutions: database name, file suffix `_H`/`_G`, mortality file, and two description strings. Nothing else changes.
- `build_cycle.py --cycle H|G` builds each cycle into its own database (`pb2_h`, `pb2_g`) in 11 steps that stop on the first error.
- The 1.0 database `pulsebridge` is not touched.

## Regression gate: 2.0 rebuild of 2013–14 against 1.0
`compare_with_v1.py` runs **69 checks** with **0 differences**:
- 21 landing CSVs and the codebook-count file are identical byte for byte.
- All 21 Bronze, 7 Silver and 10 Gold tables and 9 Gold views match: same row counts, and no row present in one and missing from the other.
- `gold.vw_ml_features`: 3,088 rows, identical.

Details: `compare_with_v1.csv` (same folder as the scripts).

## Both cycles

| | 2013–14 (`pb2_h`) | 2011–12 (`pb2_g`) |
|---|---|---|
| Silver quality gates passed | 35 / 35 | 35 / 35 |
| Gold quality gates passed | 16 / 16 | 16 / 16 |
| CDC codebook lines reproduced | 114 / 114 | 104 / 104 |
| NHANES adults 20–79 (silver.person) | 5,417 | 5,197 |
| Rows rejected with a logged reason | 159 | 203 |
| Full wear days | 19,142 | 18,793 |
| Bronze / Silver / Gold rows | 266,615 / 130,974 / 136,299 | 244,832 / 123,953 / 129,014 |
| Adults in `gold.vw_ml_features` | 3,088 | 3,049 |

The codebook-line count differs between cycles because CDC prints a different number of frequency lines per codebook.

## Not done here (on purpose)
No 2011–12 outcome was compared with any predictor. Outcomes are scored once, in M4, as the pre-registration requires.
