-- Schema of the gold layer in database pb2_g (NHANES 2011-2012), generated from the system catalog by
-- 15_Reproducibility_And_Documentation/Reproduction_Scripts/m8_fill_folders.py. The build scripts are in ../SQL.

------------------------------------------------------------------------------------------------ the questions Gold answers (OLAP)
-- Bus matrix: which dimensions each fact uses (read from the foreign keys)
CREATE   VIEW gold.vw_bus_matrix AS
WITH fk AS (SELECT OBJECT_NAME(parent_object_id) AS fact_table, OBJECT_NAME(referenced_object_id) AS dim FROM sys.foreign_keys
            WHERE schema_id = SCHEMA_ID('gold') AND OBJECT_NAME(parent_object_id) LIKE 'fact[_]%')
SELECT fact_table, MAX(IIF(dim = 'dim_person', 'X', '')) AS person, MAX(IIF(dim = 'dim_measure', 'X', '')) AS measure,
       MAX(IIF(dim = 'dim_level', 'X', '')) AS level, MAX(IIF(dim = 'dim_weekday', 'X', '')) AS weekday, MAX(IIF(dim = 'dim_dataset', 'X', '')) AS dataset
FROM fk GROUP BY fact_table;
GO

-- Drill-across watch -> every check-up measure: the share with a problem (severity 2 or 3) below and at the step target
CREATE   VIEW gold.vw_checkup_by_steps AS
SELECT m.measure, m.measure_name, m.measured_by,
       SUM(IIF(s.steps_level = 'below_target', 1, 0)) AS tested_below_target,
       CAST(100.0 * SUM(IIF(s.steps_level = 'below_target' AND l.severity >= 2, 1, 0)) / NULLIF(SUM(IIF(s.steps_level = 'below_target', 1, 0)), 0) AS DECIMAL(4,1)) AS problem_pct_below_target,
       SUM(IIF(s.steps_level = 'at_target', 1, 0)) AS tested_at_target,
       CAST(100.0 * SUM(IIF(s.steps_level = 'at_target' AND l.severity >= 2, 1, 0)) / NULLIF(SUM(IIF(s.steps_level = 'at_target', 1, 0)), 0) AS DECIMAL(4,1)) AS problem_pct_at_target
FROM gold.fact_checkup f
JOIN gold.dim_measure m ON m.measure_key = f.measure_key
JOIN gold.dim_level l ON l.level_key = f.level_key
JOIN gold.person_summary s ON s.person_key = f.person_key
WHERE s.steps_level IS NOT NULL
GROUP BY m.measure, m.measure_name, m.measured_by;
GO

-- ROLLUP: one day of food against the diet guidelines, by age group, then all
CREATE   VIEW gold.vw_diet_by_age AS
SELECT CASE WHEN GROUPING(age_group) = 1 THEN 'all ages' ELSE age_group END AS age_group,
       COUNT(*) AS people, CAST(AVG(CAST(kcal_eaten AS FLOAT)) AS INT) AS avg_kcal_eaten, CAST(AVG(CAST(kcal_need AS FLOAT)) AS INT) AS avg_kcal_need,
       CAST(100.0 * SUM(IIF(sodium_level = 'above', 1, 0)) / COUNT(*) AS DECIMAL(4,1)) AS too_much_salt_pct,
       CAST(100.0 * SUM(IIF(fiber_level = 'low', 1, 0)) / COUNT(*) AS DECIMAL(4,1)) AS low_fiber_pct,
       CAST(100.0 * SUM(IIF(sat_fat_level = 'above', 1, 0)) / COUNT(*) AS DECIMAL(4,1)) AS too_much_sat_fat_pct
FROM gold.person_summary WHERE dataset = 'NHANES' AND kcal_eaten IS NOT NULL
GROUP BY ROLLUP (age_group);
GO

