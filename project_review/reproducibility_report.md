# Notebook reproducibility report

The results below describe the original full training run. Student C's four active
notebooks have since been simplified for readability. They review saved results by
default and include optional retraining where appropriate. The full reproduction
script now uses the preserved original C training source at
`outputs/reproducibility_check/source_before_simplification/C_modeling_evaluation.ipynb`.
The simplified notebooks were checked separately; this historical run has not been
relabelled as a fresh full reproduction of their new code.

**Passed.** The automated A → B → C check used the pinned Python environment and an isolated working directory. A and B regenerated their outputs; C retrained its models and replayed the original frozen test predictions. This technical check does not record independent student sign-off or a completed team rehearsal.

## Execution results

| Notebook | Result | Seconds |
| --- | --- | --- |
| A_preprocessing.ipynb | passed | 52.64 |
| B_eda_features.ipynb | passed | 184.11 |
| 03_modeling_evaluation.ipynb | passed | 328.73 |

Current project filenames: `03_modeling_evaluation.ipynb` → `C_modeling_evaluation.ipynb`; `04_rf_boosting_finetuning.ipynb` → `C_rf_boosting_finetuning.ipynb`. The saved execution evidence retains the filenames used during that run.

The machine-readable evidence is [verification_results.json](../outputs/reproducibility_check/verification_results.json). Executed notebook copies, including clearly marked verification instrumentation, are in [the verification notebook folder](../outputs/reproducibility_check/notebooks). The optional `C_rf_boosting_finetuning.ipynb` is a separate validation experiment, outside the required A → B → C chain.

## Checks and evaluation scope

- Start with source notebooks and the raw CSV in an empty working directory, without generated training data or fitted models.
- Regenerate the train, validation and test CSVs with A and compare their decompressed SHA256 hashes against the original files.
- After exact CSV-content equality, normalize changing gzip archive headers by copying the original archive bytes. This preserves file identity for the frozen evaluation checks without changing any data.
- Run every B cell, including its full logistic search, its declared 12,000-row KNN tuning sample, full-data refits, EDA and exports. C consumes B's newly generated manifest.
- Run every C cell with its original search budgets. Require the regenerated frozen model identity and threshold to match the original selection before replaying cached test results.
- Add a verification guard that raises an error if C attempts new test inference. Recalculate the final metrics from the same saved prediction vector; these are not a new independent test result.
- Preserve the original project evaluation artifacts. Source hashes, the raw input hash, environment versions and data-content checks are recorded in the JSON evidence.

Maximum absolute difference in the C validation comparison: **0**. The predeclared tolerance is **0.001**; KNN distance ties can produce small numerical differences. Final cached test metrics must match within **1e-12**. The frozen selection and fitted-model identity checks are stricter than this validation tolerance.

## Reproducibility fixes and instrumentation

A supports `data/raw/database.csv` for offline use. This check exercised the local CSV branch. Its online fallback now uses `kagglehub.dataset_load` and pins `faa/wildlife-strikes/versions/1`. Cleaning, target selection, features, sampling and split rules were unchanged. The raw CSV used here has SHA256 `15f23b104d4d1da8270c10c8c4d8723d3c6a15a7511ed4e5a632e46141902309`.

Each verification kernel starts with bounded native thread pools. A and B use one native thread per search worker; C's existing explicit two-thread contexts remain in place. The executed verification copy of C also includes the guard against new test inference. Search spaces and training sample sizes are unchanged.

A's notebook container was formatted after execution without changing any cell text. The executed-file hash, formatted-file hash and common cell-source hash are recorded in the JSON evidence.

## Repeat the check

Use the current project workspace, or include its frozen evaluation files under `outputs/03_modeling_evaluation/`. The runner checks for the required files before training. Put the original version 1 raw CSV at `data/raw/database.csv`, or supply its actual path.

With **Python 3.12.10** selected, run in PowerShell from the project root:

```powershell
python -m venv .venv-repro
.\.venv-repro\Scripts\python.exe -m pip install -r requirements-reproducibility.txt
.\.venv-repro\Scripts\python.exe scripts\verify_reproducibility.py --raw-csv .\data\raw\database.csv
```

The package pins are in [requirements-reproducibility.txt](../requirements-reproducibility.txt). The resolved environment is recorded in [requirements_resolved.txt](../outputs/reproducibility_check/requirements_resolved.txt). A different frozen selection, model identity or CSV content stops the check rather than silently reusing another model's test predictions.

## Student confirmation

| Person | Name | Independent run and review completed | Date | Corrections |
| --- | --- | --- | --- | --- |
| A | [Student A Name] | [ ] | __________ | ____________________ |
| C | [Student C Name] | [ ] | __________ | ____________________ |

All three students still need to confirm their actual contributions in the team contribution statement and complete the timed rehearsal. The checkboxes record human actions and remain blank until those actions occur.
