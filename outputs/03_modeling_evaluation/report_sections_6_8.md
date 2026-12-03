## 6. Model evaluation and final model selection

We retained A's split (121,872 training, 26,116 validation and 26,116 test reports). We compared four model families plus dummy/plain/weighted logistic baselines. Student B supplied tuned logistic regression and KNN; Student C tuned Random Forest and histogram gradient boosting using three stratified training folds and AP. All learned preprocessing was fitted inside folds. B's winning configurations were refitted on all training rows; KNN's original tuning budget was 12000 rows. Parameter provenance: Winning settings recorded in committed B notebook; B manifest absent.

| model | precision | recall | f1 | roc_auc | pr_auc_ap |
| --- | --- | --- | --- | --- | --- |
| Model 4 - Histogram Gradient Boosting | 0.678 | 0.228 | 0.342 | 0.870 | 0.467 |
| Model 3 - Random Forest | 0.305 | 0.667 | 0.419 | 0.866 | 0.448 |
| A plain logistic baseline | 0.607 | 0.165 | 0.260 | 0.849 | 0.400 |
| Model 1 - Logistic regression | 0.602 | 0.164 | 0.258 | 0.848 | 0.398 |
| A weighted logistic baseline | 0.218 | 0.787 | 0.341 | 0.848 | 0.389 |
| Model 2 - KNN | 0.743 | 0.086 | 0.155 | 0.840 | 0.385 |
| Dummy baseline | 0.000 | 0.000 | 0.000 | 0.500 | 0.086 |

The table uses validation data and threshold 0.5. We selected Model 4 - Histogram Gradient Boosting by validation AP (0.467), then froze threshold 0.2329 by maximum training out-of-fold F1. This rule balances precision and recall without claiming a measured operational cost optimum. The selected configuration's OOF predictions are used for threshold selection, not an unbiased nested-CV estimate. The final model remains fitted on training rows only. The test set was opened after these choices were saved and evaluated only for the chosen model.

Model 3 - Random Forest: training-fold AP 0.654, held-out-fold AP 0.459 ± 0.006, validation AP 0.448; gap 0.195. The gap exceeds our descriptive 0.05 flag and suggests overfitting; stronger regularization deserves future study.

Model 4 - Histogram Gradient Boosting: training-fold AP 0.537, held-out-fold AP 0.476 ± 0.002, validation AP 0.467; gap 0.061. The gap exceeds our descriptive 0.05 flag and suggests overfitting; stronger regularization deserves future study.

## 7. Metrics and final test results

All precision, recall and F1 values concern damage (class 1). AP is average precision, not trapezoidal PR area. Accuracy is secondary because of the imbalanced target.

| split | threshold | precision | recall | f1 | roc_auc | pr_auc_ap | accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| validation | 0.233 | 0.446 | 0.508 | 0.475 | 0.870 | 0.467 | 0.903 |
| test | 0.233 | 0.436 | 0.488 | 0.461 | 0.874 | 0.465 | 0.902 |

Test confusion matrix: TN=22,456, FP=1,415, FN=1,150, TP=1,095. The rule detected 1,095 damaging strikes and missed 1,150; it produced 1,415 false alarms. Figures 02 and 04 show validation and final test ROC/PR curves and the test confusion matrix.

| metric | test_estimate | lower_95 | upper_95 |
| --- | --- | --- | --- |
| precision | 0.436 | 0.416 | 0.456 |
| recall | 0.488 | 0.467 | 0.509 |
| f1 | 0.461 | 0.442 | 0.478 |
| roc_auc | 0.874 | 0.867 | 0.881 |
| pr_auc_ap | 0.465 | 0.442 | 0.489 |

Intervals use 500 test-row bootstrap samples with fixed predictions; they exclude retraining uncertainty.

## 8. Results, interpretation and conclusions

The final model is Model 4 - Histogram Gradient Boosting. The largest positive training-sample permutation importance values were associated with Species Name, Operator, Height_log, Incident Year, Aircraft Mass. These are model associations; correlated features and derived features limit interpretation.

The following confidence-selected cases illustrate correct predictions and failures; they are not a representative random sample. Empty outcome groups mean no such cases occurred, not that examples were omitted.

