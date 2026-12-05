# Ensemble precision at high recall

Searched 316 fixed candidates using training OOF scores only.

| Policy | Precision | Recall | Accuracy | False alarms | Missed damage | Flagged |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| single_90 | 19.88% | 89.76% | 68.00% | 8127 | 230 | 38.84% |
| ensemble_90 | 20.18% | 89.45% | 68.67% | 7945 | 237 | 38.11% |
| single_92 | 18.45% | 91.18% | 64.58% | 9053 | 198 | 42.51% |
| ensemble_92 | 18.53% | 90.38% | 65.00% | 8924 | 216 | 41.94% |
| previous_R90 | 19.88% | 89.76% | 68.00% | 8127 | 230 | 38.84% |

## Interpretation

- Training target 90%: selected rank:cat_groups:HGB_refined:0.75; weights {'cat_groups': 0.75, 'HGB_refined': 0.25}. Validation precision difference vs training-selected single: +0.31 percentage points; recall difference -0.31 points. Validation recall >=90%: False.
- Training target 92%: selected raw:cat_interactions:HGB_refined:0.75; weights {'cat_interactions': 0.75, 'HGB_refined': 0.25}. Validation precision difference vs training-selected single: +0.08 percentage points; recall difference -0.80 points. Validation recall >=90%: True.

At matched validation recall of approximately 90%, the primary ensemble precision gain is +0.073 percentage points. This is a validation-label diagnostic, not a deployable threshold or independent confirmation. The combinations tested here do not demonstrate a substantial precision improvement while preserving high recall.

A precision increase accompanied by lower recall does not by itself support the hypothesis.

No model refits or test predictions were made. Validation has been reused in earlier work; results are exploratory and need independent confirmation. Blended raw scores are not calibrated probabilities; training-percentile scores are ranks, not probabilities. All original model, OOF, validation-score, and frozen-test artifact hashes were preserved.
