"""Every heap limit test measured so far as one small table, ml/formula_tests.csv, so that formulas can be compared without the run folders.

    python3 scripts/checks/java-heap-need/all_tests.py      needs numpy and pandas (ml/requirements.txt)

30 situations: the 25 of correct.py and the 5 of the third test (confirm_apps3.py). One row per situation, heap limit and round, only steps that say something about the need
(the limit was big enough; the December steps as in refit.py). Each situation keeps the rule that was fixed for its own run:
  too_small   the largest heap limit that was too small (0: none was)
  sweet_spot  the smallest heap limit that was big enough; a formula may ask for at most 25% more
"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from confirm_apps3 import CASES as THIRD
from confirm_apps3 import CLEANING, SETTLE_SMALL, cores
from correct import BUSY, JOBS, REPO, RESULTS, SLOWER_MS, MORE_FROZEN
from confirm_apps import steps

TESTS = {"heapneed": "test 1", "heapneed2": "test 2", "heapneed3": "test 3"}
DECEMBER_CPUS = {"fewer-cpus": 1.5, "data-450-cpus-1.5": 1.5, "cpus-1.75": 1.75, "mixed": 1.75}      # the others had 2
JOBS = [(*j, 1.01) for j in JOBS] + [("heapneed3", n, *((SETTLE_SMALL, "frozen", MORE_FROZEN) if cores(c[0]) <= 1 else (15, "p99", SLOWER_MS)), CLEANING) for n, c in THIRD.items()]


def rows_of(job):
    (kind, name, settle, key, _, _), r = job
    return [dict(situation=name, measured=TESTS[kind], limit=k, live=c["live"], garbage=c["garbage"], app_cpu=c["app_cpu"], cpus=c["cpus"], score=c[key], cleaning=c["cleaning"])
            for k, c in steps(RESULTS / f"2027-01-01_{kind}-{name}-r{r}", settle).items()]


if __name__ == "__main__":
    with ProcessPoolExecutor() as pool:
        new = pd.DataFrame([x for p in pool.map(rows_of, [(j, r) for j in JOBS for r in (1, 2)]) for x in p])
    for _, name, _, _, more, most_cleaning in JOBS:
        w = new.situation == name
        q = new[w].groupby("limit")[["score", "cleaning"]].mean()
        bad = (q.score > q.score[q.index.max()] + more) | (q.cleaning > most_cleaning)
        small = max(q.index[bad], default=0)
        new.loc[w, ["too_small", "sweet_spot"]] = small, min(k for k in q.index if k > small)
    old = pd.read_csv(RESULTS / "2026-12-31_heap-need-refit/steps.csv").rename(columns={"version": "situation", "slow": "too_small", "sweet": "sweet_spot"})
    old = old[~(old.situation.str.endswith("app") & (old.cycles >= BUSY))]
    old["cpus"] = old.situation.map(DECEMBER_CPUS).fillna(2)
    old["app_cpu"] = old.cpus - old.free
    old["measured"] = np.where(old.situation.str.endswith("app"), "December, study apps", "December")
    columns = ["situation", "measured", "limit", "live", "garbage", "app_cpu", "cpus", "too_small", "sweet_spot"]
    d = pd.concat([old, new[new.limit > new.too_small]])[columns].astype({"too_small": int, "sweet_spot": int})
    d.round(4).to_csv(REPO / "ml/formula_tests.csv", index=False, lineterminator="\n")
    print(f"{len(d)} rows, {d.situation.nunique()} situations")
