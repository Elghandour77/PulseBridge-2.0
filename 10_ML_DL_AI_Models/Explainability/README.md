# Explainability

Study A does not rank single features: its predictors are strongly related to each other (9 pairs with Spearman |r| ≥ 0.7, see `09_EDA/Markdown/EDA_REPORT.md`), so it compares whole predictor blocks with nested models and paired bootstrap intervals instead (`../Results/study_a/contrasts.csv`).

What the user sees is explained by rules, not by a post-hoc explainer:

| Part | How it explains itself |
|---|---|
| S1 trust layer | Every result has a state and the reasons for it (which input was missing, out of range, or unit-suspect), plus the guideline level of every lab with its cited source (`11_Application_Backend/Clinical_Engine/trust_engine.py`) |
| S2 meal planner | Every dish shows its recipe lines, the USDA food and grams of each, and the rule that left a line out; a person with no plan is told which single hard constraint blocks it (`/api/food/why`) |

PulseBridge 1.0 computed SHAP values for its models; they are part of the frozen 1.0 and are not repeated here.
