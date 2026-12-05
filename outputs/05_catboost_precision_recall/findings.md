# CatBoost and joint precision recall results

The proposed target was precision ≥45% and recall ≥55%. Candidate and threshold selection used training out-of-fold predictions only. The frozen candidate was cat_groups, with threshold 0.20416. Validation precision = 0.4425, recall = 0.5463, F1 = 0.4889, AP = 0.5111, accuracy = 90.18%. It did not meet both validation targets.

| model | threshold | precision | recall | f1 | roc_auc | pr_auc_ap | accuracy | joint_target_met |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cat_base_median | 0.2008 | 0.4424 | 0.5521 | 0.4912 | 0.8789 | 0.5077 | 0.9016 | False |
| cat_base_native | 0.2005 | 0.4414 | 0.5534 | 0.4911 | 0.8790 | 0.5073 | 0.9014 | False |
| cat_groups | 0.2042 | 0.4425 | 0.5463 | 0.4889 | 0.8795 | 0.5111 | 0.9018 | False |
| cat_interactions | 0.2025 | 0.4387 | 0.5525 | 0.4891 | 0.8785 | 0.5073 | 0.9007 | False |
| cat_full | 0.2028 | 0.4442 | 0.5525 | 0.4925 | 0.8801 | 0.5113 | 0.9021 | False |
| cat_full_depth5 | 0.2028 | 0.4419 | 0.5516 | 0.4907 | 0.8794 | 0.5111 | 0.9015 | False |
| cat_full_depth7 | 0.2049 | 0.4521 | 0.5588 | 0.4998 | 0.8807 | 0.5144 | 0.9038 | True |
| RF_original | 0.5805 | 0.3791 | 0.5548 | 0.4504 | 0.8664 | 0.4479 | 0.8836 | False |
| RF_refined | 0.2021 | 0.3899 | 0.5378 | 0.4521 | 0.8678 | 0.4585 | 0.8879 | False |
| HGB_original | 0.2011 | 0.4061 | 0.5485 | 0.4667 | 0.8697 | 0.4672 | 0.8922 | False |
| HGB_refined | 0.3429 | 0.4128 | 0.5561 | 0.4738 | 0.8711 | 0.4740 | 0.8938 | False |

1 declared goal operating points met both targets on validation. Across the predeclared default, maximum-F1 and goal rules, 7 rows improved both precision and recall over the original boosting validation reference (precision 0.4457, recall 0.5076). These are observed validation comparisons, not independently confirmed final gains.

## Controlled comparisons

cat_base_median: validation AP difference from native base = +0.0004; precision 0.4424, recall 0.5521 under its training-chosen goal threshold.

cat_groups: validation AP difference from native base = +0.0038; precision 0.4425, recall 0.5463 under its training-chosen goal threshold.

cat_interactions: validation AP difference from native base = +0.0000; precision 0.4387, recall 0.5525 under its training-chosen goal threshold.

cat_full: validation AP difference from native base = +0.0040; precision 0.4442, recall 0.5525 under its training-chosen goal threshold.

## Overfitting diagnostics

| model | mean_train_ap | mean_cv_ap | std_cv_ap | train_minus_cv_ap |
| --- | --- | --- | --- | --- |
| cat_groups | 0.5656 | 0.5175 | 0.0023 | 0.0481 |
| cat_full_depth7 | 0.5697 | 0.5168 | 0.0016 | 0.0529 |
| cat_full | 0.5612 | 0.5158 | 0.0020 | 0.0454 |
| cat_interactions | 0.5604 | 0.5148 | 0.0016 | 0.0457 |
| cat_full_depth5 | 0.5499 | 0.5153 | 0.0023 | 0.0346 |
| cat_base_median | 0.5610 | 0.5132 | 0.0002 | 0.0477 |
| cat_base_native | 0.5627 | 0.5138 | 0.0017 | 0.0489 |

Training AP is optimistic; large training/CV gaps remain a concern. CatBoost versus earlier learners changes both learner and representation. The internal ablations hold learner settings fixed. Keyword groups and fixed numeric bins are hypotheses; no new real measurements or biological annotations were obtained. The same OOF cohort helps select candidates and thresholds, so these are not nested-CV estimates. Validation has been reused; no statistical significance or deployment suitability is claimed. No test rows or prediction vectors were loaded, and the original final evaluation remains unchanged.
