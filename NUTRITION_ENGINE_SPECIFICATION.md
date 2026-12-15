# Nutrition engine specification (S2)

The binding specification is the frozen protocol `14_Research_Protocol_And_Ethics/Research_Protocol/S2_NUTRITION_PROTOCOL.md` (frozen in commit `1cfa54f`, amendments A1–A11 committed before the 300-profile run). The engine and its files are described in `11_Application_Backend/Nutrition_Engine/README.md`. This page is a summary.

| Part | Specification |
|---|---|
| Nutrient data | USDA FoodData Central SR Legacy (April 2018, CC0); zip hash and row counts checked by `build_tables.py` |
| Dishes | 12 published Egyptian recipes (one author, URL and date for each) and 12 single foods; every recipe line is mapped to an SR food and portion, or left out by a named rule (U1–U9, A1–A9) |
| Energy target | Mifflin-St Jeor × step-based activity factor (rule E1), −500 kcal when BMI ≥ 25 (rule E2) |
| Hard limits (every day) | H1 energy ±10 %; H2 sodium < 2,300 mg; H3 saturated fat < 10 % of energy; H4 fiber ≥ 14 g/1,000 kcal; H5 no excluded food; H6 a recipe at most twice a week. H2–H4 come from `gold.dim_level` 61–66 |
| Exclusions | Gluten, milk, egg, fish, sesame, tree nuts, G6PD (fava), vegetarian |
| Solver | HiGHS MILP (OR-Tools was planned but is not installed; documented deviation), two stages: feasibility (120 s) then soft goals (10 s) |
| Check | `check_plan()` recomputes every plan from the raw tables, independently of the solver |
| Done-when | Zero hard-constraint violations in tests: **met** (0 in 1,582 plan-days) |
| Known limits | Vegetarians 0/45 plans; wheat allergy 8/24; targets above 3,000 kcal 0/8; many days sit near a limit |
