% TITLE: Does the 24-Hour Rhythm of Wrist Activity Add to Body Measures? A Pre-Registered One-Shot Test in an Independent NHANES Cycle
% AUTHORS: [Author 1 First Last]¹, [Author 2 First Last]¹, [Author 3 First Last]¹, Omar M. Elzeki¹
% AFFILIATION: ¹Department of Cybersecurity Engineering, Faculty of Computer Science and Engineering, New Mansoura University, New Mansoura, Egypt
% CORRESPONDING: Corresponding author: [name], [university e-mail]

## Abstract

Wrist devices record movement every minute, and associations between the daily rhythm of activity and glucose tolerance, kidney disease, and death are well documented. Whether this rhythm improves risk discrimination once age, sex, body mass index (BMI), and waist are known has not been tested in people unused during model building. We trained logistic regression and XGBoost models on {{N:n_train}} adults aged 20–79 from NHANES 2013–2014 and scored {{N:n_test}} adults from NHANES 2011–2012 exactly once, after freezing the hypotheses, the feature code, and the scoring script in version control. Twelve rhythm and intensity features (interdaily stability, intradaily variability, relative amplitude, peak cadence, and others) were computed from minute-level step counts. Both survey cycles were built by the same lineage-preserving warehouse, and the 2013–2014 rebuild reproduced the original warehouse in 69 of 69 checks. On the test cycle, age, sex, BMI, and waist reached a ROC-AUC of {{N:dia_m1}} for diabetes-range HbA1c and {{N:mets_m1}} for the metabolic syndrome. Adding rhythm changed the AUC for a sign of chronic kidney disease by {{N:h1}} (primary hypothesis: not confirmed) and for diabetes by {{N:h2b}} (null replicated). None of the {{N:n_lg}} logistic contrasts survived Holm correction, and the upper 95 % bound of the rhythm gain was at most {{N:max_hi}} for any of eight outcomes. In this population, a week of wrist rhythm did not measurably improve on a scale and a tape measure; the study sets an upper bound on what it can add.

**Index Terms**—Accelerometry, circadian rhythm, external validation, machine learning, NHANES, pre-registration, risk prediction, wearable devices.

## Introduction

Wearable sensors now record health-related behavior continuously and at scale [@dunn2018; @bayoumy2021]. Much of the disease that matters for prevention, however, is silent and is found only by laboratory tests: the prevalence of undiagnosed diabetes in U.S. adults has remained stable for three decades [@fang2022], and most adults with stage 3 chronic kidney disease (CKD) do not know they have it [@plantinga2008; @chu2020]. If a wrist device could flag people for a test, it would reach many who never get one.

The daily rhythm of activity is an attractive candidate. In NHANES 2011–2014, a weaker rest-activity rhythm was associated with higher two-hour glucose and impaired glucose tolerance [@xu2022igt] and with higher all-cause, cardiovascular, and cancer mortality [@xu2022mort]; in Framingham, more daily activity was associated with lower odds of CKD [@lee2020]. Activity-monitor features with age reached an AUC of 0.79 for diabetes-range HbA1c in a split of the same NHANES cycles [@cichosz2025]. These studies show association or discrimination on their own, but none asks the practical question: does the rhythm add anything once the cheap measurements that every clinic already takes, BMI and waist, are in the model? An association with an odds ratio well above one can leave the AUC almost unchanged [@cook2007], and testing for an improvement is a different question from testing for an association [@pepe2013].

Our earlier warehouse, PulseBridge 1.0, built on NHANES 2013–2014, found no confirmed gain from static step and sleep summaries over age, sex, BMI, and waist. A later pilot on the same data with twelve rhythm features found one signal, for a sign of CKD, but it looked at eight outcomes without correction, so the signal could be a false positive. Selective reporting and repeated looks at the same data are a known source of false discoveries; the remedy is to state the hypothesis before seeing the test data [@nosek2018] and to validate in people not used for development [@justice1999; @steyerberg2014; @collins2024].

This study is that test. Its research question is whether the 24-hour rhythm of wrist activity improves the discrimination of eight check-up outcomes beyond age, sex, BMI, and waist in an independent survey cycle. The contributions are:

