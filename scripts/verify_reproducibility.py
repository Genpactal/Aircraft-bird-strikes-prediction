"""Run A -> B -> C in isolation and replay the frozen test predictions.

Run using the new environment's Python, from any directory:
    python scripts/verify_reproducibility.py --raw-csv PATH/TO/database.csv

The original final model, selection, predictions and metrics are read-only inputs.
No new inference on test rows is permitted. A separate human sign-off remains needed.
Student-facing C notebooks now use a simpler workflow. This full historical
reproduction runs C's preserved original source, not the simplified review notebook.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import shutil
import sys
import tempfile
import time
import traceback


NOTEBOOKS = ["A_preprocessing.ipynb", "B_eda_features.ipynb", "C_modeling_evaluation.ipynb"]
METRICS = ["precision", "recall", "f1", "roc_auc", "pr_auc_ap"]


def notebook_sources(root: Path) -> dict[str, Path]:
    sources = {name: root / name for name in NOTEBOOKS}
    sources["C_modeling_evaluation.ipynb"] = (
        root / "outputs/reproducibility_check/source_before_simplification/C_modeling_evaluation.ipynb"
    )
    return sources


def digest(path: Path, *, decompressed: bool = False) -> str:
    result = hashlib.sha256()
    opener = gzip.open if decompressed else open
    with opener(path, "rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(block)
    return result.hexdigest()


def save(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, allow_nan=False), encoding="utf-8")


def write_report(root: Path, output: Path, report: dict) -> None:
    """Create the human-readable record without implying student or team sign-off."""
    review = root / "project_review"
    review.mkdir(exist_ok=True)
    passed = report["status"] == "passed"
    heading = "Passed" if passed else "Failed"
    rows = "\n".join(
        f"| {r['notebook']} | {r['status']} | {r.get('seconds', '—')} |"
        for r in report["notebooks"]
    )
    summary = (
        f"**{heading}.** The automated A → B → C check used the pinned Python environment and an isolated working directory. "
        "A and B regenerated their outputs; C retrained its models and replayed the original frozen test predictions. "
        "This technical check does not record independent student sign-off or a completed team rehearsal."
    )
    if not passed:
        summary = f"**Failed.** The run stopped with `{report.get('error', 'see verification_results.json')}`. No team sign-off is recorded."
    delta = report.get("max_validation_metric_difference")
    difference = f"{delta:.12g}" if delta is not None else "not completed"
    formatting_note = ("A's notebook container was formatted after execution without changing any cell text. "
                       "The executed-file hash, formatted-file hash and common cell-source hash are recorded in the JSON evidence."
                       if report.get("source_formatting_after_run") else "")
    renames = report.get("notebook_renames_after_verification", {})
    naming_note = ("Current project filenames: " + "; ".join(
        f"`{old}` → `{info['current_filename']}`" for old, info in renames.items()
    ) + ". The saved execution evidence retains the filenames used during that run." if renames else "")
    contribution_ref = ("[the contribution review](team_contribution_review.md)"
                        if (review / "team_contribution_review.md").is_file() else "the team contribution statement")
    rehearsal_ref = ("[timed rehearsal](student_c_rehearsal.md)"
                     if (review / "student_c_rehearsal.md").is_file() else "timed rehearsal")
    text = f"""# Notebook reproducibility report

{summary}

## Execution results

| Notebook | Result | Seconds |
| --- | --- | --- |
{rows}

{naming_note}

The student-facing C notebooks were simplified after the original experiment.
Full reproduction uses the preserved original C source in
`outputs/reproducibility_check/source_before_simplification/`, with the same training
budgets and frozen-test guards. The simplified review notebook is not the full reproduction source.

The machine-readable evidence is [verification_results.json](../outputs/reproducibility_check/verification_results.json). Executed notebook copies, including clearly marked verification instrumentation, are in [the verification notebook folder](../outputs/reproducibility_check/notebooks). The optional `C_rf_boosting_finetuning.ipynb` is a separate validation experiment, outside the required A → B → C chain.

## Checks and evaluation scope

- Start with source notebooks and the raw CSV in an empty working directory, without generated training data or fitted models.
- Regenerate the train, validation and test CSVs with A and compare their decompressed SHA256 hashes against the original files.
- After exact CSV-content equality, normalize changing gzip archive headers by copying the original archive bytes. This preserves file identity for the frozen evaluation checks without changing any data.
- Run every B cell, including its full logistic search, its declared 12,000-row KNN tuning sample, full-data refits, EDA and exports. C consumes B's newly generated manifest.
- Run every C cell with its original search budgets. Require the regenerated frozen model identity and threshold to match the original selection before replaying cached test results.
- Add a verification guard that raises an error if C attempts new test inference. Recalculate the final metrics from the same saved prediction vector; these are not a new independent test result.
- Preserve the original project evaluation artifacts. Source hashes, the raw input hash, environment versions and data-content checks are recorded in the JSON evidence.

