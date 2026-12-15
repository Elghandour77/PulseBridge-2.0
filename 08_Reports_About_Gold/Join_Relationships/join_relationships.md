# Join relationships

Every join in the warehouse is a declared foreign key. Facts join to dimensions on surrogate keys; across layers, rows join on the business key `person_id` (dataset + original id, rule P1). NHANES people and Fitbit users are never joined to each other, and the two cycles live in separate databases (pb2_h, pb2_g), so no person is merged across datasets.

## Declared foreign keys

| child_table | child_column | parent_table | parent_column |
|---|---|---|---|
| gold.dim_level | measure_key | gold.dim_measure | measure_key |
| gold.fact_checkup | level_key | gold.dim_level | level_key |
| gold.fact_checkup | measure_key | gold.dim_measure | measure_key |
| gold.fact_checkup | person_key | gold.dim_person | person_key |
| gold.fact_food_day | person_key | gold.dim_person | person_key |
| gold.fact_outcome | person_key | gold.dim_person | person_key |
| gold.fact_watch_day | dataset_key | gold.dim_dataset | dataset_key |
| gold.fact_watch_day | person_key | gold.dim_person | person_key |
| gold.fact_watch_day | weekday_key | gold.dim_weekday | weekday_key |
| gold.person_rhythm | person_key | gold.dim_person | person_key |
| gold.person_summary | person_key | gold.dim_person | person_key |
| meta.landing_file | source_id | meta.source | source_id |
| ml.importance | run_id | ml.run | run_id |
| ml.metric | run_id | ml.run | run_id |
| ml.prediction | run_id | ml.run | run_id |

## Orphan check (run live): 0 orphan rows in 30 checks

| database | join | orphan_rows |
|---|---|---|
| pb2_h | gold.dim_level.measure_key -> gold.dim_measure.measure_key | 0 |
| pb2_h | gold.fact_checkup.level_key -> gold.dim_level.level_key | 0 |
| pb2_h | gold.fact_checkup.measure_key -> gold.dim_measure.measure_key | 0 |
| pb2_h | gold.fact_checkup.person_key -> gold.dim_person.person_key | 0 |
| pb2_h | gold.fact_food_day.person_key -> gold.dim_person.person_key | 0 |
| pb2_h | gold.fact_outcome.person_key -> gold.dim_person.person_key | 0 |
| pb2_h | gold.fact_watch_day.dataset_key -> gold.dim_dataset.dataset_key | 0 |
| pb2_h | gold.fact_watch_day.person_key -> gold.dim_person.person_key | 0 |
| pb2_h | gold.fact_watch_day.weekday_key -> gold.dim_weekday.weekday_key | 0 |
| pb2_h | gold.person_rhythm.person_key -> gold.dim_person.person_key | 0 |
| pb2_h | gold.person_summary.person_key -> gold.dim_person.person_key | 0 |
| pb2_h | meta.landing_file.source_id -> meta.source.source_id | 0 |
| pb2_h | ml.importance.run_id -> ml.run.run_id | 0 |
| pb2_h | ml.metric.run_id -> ml.run.run_id | 0 |
| pb2_h | ml.prediction.run_id -> ml.run.run_id | 0 |
| pb2_g | gold.dim_level.measure_key -> gold.dim_measure.measure_key | 0 |
| pb2_g | gold.fact_checkup.level_key -> gold.dim_level.level_key | 0 |
| pb2_g | gold.fact_checkup.measure_key -> gold.dim_measure.measure_key | 0 |
| pb2_g | gold.fact_checkup.person_key -> gold.dim_person.person_key | 0 |
| pb2_g | gold.fact_food_day.person_key -> gold.dim_person.person_key | 0 |
| pb2_g | gold.fact_outcome.person_key -> gold.dim_person.person_key | 0 |
| pb2_g | gold.fact_watch_day.dataset_key -> gold.dim_dataset.dataset_key | 0 |
| pb2_g | gold.fact_watch_day.person_key -> gold.dim_person.person_key | 0 |
| pb2_g | gold.fact_watch_day.weekday_key -> gold.dim_weekday.weekday_key | 0 |
| pb2_g | gold.person_rhythm.person_key -> gold.dim_person.person_key | 0 |
| pb2_g | gold.person_summary.person_key -> gold.dim_person.person_key | 0 |
| pb2_g | meta.landing_file.source_id -> meta.source.source_id | 0 |
| pb2_g | ml.importance.run_id -> ml.run.run_id | 0 |
| pb2_g | ml.metric.run_id -> ml.run.run_id | 0 |
| pb2_g | ml.prediction.run_id -> ml.run.run_id | 0 |
