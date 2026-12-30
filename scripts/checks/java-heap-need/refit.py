"""Fit the heap need formula again, on all 14 heap limit tests: the 12 versions of 2026-12-17 and the study's two Java apps (pilot k runs, 2026-12-18).

    python3 scripts/checks/java-heap-need/refit.py OUT_FOLDER      needs numpy and pandas (ml/requirements.txt)

All these runs were known when the new formula was chosen, so this is a fit, not a test. The test is confirm_apps.py, on new runs.
New formula: heap need = L + g x (C0 + C1 x L) / (x x S), limit = (need + GAP) / (1 - SHARE); L, g and S as in D-020.
1. Cost of one cleanup: for each version the slope of cleanup CPU against cleanups per second, over the steps with fewer than 10 cleanups a second (above that
   ZGC runs without a break and gets only the CPU that is left). C0 and C1: a straight line through the 14 slopes against L.
2. GAP and SHARE: a straight line through how far below the limit cleanups start (session store left out: its cleanups there are timed, not forced by a full heap).
3. x: the middle of the values that are right for all 14 versions. Right, as in D-020: above the largest limit that was slow, at most 25% above the sweet spot.
4. Leave one out: steps 1 and 3 without a version, then the answer for that version.
"""
import contextlib
import csv
import io
import runpy
import shutil
import sys
import tempfile
import tomllib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import median

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts/monitoring"))
from zgc_log import gc_log  # noqa: E402

RESULTS, BUSY, GRID = REPO / "experiments/results", 10, np.arange(1, 8, 0.01)


def versions_of(folder):
    """One row per version, limit and round, through summarize.py. It writes summary.md, so it works on a copy."""
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(shutil.copytree(RESULTS / folder, Path(tmp) / folder))
        sys.argv = ["summarize.py", str(d)]
        with contextlib.redirect_stdout(io.StringIO()):
            s = runpy.run_path(str(REPO / "scripts/checks/java-heap-need/summarize.py"), run_name="summarize")
        rows = []
        for w in csv.DictReader(open(d / "windows.csv")):
            v, r, limit, start, end = w["version"], int(w["round"]), int(w["limit_mib"]), int(w["start"]), int(w["end"])
            cg = [x for x in csv.DictReader(open(d / f"{v}_round{r}_cgroup.csv")) if start <= float(x["time"]) <= end]
            c = s["cells"][v, limit, r]
            pod = (int(cg[-1]["cpu_usage_us_total"]) - int(cg[0]["cpu_usage_us_total"])) / 1e6 / (float(cg[-1]["time"]) - float(cg[0]["time"]))
            again = folder.endswith("confirm") and v == "base"
            rows.append(dict(version=v + " (again)" * again, limit=limit, live=c["live"], garbage=c["garbage"], free=c["cpus"] - pod + c["gc_cpu"], gc_cpu=c["gc_cpu"],
                             cycles=c["cycles"], starts_at=c["trigger"] * limit, slow=s["truth"][v][0] or 0, sweet=s["truth"][v][1]))
        return rows


def app_steps(app):
    """The same for a k run of the pilot: the last 30 s of each 45 s step. Slow and sweet spot: summarize.py's rule on the steps' median p99."""
    d = RESULTS / f"2026-12-18_pilot-k-{app}-java"
    df, cfg = pd.read_csv(d / "run.csv"), tomllib.loads((d / "config.toml").read_text())
    m, cycles, rows = df[df.phase == "measured"], gc_log(d / "raw/gc.log.gz"), []
    t0 = int(m.time.iloc[0] - m.t.iloc[0])
    for i, limit in enumerate([1024] + [int(e["knob"].removesuffix("Mi")) for e in cfg["event"]]):
        a, b = i * 45 + 15, i * 45 + 45
        w, g = m[(m.t > a) & (m.t <= b)], [c for c in cycles if t0 + a <= c["start"] < t0 + b]
        gaps = [(y["used_start"] - x["used_end"], y["start"] - x["end"]) for x, y in zip(g, g[1:]) if y["start"] > x["end"]]
        rows.append(dict(version=f"{app} app", limit=limit, live=w.gc_live_mib.median(), garbage=sum(p for p, _ in gaps) / sum(q for _, q in gaps),
                         free=2 - (w.cpu_used_cores - w.gc_cpu_cores).mean(), gc_cpu=w.gc_cpu_cores.mean(), cycles=len(g) / 30, starts_at=median(c["heap_start"] for c in g),
                         p99=w.lat_p99_ms.median()))
    p99 = pd.DataFrame(rows).groupby("limit").p99.mean()
    slow = max(p99.index[p99 > p99[p99.index.max()] + 2], default=0)
    return [{k: v for k, v in r.items() if k != "p99"} | dict(slow=slow, sweet=min(x for x in p99.index if x > slow)) for r in rows]


