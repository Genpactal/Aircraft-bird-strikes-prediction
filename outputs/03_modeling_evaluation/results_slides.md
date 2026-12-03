## Models and evaluation

- Models 1–2: tuned logistic regression and KNN (Student B).
- Models 3–4: Random Forest and histogram gradient boosting (Student C).
- Three stratified training folds; fold-fitted preprocessing; tune by AP.
- Original split: 121,872 / 26,116 / 26,116; include strong baselines.
- Visual: 01_overfitting.png; explain the measured train/CV gaps.

## Comparison and final choice

- Selected Model 4 - Histogram Gradient Boosting by validation AP = 0.467.
- Threshold 0.233: maximum training out-of-fold F1, fixed before test.
- AP measures ranking; precision/recall/F1 depend on the decision threshold.
- Visual: validation_comparison_default_threshold.csv and 02_validation_curves.png.

## Final test results

- Precision 0.436; recall 0.488; F1 0.461.
- ROC-AUC 0.874; AP 0.465.
- Detected damage 1,095; missed damage 1,150; false alarms 1,415.
- Visual: 04_final_test_diagnostics.png; intervals in test_bootstrap_intervals.csv.

## Interpretation and research answers

- Prominent descriptive features: Species Name, Operator, Height_log, Incident Year, Aircraft Mass.
- Among reports with observed phase/height, climb or approach at ≤500 ft has damage rate 9.8%, versus 11.9% in other conditions (difference -2.1 percentage points). This is an unadjusted reported-strike association, not a causal comparison.
- Speed: mean difference 0.407, Holm-adjusted p=0.574; no statistically significant evidence of a difference. Height_log: mean difference 1.038, Holm-adjusted p=1.19e-149; evidence of a difference. Height is tested on log1p(feet); missing measurements are excluded.
- Within the declared named-bird illustration (groups ≥100 training reports), species damage rates range from 0.5% (AMERICAN KESTREL) to 49.3% (CANADA GOOSE). Known quantity-group rates range from 3.6% to 25.9%. These descriptive differences are associations, not independent causal effects.
- Visual: 05_permutation_importance.png and selected correct/incorrect examples.

## Conclusions and improvements

- The selected Model 4 - Histogram Gradient Boosting has validation AP 0.467, versus dummy validation AP 0.086. Its frozen-rule test recall is 0.488, F1 0.461, and AP 0.465; test prevalence is 0.086. Test AP exceeds the constant-score prevalence reference.
- Limits: voluntary reporting, missing values, random historical split, report-time predictors.
- Validate on later years and, where identifiers permit, hold out operators or airports to measure distribution shift.
- Agree on the cost of missed damage and false alarms; compare a cost-based or minimum-recall operating rule using training-only threshold selection.
- Assess probability calibration with training-fold calibration and reliability diagrams before operational probability use.