Maximum absolute difference in the C validation comparison: **{difference}**. The predeclared tolerance is **{report['metric_tolerance']}**; KNN distance ties can produce small numerical differences. Final cached test metrics must match within **1e-12**. The frozen selection and fitted-model identity checks are stricter than this validation tolerance.

## Reproducibility fixes and instrumentation

A supports `data/raw/database.csv` for offline use. This check exercised the local CSV branch. Its online fallback now uses `kagglehub.dataset_load` and pins `faa/wildlife-strikes/versions/1`. Cleaning, target selection, features, sampling and split rules were unchanged. The raw CSV used here has SHA256 `{report['raw_sha256']}`.

Each verification kernel starts with bounded native thread pools. A and B use one native thread per search worker; C's existing explicit two-thread contexts remain in place. The executed verification copy of C also includes the guard against new test inference. Search spaces and training sample sizes are unchanged.

{formatting_note}

## Repeat the check

Use the current project workspace, or include its frozen evaluation files under `outputs/03_modeling_evaluation/`. The runner checks for the required files before training. Put the original version 1 raw CSV at `data/raw/database.csv`, or supply its actual path.

With **Python 3.12.10** selected, run in PowerShell from the project root:

```powershell
python -m venv .venv-repro
.\\.venv-repro\\Scripts\\python.exe -m pip install -r requirements-reproducibility.txt
.\\.venv-repro\\Scripts\\python.exe scripts\\verify_reproducibility.py --raw-csv .\\data\\raw\\database.csv
```

The package pins are in [requirements-reproducibility.txt](../requirements-reproducibility.txt). The resolved environment is recorded in [requirements_resolved.txt](../outputs/reproducibility_check/requirements_resolved.txt). A different frozen selection, model identity or CSV content stops the check rather than silently reusing another model's test predictions.

## Student confirmation

| Person | Name | Independent run and review completed | Date | Corrections |
| --- | --- | --- | --- | --- |
| A | [Student A Name] | [ ] | __________ | ____________________ |
| C | [Student C Name] | [ ] | __________ | ____________________ |

