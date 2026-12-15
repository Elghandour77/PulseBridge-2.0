# S2 Egyptian meal optimizer: protocol (M6)

**Status:** written 2026-12-15, before the dish table or the optimizer exists. It is frozen in git before the constraint tests run.

**Kind of work:** a product component, checked by computation only. It makes no claim about health outcomes, adherence or taste. Those need a user study with ethics approval, and that study is deferred (blueprint S2).

## 1. Data

**Nutrients: USDA FoodData Central, SR Legacy, April 2018**

| Item | Detail |
|---|---|
| Licence | CC0 |
| File | `FoodData_Central_sr_legacy_food_csv_2018-04.zip`, downloaded on 2026-12-15 with the user's permission |
| SHA-256 | `b80817294b8850530aaedf2e515c02593b1824f763a0ff356e5c2081643e6fd0` |
| Completeness | Row counts match the file's own `all_downloaded_table_record_counts.csv`: 7,793 foods, 644,125 nutrient rows, 14,449 portions |

**Not used: Foundation Foods, October 2026 v2, CSV**

| Item | Detail |
|---|---|
| SHA-256 | `e396b1ffc3ea05d1bdccbcddbfd2a4fcb42f64d37fabdacdd9c35158c4ced817` |
| Problem | The archive is 1.1 MB, while the download page lists 4.1 MB. It has no `food.csv`, `food_nutrient.csv` or `food_portion.csv`, so it is incomplete. It is kept, hashed and reported. |

**Dishes**

| Item | Detail |
|---|---|
| Recipes | Published by one Egyptian-born author: Suzy Karadsheh, *The Mediterranean Dish* |
| What was used | The ingredient lists, read from each page's schema.org `Recipe` data on 2026-12-15 |
| Stored in | `11_Application_Backend/Nutrition_Engine/data/recipe_sources.json`, with URL, author, yield and publication date |
| Not copied | Method text |
| Labelling | Two dishes have a non-Egyptian source title; they are labelled as such in the dish table:<ul><li>"Lebanese rice with vermicelli" is served as *roz bel shareya*.</li><li>"Turkish lentil soup" is served as *shorbet ads*.</li></ul> |

**Single foods** (bread, white cheese, yogurt, eggs, fruit, grilled fish, chicken, falafel) come straight from SR Legacy, with an SR portion size. The salad side is our own combination of 1 medium tomato and ½ cucumber, and is labelled as ours.

## 2. Standardization rules

Fixed before any computation.

The app does not estimate what a cook might add. It gives the user a **standardized recipe**: the source recipe, plus fixed amounts for everything the source leaves open. The hard constraints are proved for that standardized recipe, and the app shows it.

| Id | Rule |
|---|---|
| U1 | Salt with no amount ("salt", "kosher salt", "to taste") counts as **0 g**. The app says: no salt beyond the listed amount. Water counts as 0. |
| U1b | Cooking oil or fat with no amount counts as **1 tablespoon for the whole recipe**: olive oil if the source says olive oil, otherwise corn oil. The app shows this amount. A dish whose *frying* oil has no amount is excluded, because frying absorption cannot be fixed by a rule. |
| U2 | Optional items, garnishes, "for serving" items and links to other recipes are left out. |
| U3 | Dried spices, dried herbs and black pepper of 1 tablespoon or less are left out. They carry negligible energy and no sodium. Quantified salt is never left out. |
| U4 | A range ("1–2 tbsp", "13 to 15 ounces") uses its midpoint. |
| U5 | Grams come from the SR Legacy `food_portion` row for that food and unit; its id is stored. The source's own metric or ounce weights win: 1 oz = 28.3495 g and 1 lb = 453.592 g. |
| U6 | A canned item that is drained, with no drained weight given, is counted as the whole can, solids and liquid, when SR has such a food. This is an upper bound for sodium. |
| U7 | A quantified amount of frying oil is counted in full. This is an upper bound for fat and energy. |
| U8 | Broth or stock is counted as the regular canned or ready-to-serve SR food, not low-sodium. This is an upper bound for sodium. |
| U9 | Servings = the first number of the recipe's yield. |

## 3. Person inputs and targets

| Item | Rule |
|---|---|
| Energy target | Warehouse rules E1 and E2. Mifflin-St Jeor resting calories × the activity factor of the step group (`gold.dim_level` 55–58). Then −500 kcal when BMI ≥ 25 (`dim_level` 60). |
| Activity | The user picks a step group, or the app uses their step count |
| Allergy and medical exclusions | Gluten (wheat); milk; egg; fish; sesame; tree nuts; and **fava beans for G6PD deficiency (favism)**. Each ingredient is tagged by what it is. A single USDA food whose ingredients are not listed (falafel, hummus) is tagged "unknown" and is excluded whenever any allergy is set. |
| Diet choice | Vegetarian (no meat or fish) as an option |
| Preferences | Liked and disliked dishes |

## 4. Optimizer

The optimizer is a mixed-integer linear program, solved with HiGHS through `scipy.optimize.milp`.

- **Why not OR-Tools?** The blueprint names OR-Tools, but it is not installed. HiGHS is already available and is an exact MILP solver. This deviation is reported.
- **Variables:** half-servings (0–4, that is 0 to 2 servings) of each item in each meal slot, for 7 days.
- **Meals:** each day has breakfast, lunch and dinner.
  - Lunch has exactly one main dish.
  - Each meal has 1 to 3 items.
  - The meal slot of each item is our design choice, from Egyptian eating habits.

### Hard constraints

