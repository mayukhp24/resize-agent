"""The heap need formula of D-028 on all 25 heap limit tests. Writes summary.md.

    python3 scripts/checks/java-heap-need/correct.py OUT_FOLDER      needs numpy and pandas (ml/requirements.txt)

The 14 tests behind D-026 (refit.py), the 5 situations of 2027-01-01_heapneed-* that D-026 failed, and the 6 of 2027-01-01_heapneed2-*. The formula was chosen on the first 19,
so this is a fit, not a test. Each situation is judged by the rule fixed for its own run: right = above the largest slow limit, at most 25% above the sweet spot.
Left out: T and x are chosen again without the situation (the pairs that are right most often in the other 24), then the median of what those pairs answer for it.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[3]
for p in ("scripts/checks/java-heap-need", "scripts/run", "ml"):
    sys.path.insert(0, str(REPO / p))
import heap_need as H  # noqa: E402
import make_heapneed as first  # noqa: E402
import make_heapneed2 as second  # noqa: E402
from confirm_apps import SLOWER_MS, steps  # noqa: E402
from confirm_apps2 import MORE_FROZEN  # noqa: E402

RESULTS, BUSY = REPO / "experiments/results", 10
TS, XS = np.arange(0, 0.31, 0.01), np.arange(0.02, 0.0601, 0.0005)
small = lambda name: second.CASES[name][0].endswith("m")
# folder name, situation, seconds after a change that don't count, what "fast" is judged by and how much more is still fast
JOBS = [("heapneed", n, 15, "p99", SLOWER_MS) for n in first.CASES] + \
       [("heapneed2", n, 30 if small(n) else 15, *(("frozen", MORE_FROZEN) if small(n) else ("p99", SLOWER_MS))) for n in second.CASES]


def new_steps(job):
    (kind, name, settle, key, _), r = job
    return [dict(version=name, limit=k, live=c["live"], garbage=c["garbage"], free=max(c["cpus"] - c["app_cpu"], H.S_FLOOR * c["cpus"]), cycles=c["cycles"], score=c[key])
            for k, c in steps(RESULTS / f"2027-01-01_{kind}-{name}-r{r}", settle).items()]


def answer(g, t, x):
    """The formula's heap limit for a situation: the median over its steps that say something about the need."""
    return float(np.median(H.to_limit(g.live + g.garbage * np.maximum(t, (H.C0 + H.C1 * g.live) / (x * g.free)))))


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor() as pool:
        new = pd.DataFrame([x for p in pool.map(new_steps, [(j, r) for j in JOBS for r in (1, 2)]) for x in p])
    for _, v, _, _, more in JOBS:
        q = new[new.version == v].groupby("limit").score.mean()
        slow = max(q.index[q > q[q.index.max()] + more], default=0)
        new.loc[new.version == v, ["slow", "sweet"]] = slow, min(k for k in q.index if k > slow)
    old = pd.read_csv(RESULTS / "2026-12-31_heap-need-refit/steps.csv")
    old = old[~(old.version.str.endswith("app") & (old.cycles >= BUSY))]     # as refit.py: steps where ZGC ran without a break say nothing about the need
    groups = {v: g for v, g in pd.concat([old, new[new.limit > new.slow]]).groupby("version", sort=False)}
    bounds = {v: (g.slow.iloc[0], 1.25 * g.sweet.iloc[0]) for v, g in groups.items()}
    right = lambda v, a: bounds[v][0] < a <= bounds[v][1]
    how = lambda v, a: "yes" if right(v, a) else f"**{'too low' if a <= bounds[v][0] else 'too high'}**"
    grid = {v: np.array([[answer(g, t, x) for x in XS] for t in TS]) for v, g in groups.items()}
    ok = {v: (a > bounds[v][0]) & (a <= bounds[v][1]) for v, a in grid.items()}

    lines = ["# The heap need formula on all 25 situations measured", "", "A fit, not a test: the formula was chosen on the first 19 (`correct.py`). Its own test, the last 6, it failed (`2027-01-01_heapneed2/summary.md`).", "",
             f"`heap need = L + g x max(T, cost / (x x S))` with T = {H.T} s and x = {100 * H.X:.2f}%. D-026 is the same without T.", "",
             "| Situation | Measured | Data in use | Garbage | CPU left free | Slow at | Sweet spot | Most allowed | D-026 | Right? | D-028 | Right? | Left out | Right? |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    hits = np.zeros(3, int)
    when = {n: "1 Jan, afternoon" for n in first.CASES} | {n: "1 Jan, evening" for n in second.CASES}
    for v, g in groups.items():
        rest = sum(ok[u].astype(int) for u in groups if u != v)
        a = answer(g, 0, H.X), answer(g, H.T, H.X), float(np.median(grid[v][rest == rest.max()]))
        hits += [right(v, x) for x in a]
        lines.append(f"| {v} | {when.get(v, 'December')} | {g.live.median():.0f} MiB | {g.garbage.median():.0f} MiB/s | {g.free.median():.2f} CPUs | {f'{bounds[v][0]:.0f}' if bounds[v][0] else 'none'} | {g.sweet.iloc[0]:.0f} | {bounds[v][1]:.0f} | "
                     + " | ".join(f"{x:.0f} MiB | {how(v, x)}" for x in a) + " |")
    n = len(groups)
    lines += ["", f"Right: D-026 {hits[0]} of {n}, **D-028 {hits[1]} of {n}**, D-028 with the situation left out {hits[2]} of {n}."]
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