All three students still need to confirm their actual contributions in {contribution_ref} and complete the {rehearsal_ref}. The checkboxes record human actions and remain blank until those actions occur.
"""
    (review / "reproducibility_report.md").write_text(text, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-csv", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--metric-tolerance", type=float, default=0.001,
                        help="Maximum validation metric difference; accommodates KNN distance ties.")
    parser.add_argument("--cell-timeout", type=int, default=7200)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    raw = args.raw_csv.resolve(strict=True)
    output = (args.output_dir or root / "outputs/reproducibility_check").resolve()
    output.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix="bird-strikes-repro-"))
    frozen = root / "outputs/03_modeling_evaluation"
    frozen_names = ["selection_before_test.json", "final_test_evaluation_record.json",
                    "final_test_predictions.csv.gz", "final_model_pipeline.joblib",
                    "final_validation_test_metrics.csv", "validation_comparison_default_threshold.csv"]
    sources = notebook_sources(root)
    for name, source in sources.items():
        shutil.copy2(source, stage / name)
    (stage / "data/raw").mkdir(parents=True)
    shutil.copy2(raw, stage / "data/raw/database.csv")
    for name in frozen_names:
        if not (frozen / name).is_file():
            raise FileNotFoundError(f"Missing frozen artifact: {frozen / name}")
    expected_versions = json.loads((frozen / "selection_before_test.json").read_text(encoding="utf-8"))["versions"]
    actual_versions = {p: importlib.metadata.version(p) for p in expected_versions if p != "python"}
    actual_versions["python"] = platform.python_version()
    if actual_versions != expected_versions:
        raise RuntimeError(f"Frozen evaluation requires these exact versions: {expected_versions}; got {actual_versions}")
    (output / "requirements_resolved.txt").write_text(
        "\n".join(sorted(f"{d.metadata['Name']}=={d.version}" for d in importlib.metadata.distributions())) + "\n",
        encoding="utf-8",
    )
    originals = {str((frozen / name).relative_to(root)): digest(frozen / name) for name in frozen_names}
    originals.update({name: digest(root / name) for name in NOTEBOOKS})
    originals.update({str(path.relative_to(root)): digest(path) for path in sources.values()})
    report = {
        "status": "running", "python": sys.version, "executable": sys.executable,
        "stage_directory": str(stage), "raw_sha256": digest(raw),
        "source_notebooks": {name: digest(path) for name, path in sources.items()},
        "notebook_source_paths": {name: str(path.relative_to(root)) for name, path in sources.items()},
        "versions": {p: importlib.metadata.version(p) for p in
                     ["numpy", "pandas", "scipy", "scikit-learn", "matplotlib", "joblib",
                      "nbformat", "nbclient", "ipykernel", "ipython", "threadpoolctl"]},
        "metric_tolerance": args.metric_tolerance, "notebooks": [],
        "test_mode": "replay original cached predictions; new test inference forbidden",
        "human_A_signoff": False, "human_B_contribution_signoff": False,
        "human_C_signoff": False, "team_rehearsal_completed": False,
        "original_sha256": originals,
    }
    save(output / "verification_results.json", report)
    # Bound native pools before importing numerical libraries or starting workers.
    for name in ["OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
        os.environ[name] = "1"
    os.environ["OMP_WAIT_POLICY"] = "PASSIVE"
    os.environ["MPLCONFIGDIR"] = str(stage / "runtime/matplotlib")
    os.environ["IPYTHONDIR"] = str(stage / "runtime/ipython")
    os.environ["JUPYTER_RUNTIME_DIR"] = str(stage / "runtime/jupyter")
    import nbformat
    import numpy as np
    import pandas as pd
    from nbclient import NotebookClient
    from jupyter_client import KernelManager
    from jupyter_client.kernelspec import KernelSpecManager

    spec_root = stage / "runtime/kernels"
    spec_dir = spec_root / "bird-repro"
    spec_dir.mkdir(parents=True)
    save(spec_dir / "kernel.json", {
        "argv": [sys.executable, "-m", "ipykernel_launcher", "-f", "{connection_file}"],
        "display_name": "Bird strikes isolated verification", "language": "python",
    })
    setup = '''# Verification instrumentation: bounded native pools, no changes to search budgets.
from threadpoolctl import threadpool_limits
from joblib import parallel_backend
_repro_threads = threadpool_limits(limits=1)
_repro_backend = parallel_backend("loky", inner_max_num_threads=1)
_repro_backend.__enter__()
'''
    guard = '''# Verification instrumentation: cached evaluation only.
_repro_damage_probability = damage_probability
_repro_new_test_prediction_calls = 0
def damage_probability(model, X):
    global _repro_new_test_prediction_calls
    if X is globals().get("test_inputs"):
        _repro_new_test_prediction_calls += 1
        raise AssertionError("Verification must reuse the frozen test prediction cache.")
    return _repro_damage_probability(model, X)
'''
    started_all = time.perf_counter()
    try:
        for name in NOTEBOOKS:
            n = nbformat.read(stage / name, as_version=4)
            # Keep code identical except two clearly marked verification guard cells.
            original_cells = list(n.cells)
            n.cells = [nbformat.v4.new_code_cell(setup)]
            for original in original_cells:
                if name == "C_modeling_evaluation.ipynb" and original.cell_type == "code" and original.source.startswith('test = read_clean("test")'):
                    n.cells.append(nbformat.v4.new_code_cell(guard))
                n.cells.append(original)
            for cell in n.cells:
                if cell.cell_type == "code":
                    cell.outputs, cell.execution_count = [], None
            record = {"notebook": name, "status": "running", "source_sha256": digest(sources[name])}
            report["notebooks"].append(record)
            started = time.perf_counter()
            print(f"RUN {name}", flush=True)

            def progress(cell, cell_index, **_):
                if cell.cell_type == "code":
                    message = {"notebook": name, "cell": cell_index,
                               "first_line": cell.source.splitlines()[0] if cell.source else "",
                               "elapsed_seconds": round(time.perf_counter() - started, 1)}
                    save(output / "progress.json", message)
                    print(f"  cell {cell_index}: {message['first_line'][:90]}", flush=True)

            km = KernelManager(kernel_name="bird-repro", kernel_spec_manager=KernelSpecManager(kernel_dirs=[str(spec_root)]))
            executed_path = output / "notebooks" / name
            executed_path.parent.mkdir(parents=True, exist_ok=True)
            try:
                NotebookClient(n, km=km, timeout=args.cell_timeout,
                               resources={"metadata": {"path": str(stage)}},
                               on_cell_start=progress).execute(cleanup_kc=True)
            finally:
                n.metadata.kernelspec = {"name": "python3", "display_name": "Python 3", "language": "python"}
                nbformat.write(n, executed_path)
                if km.has_kernel:
                    km.shutdown_kernel(now=True)
            nbformat.validate(n)
            assert not [o for c in n.cells if c.cell_type == "code" for o in c.outputs if o.output_type == "error"]
            record.update(status="passed", seconds=round(time.perf_counter() - started, 2),
                          executed_copy=str(executed_path.relative_to(root)) if executed_path.is_relative_to(root) else str(executed_path))
            save(output / "verification_results.json", report)
            print(f"PASS {name}: {record['seconds']}s", flush=True)
            if name.startswith("A_"):
                archive_checks = []
                for split in ["train", "val", "test"]:
                    filename = f"{split}_clean.csv.gz"
                    current, reference = stage / "data/processed" / filename, root / "data/processed" / filename
                    fresh_hash, reference_hash = digest(current, decompressed=True), digest(reference, decompressed=True)
                    if fresh_hash != reference_hash:
                        raise AssertionError(f"Regenerated {split} CSV content differs from original; cache replay is unsafe.")
                    archive_checks.append({"split": split, "csv_content_sha256": fresh_hash,
                                           "content_identical": True, "archive_bytes_identical": digest(current) == digest(reference)})
                    # Normalize only gzip headers after proving every CSV byte is identical.
                    shutil.copy2(reference, current)
                report["regenerated_split_checks"] = archive_checks
                report["gzip_normalization"] = "Original archive bytes copied only after decompressed CSV SHA256 equality; no data substitution."
            if name.startswith("B_"):
                manifest = json.loads((stage / "outputs/02_eda_features/feature_and_model_manifest.json").read_text())
                report["B_winning_parameters"] = {key: manifest[key] for key in ["logistic_best_params", "knn_best_params"]}
                if manifest["test_used"] is not False:
                    raise AssertionError("B reports unexpected test use")
                b_results = pd.read_csv(stage / "outputs/02_eda_features/validation_results.csv")
                report["B_validation_results"] = b_results.to_dict("records")
                # Seed only the immutable evaluation ledger, not fitted models or training outputs.
                replay_dir = stage / "outputs/03_modeling_evaluation"
                replay_dir.mkdir(parents=True)
                for filename in ["selection_before_test.json", "final_test_evaluation_record.json", "final_test_predictions.csv.gz"]:
                    shutil.copy2(frozen / filename, replay_dir / filename)
            if name == "C_modeling_evaluation.ipynb":
                text_outputs = "\n".join(o.get("text", "") for c in n.cells if c.cell_type == "code" for o in c.outputs if o.output_type == "stream")
                assert "Reused the existing final test predictions" in text_outputs
                reference = pd.read_csv(frozen / "validation_comparison_default_threshold.csv").set_index("model")
                current = pd.read_csv(stage / "outputs/03_modeling_evaluation/validation_comparison_default_threshold.csv").set_index("model")
                delta = current[METRICS].reindex(reference.index) - reference[METRICS]
                if delta.isna().any().any():
                    raise AssertionError("Validation model names differ from the original run")
                delta.to_csv(output / "validation_metric_differences.csv")
                max_delta = float(delta.abs().to_numpy().max())
                if max_delta > args.metric_tolerance:
                    raise AssertionError(f"Validation metric difference {max_delta} exceeds {args.metric_tolerance}")
                previous = pd.read_csv(frozen / "final_validation_test_metrics.csv").set_index("split")
                replayed = pd.read_csv(stage / "outputs/03_modeling_evaluation/final_validation_test_metrics.csv").set_index("split")
                np.testing.assert_allclose(previous.loc["test", METRICS].astype(float), replayed.loc["test", METRICS].astype(float), rtol=0, atol=1e-12)
                chosen = json.loads((stage / "outputs/03_modeling_evaluation/selection_before_test.json").read_text())
                original_chosen = json.loads((frozen / "selection_before_test.json").read_text())
                assert chosen == original_chosen, "Frozen model, threshold or training identity changed"
                report.update(max_validation_metric_difference=max_delta, test_metrics_replayed_identically=True,
                              frozen_model_and_threshold_reproduced=True, new_test_prediction_calls=0)
                report["final_test_metrics"] = replayed.loc["test", METRICS].astype(float).to_dict()
            save(output / "verification_results.json", report)
        for relative, expected in originals.items():
            assert digest(root / relative) == expected, f"Original changed during verification: {relative}"
        report.update(status="passed", original_artifacts_preserved=True,
                      total_seconds=round(time.perf_counter() - started_all, 2))
    except BaseException as exc:
        report.update(status="failed", error=repr(exc), traceback=traceback.format_exc(),
                      total_seconds=round(time.perf_counter() - started_all, 2))
        save(output / "verification_results.json", report)
        write_report(root, output, report)
        raise
    save(output / "verification_results.json", report)
    write_report(root, output, report)
    print("PASS: A -> B -> C; fresh training outputs, frozen final evaluation replay, originals preserved.", flush=True)


if __name__ == "__main__":
    main()
