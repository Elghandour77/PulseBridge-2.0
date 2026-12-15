# Flattened Gold dataset: the exact files given to the Study A models

One row per person. Built from `gold.vw_study_a` (see `04_Gold/Gold_Dictionary/vw_study_a.md`); `study_a.py` adds `SEQN`, `RIDRETH3` and `WTMEC2YR` from the DEMO files. The 2013–14 file trains the models; the 2011–12 file is the one-shot test set.

| file | rows | columns | sha256 |
|---|---|---|---|
| Final_Datasets/study_a_2013_2014.csv | 3085 | 54 | 98a2674cd4db6f421dc0a483d570ba2232189d6a7a8dfc49ce33b731bfc897db |
| Final_Datasets/study_a_2011_2012.csv | 3048 | 54 | 2985ef08c8fc8e4d1b41c9c9ea8d630a0d79f5af9a559b6d59327db82509ca2e |

`CSV/<database>/vw_ml_features.csv` is the 1.0 flat modelling view for each cycle, exported from the database.

## Targets and predictors

Predictor blocks and targets are read from `10_ML_DL_AI_Models/Evaluation/study_a.py` (frozen protocol). Targets: t_diabetes, t_high_cholesterol, t_low_hdl, t_high_bp, t_kidney_disease, t_anemia, t_metabolic_syndrome, t_died. Their definitions are rules H1–H4, K2, M1 and O2 in `08_Reports_About_Gold/Business_Rules`.

