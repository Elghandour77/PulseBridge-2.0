# S2 Egyptian meal optimizer (M6)

Protocol, with amendments A1–A11: [S2_NUTRITION_PROTOCOL.md](../../14_Research_Protocol_And_Ethics/Research_Protocol/S2_NUTRITION_PROTOCOL.md)

## Files

| File | What it is |
|---|---|
| `tables/recipe_sources.json` | Ingredient lists of 15 published recipes (The Mediterranean Dish, Suzy Karadsheh), read on 2026-12-15. Each has URL, yield and date. 12 are used; 3 are not used, and the reason is given. |
| `tables/dishes.json` | The standardized dish table: every recipe line mapped to a USDA SR Legacy food and portion, or left out by a named rule. It also holds the 12 single foods, our salad, meal roles and allergen tags. |
| `build_tables.py` | Reads SR Legacy (kept outside git, in `data/inbox/usda/`), checks its hash and row counts, and writes the tables below. When SQL Server runs, it also writes `diet_rules.json`. |
| `tables/usda_foods.csv` | The 52 SR foods used, with nutrients per 100 g |
| `tables/dish_lines.csv` | Every line, with grams and the SR portion it came from |
| `tables/dish_nutrients.csv` | Nutrients per serving of each of the 24 items |
| `tables/diet_rules.json` | Warehouse rows `gold.dim_level` 55–66 and rules E1, E2 and D1. These give the limits and the energy target. |
| `meal_planner.py` | Energy target, exclusions, the MILP (HiGHS via `scipy.optimize.milp`), the two-stage solve, the independent checker `check_plan()` and `diagnose()` |

## Hard constraints, on every day of every returned plan

| Id | Constraint | Source |
|---|---|---|
| H1 | Energy within ±10 % of the target | Target from E1 and E2 |
| H2 | Sodium < 2,300 mg | `dim_level` 61 |
| H3 | Saturated fat < 10 % of energy | `dim_level` 65 |
| H4 | Fiber ≥ 14 g per 1,000 kcal | `dim_level` 64 |
| H5 | No excluded food (allergy, G6PD, vegetarian) | — |
| H6 | A recipe dish at most twice a week | Our design choice |

There is also the meal pattern of A10. If no plan meets every hard constraint, no plan is returned.

## Rebuild and test

```powershell
python -X utf8 11_Application_Backend/Nutrition_Engine/build_tables.py
python -X utf8 -m pytest 11_Application_Backend/Tests/test_nutrition.py -q
python -X utf8 10_ML_DL_AI_Models/Evaluation/nutrition_eval.py
```

- `build_tables.py` needs the SR Legacy CSV files.
- `test_nutrition.py` runs 30 random profiles.
- `nutrition_eval.py` is the full 300-profile run. It writes to `10_ML_DL_AI_Models/Results/nutrition/`.

## Deviation from the blueprint

The blueprint names OR-Tools. OR-Tools is not installed, so the planner uses HiGHS, an exact MILP solver that ships with SciPy. The model is a plain MILP: integer and binary variables with linear constraints. The same model could be given to an OR-Tools MILP solver, but that has not been tried.
