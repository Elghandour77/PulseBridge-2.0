# Database

The app reads from the warehouse but never writes to it, and it stores nothing a user types.

| Data | Source |
|---|---|
| Plausible ranges, guideline levels with sources, units | `pb2_h`: `meta.measure`, `gold.dim_level`; or `../Backend/rules_snapshot.json` when SQL Server is off (written by `../Backend/export_rules.py`) |
| Food limits and energy rules | `../Nutrition_Engine/tables/diet_rules.json`, exported from `pb2_h` (levels 55–66, rules E1, E2, D1) |
| Dish and nutrient tables | `../Nutrition_Engine/tables/` (built by `build_tables.py` from USDA SR Legacy) |
| Training snapshot | `05_Flatten_Gold_Dataset/Final_Datasets/study_a_2013_2014.csv` |

The warehouse schema itself is in `02_Bronze`, `03_Silver` and `04_Gold` (SQL and `Exported_SQL/schema_*.sql`), and its design is in `DATABASE_DESIGN.md` at the project root.
