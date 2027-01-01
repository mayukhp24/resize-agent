"""Make the training labels for every Java run of the dataset: ml/labels.csv, one row per measured second.

    python3 ml/labels.py

Label 1, heap_need_30s_mib: the highest heap need (ml/heap_need.py) over the next 30 s, seconds t+1 to t+30, if the pod keeps the CPUs it has at t.
  A resize is something the agent is told about, not something to forecast: right after one, it asks the model again with the new CPU limit.
Label 2, nonheap_30s_mib: the highest memory of the container outside the heap (mem_current - mem_shmem) over the same 30 s.

Labels are worked out afterwards, so they may use everything the run recorded. The GC log gives L only at a major cleanup and g only for the time
between two cleanups. In the session store those can be half a minute apart, so the value known at a second (dataset column gc_live_mib) can be far
behind the truth. The label therefore uses: L on a straight line between two major cleanups, g of the gap the second lies in. g and the app's CPU use are
averaged over 10 s, because single seconds are noisy and the formula was fitted on averages.

known_30s_mib is label 1 worked out from only what is known at t+30: what the ACI margin may learn from while running (ml/aci.py).
"""
import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "ml"))
sys.path.insert(0, str(REPO / "scripts/monitoring"))
from heap_need import need  # noqa: E402
from zgc_log import gc_log  # noqa: E402

AHEAD, SMOOTH = 30, 10


def java_rows():
    """All Java rows of the dataset (steady, mixed, and varied once those runs exist), all phases, in time order per run, with each run's setup."""
    d = pd.concat([pd.read_csv(REPO / f"dataset/{kind}/java.csv") for kind in ("steady", "mixed", "varied") if (REPO / f"dataset/{kind}/java.csv").exists()], ignore_index=True)
    runs = pd.read_csv(REPO / "dataset/runs.csv").set_index("run_id")
    d = d.join(runs[["kind", "app", "setup", "pod_size", "repeat", "source"]], on="run_id")
    return d.sort_values(["run_id", "time"], ignore_index=True)


def data_in_use(cycles, seconds, until=np.inf):
    """L at each second: a straight line between major cleanups, using only cleanups finished by `until`; flat before the first and after the last."""
    major = [c for c in cycles if "old_live" in c and "young_live" in c and c.get("done", np.inf) <= until]
    if not major:
        return np.full(len(seconds), np.nan)
    return np.interp(seconds, [c["start"] for c in major], [c["old_live"] + c["young_live"] for c in major])


def garbage_rate(cycles, seconds, until=np.inf):
    """g at each second: the garbage rate of the gap between two cleanups it lies in, using only cleanups finished by `until`."""
    done = [c for c in cycles if "done" in c and "end" in c and c["done"] <= until]
    gaps = [(a["end"], b["start"], (b["used_start"] - a["used_end"]) / (b["start"] - a["end"])) for a, b in zip(done, done[1:]) if b["start"] - a["end"] > 0.05]
    if not gaps:
        return np.full(len(seconds), np.nan)
    ends = np.array([g[1] for g in gaps])
    return np.array([g[2] for g in gaps])[np.minimum(np.searchsorted(ends, seconds), len(gaps) - 1)]


def smooth(x):
    return pd.Series(x).rolling(SMOOTH, min_periods=1).mean().to_numpy()


def one_run(job):
    run_id, source, d = job
    cycles = gc_log(REPO / source / "raw/gc.log.gz")
    sec = d.time.to_numpy(float)
    app_cpu = smooth((d.cpu_used_cores - d.gc_cpu_cores).to_numpy())
    limit, nonheap = d.cpu_limit_cores.to_numpy(), (d.mem_current_mib - d.mem_shmem_mib).to_numpy()
    live, garbage = data_in_use(cycles, sec), smooth(garbage_rate(cycles, sec))
    out = []
    for i in np.flatnonzero((d.phase == "measured").to_numpy()):
        w = slice(i + 1, i + 1 + AHEAD)
        if i + AHEAD >= len(sec) or sec[i + AHEAD] != sec[i] + AHEAD:
            continue        # the run ends within the next 30 s: no label
        until, back = sec[i + AHEAD], slice(max(0, i - SMOOTH), i + 1 + AHEAD)
        live_k = data_in_use(cycles, sec[w], until)
        garbage_k = smooth(garbage_rate(cycles, sec[back], until))[-AHEAD:]
        out.append((run_id, int(sec[i]), int(d.t.iloc[i]), round(float(need(live[w], garbage[w], app_cpu[w], limit[i]).max()), 1),
                    round(float(need(live_k, garbage_k, app_cpu[w], limit[i]).max()), 1), round(float(nonheap[w].max()), 1),
                    round(float(live[i]), 1), round(float(need(live[i], garbage[i], app_cpu[i], limit[i])), 1)))
    return out


if __name__ == "__main__":
    jobs = [(k, g.source.iloc[0], g.reset_index(drop=True)) for k, g in java_rows().groupby("run_id")]
    with ProcessPoolExecutor() as pool:
        rows = [r for part in pool.map(one_run, jobs) for r in part]
    with open(REPO / "ml/labels.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["run_id", "time", "t", "heap_need_30s_mib", "known_30s_mib", "nonheap_30s_mib", "true_live_mib", "true_need_mib"])
        w.writerows(rows)
    print(f"{len(rows)} rows from {len(jobs)} runs")
