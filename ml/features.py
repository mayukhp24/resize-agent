"""Make the model's inputs from the dataset's rows. Leakage rule (CLAUDE.md): the inputs at second t use only rows up to t; ml/test_leakage.py checks it.

Only what an agent next to the app can read once a second. Left out on purpose:
- clock speed, temperature, charger: they describe this laptop, and the model has to work on AWS too;
- latency and the load generator's counts: an agent doesn't have them (the request count comes from the app itself, app_requests);
- the app's name and the setup: the model has to work on apps it hasn't seen;
- what follows the heap limit in force (heap used and committed, container memory with the heap in it, cleanups per second, cleanup CPU): the runs only had two
  limits per pod size, and the agent will choose others (D-019: ZGC fills what it is allowed). all_columns=True adds them, only to show what they would change.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from heap_need import need  # noqa: E402

WINDOWS = (5, 10, 30, 60)


def now(d):
    """The values known at each second, one row per second of one run."""
    f = pd.DataFrame(index=d.index)
    f["cpu_limit"] = d.cpu_limit_cores
    f["live"] = d.gc_live_mib                                   # as known at t: from the last finished cleanup
    f["garbage"] = d.gc_garbage_mib_s.clip(lower=0)
    f["app_cpu"] = d.cpu_used_cores - d.gc_cpu_cores
    f["requests"] = d.app_requests.diff()
    f["throttled_ms"] = d.cpu_throttled_ms
    f["cpu_pressure_ms"] = d.cpu_pressure_ms
    f["nonheap"] = d.mem_current_mib - d.mem_shmem_mib
    f["anon"] = d.mem_anon_mib
    f["kernel"] = d.mem_kernel_mib
    f["jvm_nonheap"] = d.app_nonheap_used_mib
    f["threads"] = d.app_threads
    return f


def of_one_run(d, all_columns=False):
    """The inputs for each second of one run (its rows in time order)."""
    n = now(d)
    f = n.copy()
    g10, c10 = n.garbage.rolling(10, min_periods=1).mean(), n.app_cpu.rolling(10, min_periods=1).mean()
    f["need_now"] = need(n.live, g10, c10, n.cpu_limit)         # the formula on what is known now: also the "same as now" guess
    f["free_share"] = 1 - c10 / n.cpu_limit
    f["garbage_room"] = f.need_now - n.live
    f["since_cleanup"] = _since(d.gc_cycles > 0, d.time)        # how old L and g are
    f["since_major"] = _since(d.app_gc_major_cycles.diff() > 0, d.time)
    for name, x in {"live": n.live, "garbage": n.garbage, "app_cpu": n.app_cpu, "requests": n.requests, "nonheap": n.nonheap, "need_now": f.need_now}.items():
        for w in WINDOWS:
            r = x.rolling(w, min_periods=1)
            f[f"{name}_mean{w}"] = r.mean()
            if w in (30, 60):
                f[f"{name}_max{w}"], f[f"{name}_min{w}"] = r.max(), r.min()
        for w in (10, 30):
            f[f"{name}_change{w}"] = x.rolling(5, min_periods=1).mean() - x.rolling(5, min_periods=1).mean().shift(w)
    f["throttled_mean10"] = n.throttled_ms.rolling(10, min_periods=1).mean()
    f["cpu_per_request"] = f.app_cpu_mean30 / f.requests_mean30.clip(lower=1)
    f["garbage_per_request"] = f.garbage_mean30 / f.requests_mean30.clip(lower=1)
    f["requests_5_to_60"] = f.requests_mean5 / f.requests_mean60.clip(lower=1)     # is traffic above or below the last minute's?
    if all_columns:
        f["knob"], f["heap_peak"], f["heap_committed"] = d.knob_softmax_mib, d.app_heap_used_peak_mib, d.app_heap_committed_mib
        f["mem_current"], f["gc_cpu"], f["mem_limit"] = d.mem_current_mib, d.gc_cpu_cores, d.mem_limit_mib
        f["cleanups30"] = d.gc_cycles.rolling(30, min_periods=1).sum()
        f["heap_peak_max30"], f["heap_peak_min30"] = f.heap_peak.rolling(30, min_periods=1).max(), f.heap_peak.rolling(30, min_periods=1).min()
    return f


def _since(happened, time):
    """Seconds since something last happened, at most 120 (also before the first time)."""
    return (time - time.where(happened).ffill()).fillna(120).clip(upper=120)


def scale_free(f):
    """The heap model's inputs: only ratios, shares and times, no MiB, CPUs or requests as such. With absolute numbers the trees learned which app and pod
    size a row came from, which doesn't help on one they haven't seen (cross-validation, experiments/results/2026-12-31_ml-heap-need/summary.md)."""
    s = pd.DataFrame(index=f.index)
    s["room_share"], s["free_share"] = f.garbage_room / f.need_now, f.free_share
    s["app_cpu_share"], s["app_cpu_max_share"] = f.app_cpu_mean10 / f.cpu_limit, f.app_cpu_max60 / f.cpu_limit
    s["throttled_ms"], s["cpu_pressure_ms"] = f.throttled_mean10, f.cpu_pressure_ms       # ms in each second, so a share of time
    s["since_cleanup"], s["since_major"] = f.since_cleanup, f.since_major
    s["need_max30_to_now"], s["need_max60_to_now"] = f.need_now_max30 / f.need_now, f.need_now_max60 / f.need_now
    for name in ("live", "garbage", "app_cpu", "requests", "need_now"):       # each against its own average of the last minute
        usual = f[f"{name}_mean60"].clip(lower=1e-3)
        for c in ("mean5", "mean10", "mean30", "max30", "min30", "max60", "min60", "change10", "change30"):
            s[f"{name}_{c}_rel"] = f[f"{name}_{c}"] / usual
    return s


def table(rows, all_columns=False):
    """Inputs for every row of every run. Each run on its own: nothing carries over from one run to the next."""
    return pd.concat([of_one_run(g, all_columns) for _, g in rows.groupby("run_id")]).loc[rows.index].astype(float)