- A per-cycle rebuild of a lineage-preserving medallion warehouse: the same frozen SQL builds NHANES 2013–2014 and 2011–2012 into separate databases, and the 2013–2014 rebuild equals the original in 69 of 69 checks (47 tables and views compared row by row, 22 source files compared byte by byte).
- A frozen, unit-tested module that turns minute-level step counts into twelve rhythm and intensity features, with a byte-identical reproduction of the pilot output.
- A pre-registered one-shot evaluation: hypotheses, decision rules, and the scoring script were committed before any 2011–2012 outcome was joined to a predictor, and the result was locked after a single run.
- A clear answer with a bound: the primary hypothesis was not confirmed, the earlier null for diabetes replicated, and the data exclude a rhythm gain larger than {{N:max_hi}} AUC for every outcome studied.

Section II reviews related work, Section III describes the data, warehouse, features, protocol, and statistics, Section IV reports the models and hypotheses, Section V discusses the findings and limitations, and Section VI concludes.

## Related Work

### Rhythm and Activity as Risk Markers

Nonparametric rhythm measures, interdaily stability (IS), intradaily variability (IV), and relative amplitude (RA), were introduced for actigraphy because activity rhythms are far from sinusoidal [@vansomeren1999]. In NHANES 2011–2014, each quantile increase in RA was associated with lower odds of impaired glucose tolerance (OR 0.75) [@xu2022igt], and RA quartiles were associated with mortality, with hazard ratios between 0.61 and 0.79 [@xu2022mort]. Step volume and intensity are associated with mortality [@saintmaurice2020; @paluch2022] and, in the All of Us program, with the incidence of chronic disease measured on participants' own devices [@master2022]. In Framingham, each 30 min/day of activity was associated with 14 % lower odds of CKD [@lee2020]. All of these are associations adjusted for covariates; none reports the change in discrimination when the rhythm is added to body measures.

### Wearable Signals for Prediction

Consumer wearables have predicted clinical laboratory values [@dunn2021], and smartphone photoplethysmography detected prevalent diabetes [@avram2020]. In older NHANES adults, hip-accelerometer measures were the strongest single predictors of five-year mortality (AUC 0.771 for the total activity count), and adding them to nine established predictors raised the cross-validated AUC from 0.798 to 0.838 [@smirnova2020]; this is the one positive test of added value we found, for death, in people aged 50–85. The closest work to ours used NHANES 2011–2014 activity-monitor features with XGBoost for diabetes-range HbA1c: 0.74 from activity alone and 0.79 with age, on a held-out split of the same cycles; BMI and waist were not among the inputs [@cichosz2025]. {{T:related}} compares these studies with the present one. Apart from that mortality study, none tests the gain over body measures, and none tests it in people outside the development data. The open question is not whether the wrist carries information, but whether it carries information that body measures do not.

{{TAB:related|Published studies of activity, rhythm, and health outcomes compared with this study}}

### Evaluating Added Value

A systematic review found no performance benefit of machine learning over logistic regression in low-risk-of-bias studies [@christodoulou2019], and calibration is often ignored although it determines whether predicted risks can be used [@vancalster2019]. Decision curves translate a model into net benefit at clinically relevant thresholds [@vickers2006]. Reporting guidance asks for external validation and full disclosure of the analysis plan [@collins2024], and leakage between development and evaluation data is a common reason that published gains fail to replicate [@kaufman2012]. Pre-registration fixes the hypotheses and the analysis before the data can influence them [@nosek2018]. We apply these principles to a single, sharply defined question.

## Materials and Methods

### Data Sources

NHANES is a continuous survey of the U.S. civilian non-institutionalized population with a complex, multistage sample [@johnson2014]. In 2011–2012 and 2013–2014, participants wore an ActiGraph GT3X+ on the non-dominant wrist for seven days, using the same protocol in both cycles. Minute-level step counts derived from these recordings were taken from the public PhysioNet release [@koffman2024; @goldberger2000]. Deaths to 31 December 2019 come from the NCHS public-use linked mortality file [@nchs2019]. The two cycles share no participant: respondent sequence numbers do not overlap. Training used 2013–2014 and testing used 2011–2012, so this is an independent-sample, temporal validation within the same survey family, not a validation in a different population.

### Warehouse and Data Path

PulseBridge stores each source in a Bronze layer as delivered, cleans and conforms it in Silver, and publishes analysis-ready star schemas in Gold [@kimball2013]. Every Silver and Gold build runs quality gates in the sense of a harmonized data-quality framework [@kahn2016], and Bronze is reconciled against the category counts that CDC publishes in its codebooks. For this study the frozen 1.0 code, identified by a version-control tag, was turned into cycle-parameterized SQL by counted, exact text substitutions and run once per cycle into separate databases. The 2013–2014 rebuild was then compared with the original warehouse: 47 Bronze, Silver, and Gold tables and views row by row in both directions, excluding only load timestamps, and 22 landing files byte by byte. All 69 checks were identical. This regression gate guarantees that every outcome and predictor in the test cycle is produced by exactly the rules that produced the training data [@sandve2013; @wilkinson2016]. {{T:path}} follows the rows from the sources to the analysis sets.

