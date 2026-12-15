# Deep learning: not used

No deep-learning model was trained in PulseBridge 2.0. This is a decision, not a missing part:

- Study A has about 3,000 people per cycle and 2 to 19 tabular predictors per block. On data of this size, a systematic review found no performance benefit of machine learning over logistic regression for clinical prediction (Christodoulou et al., 2019, reference `christodoulou2019` in the paper).
- The pre-registered question is whether a block of predictors adds value, not which model family is best. Adding a deep model would add complexity without a measurable reason (quality rule 10).

If a later study has minute-level data for many more people, this folder is where such a model would go.
