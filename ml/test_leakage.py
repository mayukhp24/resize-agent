"""Leakage test (CHECKLIST phase 9): no input at second t may use a row after t.   python3 ml/test_leakage.py

For a few seconds of every run, the rows after t are replaced with nonsense and the inputs are made again: the inputs at t must not change.
The same test is run on an input that does look ahead, to show that the test would catch one.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from features import of_one_run, scale_free  # noqa: E402
from labels import java_rows  # noqa: E402

rng, checked = np.random.default_rng(1), 0


def looks_ahead(d, make, i):
    spoiled = d.copy()
    numbers = [c for c in d.columns if d[c].dtype.kind in "if" and c != "time"]
    spoiled[numbers] = spoiled[numbers].astype(float)
    spoiled.loc[spoiled.index[i + 1:], numbers] = rng.uniform(-1e6, 1e6, (len(d) - i - 1, len(numbers)))
    a, b = make(d).iloc[i].astype(float), make(spoiled).iloc[i].astype(float)
    return [c for c in a.index if not np.isclose(a[c], b[c], equal_nan=True)]


runs = {k: g.reset_index(drop=True) for k, g in java_rows().groupby("run_id")}
for run_id, d in runs.items():
    for i in rng.integers(60, len(d) - 31, 4):
        for wide in (False, True):
            bad = looks_ahead(d, (lambda x: of_one_run(x, True)) if wide else lambda x: scale_free(of_one_run(x)), i)
            assert not bad, f"{run_id}, row {i}: these inputs use the future: {bad}"
            checked += 1
d = next(iter(runs.values()))
assert looks_ahead(d, lambda x: of_one_run(x).assign(cheat=x.cpu_used_cores.shift(-1)), 200) == ["cheat"], "the test misses an input that looks ahead"
print(f"ok: {checked} checks over {len(runs)} runs, no input uses the future; a planted one is caught")