| test_row | outcome | actual | predicted | damage_probability | Flight Phase | Species Name | Species Quantity | Speed | Height_log |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2157 | true_positive | 1 | 1 | 0.937 | LANDING ROLL | WHITE-TAILED DEER | 1 | nan | 0.000 |
| 15679 | true_positive | 1 | 1 | 0.933 | LANDING ROLL | WHITE-TAILED DEER | 1 | nan | 0.000 |
| 535 | true_positive | 1 | 1 | 0.924 | LANDING ROLL | WHITE-TAILED DEER | 1 | nan | 0.000 |
| 14487 | true_negative | 0 | 0 | 0.000 | UNKNOWN | HORNED LARK | 1 | nan | nan |
| 20321 | true_negative | 0 | 0 | 0.000 | UNKNOWN | HORNED LARK | 1 | nan | nan |
| 22866 | true_negative | 0 | 0 | 0.000 | UNKNOWN | HORNED LARK | 1 | nan | nan |
| 11902 | false_positive | 0 | 1 | 0.925 | LANDING ROLL | WHITE-TAILED DEER | 1 | nan | 0.000 |
| 10436 | false_positive | 0 | 1 | 0.898 | LANDING ROLL | WHITE-TAILED DEER | 1 | nan | 0.000 |
| 906 | false_positive | 0 | 1 | 0.859 | LANDING ROLL | CANADA GOOSE | 1 | 30.000 | 0.000 |
| 13097 | false_negative | 1 | 0 | 0.002 | UNKNOWN | CANADA GOOSE | 1 | nan | nan |
| 23122 | false_negative | 1 | 0 | 0.007 | LANDING ROLL | BARN SWALLOW | 2-10 | nan | 0.000 |
| 3044 | false_negative | 1 | 0 | 0.007 | LANDING ROLL | SPARROW | 1 | nan | 0.000 |

### Research questions

**RQ1.** Among reports with observed phase/height, climb or approach at ≤500 ft has damage rate 9.8%, versus 11.9% in other conditions (difference -2.1 percentage points). This is an unadjusted reported-strike association, not a causal comparison.

**RQ2.** Speed: mean difference 0.407, Holm-adjusted p=0.574; no statistically significant evidence of a difference. Height_log: mean difference 1.038, Holm-adjusted p=1.19e-149; evidence of a difference. Height is tested on log1p(feet); missing measurements are excluded.

**RQ3.** Within the declared named-bird illustration (groups ≥100 training reports), species damage rates range from 0.5% (AMERICAN KESTREL) to 49.3% (CANADA GOOSE). Known quantity-group rates range from 3.6% to 25.9%. These descriptive differences are associations, not independent causal effects.

**RQ4.** The selected Model 4 - Histogram Gradient Boosting has validation AP 0.467, versus dummy validation AP 0.086. Its frozen-rule test recall is 0.488, F1 0.461, and AP 0.465; test prevalence is 0.086. Test AP exceeds the constant-score prevalence reference.

### Limitations

- Voluntary reporting and substantial missingness may bias the recorded sample and learned associations.
- The random stratified split does not establish generalization to future years, unseen operators or airports; record IDs are absent from the exported splits.
- The FAA cohort includes non-bird wildlife; species/quantity may be identified at or after the strike, so the model is conditional on report-time information.
- Repeated validation-based model selection has some selection optimism; the untouched test provides the final check. Search budgets are limited and B's KNN tuning used a smaller sample.
- Threshold selection maximizes F1 without measured false-negative/false-positive costs. Probability calibration and deployment suitability were not established.
- Training-sample permutation importance can be optimistic and affected by correlated features. Test subgroup summaries are descriptive; bootstrap intervals omit model-training uncertainty.

### Future improvements

- Validate on later years and, where identifiers permit, hold out operators or airports to measure distribution shift.
- Agree on the cost of missed damage and false alarms; compare a cost-based or minimum-recall operating rule using training-only threshold selection.
- Assess probability calibration with training-fold calibration and reliability diagrams before operational probability use.
- Improve wildlife species grouping and missing-data measurement; evaluate new features and broader tuning with nested cross-validation or a new validation cohort.
