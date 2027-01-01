"""Correct the heap need formula (D-028) after confirm_apps.py found it too low on the study's keyword app. Writes summary.md.

    python3 scripts/checks/java-heap-need/correct.py OUT_FOLDER      needs numpy and pandas (ml/requirements.txt)

All 19 situations so far: the 14 of refit.py and the 5 of 2027-01-01_heapneed-*. The correction was chosen on them, so this is a fit, not a test. The test is
confirm_apps2.py, on new runs. Same rule for right as before: above the largest limit that was slow, at most 25% above the sweet spot.
1. Why it failed: for each step of the new runs, the time between two cleanups and whether cleanups ran without a break.
2. T: the values that are right for each situation with at least 1 CPU, everything else as in refit.py.
3. The share of the free CPU for the two situations below 1 CPU: the values that are right, next to the 1% that is used.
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
from confirm_apps import SLOWER_MS, steps  # noqa: E402
from make_heapneed import CASES  # noqa: E402

RESULTS, BUSY = REPO / "experiments/results", 10
TS, XS = np.arange(0, 1, 0.01), np.arange(0.2, 12, 0.01)
limit = lambda L, g, S, t, x: H.to_limit(L + g * np.maximum(t, (H.C0 + H.C1 * L) / (x / 100 * S)))


def new_steps(job):
    name, r = job
    return [dict(version=name, limit=k, live=c["live"], garbage=c["garbage"], free=max(c["cpus"] - c["app_cpu"], H.S_FLOOR * c["cpus"]), cycles=c["cycles"], p99=c["p99"],
                 cpus=c["cpus"]) for k, c in steps(RESULTS / f"2027-01-01_heapneed-{name}-r{r}").items()]


def span(ok, values, unit):
    return "none" if not ok.any() else f"{values[ok].min():.2f} to {values[ok].max():.2f}{unit}" if ok.sum() < len(values) and not ok[-1] else f"{values[ok].min():.2f}{unit} or more"


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor() as pool:
        new = pd.DataFrame([x for p in pool.map(new_steps, [(n, r) for n in CASES for r in (1, 2)]) for x in p])
    p99 = new.groupby(["version", "limit"]).p99.mean()
    for v in CASES:
        q = p99[v]
        slow = max(q.index[q > q[q.index.max()] + SLOWER_MS], default=0)
        new.loc[new.version == v, ["slow", "sweet"]] = slow, min(k for k in q.index if k > slow)
    old = pd.read_csv(RESULTS / "2026-12-31_heap-need-refit/steps.csv").assign(cpus=2.0)
    old = old[~(old.version.str.endswith("app") & (old.cycles >= BUSY))]     # as refit.py: steps where ZGC ran without a break say nothing about the need
    d = pd.concat([old, new[new.limit > new.slow]])
    groups = {v: g for v, g in d.groupby("version", sort=False)}
    right = lambda g, a: (a > g.slow.iloc[0]) & (a <= 1.25 * g.sweet.iloc[0])
    ask = lambda g, t, x: np.array([limit(g.live, g.garbage, g.free, a, b).median() for a, b in zip(*np.broadcast_arrays(t, x))])

    lines = ["# The heap need formula, corrected after its test failed", "", "A fit, not a test: the correction was chosen on these runs (`correct.py`). The test is `confirm_apps2.py`, on new runs.", "",
             "## Why the formula of D-026 asked for too little", "",
             "At a heap limit that is a little too small, the keyword app's cleanups don't get a bit more frequent, they jump: ZGC starts the next one as soon as the last one ends.",
             "D-026 only asked whether cleanups take too much CPU. With little data in use one cleanup is so cheap that the formula allowed more of them per second than ZGC can keep up with.", "",
             "| Situation | Smallest fast limit | Cleanups per second there | Largest slow limit | Cleanups per second there |", "|---|---|---|---|---|"]
    for v in CASES:
        g = new[new.version == v]
        n = g.groupby("limit").cycles.mean()
        slow, sweet = g.slow.iloc[0], g.sweet.iloc[0]
        lines.append(f"| {v} | {sweet:.0f} MiB | {n[sweet]:.1f} | {f'{slow:.0f} MiB' if slow else 'none'} | {f'{n[slow]:.1f}' if slow else ''} |")
    lines += ["", "## The corrected formula on all 19", "", f"`heap need = L + g x max(T, cost / (x x S))` with T = {H.T} s, x = {100 * H.X:.2f}% (unchanged), and x = {100 * H.X_SMALL:.0f}% for pods with less than 1 CPU.", "",
              "| Situation | Data in use | Garbage | CPU left free | Slow at | Sweet spot | Most allowed | D-026 | Right? | Corrected | Right? | T that would be right | x that would be right |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    hits, t_ok = [0, 0], np.ones(len(TS), bool)
    for v, g in groups.items():
        small = g.cpus.iloc[0] < 1
        x = 100 * (H.X_SMALL if small else H.X)
        before, after = limit(g.live, g.garbage, g.free, 0, 100 * H.X).median(), limit(g.live, g.garbage, g.free, H.T, x).median()
        ts, xs = right(g, ask(g, TS, x)), right(g, ask(g, H.T, XS))
        if not small:
            t_ok &= ts
        hits = [hits[0] + bool(right(g, before)), hits[1] + bool(right(g, after))]
        yes = lambda a: "yes" if right(g, a) else "NO"
        lines.append(f"| {v}{' (new)' if v in CASES else ''} | {g.live.median():.0f} MiB | {g.garbage.median():.0f} MiB/s | {g.free.median():.2f} CPUs | {g.slow.iloc[0]:.0f} | {g.sweet.iloc[0]:.0f} | {1.25 * g.sweet.iloc[0]:.0f} | "
                     f"{before:.0f} MiB | {yes(before)} | {after:.0f} MiB | {yes(after)} | {span(ts, TS, ' s')} | {span(xs, XS, '%')} |")
    lines += ["", f"Right: D-026 {hits[0]} of {len(groups)}, corrected **{hits[1]} of {len(groups)}**. T = {span(t_ok, TS, ' s')} is right for all {sum(g.cpus.iloc[0] >= 1 for g in groups.values())} situations with at least 1 CPU."]
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
