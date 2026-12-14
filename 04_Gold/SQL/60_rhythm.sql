-- PulseBridge 2.0, Study A: the 24-hour rhythm features in the warehouse, for one cycle (database $(DB)).
--   bronze.physionet_rhythm_features  the CSV written by the frozen feature code, as text, all ages, both cycles (lineage: kept whole)
--   gold.person_rhythm                one typed row per NHANES adult 20-79 of this cycle with >= 3 valid days
--   gold.vw_study_a                   gold.vw_ml_features + the rhythm block + cycle: the exact table Study A reads
-- Gates R1-R7 go to audit.quality_gate (layer GOLD). Any failure stops the script.
-- Run with: -v DB=pb2_h RHYTHM_CSV=C:\PulseBridgeData\v2\rhythm_features.csv RHYTHM_ROWS=14396 YEARS=2013-2014
USE $(DB);
GO
DROP VIEW IF EXISTS gold.vw_study_a;
DROP TABLE IF EXISTS gold.person_rhythm, bronze.physionet_rhythm_features;
GO
CREATE TABLE bronze.physionet_rhythm_features (
    SEQN VARCHAR(20), n_days VARCHAR(40), steps_mean VARCHAR(40), peak30 VARCHAR(40), peak1 VARCHAR(40), min_100 VARCHAR(40),
    min_1_19 VARCHAR(40), active_min VARCHAR(40), [IS] VARCHAR(40), IV VARCHAR(40), RA VARCHAR(40), M10_start VARCHAR(40),
    L5_start VARCHAR(40), first_step_hour_sd VARCHAR(40), day_profile_corr VARCHAR(40));
BULK INSERT bronze.physionet_rhythm_features FROM '$(RHYTHM_CSV)'
    WITH (FORMAT = 'CSV', FIRSTROW = 2, CODEPAGE = '65001', ROWTERMINATOR = '0x0d0a', TABLOCK);
GO
CREATE TABLE gold.person_rhythm (
    person_key          INT          NOT NULL PRIMARY KEY REFERENCES gold.dim_person (person_key),
    person_id           VARCHAR(30)  NOT NULL UNIQUE,
    n_days              TINYINT      NOT NULL,   -- valid days: >= 1,200 minutes with data
    steps_mean          FLOAT        NOT NULL,   -- steps per valid day (missing minutes count as 0)
    peak30              FLOAT        NOT NULL,   -- mean of the 30 highest minutes of the day, averaged over days (steps/min)
    peak1               FLOAT        NOT NULL,   -- highest minute of the day, averaged (steps/min)
    min_100             FLOAT        NOT NULL,   -- minutes at >= 100 steps/min per day
    min_1_19            FLOAT        NOT NULL,   -- minutes at 1-19 steps/min per day
    active_min          FLOAT        NOT NULL,   -- minutes with any step per day
    [IS]                FLOAT        NOT NULL,   -- interdaily stability, 0-1 (hourly steps)
    IV                  FLOAT        NOT NULL,   -- intradaily variability (fragmentation), >= 0
    RA                  FLOAT        NULL,       -- relative amplitude (M10 - L5) / (M10 + L5), 0-1
    M10_start           TINYINT      NOT NULL,   -- clock hour when the most active 10 hours start
    L5_start            TINYINT      NOT NULL,   -- clock hour when the least active 5 hours start
    first_step_hour_sd  FLOAT        NULL,       -- SD across days of the first clock hour with a step
    day_profile_corr    FLOAT        NULL );     -- mean correlation between the hourly profiles of the days
GO
INSERT gold.person_rhythm
SELECT p.person_key, p.person_id, CAST(b.n_days AS TINYINT),
       TRY_CONVERT(FLOAT, b.steps_mean), TRY_CONVERT(FLOAT, b.peak30), TRY_CONVERT(FLOAT, b.peak1), TRY_CONVERT(FLOAT, b.min_100),
       TRY_CONVERT(FLOAT, b.min_1_19), TRY_CONVERT(FLOAT, b.active_min), TRY_CONVERT(FLOAT, b.[IS]), TRY_CONVERT(FLOAT, b.IV),
       TRY_CONVERT(FLOAT, NULLIF(b.RA, '')), CAST(TRY_CONVERT(FLOAT, b.M10_start) AS TINYINT), CAST(TRY_CONVERT(FLOAT, b.L5_start) AS TINYINT),
       TRY_CONVERT(FLOAT, NULLIF(b.first_step_hour_sd, '')), TRY_CONVERT(FLOAT, NULLIF(b.day_profile_corr, ''))
