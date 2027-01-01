# Machine Learning: offline training kit

Predicts how much heap a Java app will need in the next 30 seconds, and compares formulas and algorithms for it. Everything runs on a normal laptop CPU, without internet once it is set up.
Made from the `resize-agent` repository by `ml/pack.py`; the repository is the original.

## Set up, once (needs internet)

1. Install [Python](https://www.python.org/downloads/) 3.12 or newer (64-bit) and VS Code with the **Python** extension.
2. In VS Code: **File > Open Folder**, and choose this folder (the one this README is in).
3. Press `Ctrl+Shift+P`, choose **Python: Create Environment**, then **Venv**, your Python, and tick **requirements.txt**. It installs about 700 MB into `.venv`.

Or in a terminal in this folder (Windows):

    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt

## Run

Open **Run and Debug** (`Ctrl+Shift+D`), choose a line at the top, press `F5`:

| Choose | What it does | Where the graphs and tables go |
|---|---|---|
| 1. Compare the formulas | The project's four heap need formulas against 30 measured situations, and as the ML's teacher | `ml/results/formulas/` |
| 2. Compare the algorithms | Trains seven algorithms and compares them with three simple guesses | `ml/results/algorithms/` |
| 3. Practice check | The chosen model (LightGBM) with different safety margins, training runs only | `ml/results/chosen_model/cv.md` |
| 4. Final exam | Trains on all 34 training runs, scores the 14 test runs, saves the model in `ml/models/` | `ml/results/chosen_model/summary.md` |

The same from a terminal, for example: `.venv\Scripts\python ml\compare_algorithms.py LightGBM XGBoost` (only these two).
Run one at a time: two together slow each other down a lot. The results already in `ml/results/` are from 1 January 2027. Running again replaces them.

## What the results say

- **Formulas:** number 4, the one in use, is right in 27 of 30 situations, and in all 5 that were measured after it was chosen. The first was right in 8 of the 18 that were new to it.
- **Algorithms:** LightGBM (26.5 MiB off), XGBoost (26.7) and the neural network (27.5) are practically equal: another random start alone moves LightGBM by up to 0.4 MiB and the network by up to 1.2.
  All of them beat the best simple guess (44 MiB). The other algorithms' settings weren't searched as long as LightGBM's.
- **On an app it has never seen** no algorithm is clearly better than "same as now", and the neural network and the linear model are much worse.

## Try your own

- **Another algorithm or other settings:** `ml/compare_algorithms.py`, the functions above `ALGORITHMS`. Add yours to `ALGORITHMS` and run 2.
- **Another formula:** `ml/formulas.py`, add it to `FORMULAS` and run 1. To make it the one in use, change `ml/heap_need.py` and run "make the labels again" before 2 to 4.
- **Other inputs for the model:** `ml/features.py`. Run "check that no input uses the future" afterwards.

## Two rules that keep the numbers honest

- **Choose with 1 to 3 only.** The 14 test runs are the exam. If you look at the exam, change something and look again, its score means nothing any more. Their official score is already taken
  (24 MiB off under changing traffic, 1 January 2027). If you change nothing, 4 gives the same numbers again.
- **Split by run, never by row.** Seconds next to each other are nearly the same. The code keeps all runs of one setup together.

## What is in here

| Folder or file | What it is |
|---|---|
| `dataset/` | The whole dataset, 170 runs, one row per second: Java, Python and Go (`dataset/README.md` explains every column). The ML uses the 48 Java runs |
| `ml/labels.csv` | The right answers the ML learns from, made by the formula |
| `ml/split.csv` | Which runs are for training and which are the exam |
| `ml/formula_tests.csv` | The 30 situations in which the right heap limit was measured |
| `ml/heap_need.py`, `ml/formulas.py` | The formula in use, and all four |
| `ml/features.py` | The model's 55 inputs |
| `ml/train.py`, `ml/aci.py` | Training the chosen model, and the safety margin (ACI) |
| `ml/compare_formulas.py`, `ml/compare_algorithms.py`, `ml/charts.py` | The comparisons and the graphs |
| `experiments/results/*/raw/gc.log.gz` | Java's cleanup logs of the 48 runs, needed to make the answers again with another formula |
