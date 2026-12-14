# gold.vw_study_a

The Study A analysis view: `gold.vw_ml_features` (the frozen 1.0 modelling table) inner-joined to `gold.person_rhythm`, one row per person. The scoring script `10_ML_DL_AI_Models/Evaluation/study_a.py` reads it and adds race/ethnicity (`RIDRETH3`) and the exam weight (`WTMEC2YR`) from the DEMO files.

| Cycle | Rows |
|---|---|
| 2013–14 (pb2_h) | 3,085 |
| 2011–12 (pb2_g) | 3,048 |

| # | Column | SQL type | Unit | Meaning | 2013–14 (pb2_h): non-null; min / mean / max | 2011–12 (pb2_g): non-null; min / mean / max |
|---|---|---|---|---|---|---|
| 1 | `cycle` | varchar | — | Survey cycle of the row ('2013-2014' or '2011-2012'), set by the build | 3,085; 1 distinct | 3,048; 1 distinct |
| 2 | `person_id` | varchar | — | Business key, 'NHANES-' + SEQN; joins to gold.dim_person | 3,085; 3,085 distinct | 3,048; 3,048 distinct |
| 3 | `age` | tinyint | years | Age at the exam (20–79) | 3,085; 20 / 47.67 / 79 | 3,048; 20 / 47.07 / 79 |
| 4 | `male` | int | 0/1 | 1 = male | 3,085; 0 / 0.4243 / 1 | 3,048; 0 / 0.437 / 1 |
| 5 | `bmi` | decimal | kg/m² | Body mass index from the exam | 3,072; 14.1 / 28.89 / 82.9 | 3,024; 13.6 / 28.79 / 82.1 |
| 6 | `waist_cm` | decimal | cm | Waist circumference from the exam | 3,010; 55.5 / 98.03 / 172.5 | 2,961; 61.9 / 97.76 / 176 |
| 7 | `avg_steps` | int | steps/day | 1.0 watch block: mean steps over full wear days | 3,085; 11 / 1.006e+04 / 3.474e+04 | 3,048; 0 / 1.019e+04 / 3.316e+04 |
| 8 | `avg_sleep_hours` | decimal | h | 1.0 watch block: mean sleep | 3,085; 1.7 / 7.509 / 12.1 | 3,048; 0.5 / 7.421 / 12.6 |
| 9 | `steps_sd` | decimal | steps/day | 1.0 watch block: SD of daily steps | 3,085; 16.9 / 2742 / 1.777e+04 | 3,048; 0 / 2817 / 2.406e+04 |
| 10 | `weekend_ratio` | decimal | ratio | 1.0 watch block: weekend / weekday steps | 2,744; 0 / 1.011 / 6.389 | 2,700; 0 / 0.9899 / 4.301 |
| 11 | `min_steps` | int | steps/day | 1.0 watch block: lowest daily steps | 3,085; 0 / 6701 / 2.879e+04 | 3,048; 0 / 6766 / 2.338e+04 |
| 12 | `kcal_eaten` | int | kcal | 1.0 food block: energy, day 1 recall | 2,909; 193 / 2149 / 1.211e+04 | 2,847; 93 / 2167 / 1.369e+04 |
| 13 | `sodium_mg` | int | mg | 1.0 food block: sodium | 2,909; 138 / 3508 / 2.14e+04 | 2,847; 106 / 3570 / 2.018e+04 |
| 14 | `fiber_per_1000kcal` | decimal | g/1000 kcal | 1.0 food block: fiber density | 2,909; 0.2 / 8.496 / 62.9 | 2,847; 0 / 8.602 / 42.4 |
| 15 | `sat_fat_pct` | decimal | % kcal | 1.0 food block: saturated fat | 2,909; 0.8 / 10.79 / 31 | 2,847; 0 / 10.29 / 29.3 |
| 16 | `sugar_g` | decimal | g | 1.0 food block: total sugars | 2,909; 0.1 / 113.1 / 1116 | 2,847; 0.1 / 117.9 / 1048 |
| 17 | `carbs_pct` | decimal | % kcal | 1.0 food block: carbohydrate | 2,909; 3.9 / 48.43 / 91.7 | 2,847; 2.3 / 50.14 / 105.2 |
| 18 | `protein_pct` | decimal | % kcal | 1.0 food block: protein | 2,909; 2.2 / 15.94 / 51.6 | 2,847; 0.3 / 15.65 / 48 |
| 19 | `sugar_hba1c` | decimal | % | Laboratory HbA1c (outcome source, not a predictor) | 3,003; 3.5 / 5.711 / 17.5 | 2,939; 3.6 / 5.763 / 17.8 |
| 20 | `cholesterol` | decimal | mg/dL | Total cholesterol (outcome source) | 2,978; 69 / 190.7 / 813 | 2,875; 59 / 194.9 / 475 |
| 21 | `hdl` | decimal | mg/dL | HDL cholesterol (outcome source) | 2,978; 10 / 53.74 / 152 | 2,875; 16 / 53.22 / 175 |
| 22 | `egfr` | decimal | mL/min/1.73 m² | CKD-EPI 2021 eGFR (outcome source) | 2,972; 6.2 / 96.05 / 148 | 2,862; 10.5 / 97.26 / 148.1 |
| 23 | `urine_acr` | decimal | mg/g | Urine albumin-to-creatinine ratio (outcome source) | 3,061; 0.21 / 40.07 / 9000 | 3,023; 0.61 / 31.44 / 3667 |
| 24 | `hemoglobin` | decimal | g/dL | Hemoglobin (outcome source) | 3,003; 6.4 / 13.94 / 18.8 | 2,944; 6.1 / 13.85 / 19.6 |
| 25 | `systolic_bp` | decimal | mmHg | Mean systolic BP (outcome source) | 3,019; 79 / 122.5 / 216.7 | 2,950; 84 / 122.5 / 222 |
| 26 | `diastolic_bp` | decimal | mmHg | Mean diastolic BP (outcome source) | 3,013; 32 / 70.32 / 116.7 | 2,946; 14 / 71.43 / 114 |
| 27 | `told_diabetes` | varchar | yes / no / unknown | Self-report: did a doctor say diabetes? (not a predictor) | 3,085; 3 distinct | 3,048; 3 distinct |
| 28 | `told_high_cholesterol` | varchar | yes / no / unknown | Self-report: high cholesterol (not a predictor) | 3,085; 3 distinct | 3,048; 3 distinct |
| 29 | `told_high_bp` | varchar | yes / no / unknown | Self-report: high blood pressure (not a predictor) | 3,085; 2 distinct | 3,048; 3 distinct |
| 30 | `told_kidney_disease` | varchar | yes / no / unknown | Self-report: weak or failing kidneys (not a predictor) | 3,085; 3 distinct | 3,048; 3 distinct |
| 31 | `t_diabetes` | int | 0/1 | Target: HbA1c ≥ 6.5 % | 3,003; 0 / 0.09857 / 1 | 2,939; 0 / 0.1031 / 1 |
| 32 | `t_high_cholesterol` | int | 0/1 | Target: total cholesterol ≥ 240 mg/dL | 2,978; 0 / 0.1145 / 1 | 2,875; 0 / 0.135 / 1 |
| 33 | `t_low_hdl` | int | 0/1 | Target: HDL < 40 (men) / < 50 (women) mg/dL | 2,978; 0 / 0.3109 / 1 | 2,875; 0 / 0.2998 / 1 |
| 34 | `t_high_bp` | int | 0/1 | Target: stage 2 BP level (≥ 140/90 mmHg) | 3,013; 0 / 0.1557 / 1 | 2,946; 0 / 0.1633 / 1 |
| 35 | `t_kidney_disease` | int | 0/1 | Target: eGFR < 60 or ACR ≥ 30 mg/g; 0 only if both measured and normal | 2,986; 0 / 0.149 / 1 | 2,874; 0 / 0.1437 / 1 |
| 36 | `t_anemia` | int | 0/1 | Target: Hb < 13 (men) / < 12 (women) g/dL | 3,003; 0 / 0.0999 / 1 | 2,944; 0 / 0.1114 / 1 |
| 37 | `t_metabolic_syndrome` | int | 0/1 | Target: ≥ 3 of 5 AHA/NHLBI criteria | 1,918; 0 / 0.2899 / 1 | 1,898; 0 / 0.2819 / 1 |
| 38 | `t_died` | int | 0/1 | Target: death to 31 Dec 2019 (NCHS linked mortality) | 3,079; 0 / 0.04644 / 1 | 3,041; 0 / 0.05788 / 1 |
| 39 | `n_days` | tinyint | days | Valid days: days with ≥ 1,200 of 1,440 minutes recorded (people need ≥ 3) | 3,085; 3 / 7.122 / 8 | 3,048; 3 / 7.085 / 8 |
| 40 | `peak30` | float | steps/min | Mean over days of the mean of the 30 highest minutes | 3,085; 0.481 / 80.51 / 157.5 | 3,048; 0.07619 / 82.12 / 143.1 |
| 41 | `peak1` | float | steps/min | Mean over days of the single highest minute | 3,085; 10.29 / 103.6 / 168 | 3,048; 2.286 / 104.8 / 151.2 |
| 42 | `min_100` | float | min/day | Minutes with ≥ 100 steps | 3,085; 0 / 7.455 / 162.4 | 3,048; 0 / 8.888 / 106.4 |
| 43 | `min_1_19` | float | min/day | Minutes with 1–19 steps | 3,085; 0 / 44.53 / 136.3 | 3,048; 0 / 44.3 / 143.3 |
| 44 | `active_min` | float | min/day | Minutes with any step | 3,085; 0.8571 / 215.6 / 603.3 | 3,048; 0.1429 / 215.4 / 538.9 |
| 45 | `IS` | float | 0–1 | Interdaily stability of the 24 hourly sums (Van Someren 1999); 1 = every day identical | 3,085; 0.04703 / 0.4051 / 0.8757 | 3,048; 0.0603 / 0.3999 / 0.9102 |
| 46 | `IV` | float | ≥ 0 | Intradaily variability; higher = more fragmented hour to hour | 3,085; 0.2758 / 1.031 / 2.09 | 3,048; 0.2419 / 1.041 / 2.07 |
| 47 | `RA` | float | 0–1 | Relative amplitude (M10 − L5)/(M10 + L5) of the mean day | 3,085; 0.1703 / 0.9342 / 1 | 3,048; 0.2439 / 0.936 / 1 |
| 48 | `M10_start` | tinyint | clock hour | Start hour of the most active 10 h of the mean day (circular) | 3,085; 0 / 9.264 / 23 | 3,048; 0 / 9.409 / 23 |
| 49 | `L5_start` | tinyint | clock hour | Start hour of the least active 5 h of the mean day (circular) | 3,085; 0 / 4.804 / 23 | 3,048; 0 / 4.556 / 23 |
| 50 | `first_step_hour_sd` | float | hours | SD across days of the first clock hour with a step | 3,085; 0 / 2.227 / 7.904 | 3,048; 0 / 2.254 / 9.672 |
| 51 | `day_profile_corr` | float | −1–1 | Mean pairwise correlation of the days' hourly profiles | 3,085; -0.1332 / 0.3607 / 0.8547 | 3,047; -0.08835 / 0.3548 / 0.8763 |
