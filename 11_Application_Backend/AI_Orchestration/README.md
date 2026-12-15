# AI orchestration: none

The app uses no language model and no chat assistant. Every output comes from a fitted logistic model, a written rule, or a solver, so each one can be traced to a file. A language-model coach is listed as possible product work after M8 and would be labelled as a demonstration until tested (decision D6).

How the parts work together:

| Request | Component |
|---|---|
| Check-up | `../Clinical_Engine/trust_engine.py` (input checks, then risk model, then trust state) |
| Food plan | `../Nutrition_Engine/meal_planner.py` (HiGHS MILP, then an independent checker) |
| Study and trust reports | Locked files in `10_ML_DL_AI_Models/Results/` |

They are called by `../Backend/app.py`; nothing calls an outside service.
