"""Compare what Prometheus stored with the kernel's own cgroup files. Called by run.sh after the 10 minutes.

Writes prometheus.csv (every stored sample of the test pod) and summary.md, and prints PASS/FAIL lines.
"""
import csv
import json
import subprocess
import sys
from bisect import bisect_right
from pathlib import Path
from statistics import mean, median
from urllib.parse import quote

out, pod, start, end = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
MIB = 1048576
WINDOW, SETTLE = 10, 5      # compare over 10 s windows, from 5 s after each change
TOLERANCE = 0.02            # agreed before the run: CPU and memory within 2% ...
CPU_FLOOR = 0.01            # ... or within 0.01 CPUs, for windows in which the pod does almost nothing
MEM_FLOOR = 1.0             # ... or within 1 MiB. Added after the first run (2026-12-16): the kernel's count moves in steps of about
                            # 0.25 MiB, which is already 3% of an idle 8 MiB pod


def stored(metric, selector):
    """Every raw sample Prometheus stored, with the time it was stored under: [(time, value), ...]"""
    query = f"{metric}{{{selector}}}[{end - start + 10}s]"
    path = f"/api/v1/namespaces/monitoring/services/prometheus:9090/proxy/api/v1/query?query={quote(query)}&time={end + 2}"
    result = json.loads(subprocess.check_output(["kubectl", "get", "--raw", path]))["data"]["result"]
    if len(result) != 1:
        sys.exit(f"expected one series for {query}, got {len(result)}")
    return [(float(t), float(v)) for t, v in result[0]["values"]]


