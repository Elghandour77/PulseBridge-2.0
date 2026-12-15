-- Schema of the silver layer in database pb2_g (NHANES 2011-2012), generated from the system catalog by
-- 15_Reproducibility_And_Documentation/Reproduction_Scripts/m8_fill_folders.py. The build scripts are in ../SQL.

-- The check-up results of Bronze in one long list: one row per Bronze row and measure, value still text.
-- Blood pressure: the average of the readings taken (rule C3); a bottom number of 0 is not used.
CREATE VIEW silver.vw_checkup_source AS
SELECT 'cdc_sugar_test' AS bronze_table, SEQN, 'sugar_hba1c' AS measure, LBXGH AS raw_value FROM bronze.cdc_sugar_test
UNION ALL SELECT 'cdc_fasting_sugar_test', SEQN, 'fasting_sugar', LBXGLU   FROM bronze.cdc_fasting_sugar_test
UNION ALL SELECT 'cdc_cholesterol_test',   SEQN, 'cholesterol',   LBXTC    FROM bronze.cdc_cholesterol_test
UNION ALL SELECT 'cdc_hdl_test',           SEQN, 'hdl',           LBDHDD   FROM bronze.cdc_hdl_test
UNION ALL SELECT 'cdc_triglyceride_test',  SEQN, 'triglycerides', LBXTR    FROM bronze.cdc_triglyceride_test
UNION ALL SELECT 'cdc_triglyceride_test',  SEQN, 'ldl',           LBDLDL   FROM bronze.cdc_triglyceride_test
UNION ALL SELECT 'cdc_kidney_blood_test',  SEQN, 'creatinine',    LBXSCR   FROM bronze.cdc_kidney_blood_test
UNION ALL SELECT 'cdc_kidney_urine_test',  SEQN, 'urine_acr',     URDACT   FROM bronze.cdc_kidney_urine_test
UNION ALL SELECT 'cdc_blood_count',        SEQN, 'hemoglobin',    LBXHGB   FROM bronze.cdc_blood_count
UNION ALL SELECT 'cdc_body',               SEQN, 'weight',        BMXWT    FROM bronze.cdc_body
UNION ALL SELECT 'cdc_body',               SEQN, 'height',        BMXHT    FROM bronze.cdc_body
UNION ALL SELECT 'cdc_body',               SEQN, 'bmi',           BMXBMI   FROM bronze.cdc_body
UNION ALL SELECT 'cdc_body',               SEQN, 'waist',         BMXWAIST FROM bronze.cdc_body
UNION ALL SELECT 'cdc_blood_pressure', b.SEQN, 'systolic_bp',
       (SELECT CAST(CAST(ROUND(AVG(r.v), 1) AS DECIMAL(5,1)) AS VARCHAR(20))
        FROM (VALUES (TRY_CONVERT(FLOAT, NULLIF(b.BPXSY1, ''))), (TRY_CONVERT(FLOAT, NULLIF(b.BPXSY2, ''))),
                     (TRY_CONVERT(FLOAT, NULLIF(b.BPXSY3, ''))), (TRY_CONVERT(FLOAT, NULLIF(b.BPXSY4, '')))) r(v))
FROM bronze.cdc_blood_pressure b
UNION ALL SELECT 'cdc_blood_pressure', b.SEQN, 'diastolic_bp',
       (SELECT CAST(CAST(ROUND(AVG(r.v), 1) AS DECIMAL(5,1)) AS VARCHAR(20))
        FROM (VALUES (NULLIF(TRY_CONVERT(FLOAT, NULLIF(b.BPXDI1, '')), 0)), (NULLIF(TRY_CONVERT(FLOAT, NULLIF(b.BPXDI2, '')), 0)),
                     (NULLIF(TRY_CONVERT(FLOAT, NULLIF(b.BPXDI3, '')), 0)), (NULLIF(TRY_CONVERT(FLOAT, NULLIF(b.BPXDI4, '')), 0))) r(v))
FROM bronze.cdc_blood_pressure b;
GO

CREATE TABLE silver.checkup (
    person_id varchar(20) NOT NULL,
    measure varchar(20) NOT NULL,
    value decimal(10,3) NOT NULL,
    unit varchar(16) NOT NULL,
    batch_id uniqueidentifier NOT NULL,
    loaded_at datetime2 NOT NULL,
    PRIMARY KEY (person_id, measure)
);

CREATE TABLE silver.food_day (
    person_id varchar(20) NOT NULL,
    kcal decimal(10,3) NOT NULL,
    protein_g decimal(10,3) NOT NULL,
    carbs_g decimal(10,3) NOT NULL,
    sugar_g decimal(10,3) NOT NULL,
    fiber_g decimal(10,3) NOT NULL,
    fat_g decimal(10,3) NOT NULL,
    sat_fat_g decimal(10,3) NOT NULL,
    sodium_mg decimal(10,3) NOT NULL,
    batch_id uniqueidentifier NOT NULL,
    loaded_at datetime2 NOT NULL,
    PRIMARY KEY (person_id)
);

CREATE TABLE silver.guideline (
    guideline_id tinyint NOT NULL,
    measure varchar(20) NOT NULL,
    level varchar(20) NOT NULL,
    severity tinyint NOT NULL,
    sex varchar(6),
    low decimal(8,1),
    high decimal(8,1),
    unit varchar(16) NOT NULL,
    age_from tinyint,
    age_to tinyint,
    factor decimal(7,3),
    meaning varchar(200) NOT NULL,
    source varchar(300) NOT NULL,
    batch_id uniqueidentifier NOT NULL,
    PRIMARY KEY (guideline_id)
);

CREATE TABLE silver.outcome (
    person_id varchar(20) NOT NULL,
    died bit NOT NULL,
    months_followed smallint NOT NULL,
    batch_id uniqueidentifier NOT NULL,
    loaded_at datetime2 NOT NULL,
    PRIMARY KEY (person_id)
);

CREATE TABLE silver.person (
    person_id varchar(20) NOT NULL,
    dataset varchar(10) NOT NULL,
    original_id varchar(20) NOT NULL,
    age tinyint,
    sex varchar(6),
    told_diabetes bit,
    told_high_cholesterol bit,
    told_high_bp bit,
    told_kidney_disease bit,
    batch_id uniqueidentifier NOT NULL,
    loaded_at datetime2 NOT NULL,
    PRIMARY KEY (person_id)
);

CREATE TABLE silver.reject_log (
    reject_id int NOT NULL,
    batch_id uniqueidentifier NOT NULL,
    bronze_table varchar(40) NOT NULL,
    measure varchar(20),
    record_key varchar(60) NOT NULL,
    rule_id varchar(4) NOT NULL,
    reason varchar(100) NOT NULL,
    raw_value varchar(100),
    PRIMARY KEY (reject_id)
);

CREATE TABLE silver.watch_day (
    person_id varchar(20) NOT NULL,
    day_no tinyint NOT NULL,
    activity_date date,
    weekday varchar(9) NOT NULL,
    steps int NOT NULL,
    sleep_hours decimal(4,1),
    worn_hours decimal(4,1),
    full_day bit NOT NULL,
    batch_id uniqueidentifier NOT NULL,
    loaded_at datetime2 NOT NULL,
    PRIMARY KEY (person_id, day_no)
);