These are checked on every day of every plan returned.

| Id | Constraint | Source |
|---|---|---|
| H1 | Energy within ±10 % of the target. The ±10 % tolerance is our design parameter. | Target: rules E1 and E2 |
| H2 | Sodium < 2,300 mg | `gold.dim_level` 61/62 (Dietary Guidelines 2020–2025) |
| H3 | Saturated fat < 10 % of energy | `gold.dim_level` 65/66 |
| H4 | Fiber ≥ 14 g per 1,000 kcal | `gold.dim_level` 63/64 |
| H5 | No excluded item (allergy, G6PD, vegetarian) | §3 |
| H6 | A recipe dish appears at most 2 times a week, which gives variety. This is our design parameter. | — |

### Soft goals

These go in the objective:

- Stay close to the energy target.
- Use liked dishes, avoid disliked ones.

**If no plan meets the hard constraints, the optimizer says so and returns no plan.** It never relaxes a hard constraint silently.

## 5. Tests and the "done" criterion

Every plan is checked by an **independent checker**: it recomputes the nutrients from the dish table, not from the solver's numbers.

- **Unit tests:**
  - Every recipe line maps to a USDA food, or to a rule that leaves it out.
  - Grams match the stated portion.
  - Allergen tags are complete.
- **Property test:** 300 random adult profiles, with seed 20261215.
  - Age 20–79, both sexes.
  - Plausible height and weight.
  - All 4 activity groups.
  - Random allergies, G6PD and vegetarian flags.
- **Done when:** zero hard-constraint violations in all returned plans, and every infeasible profile is reported as infeasible, never as a plan.
- **Reported:** the share of profiles that are infeasible, and which constraint binds.

## 6. Amendments

These were made while the dish table was being built (2026-12-15). They were committed before any optimizer run or constraint test. They only cover cases the source recipes raised and that §2 did not settle.

| Id | Amendment |
|---|---|
| A1 | When the size is not given, the SR "medium" portion is used. When SR has no medium portion, the larger one is used (pita: "large"). |
| A2 | When SR has no portion for the stated unit, the closest SR portion is used, and the dish table says so:<ul><li>1 shallot → the SR "1 small" onion portion (70 g);</li><li>1 cup broken vermicelli → the SR "1 cup spaghetti" pasta portion (91 g).</li></ul> |
| A3 | "X or Y" uses the first one named. Examples: ghee, not butter; long-grain rice; beef, not turkey; frozen okra; split fava beans; olive oil, not ghee, for molokhia. |
| A4 | When a line gives two measures and neither is a weight, the first is used. Example: "1 small onion (1 cup chopped)" counts as 1 small onion. |
| A5 | Fetched but **not used**:<ul><li>the Egyptian fried fish sandwich: its frying oil has no amount (U1b);</li><li>shakshuka and baba ganoush: the source labels them Tunisian or Middle Eastern.</li></ul> |
| A6 | When one recipe has several oil lines with no amount, they share the single tablespoon of U1b. It is counted once. |
| A7 | The serving sizes of single foods are our design choices: 1 loaf, 2 oz cheese, 6 oz yogurt, 2 eggs, 4 taameya, 1 fillet, half a breast, 1 orange, 2 guavas, 3 dates, 1 apple. So is the meal-slot list of each item. |
| A8 | SR Legacy has no fiber value for "Jute, potherb, raw" (168419) or "Falafel, home-prepared" (172455). Their fiber counts as 0 g. This is a lower bound, so H4 (fiber minimum) is checked conservatively. No other nutrient used by a hard constraint is missing. |
| A9 | Composite SR foods whose ingredients are not listed are tagged "unknown":<ul><li>chicken broth ready-to-serve (174536);</li><li>vegetable broth ready-to-serve (171583);</li><li>falafel (172455).</li></ul>A dish containing one of them is excluded whenever any allergy or G6PD is set. |
| A10 | Added after a first trial run on 4 hand-made profiles, and before the 300-profile test. **What the trial showed:** the plans met every hard constraint, but some dinners were fruit only, and the solver ran to its 30 s limit because the objective was close to zero. **Changes:**<ul><li>Each item has a meal role: main, base, side, bread or fruit.</li><li>Breakfast and dinner each have at least one base or main item. No meal has more than one fruit. The checker tests this too.</li><li>Energy within ±2 % of the target costs nothing in the objective. H1 stays at ±10 %.</li><li>Variety: a single food used more than 4 times a week costs 2 units per extra use. Bread and the salad are exempt.</li><li>The solver stops after 10 s and returns the best plan it found. The checker tests every returned plan.</li><li>So that the strict "<" of H2 and H3 holds, the solver bounds sodium at 2,299 mg and keeps saturated-fat energy 0.01 kcal under 10 %.</li><li>For a profile with no plan, the binding constraint is found by dropping one hard constraint at a time.</li></ul> |
| A11 | Added after a timing check on the first 20 synthetic profiles. That check ran before the 300-profile test, and its plans were not counted. **What it showed:** one profile got no plan within 10 s, but a later hard-constraints-only solve proved that no plan exists for it. **Change:** two-stage solve.<ul><li>**Stage 1** has no soft goals and a 120 s limit. It finds a plan that meets H1–H6 and the meal pattern, or proves there is none.</li><li>**Stage 2** is the soft-goal solve of A10. If it finds nothing within its limit, the stage-1 plan is returned.</li><li>`diagnose()` also uses stage-1 solves.</li><li>The run reports which stage produced each plan.</li></ul> |