POD = f'namespace="default",pod="{pod}",container="go"'
SERIES = {
    "cpu": "container_cpu_usage_seconds_total",
    "throttled": "container_cpu_cfs_throttled_periods_total",
    "memory": "container_memory_usage_bytes",
    "anon": "container_memory_rss",
    "memory_limit": "container_spec_memory_limit_bytes",
    "cpu_quota": "container_spec_cpu_quota",
}
prom = {name: stored(metric, POD) for name, metric in SERIES.items()}
with open(out / "prometheus.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["metric", "time", "value"])
    for name, metric in SERIES.items():
        w.writerows([metric, f"{t:.3f}", f"{v:.15g}"] for t, v in prom[name])

with open(out / "cgroup.csv") as f:
    rows = [{k: float(v) if v else None for k, v in r.items()} for r in csv.DictReader(f)]
kernel = {
    "cpu": [(r["time"], r["cpu_usage_us_total"] / 1e6) for r in rows],
    "throttled": [(r["time"], r["cpu_throttled_periods_total"]) for r in rows],
    "memory": [(r["time"], r["memory_current_bytes"]) for r in rows],
    "anon": [(r["time"], r["memory_anon_bytes"]) for r in rows],
    "memory_limit": [(r["time"], r["memory_limit_bytes"]) for r in rows],
}
with open(out / "events.csv") as f:
    events = [(float(r["time"]), r["event"]) for r in csv.DictReader(f)]


def at(series, t):
    """Value of a running total at time t, on the straight line between the two samples around it."""
    i = min(max(bisect_right(series, (t, float("inf"))), 1), len(series) - 1)
    (t0, v0), (t1, v1) = series[i - 1], series[i]
    return v0 + (v1 - v0) * (t - t0) / (t1 - t0)


def average(series, t0, t1):
    return mean(v for t, v in series if t0 <= t < t1)


def change_times(series):
    return [(t, v) for (_, old), (t, v) in zip(series, series[1:]) if v != old]


# 1. Is there a fresh reading every second? "up" has one entry per scrape, stamped with the scrape's start.
scrapes = [s for s in stored("up", 'job="cadvisor"') if start <= s[0] < end]
took = dict(stored("scrape_duration_seconds", 'job="cadvisor"'))
readings = [t for t, _ in prom["cpu"]]
used = [readings[bisect_right(readings, t + took.get(t, 0)) - 1] for t, _ in scrapes]
ages = [max(0.0, t - r) for (t, _), r in zip(scrapes, used)]
fresh = sum(b > a for a, b in zip(used, used[1:])) + 1
scrape_gap = max(b[0] - a[0] for a, b in zip(scrapes, scrapes[1:]))
failed = sum(v != 1 for _, v in scrapes)
kernel_times = [r["time"] for r in rows if start <= r["time"] < end]
kernel_gap = max(b - a for a, b in zip(kernel_times, kernel_times[1:]))

# 2. Are the numbers right? Windows of 10 s inside each step.
windows = []
for (t0, name), (t1, _) in zip(events, events[1:]):
    t = t0 + SETTLE
    while t + WINDOW <= t1:
        cores = [(at(s["cpu"], t + WINDOW) - at(s["cpu"], t)) / WINDOW for s in (kernel, prom)]
        mem = [average(s["memory"], t, t + WINDOW) / MIB for s in (kernel, prom)]
        anon = [average(s["anon"], t, t + WINDOW) / MIB for s in (kernel, prom)]
        windows.append(dict(step=name, cores=cores, mem=mem, anon=anon))
        t += WINDOW


def off(pair):
    return abs(pair[1] - pair[0]) / pair[0] if pair[0] else 0.0


lines = [f"{end - start} s of a busy pod, {len(scrapes)} scrapes. Kernel = cgroup files read once a second; Prometheus = what cAdvisor "
         f"reported and Prometheus stored. Averages over the {WINDOW} s windows inside each step, from {SETTLE} s after the change.", "",
         "| Step | CPUs used, kernel | CPUs used, Prometheus | Memory, kernel (MiB) | Memory, Prometheus (MiB) |", "|---|---|---|---|---|"]
for step in dict.fromkeys(w["step"] for w in windows):
    ws = [w for w in windows if w["step"] == step]
    col = lambda key, i: mean(w[key][i] for w in ws)
    lines.append(f"| {step} | {col('cores', 0):.3f} | {col('cores', 1):.3f} | {col('mem', 0):.1f} | {col('mem', 1):.1f} |")

cpu_ok = [abs(w["cores"][1] - w["cores"][0]) <= max(TOLERANCE * w["cores"][0], CPU_FLOOR) for w in windows]
busy = [off(w["cores"]) for w in windows if w["cores"][0] * TOLERANCE >= CPU_FLOOR]
mem_off, anon_off = [off(w["mem"]) for w in windows], [off(w["anon"]) for w in windows]
close = lambda pair: abs(pair[1] - pair[0]) <= max(TOLERANCE * pair[0], MEM_FLOOR)
mem_ok, anon_ok = [close(w["mem"]) for w in windows], [close(w["anon"]) for w in windows]
mem_big = [off(w["mem"]) for w in windows if w["mem"][0] * TOLERANCE >= MEM_FLOOR]
throttled = [at(s["throttled"], end) - at(s["throttled"], start) for s in (kernel, prom)]

# 3. How late does Prometheus see a new limit? The kernel's file is read once a second, so this is right to about 1 s.
delays = []
for t, v in change_times(kernel["memory_limit"]):
    seen = [tp for tp, vp in change_times(prom["memory_limit"]) if vp == v and tp >= t - 1]
    delays.append(seen[0] - t if seen else float("inf"))

lines += ["", f"- Reading age when scraped: median {median(ages):.2f} s, highest {max(ages):.2f} s",
          f"- Scrapes: longest gap {scrape_gap:.2f} s, {failed} failed; cgroup sampler: longest gap {kernel_gap:.2f} s",
          f"- Largest difference in any window: CPU {100 * max(busy):.2f}% (windows with real load), memory {100 * max(mem_big):.2f}% "
          f"(windows above {MEM_FLOOR / TOLERANCE:.0f} MiB; {100 * max(mem_off):.2f}% in all), anonymous memory {100 * max(anon_off):.2f}%",
          f"- Throttled periods in total: kernel {throttled[0]:.0f}, Prometheus {throttled[1]:.0f}",
          "- New memory limit seen by Prometheus after: " + ", ".join(f"{d:.1f} s" for d in delays) + " (compared with the once-a-second cgroup reading)"]

# What the kubelet's built-in cAdvisor would have given, asked once a second before the run.
with open(out / "kubelet_cadvisor.csv") as f:
    kubelet = [(float(r["asked"]), float(r["read"])) for r in csv.DictReader(f)]
distinct = sorted({r for _, r in kubelet})
k_gaps = [b - a for a, b in zip(distinct, distinct[1:])]
lines.append(f"- For comparison, the kubelet's built-in cAdvisor, asked {len(kubelet)} times, once a second: {len(distinct)} different readings, "
             f"{min(k_gaps):.1f} to {max(k_gaps):.1f} s apart, up to {max(a - r for a, r in kubelet):.1f} s old")

lines += ["", "**Cost of the monitoring itself**, read from its own cgroup files during the same run", "",
          "| Pod | CPUs, average | Memory, highest (MiB) | of which the program's own (anon, MiB) |", "|---|---|---|---|"]
total = [0.0, 0.0, 0.0]
for path in sorted(out.glob("cost_*.csv")):
    with open(path) as f:
        c = [r for r in csv.DictReader(f) if start <= float(r["time"]) < end]
    cost = [(int(c[-1]["cpu_usage_us_total"]) - int(c[0]["cpu_usage_us_total"])) / 1e6 / (float(c[-1]["time"]) - float(c[0]["time"])),
            max(int(r["memory_current_bytes"]) for r in c) / MIB, max(int(r["memory_anon_bytes"]) for r in c) / MIB]
    total = [a + b for a, b in zip(total, cost)]
    lines.append(f"| {path.stem.removeprefix('cost_')} | {cost[0]:.3f} | {cost[1]:.0f} | {cost[2]:.0f} |")
lines += [f"| **all** | {total[0]:.3f} | {total[1]:.0f} | {total[2]:.0f} |", ""]

checks = [
    ("No second is missing in Prometheus: no failed scrape, and never more than 1.5 s between two",
     failed == 0 and scrape_gap <= 1.5 and len(scrapes) >= end - start - 1),
    ("No second is missing in the cgroup sampler", kernel_gap <= 1.5 and len(kernel_times) >= end - start - 1),
    (f"Every scrape found a new reading, not an old one again ({fresh} of {len(scrapes)})", fresh == len(scrapes)),
    ("No reading is more than 1 s old when it is stored", max(ages) <= 1.0),
    (f"CPU use agrees within 2% (or 0.01 CPUs) in every window ({sum(cpu_ok)} of {len(cpu_ok)})", all(cpu_ok)),
    (f"Memory use agrees within 2% (or 1 MiB) in every window ({sum(mem_ok)} of {len(mem_ok)})", all(mem_ok)),
    (f"Anonymous memory agrees within 2% (or 1 MiB) in every window ({sum(anon_ok)} of {len(anon_ok)})", all(anon_ok)),
    ("Throttled periods agree within 2% over the run", off(throttled) <= TOLERANCE),
    ("Prometheus saw all four resizes", len(delays) == 4 and max(delays) < float("inf")),
]
lines += [f"- {'PASS' if passed else 'FAIL'}: {text}" for text, passed in checks]
(out / "summary.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
sys.exit(0 if all(passed for _, passed in checks) else 1)
