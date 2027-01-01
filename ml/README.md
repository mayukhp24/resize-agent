# ML for Java: how much heap will the app need in the next 30 seconds?

A LightGBM model (gradient-boosted trees) predicts Java's heap need once a second, ACI adds a safety margin, and the result becomes `SoftMaxHeapSize`
(D-003, D-026 to D-028). Labels, model and results all use the formula that passed its test on 2027-01-01 (D-028). Results: [summary](../experiments/results/2027-01-01_ml-heap-need/summary.md),
[cross-validation](../experiments/results/2027-01-01_ml-heap-need/cv.md). The same with the formula before it, for the record: [2026-12-31](../experiments/results/2026-12-31_ml-heap-need/summary.md), where the choices were made ([cross-validation](../experiments/results/2026-12-31_ml-heap-need/cv.md)).

    python3 -m venv ~/ml && ~/ml/bin/pip install -r ml/requirements.txt
    ~/ml/bin/python ml/labels.py                                                     # labels.csv, from dataset/ and the runs' GC logs
    ~/ml/bin/python ml/test_leakage.py                                               # no input may use the future
    ~/ml/bin/python ml/train.py cv experiments/results/2027-01-01_ml-heap-need       # training runs only
    ~/ml/bin/python ml/train.py test experiments/results/2027-01-01_ml-heap-need     # test runs, and the final model

    ~/ml/bin/python ml/compare_formulas.py                                           # the four formulas, with graphs, in ml/results/
    ~/ml/bin/python ml/compare_algorithms.py                                         # seven algorithms, with graphs; training runs only
    ~/ml/bin/python ml/pack.py OUT_FOLDER                                            # a folder with only what the ML needs, to open in VS Code

Everything runs in about a minute or less on a normal CPU; no GPU and no laptop testbed needed. Kept results of the comparisons: [2027-01-01](../experiments/results/2027-01-01_ml-comparison/meta.md).

| File | What it is |
|---|---|
| `heap_need.py` | The formula for the heap need (D-026, D-028) and its numbers |
| `labels.py`, `labels.csv` | The answers the model learns, one row per measured second of the 48 Java runs |
| `formulas.py`, `formula_tests.csv` | All four formulas so far, and the 30 measured situations they are judged by (made by `scripts/checks/java-heap-need/all_tests.py`) |
| `compare_formulas.py`, `compare_algorithms.py`, `charts.py` | The comparisons and their graphs |
| `pack.py`, `vscode/` | The offline kit: its README and the Run menu for VS Code |
| `features.py` | The model's inputs, and what is left out and why |
| `check_labels.py` | Compares the labels' data in use with the sessions really alive |
| `test_leakage.py` | Spoils every row after second t and checks that the inputs at t don't change |
| `split.csv` | Which run is for training and which for testing, and its setup group |
| `aci.py` | The safety margin |
| `train.py` | Cross-validation, training, comparison on the test runs |
| `compare_varied.py` | Judges whether the 36 varied Java runs (D-030, not run yet) made the model better; rules fixed before the run |
| `models/` | The trained model and the errors its margin is taken from |

## Labels (`labels.csv`)

| Column | Meaning |
|---|---|
| `run_id`, `time`, `t` | As in `dataset/`; join on `run_id` and `time` |
| `heap_need_30s_mib` | **What the model learns:** the highest heap need over seconds t+1 to t+30, if the pod keeps the CPUs it has at t |
| `known_30s_mib` | The same from only what is known at t+30: what ACI may learn from while running |
| `nonheap_30s_mib` | The highest memory outside the heap (container memory minus shared memory) over the same 30 s |
| `true_live_mib`, `true_need_mib` | Data in use and heap need at second t, worked out afterwards |

The last 28 or so seconds of a run have no label, because the run ends before their 30 s are over.
Labels may look ahead, inputs may not: `true_*` columns are never inputs.

## Split

By setup, not only by run (D-027): 34 training runs (12 setups) and 14 test runs (6 setups). The test runs are the `waves` traffic pattern and the
half-load runs, for both apps: a pattern and a load the model has never seen. The held-out search app isn't touched here (D-005).