{{TAB:path|Data path from the sources to the analysis sets in each cycle (live counts from the two warehouse databases)}}

The analysis set of each cycle comprises adults aged 20–79 with at least three full wear days (the 1.0 rule for the step and sleep summaries) and at least three valid days for the rhythm features. It contains {{N:n_train}} adults in 2013–2014, the same people as the pilot, and {{N:n_test}} in 2011–2012. Each outcome uses the people in whom it was measured.

### Outcomes

The eight targets are those of the 1.0 Gold layer, defined by published guideline thresholds stored as data in the warehouse ({{T:outcomes}}). A sign of CKD is an estimated GFR below 60 mL/min/1.73 m² by the race-free CKD-EPI 2021 equation [@inker2021] or a urine albumin-to-creatinine ratio of at least 30 mg/g [@kdigo2013]; it is coded 0 only when both are measured and normal. Death by 2019 is secondary because follow-up is about two years longer in the 2011–2012 cycle.

{{TAB:outcomes|Outcomes, their rules, and their size in the 2011–2012 test cycle}}

### Rhythm Features

For each person, a day is valid if at least 1,200 of its 1,440 minutes are recorded; missing minutes within a valid day count as zero steps, and people with fewer than three valid days are excluded. Steps are summed into 24 hourly values per day, giving a series x_{i}, i = 1 … n, with mean x̄ and hourly means x̄_{h} of the average day. Following [@vansomeren1999], the interdaily stability measures how closely each day repeats the average day, and the intradaily variability measures fragmentation from hour to hour:

{{EQ:IS = n · Σ_{h=1}^{24} (x̄_{h} − x̄)^{2} / (24 · Σ_{i=1}^{n} (x_{i} − x̄)^{2})|1}}

{{EQ:IV = n · Σ_{i=2}^{n} (x_{i} − x_{i−1})^{2} / ((n − 1) · Σ_{i=1}^{n} (x_{i} − x̄)^{2})|2}}

The relative amplitude contrasts the most active ten hours (M10) with the least active five hours (L5) of the average day:

{{EQ:RA = (M10 − L5) / (M10 + L5)|3}}

{{T:features}} lists all twelve features. The code that computes them was copied unchanged from the pilot and frozen by the protocol. Six unit tests run it on constructed inputs: identical days give IS = RA = 1; IS, IV, RA, M10, and L5 match an independent implementation on random data; 1,199 recorded minutes do not make a valid day but 1,200 do; missing minutes count as zero; a person without steps is dropped; and the file hash is unchanged. On the full PhysioNet file the frozen code reproduced the pilot output byte for byte ({{N:rhythm_h}} adults aged 20–79 in 2013–2014 and {{N:rhythm_g}} in 2011–2012 with three valid days). Seven further gates in each warehouse reconcile row counts from the feature file to Gold, check that no value is lost in type conversion, and check the rule of three valid days, the ranges of IS, IV, and RA, the internal consistency of the intensity features, and one row per person in the analysis view.

{{TAB:features|The twelve rhythm and intensity features computed from minute-level steps}}

### Predictor Blocks and Models

Nested predictor blocks isolate the contribution of each information source ({{T:blocks}}). M1, age, sex, BMI, and waist, is the reference: everything in it can be measured at home with a scale and a tape. M2 adds the 1.0 step and sleep summaries, M3 adds the rhythm block to M1, M3+ adds it to M2, M5 adds the number of valid days as a wear-quality check, and F adds the 1.0 dietary block as a sensitivity analysis.

{{TAB:blocks|Nested predictor blocks}}

The primary model is the 1.0 pipeline in scikit-learn [@pedregosa2011]: median imputation with missing-value indicators, standardization, and logistic regression. XGBoost with the 1.0 settings is the sensitivity model [@chen2016]. Every model is fitted once on all 2013–2014 rows with the outcome measured; nothing is tuned on, or refitted after seeing, the test cycle.

### Pre-Registration and One-Shot Protocol

