# Additional tuning results — exploratory validation

Focused searches evaluated 7 forest and 13 boosting configurations using three stratified training folds, selecting by average precision. Each refined model received a training out-of-fold maximum-F1 threshold.

| model | threshold | precision | recall | f1 | roc_auc | pr_auc_ap |
| --- | --- | --- | --- | --- | --- | --- |
| Gradient Boosting original | 0.2329 | 0.4457 | 0.5076 | 0.4746 | 0.8697 | 0.4672 |
| Gradient Boosting refined | 0.3711 | 0.4314 | 0.5218 | 0.4723 | 0.8711 | 0.4740 |
| Random Forest refined | 0.2196 | 0.4176 | 0.5062 | 0.4576 | 0.8678 | 0.4585 |
| Random Forest original | 0.6228 | 0.4275 | 0.4880 | 0.4557 | 0.8664 | 0.4479 |

Random Forest: original F1 at 0.5 = 0.4187; original model with OOF threshold = 0.4557; refined model with OOF threshold = 0.4576. Parameter-plus-new-threshold F1 change = +0.0019; AP change = +0.0106.

Gradient Boosting: original F1 at 0.5 = 0.3417; original model with OOF threshold = 0.4746; refined model with OOF threshold = 0.4723. Parameter-plus-new-threshold F1 change = -0.0023; AP change = +0.0068.

Best observed validation F1: Gradient Boosting original (0.4746). Best observed validation AP: Gradient Boosting refined (0.4740). These may be different models. Differences on reused validation data are exploratory, not a new final test result.

## Overfitting diagnostics

| family | configurations | train_fold_ap | cv_ap | cv_ap_std | validation_ap | seconds | train_minus_cv_ap | large_gap_flag |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Random Forest | 7 | 0.7042 | 0.4662 | 0.0046 | 0.4585 | 425.0637 | 0.2380 | True |
| Gradient Boosting | 13 | 0.5722 | 0.4798 | 0.0021 | 0.4740 | 580.1205 | 0.0924 | True |

## Evaluation limits

Searches are bounded and AP-oriented; OOF threshold scores share training data with hyperparameter selection. Repeated validation comparison has selection optimism. No statistical significance of the observed gains is claimed. The original test set was already evaluated, so it was excluded from this follow-up; Notebook 3 and its final model remain intact. Use a new independent holdout before reporting final performance for a newly selected model.
