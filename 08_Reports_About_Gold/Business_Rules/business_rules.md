# Business rules

All rules live in `meta.cleaning_rule` (both databases hold the same rules) and are applied by the SQL in `02_Bronze/SQL`, `03_Silver/SQL` and `04_Gold/SQL`. Guideline levels with their cited sources are in `07_Descriptive_Reports/Gold_Feature_Descriptions/guideline_levels.csv`.

| rule_id | layer | table_name | rule_text | action |
|---|---|---|---|---|
| A1 | GOLD | person_summary | Average steps and sleep use full days only, and only for people with at least 3 full days | DERIVE |
| B1 | BRONZE | all | Every file is loaded exactly as it is, as text; its row count must equal the extract manifest | KEEP |
| C1 | SILVER | checkup | A blank result means the person was not tested or measured: no row | CLEAN |
| C2 | SILVER | checkup | A result must be a number inside the wide plausible range of its measure (meta.measure), else the row is rejected | REJECT |
| C3 | SILVER | checkup | Blood pressure = the average of the readings taken (up to 4, one decimal); a bottom number of 0 means it could not be heard and is not used | DERIVE |
| C4 | SILVER | checkup | egfr (kidney filtering) = CKD-EPI 2021 equation from creatinine, age and sex (Inker LA et al. N Engl J Med 2021;385:1737-1749), one decimal | DERIVE |
| D1 | GOLD | person_summary | Diet shares: protein and carbohydrate give 4 kcal per gram, fat 9; fiber per 1,000 kcal = fiber / kcal x 1,000 | DERIVE |
| E1 | GOLD | person_summary | kcal_need = resting calories (Mifflin-St Jeor 1990: 10 x kg + 6.25 x cm - 5 x age, +5 men, -161 women) x the activity factor of the average steps | DERIVE |
| E2 | GOLD | person_summary | kcal_target = kcal_need + the calorie change of the BMI level (0, or -500 kcal when BMI is 25 or more) | DERIVE |
| F1 | SILVER | food_day | Only food records CDC marks reliable (DR1DRSTZ = 1) are loaded; not reliable (2), breast milk (4) and not done (5) are counted, not loaded | SCOPE |
| F2 | SILVER | food_day | Calories and nutrients must be numbers, calories above 0, else the row is rejected | REJECT |
| H1 | GOLD | person_summary | hidden_high_sugar = HbA1c in the diabetes range (6.5 % or more) and told_diabetes = no | DERIVE |
| H2 | GOLD | person_summary | hidden_high_cholesterol = cholesterol high (240 mg/dL or more) and told_high_cholesterol = no | DERIVE |
| H3 | GOLD | person_summary | hidden_high_bp = blood pressure stage 2 (140/90 or more) and told_high_bp = no | DERIVE |
| H4 | GOLD | person_summary | hidden_kidney_disease = kidney_disease = 1 and told_kidney_disease = no | DERIVE |
| K1 | SILVER | all | A test, a food record, a watch day or an outcome belongs to a person of the study, else it is counted as out of study | SCOPE |
| K2 | GOLD | person_summary | kidney_disease = 1 when eGFR is below 60 or urine albumin is 30 mg/g or more (KDIGO); 0 when both are measured and normal; else unknown | DERIVE |
| L1 | GOLD | level | A value is in a guideline level when it is at least the low limit and below the high limit, and the level is for the person's sex and age (when it names one) | DERIVE |
| L2 | GOLD | person_summary | bp_level = the worse of the two blood pressure numbers (normal, elevated, stage_1, stage_2); needs both numbers | DERIVE |
| M1 | GOLD | person_summary | metabolic_syndrome = 3 or more of 5 signs: waist high, triglycerides 150+, HDL low, blood pressure 130/85+, fasting sugar 100+ (AHA/NHLBI 2005; medicines not counted); unknown when the missing tests could still decide it | DERIVE |
| O1 | SILVER | outcome | Only people linked to the death records (ELIGSTAT = 1) get a row | SCOPE |
| O2 | SILVER | outcome | died: MORTSTAT 0 = alive, 1 = died by 31 Dec 2019; months_followed = PERMTH_EXM (months from the exam). Without the months (no exam) the row is rejected | REJECT |
| P1 | SILVER | person | person_id = dataset + original id, e.g. NHANES-73557 or FITBIT-1503960366 | CLEAN |
| P2 | SILVER | person | The study keeps NHANES adults aged 20 to 79; younger and older people are counted, not loaded | SCOPE |
| P3 | SILVER | person | sex: 1 = male, 2 = female (CDC codes) | CLEAN |
| P4 | SILVER | person | told_diabetes: 1 = yes; 2 (no) or 3 (borderline) = no; 7 (refused), 9 (don't know) or blank = unknown | CLEAN |
| P5 | SILVER | person | told_high_cholesterol (BPQ080) and told_high_bp (BPQ020): 1 = yes, 2 = no; 7, 9 or blank = unknown | CLEAN |
| P6 | SILVER | person | told_kidney_disease (KIQ022, weak or failing kidneys): 1 = yes, 2 = no; 7, 9 or blank = unknown | CLEAN |
| W1 | SILVER | watch_day | NHANES: steps (PhysioNet) and wear and sleep minutes (CDC) are joined on person and day of wear | CLEAN |
| W2 | SILVER | watch_day | NHANES full_day = day 2 to 8, watch worn at least 1,368 minutes (95 %), at least 600 of them awake, at most 10 quality flags | DERIVE |
| W3 | SILVER | watch_day | Fitbit: a day with 0 steps means the watch was not worn (full_day = 0) | DERIVE |
| W4 | SILVER | watch_day | Fitbit: the same user and date in both exports: keep the newer export (the older one stops in the middle of that day) | DEDUP |
| W5 | SILVER | watch_day | Fitbit sleep: identical rows are kept once | DEDUP |
| W6 | SILVER | watch_day | sleep_hours = sleep minutes / 60; worn_hours = (awake + sleep wear minutes) / 60, one decimal | CLEAN |

## Rows rejected by the rules, NHANES 2013-2014 (pb2_h)

| bronze_table | rule_id | reason | n |
|---|---|---|---|
| nchs_deaths | O2 | no months from the exam (PERMTH_EXM = .): the person skipped the exam | 159 |

## Rows rejected by the rules, NHANES 2011-2012 (pb2_g)

| bronze_table | rule_id | reason | n |
|---|---|---|---|
| nchs_deaths | O2 | no months from the exam (PERMTH_EXM = .): the person skipped the exam | 201 |
| cdc_food_day | F2 | calories or a nutrient is not a number, or calories are 0 | 1 |
| cdc_kidney_urine_test | C2 | outside the plausible range | 1 |