{{F:design}} shows the order of events. The protocol, with its hypotheses, decision rules, inclusion rules, blocks, models, and metrics, was committed to version control (commit {{N:protocol_commit}}) before any 2011–2012 outcome was computed. The scoring script was then written, run in a dry mode that reads only 2013–2014 and uses five-fold out-of-fold predictions, and committed with its hash (SHA-256 beginning {{N:script_sha}}) before the final run. The final run trained on 2013–2014, scored 2011–2012 once, and wrote a lock file that records the hypotheses' verdicts, the script hash, and the hashes of both analysis snapshots; any later run is labelled post hoc. Scalers, imputers, thresholds, and models saw only 2013–2014, which rules out the usual forms of leakage [@kaufman2012].

{{FIG:design|figures/design.png|Study design. Both cycles are built by the same frozen warehouse code; the rhythm features come from one frozen module; the hypotheses and the scoring script were committed before the test cycle was scored, once.}}

The primary hypothesis (H1) is that adding rhythm improves the AUC for a sign of CKD: AUC(M3) − AUC(M1) > 0, supported only if the lower bound of its 95 % interval is above zero. The second hypothesis (H2) is a replication of the 1.0 result for diabetes-range HbA1c: the null is replicated if the intervals of both M2 − M1 and M3 − M1 include zero. All other contrasts are exploratory.

### Statistical Analysis

For a contrast between blocks a and b on the test cycle,

{{EQ:ΔAUC = AUC(M_{b}) − AUC(M_{a})|4}}

with a percentile 95 % interval from 2,000 paired bootstrap resamples of the test set (seed {{N:seeds}}), in which both models are evaluated on the same resampled people [@efron1993]. A two-sided bootstrap p-value is twice the smaller tail share of ΔAUC on either side of zero. Within each contrast, p-values are adjusted across the eight outcomes by the Holm procedure [@holm1979], which controls the family-wise error rate.

Calibration of the transported risks is summarized by the calibration intercept (calibration-in-the-large, with the linear predictor as an offset) and the calibration slope [@vancalster2019]. The classification threshold of each model is the Youden point of its 2013–2014 out-of-fold predictions, so the test cycle never influences it; at that threshold we report sensitivity, specificity, and the Matthews correlation coefficient, which is robust to class imbalance [@chicco2020]. The precision-recall AUC is reported because several outcomes are rare [@saito2015]. Net benefit at threshold p_{t} weighs true positives against false positives at the odds the threshold implies [@vickers2006]:

{{EQ:NB(p_{t}) = TP/N − (FP/N) · p_{t} / (1 − p_{t})|5}}

Discrimination is unweighted (primary); prevalence and a sensitivity AUC use the mobile examination center weights. Subgroup results by sex, age band, and race/ethnicity are descriptive.

## Results

### The Two Cycles Are Comparable

{{T:cohort}} compares the analysis sets. Every standardized mean difference is below 0.1, including those of the rhythm features, whose distributions overlap almost completely ({{F:distributions}}). Weighted prevalence was similar across cycles except for high total cholesterol ({{N:chol_prev_tr}} % in 2013–2014 against {{N:chol_prev_te}} % in 2011–2012).

{{TAB:cohort|Characteristics of the analysis sets (unweighted); SMD: standardized mean difference, 2011–2012 minus 2013–2014}}

{{FIG:distributions|figures/distributions.png|Distributions of four rhythm features in the training (2013–2014) and test (2011–2012) cycles.}}

### Model Performance on the Test Cycle

{{T:auc}} gives the test-cycle AUC of every block and outcome, with XGBoost and the internal 2013–2014 estimate of M1 for reference. Body measures did most of the work. From age and sex alone (M0) to M1, the AUC rose from {{N:dia_m0}} to {{N:dia_m1}} for diabetes-range HbA1c, from {{N:hdl_m0}} to {{N:hdl_m1}} for low HDL cholesterol, and from {{N:mets_m0}} to {{N:mets_m1}} for the metabolic syndrome. The rhythm block then moved every outcome by at most a few thousandths to about 0.015 ({{F:ladder}}). The highest diabetes AUC was {{N:dia_f}}, from the dietary sensitivity block. The models transported well: the M1 AUC for diabetes was {{N:dia_m1_dry}} internally and {{N:dia_m1}} on the test cycle, and for a sign of CKD {{N:ckd_m1_dry}} and {{N:ckd_m1}}. Logistic regression matched or exceeded XGBoost for most outcomes, as reported for low-risk-of-bias comparisons [@christodoulou2019].

