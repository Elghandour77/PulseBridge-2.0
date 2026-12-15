# Machine learning

| Study | Code | Models | Results |
|---|---|---|---|
| Study A (primary research question) | `../Evaluation/study_a.py` | Logistic regression for every predictor block; XGBoost as a pre-registered sensitivity model (blocks M1–M3). The pipelines are copied from PulseBridge 1.0 at `v1.0-frozen`. | `../Results/study_a/` (one-shot 2011–12 test), `../Results/study_a_dryrun/` (2013–14 out-of-fold) |
| S1 trust layer | `11_Application_Backend/Clinical_Engine/trust_engine.py`, evaluated by `../Evaluation/trust_eval.py` | Logistic regression with median imputation and scaling, plus rule-based input checks | `../Results/trust/` |

The training script and the evaluation script are the same file for Study A: it fits on 2013–14 and scores 2011–12 once. The protocol is `14_Research_Protocol_And_Ethics/Research_Protocol/STUDY_A_PREREGISTRATION.md`.