-- CUBE: the four hidden problems by age group and sex (NHANES adults with the test and an answer)
CREATE   VIEW gold.vw_hidden_by_age_sex AS
SELECT CASE WHEN GROUPING(age_group) = 1 THEN 'all ages' ELSE age_group END AS age_group,
       CASE WHEN GROUPING(sex) = 1 THEN 'all' ELSE sex END AS sex,
       SUM(IIF(hidden_high_sugar IS NOT NULL, 1, 0)) AS sugar_tested,
       SUM(CAST(hidden_high_sugar AS INT)) AS hidden_high_sugar,
       CAST(100.0 * SUM(CAST(hidden_high_sugar AS INT)) / NULLIF(SUM(IIF(hidden_high_sugar IS NOT NULL, 1, 0)), 0) AS DECIMAL(4,1)) AS hidden_sugar_pct,
       SUM(IIF(hidden_high_cholesterol IS NOT NULL, 1, 0)) AS cholesterol_tested,
       SUM(CAST(hidden_high_cholesterol AS INT)) AS hidden_high_cholesterol,
       CAST(100.0 * SUM(CAST(hidden_high_cholesterol AS INT)) / NULLIF(SUM(IIF(hidden_high_cholesterol IS NOT NULL, 1, 0)), 0) AS DECIMAL(4,1)) AS hidden_cholesterol_pct,
       SUM(IIF(hidden_high_bp IS NOT NULL, 1, 0)) AS bp_measured,
       SUM(CAST(hidden_high_bp AS INT)) AS hidden_high_bp,
       CAST(100.0 * SUM(CAST(hidden_high_bp AS INT)) / NULLIF(SUM(IIF(hidden_high_bp IS NOT NULL, 1, 0)), 0) AS DECIMAL(4,1)) AS hidden_bp_pct,
       SUM(IIF(hidden_kidney_disease IS NOT NULL, 1, 0)) AS kidney_tested,
       SUM(CAST(hidden_kidney_disease AS INT)) AS hidden_kidney_disease,
       CAST(100.0 * SUM(CAST(hidden_kidney_disease AS INT)) / NULLIF(SUM(IIF(hidden_kidney_disease IS NOT NULL, 1, 0)), 0) AS DECIMAL(4,1)) AS hidden_kidney_pct
FROM gold.person_summary WHERE dataset = 'NHANES'
GROUP BY CUBE (age_group, sex);
GO

-- The feature table. Targets are 1/0 (empty = not tested). Features never include the "told" answers (they would give the answer away).
CREATE   VIEW gold.vw_ml_features AS
WITH watch AS (                      -- the shape of the week, from the full days of the watch (rule A1: 3 or more full days)
    SELECT f.person_key, STDEV(CAST(f.steps AS FLOAT)) AS steps_sd, MIN(f.steps) AS min_steps,
           AVG(CASE WHEN w.is_weekend = 1 THEN CAST(f.steps AS FLOAT) END) / NULLIF(AVG(CASE WHEN w.is_weekend = 0 THEN CAST(f.steps AS FLOAT) END), 0) AS weekend_ratio
    FROM gold.fact_watch_day f JOIN gold.dim_weekday w ON w.weekday_key = f.weekday_key
    WHERE f.full_day = 1 GROUP BY f.person_key HAVING COUNT(*) >= 3)
SELECT s.person_id, s.age, IIF(s.sex = 'male', 1, 0) AS male,
       -- at home: a scale and a tape
       s.bmi, s.waist_cm,
       -- the watch
       s.avg_steps, s.avg_sleep_hours, CAST(w.steps_sd AS DECIMAL(8,1)) AS steps_sd, CAST(w.weekend_ratio AS DECIMAL(6,3)) AS weekend_ratio, w.min_steps,
       -- one day of food
       s.kcal_eaten, s.sodium_mg, s.fiber_per_1000kcal, s.sat_fat_pct, s.sugar_g, s.carbs_pct, s.protein_pct,
       -- the check-up (used only to predict death)
       s.sugar_hba1c, s.cholesterol, s.hdl, s.egfr, s.urine_acr, s.hemoglobin, s.systolic_bp, s.diastolic_bp,
       -- what a doctor said (never a feature; used to find hidden cases)
       s.told_diabetes, s.told_high_cholesterol, s.told_high_bp, s.told_kidney_disease,
       -- the targets
       CASE WHEN s.sugar_level IS NULL THEN NULL WHEN s.sugar_level = 'diabetes' THEN 1 ELSE 0 END AS t_diabetes,
       CASE WHEN s.cholesterol_level IS NULL THEN NULL WHEN s.cholesterol_level = 'high' THEN 1 ELSE 0 END AS t_high_cholesterol,
       CASE WHEN s.hdl_level IS NULL THEN NULL WHEN s.hdl_level = 'low' THEN 1 ELSE 0 END AS t_low_hdl,
       CASE WHEN s.bp_level IS NULL THEN NULL WHEN s.bp_level = 'stage_2' THEN 1 ELSE 0 END AS t_high_bp,
       CAST(s.kidney_disease AS INT) AS t_kidney_disease,
       CASE WHEN s.hemoglobin_level IS NULL THEN NULL WHEN s.hemoglobin_level = 'anemia' THEN 1 ELSE 0 END AS t_anemia,
       CAST(s.metabolic_syndrome AS INT) AS t_metabolic_syndrome,
       CAST(s.died AS INT) AS t_died
