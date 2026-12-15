# Database design

Two SQL Server databases with the same schema: `pb2_h` (NHANES 2013–14) and `pb2_g` (NHANES 2011–12). Both are built by the same scripts (`02_Bronze/SQL`, `03_Silver/SQL`, `04_Gold/SQL`); only the database name and the cycle's file names differ (decision D8). The 1.0 database `pulsebridge` is never touched.

| Schema | Role | Objects (each database) |
|---|---|---|
| `bronze` | Files loaded as delivered, as text; row counts checked against the extract manifest (rule B1) | 22 tables |
| `silver` | Typed and cleaned; every dropped row counted or logged in `silver.reject_log` | 7 tables, 1 view |
| `gold` | Star schema: 4 facts (`fact_checkup`, `fact_food_day`, `fact_watch_day`, `fact_outcome`), 5 dimensions, `person_summary`, `person_rhythm`; 10 views | 11 tables, 10 views |
| `meta` | Sources, landing files, measures with units and plausible ranges, cleaning rules | 4 tables |
| `audit` | Load log, extract manifest, quality gates, publisher checks, reconciliation | 6 tables, 2 views |
| `ml` | Run, metric, prediction, importance (empty in 2.0: results are kept as locked files) | 4 tables |

| Detail | File |
|---|---|
| Every table and column (DDL) | `0x_*/Exported_SQL/schema_pb2_h.sql`, `schema_pb2_g.sql` |
| Foreign keys and orphan check (0 orphans) | `08_Reports_About_Gold/Join_Relationships/` |
| Bus matrix and views | `08_Reports_About_Gold/Semantic_Layer/semantic_layer.md` |
| Column meanings and units | `07_Descriptive_Reports/` |
| Rules | `08_Reports_About_Gold/Business_Rules/business_rules.md` |
| Row reconciliation and quality gates | `08_Reports_About_Gold/Source_Analysis/source_analysis.md` |

**Keys.** Surrogate keys inside Gold; the business key `person_id` = dataset + original id (rule P1). NHANES and Fitbit people are never joined.
