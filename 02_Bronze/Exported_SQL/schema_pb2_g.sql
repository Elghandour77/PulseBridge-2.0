-- Schema of the bronze layer in database pb2_g (NHANES 2011-2012), generated from the system catalog by
-- 15_Reproducibility_And_Documentation/Reproduction_Scripts/m8_fill_folders.py. The build scripts are in ../SQL.

CREATE TABLE bronze.cdc_blood_count (
    SEQN varchar(20),
    LBXHGB varchar(20)
);

CREATE TABLE bronze.cdc_blood_pressure (
    SEQN varchar(20),
    BPXSY1 varchar(20),
    BPXDI1 varchar(20),
    BPXSY2 varchar(20),
    BPXDI2 varchar(20),
    BPXSY3 varchar(20),
    BPXDI3 varchar(20),
    BPXSY4 varchar(20),
    BPXDI4 varchar(20)
);

CREATE TABLE bronze.cdc_body (
    SEQN varchar(20),
    BMXWT varchar(20),
    BMXHT varchar(20),
    BMXBMI varchar(20),
    BMXWAIST varchar(20)
);

CREATE TABLE bronze.cdc_bp_cholesterol_questions (
    SEQN varchar(20),
    BPQ020 varchar(20),
    BPQ080 varchar(20)
);

CREATE TABLE bronze.cdc_cholesterol_test (
    SEQN varchar(20),
    LBXTC varchar(20)
);

CREATE TABLE bronze.cdc_diabetes_question (
    SEQN varchar(20),
    DIQ010 varchar(20)
);

CREATE TABLE bronze.cdc_fasting_sugar_test (
    SEQN varchar(20),
    LBXGLU varchar(20)
);

CREATE TABLE bronze.cdc_food_day (
    SEQN varchar(20),
    DR1DRSTZ varchar(20),
    DR1TKCAL varchar(30),
    DR1TPROT varchar(30),
    DR1TCARB varchar(30),
    DR1TSUGR varchar(30),
    DR1TFIBE varchar(30),
    DR1TTFAT varchar(30),
    DR1TSFAT varchar(30),
    DR1TSODI varchar(30)
);

CREATE TABLE bronze.cdc_hdl_test (
    SEQN varchar(20),
    LBDHDD varchar(20)
);

CREATE TABLE bronze.cdc_kidney_blood_test (
    SEQN varchar(20),
    LBXSCR varchar(20)
);

CREATE TABLE bronze.cdc_kidney_question (
    SEQN varchar(20),
    KIQ022 varchar(20)
);

CREATE TABLE bronze.cdc_kidney_urine_test (
    SEQN varchar(20),
    URDACT varchar(20)
);

CREATE TABLE bronze.cdc_people (
    SEQN varchar(20),
    RIAGENDR varchar(20),
    RIDAGEYR varchar(20)
);

CREATE TABLE bronze.cdc_sugar_test (
    SEQN varchar(20),
    LBXGH varchar(20)
);

CREATE TABLE bronze.cdc_triglyceride_test (
    SEQN varchar(20),
    LBXTR varchar(20),
    LBDLDL varchar(20)
);

CREATE TABLE bronze.cdc_watch_days (
    SEQN varchar(20),
    PAXDAYD varchar(20),
    PAXDAYWD varchar(20),
    PAXWWMD varchar(20),
    PAXSWMD varchar(20),
    PAXQFD varchar(20)
);

CREATE TABLE bronze.fitbit_daily_steps (
    Id varchar(20),
    ActivityDate varchar(20),
    TotalSteps varchar(20),
    export_file varchar(60)
);

CREATE TABLE bronze.fitbit_sleep (
    Id varchar(20),
    SleepDay varchar(30),
    TotalMinutesAsleep varchar(20),
    export_file varchar(60)
);

CREATE TABLE bronze.guidelines (
    measure varchar(20),
    level varchar(20),
    severity varchar(20),
    sex varchar(20),
    low varchar(20),
    high varchar(20),
    unit varchar(20),
    age_from varchar(20),
    age_to varchar(20),
    factor varchar(20),
    meaning varchar(200),
    source varchar(300)
);

CREATE TABLE bronze.nchs_deaths (
    SEQN varchar(20),
    ELIGSTAT varchar(20),
    MORTSTAT varchar(20),
    PERMTH_EXM varchar(20)
);

CREATE TABLE bronze.physionet_daily_steps (
    SEQN varchar(20),
    PAXDAYM varchar(20),
    PAXDAYWM varchar(20),
    steps varchar(20),
    minutes_with_data varchar(20)
);

CREATE TABLE bronze.physionet_rhythm_features (
    SEQN varchar(20),
    n_days varchar(40),
    steps_mean varchar(40),
    peak30 varchar(40),
    peak1 varchar(40),
    min_100 varchar(40),
    min_1_19 varchar(40),
    active_min varchar(40),
    IS varchar(40),
    IV varchar(40),
    RA varchar(40),
    M10_start varchar(40),
    L5_start varchar(40),
    first_step_hour_sd varchar(40),
    day_profile_corr varchar(40)
);