FROM gold.person_summary s JOIN watch w ON w.person_key = s.person_key
WHERE s.dataset = 'NHANES' AND s.avg_steps IS NOT NULL;
GO

-- ROLLUP: steps and sleep by dataset, then age group, then all
CREATE   VIEW gold.vw_steps_by_group AS
SELECT CASE WHEN GROUPING(dataset) = 1 THEN 'all' ELSE dataset END AS dataset,
       CASE WHEN GROUPING(age_group) = 1 THEN 'all ages' ELSE age_group END AS age_group,
       COUNT(*) AS people, CAST(AVG(CAST(avg_steps AS FLOAT)) AS INT) AS avg_steps, CAST(AVG(CAST(avg_sleep_hours AS FLOAT)) AS DECIMAL(4,1)) AS avg_sleep_hours
FROM gold.person_summary WHERE avg_steps IS NOT NULL
GROUP BY ROLLUP (dataset, age_group);
GO

-- Drill-across watch -> outcome: deaths by steps level
CREATE   VIEW gold.vw_steps_vs_death AS
SELECT steps_level, COUNT(*) AS people, SUM(CAST(died AS INT)) AS deaths,
       CAST(100.0 * SUM(CAST(died AS INT)) / COUNT(*) AS DECIMAL(4,1)) AS died_pct,
       CAST(SUM(years_followed) AS DECIMAL(8,1)) AS person_years,
       CAST(1000.0 * SUM(CAST(died AS INT)) / NULLIF(SUM(years_followed), 0) AS DECIMAL(5,2)) AS deaths_per_1000_person_years
FROM gold.person_summary WHERE steps_level IS NOT NULL AND died IS NOT NULL
GROUP BY steps_level;
GO

-- Drill-across watch -> blood: sugar level by steps level (people with 3+ full days and a sugar test)
CREATE   VIEW gold.vw_steps_vs_sugar AS
SELECT steps_level, COUNT(*) AS people,
       SUM(IIF(sugar_level = 'normal', 1, 0)) AS normal, SUM(IIF(sugar_level = 'prediabetes', 1, 0)) AS prediabetes,
       SUM(IIF(sugar_level = 'diabetes', 1, 0)) AS diabetes,
       CAST(100.0 * SUM(IIF(sugar_level = 'diabetes', 1, 0)) / COUNT(*) AS DECIMAL(4,1)) AS diabetes_pct,
       SUM(IIF(hidden_high_sugar = 1, 1, 0)) AS hidden_high_sugar
FROM gold.person_summary WHERE steps_level IS NOT NULL AND sugar_level IS NOT NULL
GROUP BY steps_level;
GO

CREATE VIEW gold.vw_study_a AS
SELECT '2011-2012' AS cycle, f.*, r.n_days, r.peak30, r.peak1, r.min_100, r.min_1_19, r.active_min, r.[IS], r.IV, r.RA,
       r.M10_start, r.L5_start, r.first_step_hour_sd, r.day_profile_corr
FROM gold.vw_ml_features f JOIN gold.person_rhythm r ON r.person_id = f.person_id;
GO