| column | role | unit | meaning | non_null_2013_14 | non_null_2011_12 |
|---|---|---|---|---|---|
| cycle | identifier | — | Survey cycle of the row ('2013-2014' or '2011-2012'), set by the build | 3085 | 3048 |
| person_id | identifier | — | Business key, 'NHANES-' + SEQN; joins to gold.dim_person | 3085 | 3048 |
| age | predictor (base block) | years | Age at the exam (20–79) | 3085 | 3048 |
| male | predictor (base block) | 0/1 | 1 = male | 3085 | 3048 |
| bmi | predictor (body block) | kg/m² | Body mass index from the exam | 3072 | 3024 |
| waist_cm | predictor (body block) | cm | Waist circumference from the exam | 3010 | 2961 |
| avg_steps | predictor (watch block) | steps/day | 1.0 watch block: mean steps over full wear days | 3085 | 3048 |
| avg_sleep_hours | predictor (watch block) | h | 1.0 watch block: mean sleep | 3085 | 3048 |
| steps_sd | predictor (watch block) | steps/day | 1.0 watch block: SD of daily steps | 3085 | 3048 |
| weekend_ratio | predictor (watch block) | ratio | 1.0 watch block: weekend / weekday steps | 2744 | 2700 |
| min_steps | predictor (watch block) | steps/day | 1.0 watch block: lowest daily steps | 3085 | 3048 |
| kcal_eaten | predictor (food block) | kcal | 1.0 food block: energy, day 1 recall | 2909 | 2847 |
| sodium_mg | predictor (food block) | mg | 1.0 food block: sodium | 2909 | 2847 |
| fiber_per_1000kcal | predictor (food block) | g/1000 kcal | 1.0 food block: fiber density | 2909 | 2847 |
| sat_fat_pct | predictor (food block) | % kcal | 1.0 food block: saturated fat | 2909 | 2847 |
| sugar_g | predictor (food block) | g | 1.0 food block: total sugars | 2909 | 2847 |
| carbs_pct | predictor (food block) | % kcal | 1.0 food block: carbohydrate | 2909 | 2847 |
| protein_pct | predictor (food block) | % kcal | 1.0 food block: protein | 2909 | 2847 |
| sugar_hba1c | not used by the models (told_* questions feed the hidden-case outcomes) | % | Laboratory HbA1c (outcome source, not a predictor) | 3003 | 2939 |
| cholesterol | not used by the models (told_* questions feed the hidden-case outcomes) | mg/dL | Total cholesterol (outcome source) | 2978 | 2875 |
| hdl | not used by the models (told_* questions feed the hidden-case outcomes) | mg/dL | HDL cholesterol (outcome source) | 2978 | 2875 |
| egfr | not used by the models (told_* questions feed the hidden-case outcomes) | mL/min/1.73 m² | CKD-EPI 2021 eGFR (outcome source) | 2972 | 2862 |
| urine_acr | not used by the models (told_* questions feed the hidden-case outcomes) | mg/g | Urine albumin-to-creatinine ratio (outcome source) | 3061 | 3023 |
| hemoglobin | not used by the models (told_* questions feed the hidden-case outcomes) | g/dL | Hemoglobin (outcome source) | 3003 | 2944 |
| systolic_bp | not used by the models (told_* questions feed the hidden-case outcomes) | mmHg | Mean systolic BP (outcome source) | 3019 | 2950 |
| diastolic_bp | not used by the models (told_* questions feed the hidden-case outcomes) | mmHg | Mean diastolic BP (outcome source) | 3013 | 2946 |
| told_diabetes | not used by the models (told_* questions feed the hidden-case outcomes) | yes / no / unknown | Self-report: did a doctor say diabetes? (not a predictor) | 3085 | 3048 |
| told_high_cholesterol | not used by the models (told_* questions feed the hidden-case outcomes) | yes / no / unknown | Self-report: high cholesterol (not a predictor) | 3085 | 3048 |
| told_high_bp | not used by the models (told_* questions feed the hidden-case outcomes) | yes / no / unknown | Self-report: high blood pressure (not a predictor) | 3085 | 3048 |
| told_kidney_disease | not used by the models (told_* questions feed the hidden-case outcomes) | yes / no / unknown | Self-report: weak or failing kidneys (not a predictor) | 3085 | 3048 |
| t_diabetes | target (outcome) | 0/1 | Target: HbA1c ≥ 6.5 % | 3003 | 2939 |
| t_high_cholesterol | target (outcome) | 0/1 | Target: total cholesterol ≥ 240 mg/dL | 2978 | 2875 |
| t_low_hdl | target (outcome) | 0/1 | Target: HDL < 40 (men) / < 50 (women) mg/dL | 2978 | 2875 |
| t_high_bp | target (outcome) | 0/1 | Target: stage 2 BP level (≥ 140/90 mmHg) | 3013 | 2946 |
| t_kidney_disease | target (outcome) | 0/1 | Target: eGFR < 60 or ACR ≥ 30 mg/g; 0 only if both measured and normal | 2986 | 2874 |
| t_anemia | target (outcome) | 0/1 | Target: Hb < 13 (men) / < 12 (women) g/dL | 3003 | 2944 |
| t_metabolic_syndrome | target (outcome) | 0/1 | Target: ≥ 3 of 5 AHA/NHLBI criteria | 1918 | 1898 |
| t_died | target (outcome) | 0/1 | Target: death to 31 Dec 2019 (NCHS linked mortality) | 3079 | 3041 |
| n_days | predictor (M5 only: valid days) | days | Valid days: days with ≥ 1,200 of 1,440 minutes recorded (people need ≥ 3) | 3085 | 3048 |
| peak30 | predictor (rhythm block) | steps/min | Mean over days of the mean of the 30 highest minutes | 3085 | 3048 |
| peak1 | predictor (rhythm block) | steps/min | Mean over days of the single highest minute | 3085 | 3048 |
| min_100 | predictor (rhythm block) | min/day | Minutes with ≥ 100 steps | 3085 | 3048 |
| min_1_19 | predictor (rhythm block) | min/day | Minutes with 1–19 steps | 3085 | 3048 |
| active_min | predictor (rhythm block) | min/day | Minutes with any step | 3085 | 3048 |
| IS | predictor (rhythm block) | 0–1 | Interdaily stability of the 24 hourly sums (Van Someren 1999); 1 = every day identical | 3085 | 3048 |
| IV | predictor (rhythm block) | ≥ 0 | Intradaily variability; higher = more fragmented hour to hour | 3085 | 3048 |
| RA | predictor (rhythm block) | 0–1 | Relative amplitude (M10 − L5)/(M10 + L5) of the mean day | 3085 | 3048 |
| M10_start | predictor (rhythm block) | clock hour | Start hour of the most active 10 h of the mean day (circular) | 3085 | 3048 |
| L5_start | predictor (rhythm block) | clock hour | Start hour of the least active 5 h of the mean day (circular) | 3085 | 3048 |
| first_step_hour_sd | predictor (rhythm block) | hours | SD across days of the first clock hour with a step | 3085 | 3048 |
| day_profile_corr | predictor (rhythm block) | −1–1 | Mean pairwise correlation of the days' hourly profiles | 3085 | 3047 |
| SEQN | identifier | — | Added by study_a.py from the DEMO file | 3085 | 3048 |
| RIDRETH3 | subgroup only (never a predictor) | — | Added by study_a.py from the DEMO file | 3085 | 3048 |
| WTMEC2YR | survey weight (descriptive only) | — | Added by study_a.py from the DEMO file | 3085 | 3048 |