{{TAB:auc|ROC-AUC on the 2011–2012 test cycle by predictor block (logistic regression unless marked XGB); last column: internal out-of-fold AUC of M1 in 2013–2014}}

{{FIG:ladder|figures/ladder.png|Test-cycle AUC with age and sex (M0), with BMI and waist added (M1), and with the rhythm block added (M3).}}

### Pre-Registered Hypotheses

{{T:hyp}} gives the verdicts. For a sign of CKD ({{N:ckd_events}} events among {{N:ckd_n}} adults), adding rhythm raised the AUC from {{N:ckd_m1}} to {{N:ckd_m3}}, a change of {{N:h1}} (bootstrap p = {{N:h1_p}}; Holm p = {{N:h1_holm}}). The point estimate was close to the internal one ({{N:h1_dry}}), but the lower bound fell below zero, so **H1 was not confirmed**. For diabetes-range HbA1c, both the step and sleep block ({{N:h2a}}) and the rhythm block ({{N:h2b}}) had intervals that include zero, so **the 1.0 null was replicated** in an independent cycle. {{F:forest}} shows the rhythm gain for every outcome, internal and test.

{{TAB:hyp|Pre-registered hypotheses on the 2011–2012 test cycle}}

{{FIG:forest|figures/forest.png|Change in AUC when the rhythm block is added to age, sex, BMI, and waist (M3 − M1), with paired-bootstrap 95 % intervals, internally in 2013–2014 and on the one-shot 2011–2012 test.}}

### Secondary Contrasts

None of the {{N:n_lg}} logistic contrasts survived Holm correction ({{T:contrasts}}). Before correction, adding rhythm to the step and sleep block (M3+ − M2) gave {{N:ckd_plus}} for a sign of CKD (p = {{N:ckd_plus_p}}; Holm {{N:ckd_plus_holm}}) and {{N:died_plus}} for death (p = {{N:died_plus_p}}; Holm {{N:died_plus_holm}}). Wear quality (M5 − M3) changed nothing. Among the {{N:xg_n}} XGBoost contrasts, {{N:xg_holm}} passed Holm within its own family: the step and sleep block for high total cholesterol, {{N:xchol}} (Holm p = {{N:xchol_holm}}). Logistic regression did not show it ({{N:xchol_lg}}), it was not a hypothesis, and XGBoost's own reference model for this outcome was weak, so we report it without claiming it.

{{TAB:contrasts|Secondary contrasts on the test cycle (logistic regression): ΔAUC [95 % CI]; Holm-adjusted p}}

### Calibration and Thresholds

The transported models needed recalibration ({{T:calib}}). Calibration slopes of M1 ranged from {{N:slope_lo}} ({{N:slope_lo_o}}) to {{N:slope_hi}} ({{N:slope_hi_o}}); for diabetes the intercept was {{N:dia_citl}} and the slope {{N:dia_slope}}, and for a sign of CKD the slope was {{N:ckd_slope}}. Adding rhythm changed the calibration slope by at most {{N:slope_chg}} ({{N:slope_chg_o}}). At the thresholds fixed on the training cycle, the rhythm block traded sensitivity for specificity for several outcomes without a consistent gain in MCC.

{{TAB:calib|Calibration and threshold metrics on the test cycle for M1 and M3 (logistic regression). CITL: calibration-in-the-large; Sens., Spec.: at the training-cycle Youden threshold}}

### Decision Curve and Subgroups

For a sign of CKD, M3 had a net benefit at most {{N:nb_max}} higher than M1 between thresholds of 10 % and 30 % ({{F:dca}}), about {{N:nb_per1000}} more correctly flagged people per 1,000 at equal harm; since the AUC gain was not confirmed, this is not claimed as a benefit. Both models were above the test-everyone strategy from a threshold of {{N:dca_cross}} %. In subgroups ({{T:subgroups}}), the CKD AUC was lower within age bands than overall, because age is the strongest predictor of CKD; within bands the rhythm gain ranged from {{N:sub_lo}} to {{N:sub_hi}}, with wide uncertainty in these smaller groups.

{{FIG:dca|figures/dca.png|Decision curve for a sign of CKD on the 2011–2012 test cycle.}}

{{TAB:subgroups|AUC of M1 and M3 by subgroup on the test cycle (descriptive)}}

## Discussion

### Principal Finding

