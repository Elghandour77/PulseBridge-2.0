# Time series

The only time-series data in 2.0 is the minute-level step count of each NHANES person (PhysioNet, about 7 days per person). It is not modelled as a sequence; it is summarised into 12 pre-registered 24-hour rhythm features per person:

- Code (frozen before any test): `../Feature_Engineering/rhythm_features_frozen.py`
- Tests: `15_Reproducibility_And_Documentation/Tests/test_rhythm_features.py`
- Gold table: `gold.person_rhythm` (dictionary: `04_Gold/Gold_Dictionary/person_rhythm.md`)

Seven days per person is too short for a personal baseline or a forecasting model (decision D4 in `DECISION_LOG.md`).
