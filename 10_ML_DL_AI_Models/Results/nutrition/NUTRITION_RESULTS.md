# S2 Egyptian meal optimizer: constraint test results (M6)

**Protocol:** [S2_NUTRITION_PROTOCOL.md](../../../14_Research_Protocol_And_Ethics/Research_Protocol/S2_NUTRITION_PROTOCOL.md). It was frozen in `1cfa54f`. Amendments A1–A9 were committed in `b707c8a` and A10–A11 in `298d6f9`, all before this run.

**Run:** `10_ML_DL_AI_Models/Evaluation/nutrition_eval.py`, on 300 synthetic adult profiles with seed 20261215, using 12 worker processes. Run details are in `RESULTS_LOCK`.

**What this is:** a computational test of a product component. The profiles are **synthetic test inputs**, not people. No claim is made here about health, taste, cost or adherence.

## Headline

| Measure | Result |
|---|---|
| Plans returned | 226 of 300 |
| Plan-days checked by the independent checker | 1,582 (226 × 7) |
| **Hard-constraint violations** | **0** (target: 0) **— met** |
| Profiles proven to have no plan | 70, reported as "no plan", never as a plan |
| Profiles with no plan found in time | 4: none found and none proven impossible within 120 s; reported as such |
| Plans from the soft-goal solve | 214 (146 within the 1 % gap; 68 stopped at the 10 s limit) |
| Plans from the hard-constraints-only stage | 12 |
| Median solve time | 2.2 s |
| Longest solve time | 120 s (stage-1 limit) |

The checker recomputes every day from `dish_lines.csv` × `usda_foods.csv`, not from the solver's numbers. Across returned days, the extremes are:

| Constraint | Limit | Worst day | Note |
|---|---|---|---|
| Sodium | < 2,300 mg | 2,298.9 mg | |
| Saturated fat | < 10 % of energy | 9.999 % | |
| Fiber | ≥ 14 g per 1,000 kcal | exactly 14.0 g | |
| Energy | within ±10 % of target | 9.998 % from target | Median deviation 1.5 % |

## Who gets no plan (negative results, reported in full)

| Group | Profiles | Plans |
|---|---|---|
| No allergy, not vegetarian | 138 | 135 (97.8 %) |
| Any allergy or G6PD, not vegetarian | 117 | 91 (77.8 %) |
| **Vegetarian** | **45** | **0** |

1. **Vegetarians get no plan with this dish table.**
   - **Why:** lunch needs exactly one main dish. Only 3 mains are vegetarian (koshari, peas stew, bamya), and each may appear at most twice a week. That allows 6 lunches, not 7. So no vegetarian week can exist under H6, whatever the person.
   - **Diagnosis:** dropping H6 alone gives a plan for 40 of the 45. The other 5 also need another constraint dropped.
   - **What this means:** it is a gap in the sourced dish base, not in the optimizer. Fixing it needs more sourced vegetarian mains, or a change to H6 decided before a new run.
2. **Wheat (gluten) allergy:** 8 of 24 non-vegetarian profiles got a plan. Of the 16 without one:
   - 14 have H1 and H6 among their binding constraints (9 of these also H3).
   - 1 is bound by H1 alone.
   - 1 is blocked by the constraints together.

   The reason: few gluten-free items carry enough energy.
3. **Targets above 3,000 kcal:** 0 of 8 non-vegetarian profiles got a plan. With at most 3 items per meal and at most 2 servings per item, H1 conflicts with H2 (sodium) and H6.
4. **Binding constraints.** Among the infeasible profiles, these constraints alone would allow a plan once dropped:

   | Constraint dropped | Profiles |
   |---|---|
   | H6 | 63 |
   | H1 | 23 |
   | H3 | 9 |
   | H2 | 7 |
   | Meal pattern | 3 |
   | None of them alone | 6 profiles: the constraints block it together |

   Details are in `binding.csv`.

## Plans sit near the limits

The objective rewards closeness to the energy target, not distance from the limits. So many days end close to a limit:

| Near-limit condition | Share of days |
|---|---|
| Sodium ≥ 2,250 mg | 22 % |
| Saturated fat ≥ 9.5 % | 21 % |
| Fiber ≤ 14.5 g per 1,000 kcal | 14 % |

These days are legal, but they have little margin. This matters because the dish values are standardized estimates (protocol §2): salt "to taste" counts as 0 g, and unmeasured oil counts as 1 tablespoon. A real cook may add more.

## Other honest notes

- **Run order.** A first, serial run of this same script was stopped by us after 40 profiles, only because it was too slow (about 4 hours projected). It had 0 violations so far, and its outputs were discarded. The script was then changed only to run profiles in parallel, and was run once in full. Results depend on solver time limits, so a run on another machine may return slightly different plans. The hard constraints are checked on every plan either way.
- **Energy targets.** Rules E1 and E2 have no lower floor. The smallest target in this test was 835 kcal/day, for a small older woman with BMI ≥ 25. The warehouse rules set no minimum, and we add none.
- **Missing fiber.** Fiber is counted as 0 for jute (molokhia) and falafel (A8). This makes H4 conservative for dishes with those foods.
- **Liked and disliked dishes.** Liked dishes were used 6.9 times per plan on average. Disliked dishes were still used 82 times in total, because they are a soft goal, not an exclusion.

## Files

| File | Contents |
|---|---|
| `profiles.csv` | The 300 synthetic test inputs |
| `runs.csv` | One row per profile: status, stage, time, violations, binding constraints |
| `day_totals.csv` | Every returned day |
| `binding.csv` | Binding constraints of the infeasible profiles |
| `summary.csv` | The headline numbers |
| `example_plan.json` | One example plan |
| `RESULTS_LOCK` | Run details |
| `run.log` | The run log |
