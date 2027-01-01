# ML for Java, labels made again with the corrected formula (2027-01-01)

- Made in the cloud from data in the repo, as `2026-12-31_ml-heap-need`, which this replaces. The labels use the corrected heap need formula (D-028).
- `cv.md`: cross-validation on the training runs only. `label_check.md`: the labels against the sessions really alive.
- The test runs have **not** been looked at again: that happens once, after the corrected formula has passed its own test on the laptop (`confirm_apps2.py`).
  Until then `ml/models/` still holds the model trained on the old labels; don't use it.