FROM bronze.physionet_rhythm_features b
JOIN gold.dim_person p ON p.person_id = CONCAT('NHANES-', b.SEQN) AND p.dataset = 'NHANES';
GO
CREATE VIEW gold.vw_study_a AS
SELECT '$(YEARS)' AS cycle, f.*, r.n_days, r.peak30, r.peak1, r.min_100, r.min_1_19, r.active_min, r.[IS], r.IV, r.RA,
       r.M10_start, r.L5_start, r.first_step_hour_sd, r.day_profile_corr
FROM gold.vw_ml_features f JOIN gold.person_rhythm r ON r.person_id = f.person_id;
GO
DECLARE @batch UNIQUEIDENTIFIER = NEWID();
DECLARE @g TABLE (gate_id VARCHAR(10), check_text NVARCHAR(300), expected VARCHAR(40), actual VARCHAR(40));
INSERT @g SELECT 'R1', N'rows: rhythm CSV (all ages, both cycles) = bronze.physionet_rhythm_features', '$(RHYTHM_ROWS)',
                 (SELECT COUNT(*) FROM bronze.physionet_rhythm_features);
INSERT @g SELECT 'R2', N'reconciliation: bronze rows of this cycle''s adults 20-79 = gold.person_rhythm rows',
                 (SELECT COUNT(*) FROM bronze.physionet_rhythm_features b JOIN gold.dim_person p ON p.person_id = CONCAT('NHANES-', b.SEQN)),
                 (SELECT COUNT(*) FROM gold.person_rhythm);
INSERT @g SELECT 'R3', N'every numeric text converted (no value lost to TRY_CONVERT in required columns)', '0',
                 (SELECT COUNT(*) FROM gold.person_rhythm WHERE steps_mean IS NULL OR peak30 IS NULL OR [IS] IS NULL OR IV IS NULL);
INSERT @g SELECT 'R4', N'n_days >= 3 (rule of the frozen feature code)', '0', (SELECT COUNT(*) FROM gold.person_rhythm WHERE n_days < 3);
INSERT @g SELECT 'R5', N'ranges: 0<=IS<=1, IV>=0, 0<=RA<=1, M10/L5 start 0-23', '0',
                 (SELECT COUNT(*) FROM gold.person_rhythm WHERE [IS] < 0 OR [IS] > 1.0000001 OR IV < 0 OR RA < 0 OR RA > 1
                     OR M10_start > 23 OR L5_start > 23);
INSERT @g SELECT 'R6', N'consistency: peak1 >= peak30; min_100 and min_1_19 <= active_min <= 1440', '0',
                 (SELECT COUNT(*) FROM gold.person_rhythm WHERE peak1 < peak30 OR min_100 > active_min OR min_1_19 > active_min OR active_min > 1440);
INSERT @g SELECT 'R7', N'gold.vw_study_a: one row per person', (SELECT COUNT(DISTINCT person_id) FROM gold.vw_study_a),
                 (SELECT COUNT(*) FROM gold.vw_study_a);
INSERT audit.quality_gate (batch_id, layer, gate_id, check_text, expected, actual, passed, checked_at)
SELECT @batch, 'GOLD', gate_id, check_text, expected, actual, IIF(expected = actual, 1, 0), SYSDATETIME() FROM @g;
SELECT gate_id, check_text, expected, actual, IIF(expected = actual, 'PASS', 'FAIL') AS result FROM @g;
IF EXISTS (SELECT 1 FROM @g WHERE expected <> actual) THROW 50060, 'A rhythm quality gate failed: see audit.quality_gate', 1;
SELECT COUNT(*) AS study_a_rows FROM gold.vw_study_a;