-- PIVOT: average steps on full days by weekday, NHANES and Fitbit side by side
CREATE   VIEW gold.vw_weekday_steps AS
SELECT dataset, CAST(Sunday AS INT) AS Sunday, CAST(Monday AS INT) AS Monday, CAST(Tuesday AS INT) AS Tuesday, CAST(Wednesday AS INT) AS Wednesday,
       CAST(Thursday AS INT) AS Thursday, CAST(Friday AS INT) AS Friday, CAST(Saturday AS INT) AS Saturday
FROM (SELECT ds.dataset, w.weekday, CAST(f.steps AS FLOAT) AS steps FROM gold.fact_watch_day f
      JOIN gold.dim_weekday w ON w.weekday_key = f.weekday_key JOIN gold.dim_dataset ds ON ds.dataset_key = f.dataset_key WHERE f.full_day = 1) s
PIVOT (AVG(steps) FOR weekday IN (Sunday, Monday, Tuesday, Wednesday, Thursday, Friday, Saturday)) p;
GO

CREATE TABLE gold.dim_dataset (
    dataset_key tinyint NOT NULL,
    dataset varchar(10) NOT NULL,
    people varchar(80) NOT NULL,
    sources varchar(80) NOT NULL,
    PRIMARY KEY (dataset_key)
);

CREATE TABLE gold.dim_level (
    level_key tinyint NOT NULL,
    measure_key tinyint NOT NULL,
    level varchar(20) NOT NULL,
    severity tinyint NOT NULL,
    sex varchar(6),
    low decimal(8,1),
    high decimal(8,1),
    age_from tinyint,
    age_to tinyint,
    factor decimal(7,3),
    meaning varchar(200) NOT NULL,
    source varchar(300) NOT NULL,
    PRIMARY KEY (level_key),
    FOREIGN KEY (measure_key) REFERENCES gold.dim_measure (measure_key)
);

CREATE TABLE gold.dim_measure (
    measure_key tinyint NOT NULL,
    measure varchar(20) NOT NULL,
    measure_name varchar(50) NOT NULL,
    unit varchar(16) NOT NULL,
    measured_by varchar(12) NOT NULL,
    PRIMARY KEY (measure_key)
);

CREATE TABLE gold.dim_person (
    person_key int NOT NULL,
    person_id varchar(20) NOT NULL,
    dataset varchar(10) NOT NULL,
    age tinyint,
    age_group varchar(8) NOT NULL,
    sex varchar(7) NOT NULL,
    told_diabetes varchar(7) NOT NULL,
    told_high_cholesterol varchar(7) NOT NULL,
    told_high_bp varchar(7) NOT NULL,
    told_kidney_disease varchar(7) NOT NULL,
    PRIMARY KEY (person_key)
);

CREATE TABLE gold.dim_weekday (
    weekday_key tinyint NOT NULL,
    weekday varchar(9) NOT NULL,
    is_weekend bit NOT NULL,
    PRIMARY KEY (weekday_key)
);

CREATE TABLE gold.fact_checkup (
    person_key int NOT NULL,
    measure_key tinyint NOT NULL,
    level_key tinyint,
    value decimal(10,3) NOT NULL,
    PRIMARY KEY (person_key, measure_key),
    FOREIGN KEY (person_key) REFERENCES gold.dim_person (person_key),
    FOREIGN KEY (measure_key) REFERENCES gold.dim_measure (measure_key),
    FOREIGN KEY (level_key) REFERENCES gold.dim_level (level_key)
);

CREATE TABLE gold.fact_food_day (
    person_key int NOT NULL,
    kcal decimal(10,3) NOT NULL,
    protein_g decimal(10,3) NOT NULL,
    carbs_g decimal(10,3) NOT NULL,
    sugar_g decimal(10,3) NOT NULL,
    fiber_g decimal(10,3) NOT NULL,
    fat_g decimal(10,3) NOT NULL,
    sat_fat_g decimal(10,3) NOT NULL,
    sodium_mg decimal(10,3) NOT NULL,
    PRIMARY KEY (person_key),
    FOREIGN KEY (person_key) REFERENCES gold.dim_person (person_key)
);

CREATE TABLE gold.fact_outcome (
    person_key int NOT NULL,
    died bit NOT NULL,
    months_followed smallint NOT NULL,
    years_followed decimal(4,1) NOT NULL,
    PRIMARY KEY (person_key),
    FOREIGN KEY (person_key) REFERENCES gold.dim_person (person_key)
);