def fit_cost(d):
    live, cost = zip(*((g.live.median(), np.polyfit(g.cycles, g.gc_cpu, 1)[0]) for _, g in d[d.cycles < BUSY].groupby("version")))
    c1, c0 = np.polyfit(live, cost, 1)
    return c0, c1


def answers(g, need, to_limit):
    """The limit for each x of the grid: median over the version's steps that weren't saturated."""
    g = g[g.cycles < BUSY] if g.version.iloc[0].endswith("app") else g
    return np.array([to_limit(need(g.live, g.garbage, g.free, x / 100).median()) for x in GRID])


def right(g, limit):
    return (limit > g.slow.iloc[0]) & (limit <= 1.25 * g.sweet.iloc[0])


def fits_all(groups, need, to_limit):
    ok = np.all([right(g, answers(g, need, to_limit)) for g in groups], axis=0)
    return GRID[ok]


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor() as pool:
        parts = [*pool.map(versions_of, ("2026-12-17_java-heap-need", "2026-12-17_java-heap-need-confirm", "2026-12-17_java-heap-need-decide")),
                 *pool.map(app_steps, ("keywords", "sessions"))]
    d = pd.DataFrame([r for p in parts for r in p])
    d.round(4).to_csv(out / "steps.csv", index=False)
    groups = {v: g for v, g in d.groupby("version", sort=False)}
    c0, c1 = fit_cost(d)
    forced = d[(d.cycles < BUSY) & (d.version != "sessions app")]
    share, gap = np.polyfit(forced.limit, forced.limit - forced.starts_at, 1)
    new = lambda a, b: (lambda L, g, S, x: L + g * (a + b * L) / (x * S))
    limit = lambda n: (n + gap) / (1 - share)
    old_all = fits_all(groups.values(), lambda L, g, S, x: L * (1 + g * 29.6e-6 / (x * S)), lambda n: n / 0.9)
    all_x = fits_all(groups.values(), new(c0, c1), limit)
    x = all_x[len(all_x) // 2]
    lines = ["# The heap need formula, fitted again on all 14 heap limit tests", "", "A fit, not a test: every run here was known when the formula was chosen (`refit.py`). The test is `confirm_apps.py`.", "",
             f"- D-020's formula: {'x = %.2f to %.2f%% fits all 14' % (old_all[0], old_all[-1]) if len(old_all) else 'no value of x fits all 14'}.",
             f"- One cleanup costs **{1e3 * c0:.2f} ms + {1e6 * c1:.1f} µs for each MiB of data in use**. D-020 had no fixed part; the keyword finder has little data in use, so the fixed part matters there.",
             f"- ZGC starts a cleanup **{gap:.1f} MiB + {100 * share:.2f}% of the limit** before the heap is full. D-020 used 10% of the limit, too little for small heaps.",
             f"- **x = {x:.2f}%**, the middle of {all_x[0]:.2f} to {all_x[-1]:.2f}%, the values that fit all 14.", "",
             "Left out: the answer when the version itself isn't used to choose the cost or x.", "",
             "| Version | Data in use | Garbage | CPU left free | Slow at | Sweet spot | Most allowed | New formula | Right? | Left out | Right? |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    hits = 0
    for v, g in groups.items():
        rest = d[d.version != v]
        a, b = fit_cost(rest)
        ok = fits_all([h for u, h in groups.items() if u != v], new(a, b), limit)
        at = lambda need, q: answers(g, need, limit)[np.argmin(np.abs(GRID - q))]
        full, left = at(new(c0, c1), x), at(new(a, b), ok[len(ok) // 2])
        hits += right(g, left)
        lines.append(f"| {v} | {g.live.median():.0f} MiB | {g.garbage.median():.0f} MiB/s | {g.free.median():.2f} CPUs | {g.slow.iloc[0]:.0f} | {g.sweet.iloc[0]:.0f} | {1.25 * g.sweet.iloc[0]:.0f} | "
                     f"{full:.0f} MiB | {'yes' if right(g, full) else 'NO'} | {left:.0f} MiB | {'yes' if right(g, left) else 'NO'} |")
    lines += ["", f"**Left out, {hits} of {len(groups)} are right.** The session store was fast at every limit tried, so only \"not too much\" is checked there."]
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
