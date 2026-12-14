# gold.person_rhythm

One row per adult aged 20–79 with at least 3 valid days of minute-level steps. Built by `04_Gold/SQL/60_rhythm.sql` from the output of the frozen feature code `10_ML_DL_AI_Models/Feature_Engineering/rhythm_features_frozen.py` (Study A protocol §5). Gates R1–R7 check it on every build.

| Cycle | Rows |
|---|---|
| 2013–14 (pb2_h) | 4,472 |
| 2011–12 (pb2_g) | 4,312 |

| # | Column | SQL type | Unit | Meaning | 2013–14 (pb2_h): non-null; min / mean / max | 2011–12 (pb2_g): non-null; min / mean / max |
|---|---|---|---|---|---|---|
| 1 | `person_key` | int | — | Surrogate key of the person in gold.dim_person | 4,472; 36 / 2740 / 5452 | 4,312; 36 / 2623 / 5232 |
| 2 | `person_id` | varchar | — | Business key, 'NHANES-' + SEQN; joins to gold.dim_person | 4,472; 4,472 distinct | 4,312; 4,312 distinct |
| 3 | `n_days` | tinyint | days | Valid days: days with ≥ 1,200 of 1,440 minutes recorded (people need ≥ 3) | 4,472; 3 / 7.12 / 8 | 4,312; 3 / 7.066 / 8 |
| 4 | `steps_mean` | float | steps/day | Mean daily steps over valid days (missing minutes count as 0) | 4,472; 1.714 / 8243 / 3.289e+04 | 4,312; 2.286 / 8434 / 3.065e+04 |
| 5 | `peak30` | float | steps/min | Mean over days of the mean of the 30 highest minutes | 4,472; 0.05714 / 75.3 / 157.5 | 4,312; 0.07619 / 77.29 / 143.1 |
| 6 | `peak1` | float | steps/min | Mean over days of the single highest minute | 4,472; 1 / 98.96 / 168 | 4,312; 2.143 / 100.6 / 151.2 |
| 7 | `min_100` | float | min/day | Minutes with ≥ 100 steps | 4,472; 0 / 6.837 / 162.4 | 4,312; 0 / 8.106 / 106.4 |
| 8 | `min_1_19` | float | min/day | Minutes with 1–19 steps | 4,472; 0 / 39.5 / 136.3 | 4,312; 0 / 39.8 / 143.3 |
| 9 | `active_min` | float | min/day | Minutes with any step | 4,472; 0.1429 / 189.6 / 603.3 | 4,312; 0.1429 / 191.8 / 538.9 |
| 10 | `IS` | float | 0–1 | Interdaily stability of the 24 hourly sums (Van Someren 1999); 1 = every day identical | 4,472; 0.04395 / 0.3739 / 0.8757 | 4,312; 0.05172 / 0.3751 / 0.9102 |
| 11 | `IV` | float | ≥ 0 | Intradaily variability; higher = more fragmented hour to hour | 4,472; 0.2758 / 1.062 / 2.141 | 4,312; 0.2419 / 1.066 / 2.148 |
| 12 | `RA` | float | 0–1 | Relative amplitude (M10 − L5)/(M10 + L5) of the mean day | 4,472; 0.1703 / 0.9358 / 1 | 4,312; 0.2439 / 0.9368 / 1 |
| 13 | `M10_start` | tinyint | clock hour | Start hour of the most active 10 h of the mean day (circular) | 4,472; 0 / 9.334 / 23 | 4,312; 0 / 9.421 / 23 |
| 14 | `L5_start` | tinyint | clock hour | Start hour of the least active 5 h of the mean day (circular) | 4,472; 0 / 4.681 / 23 | 4,312; 0 / 4.454 / 23 |
| 15 | `first_step_hour_sd` | float | hours | SD across days of the first clock hour with a step | 4,472; 0 / 2.396 / 9.568 | 4,312; 0 / 2.429 / 9.672 |
| 16 | `day_profile_corr` | float | −1–1 | Mean pairwise correlation of the days' hourly profiles | 4,438; -0.2448 / 0.3322 / 0.993 | 4,287; -0.2565 / 0.3292 / 0.8768 |