CREATE TABLE gold.fact_watch_day (
    person_key int NOT NULL,
    day_no tinyint NOT NULL,
    weekday_key tinyint NOT NULL,
    dataset_key tinyint NOT NULL,
    steps int NOT NULL,
    sleep_hours decimal(4,1),
    worn_hours decimal(4,1),
    full_day bit NOT NULL,
    PRIMARY KEY (person_key, day_no),
    FOREIGN KEY (person_key) REFERENCES gold.dim_person (person_key),
    FOREIGN KEY (weekday_key) REFERENCES gold.dim_weekday (weekday_key),
    FOREIGN KEY (dataset_key) REFERENCES gold.dim_dataset (dataset_key)
);

CREATE TABLE gold.person_rhythm (
    person_key int NOT NULL,
    person_id varchar(30) NOT NULL,
    n_days tinyint NOT NULL,
    steps_mean float NOT NULL,
    peak30 float NOT NULL,
    peak1 float NOT NULL,
    min_100 float NOT NULL,
    min_1_19 float NOT NULL,
    active_min float NOT NULL,
    IS float NOT NULL,
    IV float NOT NULL,
    RA float,
    M10_start tinyint NOT NULL,
    L5_start tinyint NOT NULL,
    first_step_hour_sd float,
    day_profile_corr float,
    PRIMARY KEY (person_key),
    FOREIGN KEY (person_key) REFERENCES gold.dim_person (person_key)
);

CREATE TABLE gold.person_summary (
    person_key int NOT NULL,
    person_id varchar(20) NOT NULL,
    dataset varchar(10) NOT NULL,
    age tinyint,
    age_group varchar(8) NOT NULL,
    sex varchar(7) NOT NULL,
    full_days tinyint NOT NULL,
    avg_steps int,
    steps_level varchar(20),
    avg_sleep_hours decimal(4,1),
    sleep_level varchar(20),
    activity_level varchar(20),
    weight_kg decimal(5,1),
    height_cm decimal(5,1),
    bmi decimal(5,1),
    bmi_level varchar(20),
    waist_cm decimal(5,1),
    waist_level varchar(20),
    systolic_bp decimal(5,1),
    diastolic_bp decimal(5,1),
    bp_level varchar(20),
    sugar_hba1c decimal(4,1),
    sugar_level varchar(20),
    fasting_sugar decimal(5,1),
    fasting_sugar_level varchar(20),
    cholesterol decimal(5,1),
    cholesterol_level varchar(20),
    hdl decimal(5,1),
    hdl_level varchar(20),
    ldl decimal(5,1),
    ldl_level varchar(20),
    triglycerides decimal(6,1),
    triglycerides_level varchar(20),
    egfr decimal(5,1),
    egfr_level varchar(20),
    urine_acr decimal(8,2),
    urine_acr_level varchar(20),
    hemoglobin decimal(4,1),
    hemoglobin_level varchar(20),
    kidney_disease bit,
    metabolic_signs tinyint,
    metabolic_syndrome bit,
    told_diabetes varchar(7) NOT NULL,
    told_high_cholesterol varchar(7) NOT NULL,
    told_high_bp varchar(7) NOT NULL,
    told_kidney_disease varchar(7) NOT NULL,
    hidden_high_sugar bit,
    hidden_high_cholesterol bit,
    hidden_high_bp bit,
    hidden_kidney_disease bit,
    kcal_eaten int,
    protein_pct decimal(4,1),
    carbs_pct decimal(4,1),
    fat_pct decimal(4,1),
    sat_fat_pct decimal(4,1),
    sat_fat_level varchar(20),
    fiber_per_1000kcal decimal(5,1),
    fiber_level varchar(20),
    sodium_mg int,
    sodium_level varchar(20),
    sugar_g decimal(6,1),
    kcal_need int,
    kcal_target int,
    died bit,
    years_followed decimal(4,1),
    PRIMARY KEY (person_key),
    FOREIGN KEY (person_key) REFERENCES gold.dim_person (person_key)
);
