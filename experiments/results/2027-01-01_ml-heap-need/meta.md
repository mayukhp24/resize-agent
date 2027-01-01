# ML for Java, labels made again with the corrected formula (2027-01-01)

- Made in the cloud from data in the repo, as `2026-12-31_ml-heap-need`, which this replaces. The labels use the heap need formula of D-028, without the small-pod rule that failed its test.
- `cv.md`: cross-validation on the training runs only. `label_check.md`: the labels against the sessions really alive.
- `summary.md`, `test_predictions.csv` and `ml/models/`: made once, on 2027-01-01 at 22:38 IST, after the formula had passed its test (`2027-01-01_heapneed3/summary.md`), with `ml/train.py test` at commit cd555cf.
- The same test runs were used on 2026-12-31 with the old labels. Nothing in the model, its inputs or ACI was changed in between.
