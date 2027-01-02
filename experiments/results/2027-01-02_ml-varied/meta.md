# ML for Java, trained with the 36 varied runs (2027-01-02)

- Made in the cloud from data in the repo: `dataset/` with the runs `2027-01-02_vr-*`, labels by `ml/labels.py` with the formula of D-028.
- `varied.md`: the three rules of D-030, fixed before the runs (`ml/compare_varied.py`). Run twice, the same result both times.
- `cv.md`: cross-validation on the 62 training runs only, with the errors per kind of traffic. That last table was added after `varied.md` was known, to find the reason.
- `summary.md`, `test_predictions.csv` and `ml/models/`: `ml/train.py test`. The 14 test runs had been used on 2026-12-31 and 2027-01-01; the 8 runs of the new settings were used here for the first time. Model, inputs and ACI weren't changed.