In a pre-registered, one-shot test on people never used for model building, the 24-hour rhythm of wrist activity did not improve the discrimination of eight check-up outcomes beyond age, sex, BMI, and waist. The kidney signal seen in the training cycle kept nearly the same size ({{N:h1_d}} on the test cycle against {{N:h1_dry_d}} internally) but not its significance, which is what a small true effect, or a false positive inflated by selection among eight outcomes, would both look like. The data now bound the answer: the upper 95 % limit of the rhythm gain is at most {{N:max_hi}} AUC for every outcome. For practice this means a clear order of priorities. A scale and a tape measure lifted the AUC for low HDL cholesterol by {{N:hdl_lift}} and for the metabolic syndrome by {{N:mets_lift}}; a week of wrist rhythm added at most a few hundredths, and probably less.

### Comparison with Published Work

Our results are consistent with the published associations and explain why they do not translate into better screening. The rhythm–glucose and rhythm–mortality associations in NHANES [@xu2022igt; @xu2022mort] and the activity–CKD association in Framingham [@lee2020] are adjusted effects; an association of that size can leave the AUC almost unchanged once strong predictors are present [@cook2007]. The closest prediction study reached an AUC of 0.79 for diabetes-range HbA1c from activity features and age, but on a split of the same cycles and without body measures [@cichosz2025]. On an independent cycle, our M1 reached {{N:dia_m1}} and M3 {{N:dia_m3}}: the activity information they exploited appears to be largely the information that BMI and waist already carry. For death, the one published test of added value found a gain of 0.04 AUC from hip-accelerometer measures in adults aged 50–85, with cross-validation inside the development data and forward selection [@smirnova2020]. Our estimate points the same way but is smaller and uncertain ({{N:died31}}, AUC {{N:died_m0}} with age and sex alone and {{N:died_m3}} with rhythm, {{N:died_events}} deaths): our population is younger, our follow-up shorter, and our test is on people outside the development data, where selection-inflated gains shrink. It is consistent with the reported RA–mortality association [@xu2022mort] but not established here.

### Limitations

First, the test cycle comes from the same survey, device, and protocol, so this is temporal validation, not transport to another country or a consumer device. Second, outcomes and rhythm were measured at the same visit; a sign of CKD from one measurement is not a confirmed CKD diagnosis, which requires persistence for three months [@kdigo2013]. Third, one week of wear may be too short to capture a stable rhythm; a longer recording could carry more signal. Fourth, testing ΔAUC with fixed models is conservative, and an estimation focus is recommended [@pepe2013]; we therefore report the intervals as the main result, and a block-level association test in the training data would have more power for the narrower question of whether the rhythm is a risk factor. Fifth, the primary analysis is unweighted, and death has a longer follow-up in the test cycle. Finally, the conclusions hold for adults aged 20–79 in the U.S. population; they do not speak to people with a personal baseline recorded over months.

## Conclusion

We asked whether the daily rhythm of wrist activity improves the detection of common check-up findings beyond age, sex, BMI, and waist, and answered it once, in an independent NHANES cycle, after fixing the question, the code, and the analysis in advance. The primary hypothesis for CKD was not confirmed, the earlier null for diabetes replicated, and no rhythm gain above {{N:max_hi}} AUC remains compatible with the data. The warehouse rebuild, the frozen features, and the locked result make this negative answer as trustworthy as a positive one would have been. Future work that wants to show a benefit of the wrist should use months of wear, outcomes measured over time, and a pre-registered test in another population.

## Data and Code Availability

All data are public: NHANES 2011–2012 and 2013–2014 (CDC), the NHANES minute-level step counts (PhysioNet), and the NCHS linked mortality file. The warehouse code, the frozen feature module and its tests, the protocol, the scoring script, the result tables, and the lock file are kept in the project repository; the protocol commit is {{N:protocol_commit}}, and the lock file records the SHA-256 of the scoring script and of both analysis snapshots. Every number in this paper is read by the build script from those files and from the two warehouse databases.

## Declarations

**Ethics.** NHANES protocols were approved by the NCHS Research Ethics Review Board with written informed consent; this secondary analysis of public de-identified data required no additional approval. **Conflicts of interest and funding.** None. **Author contributions (CRediT).** Abdelrahman Mohamed Mohamed Elghandour: conceptualization, methodology, software, data curation, formal analysis, investigation, validation, visualization, writing (original draft, review and editing), and project administration. Ahmed Reda Fayed: writing (original draft) and visualization. Omar M. Elzeki: supervision.
