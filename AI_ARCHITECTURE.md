# AI architecture

PulseBridge 2.0 uses three kinds of model. It uses **no** language model, chat assistant or outside AI service.

| Component | Method | Trained on | Evaluated on | Result file |
|---|---|---|---|---|
| Study A (research) | Logistic regression per predictor block; XGBoost as a sensitivity model | NHANES 2013–14 | NHANES 2011–12, once (pre-registered) | `10_ML_DL_AI_Models/Results/study_a/STUDY_A_RESULTS.md` |
| S1 trust layer | Rule checks (missing, implausible, unit-suspect, out of distribution, conflicting self-report, severity) before and after a logistic model (block M1) | NHANES 2013–14 | Real 2011–12 records with synthetic faults injected (labelled synthetic) | `10_ML_DL_AI_Models/Results/trust/TRUST_RESULTS.md` |
| S2 meal planner | Mixed-integer linear program (HiGHS via SciPy) with hard limits from the warehouse; an independent checker recomputes every plan | — (an optimizer, not trained) | 300 synthetic profiles (labelled synthetic) | `10_ML_DL_AI_Models/Results/nutrition/NUTRITION_RESULTS.md` |

**Why these methods.** The data is small and tabular; logistic regression is as good as more complex learners on such data (Christodoulou et al., 2019) and its output can be explained. A solver gives a provable answer: a plan either meets every limit or the person is told that none exists.

**Safety rules built in.** The engine abstains instead of guessing (no number is shown); the death model is hidden from users; every result says it is not a diagnosis; nothing is stored. Folders `10_ML_DL_AI_Models/Deep_Learning`, `Time_Series` and `11_Application_Backend/AI_Orchestration` explain what is deliberately not used.
