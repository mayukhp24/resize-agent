# Formulas and algorithms compared (2027-01-01)

- Made in the cloud from data in the repo with `ml/compare_formulas.py` and `ml/compare_algorithms.py`, both at their committed state; no new laptop runs.
- [Formulas](formulas/summary.md): the project's four heap need formulas on the 30 situations in which the right heap limit was measured (`ml/formula_tests.csv`), and as the ML's teacher.
- [Algorithms](algorithms/summary.md): seven algorithms and three simple guesses, cross-validation on the 34 training runs. **The 14 test runs weren't used.**
- LightGBM's settings were searched in December by the same cross-validation, the others' weren't, so small differences prove little. Another random start (6 tried) gives LightGBM 26.5 to 26.8 MiB and the
  neural network 26.8 to 28.0.
- `algorithms/predictions.csv` (every prediction, second by second) is left out; running the script writes it to `ml/results/`.
