# Recall first screening results

The project hypothesis gives missed recorded damage a higher priority than extra checks. The analysis measures detection and flagged-report workload; it does not validate actual inspection costs or aircraft safety. All model/threshold choices were frozen using saved training-OOF scores before validation scoring.

| policy_id | model | precision | recall | f1 | f2 | accuracy | fn | fp | flagged_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HGB_F1 | HGB_original | 0.4457 | 0.5076 | 0.4746 | 0.4938 | 0.9034 | 1106 | 1418 | 9.7948 |
| CAT55 | cat_full_depth7 | 0.4521 | 0.5588 | 0.4998 | 0.5336 | 0.9038 | 991 | 1521 | 10.6295 |
| LR_BAL | A weighted logistic baseline | 0.2177 | 0.7872 | 0.3410 | 0.5168 | 0.7384 | 478 | 6354 | 31.0997 |
| F2 | cat_full_depth7 | 0.2944 | 0.7444 | 0.4220 | 0.5701 | 0.8246 | 574 | 4007 | 21.7453 |
| R80 | cat_groups | 0.2566 | 0.7858 | 0.3869 | 0.5564 | 0.7858 | 481 | 5113 | 26.3363 |
| R90 | cat_groups | 0.1988 | 0.8976 | 0.3254 | 0.5270 | 0.6800 | 230 | 8127 | 38.8383 |
| R95 | cat_full | 0.1621 | 0.9492 | 0.2769 | 0.4815 | 0.5736 | 114 | 11022 | 50.3676 |
| ALL | nan | 0.0860 | 1.0000 | 0.1584 | 0.3199 | 0.0860 | 0 | 23870 | 100.0000 |
| NONE | nan | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.9140 | 2246 | 0 | 0.0000 |

R80 selected cat_groups on training OOF scores. Validation recall was 78.6% and precision 25.7%; it missed 481 of 2,246 recorded damage cases and flagged 26.3% of reports. The point recall fell short of the training target.

R90 selected cat_groups on training OOF scores. Validation recall was 89.8% and precision 19.9%; it missed 230 of 2,246 recorded damage cases and flagged 38.8% of reports. The point recall fell short of the training target.

R95 selected cat_full on training OOF scores. Validation recall was 94.9% and precision 16.2%; it missed 114 of 2,246 recorded damage cases and flagged 50.4% of reports. The point recall fell short of the training target.

The original boosting F1 rule had recall 50.8%, missed 1,106 damage cases and flagged 9.8% of reports. The training-max-F2 policy had validation recall 74.4% and flagged 21.7%. F2 does not guarantee a minimum recall.

## Interpretation

Higher recall can reduce missed damage while requiring more checks and lowering precision/accuracy. Flagging every report yields 100% recall on the recorded labels, but no workload reduction. Whether another point is acceptable depends on real costs and capacity; no such operating limit was supplied. The cost grid uses assumed units only. Its validation minima are descriptive, not new model-selection decisions. Wilson intervals describe sampling variation conditional on these scores, not all model/selection uncertainty. The cohort contains reported wildlife strikes and does not provide flight-level strike probabilities. Validation has been reused, and the original final test was already seen. No test rows or prediction vectors were loaded here; a new final claim needs independent evaluation.
