"""Work out the results of the load generator check from the files run.sh wrote. Writes summary.md and prints PASS/FAIL lines.

The limits below were set after short tries by hand and before the recorded run.
"""
import csv
import gzip
import re
import sys
from collections import Counter
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).parents[2] / "loadgen"))
from per_second import percentile, read_log  # noqa: E402

out = Path(sys.argv[1])
RATE_OFF = 0.01         # agreed with Mayukh before the work began: the rate within 1% overall ...
SECOND_OFF = 2          # ... and in every single second within 2 requests or 1%, whichever is larger
LATENCY_OFF = 0.05      # p99 after a freeze within 5% of the arithmetic
WORK_OFF = 0.02         # agreed with Mayukh before the work began: a busy pod's work within 2%
WARMUP = 10_000_000     # microseconds; wrk2's own report leaves out the first 10 s, so we do too
lines, checks = [], []
ms = lambda values, p: percentile(values, p) / 1000


def report(name):
    """Percentiles from wrk2's own printed report, in ms: corrected first, then uncorrected."""
    unit = {"us": 0.001, "ms": 1, "s": 1000, "m": 60000}
    found = re.findall(r"^ *([\d.]+)% +([\d.]+)(us|ms|s|m)\s*$", (out / f"{name}.txt").read_text(), re.M)
    values = [(float(p), float(v) * unit[u]) for p, v, u in found]
    half = len(values) // 2
    return dict(values[:half]), dict(values[half:])


def measured(log):
    start = log[0][0] + WARMUP
    return [r for r in log if r[0] >= start and r[2]]


def arrivals(name):
    """The server's own list, without the start and the end, where a second isn't full."""
    with gzip.open(out / f"{name}_arrivals.txt.gz", "rt") as f:
        times = sorted(map(int, f))
    return times, [t for t in times if times[0] + 2_000_000 <= t < times[0] + 39_000_000]


def longest_gap(times):
    """Longest time between two requests, in ms."""
    return max(b - a for a, b in zip(times, times[1:])) / 1000


rates = sorted(int(p.stem.split("_")[1]) for p in out.glob("rate_*_1s.csv"))
if rates:
    lines += ["## 1. Rate", "", "What the server counted itself, over 37 s from 2 s after the start. Latency: wrk2's corrected latency from 10 s on.", "",
              "| Asked for (requests/s) | Server counted | Difference | Fewest and most in one second | Longest gap between two | Latency p50 | Latency p99 | of which sent late, p99 | wrk2's own CPU use |",
              "|---|---|---|---|---|---|---|---|---|"]
    ok_rate, ok_second, ok_all, ok_count, ok_report = [], [], [], [], []
    for rate in rates:
        name = f"rate_{rate}"
        everything, middle = arrivals(name)
        t0 = everything[0] + 2_000_000
        counted = len(middle) / 37
        seconds = Counter((t - t0) // 1_000_000 for t in middle)
        low, high = min(seconds[i] for i in range(37)), max(seconds[i] for i in range(37))
        log = read_log(out / f"{name}_requests.csv.gz")
        m = measured(log)
        latency, late = sorted(d - due for due, _, d, _ in m), sorted(s - due for due, s, _, _ in m)
        user, system, elapsed = map(float, re.search(r"wrk2 itself: ([\d.]+) s user, ([\d.]+) s system, ([\d.]+) s", (out / f"{name}.txt").read_text()).groups())
        lines.append(f"| {rate} | {counted:.2f} | {100 * (counted / rate - 1):+.2f}% | {low}, {high} | {longest_gap(middle):.1f} ms | {ms(latency, 50):.2f} ms | "
                     f"{ms(latency, 99):.2f} ms | {ms(late, 99):.2f} ms | {(user + system) / elapsed:.3f} CPUs |")
        allowed = max(SECOND_OFF, RATE_OFF * rate)
        ok_rate.append(abs(counted / rate - 1) <= RATE_OFF)
        ok_second.append(rate - allowed <= low and high <= rate + allowed)
        # A request that was due just before the load stopped may still be on its way.
        ok_all.append(all(r[3] == 200 for r in log if r[0] < log[-1][0] - 100_000))
        ok_count.append(sum(r[1] > 0 for r in log) == len(everything))
        ok_report.append(abs(report(name)[0][99.0] - ms(latency, 99)) <= 0.1)
    lines.append("")
    checks += [
        ("The server gets the rate we ask for, within 1%, at " + ", ".join(map(str, rates)) + " requests per second", all(ok_rate)),
        ("Also in every single second (within 2 requests or 1%)", all(ok_second)),
        ("Every request was answered with status 200", all(ok_all)),
        ("The request log has exactly as many sent requests as the server counted", all(ok_count)),
        ("The p99 from the request log is the p99 wrk2 prints, within 0.1 ms", all(ok_report)),
    ]
    lines += ["What our fixes change: the longest time without any request, at the server.", "",
              "| Requests/s, connections | Even would be | Official wrk2 | Our wrk2 |", "|---|---|---|---|"]
    for p in sorted(out.glob("official_*.txt"), key=lambda p: int(p.stem.split("_")[1])):
        rate = int(p.stem.split("_")[1])
        lines.append(f"| {rate}, {10 if rate < 500 else 50} | {1000 / rate:g} ms | {longest_gap(arrivals(p.stem)[1]):.1f} ms | {longest_gap(arrivals(f'rate_{rate}')[1]):.1f} ms |")
    lines.append("")

freezes = sorted(out.glob("freeze_?.csv"))
if freezes:
    lines += ["## 2. Latency after a 1 second freeze", "",
              "1000 requests per second, 30 s of them measured. By hand: a request due x ms after the freeze began has to wait until it ends, "
              "so 1000 - x ms; all others take about 0.", "",
              "| Run | Freeze lasted | p99 by hand | p99 from wrk2 | Difference | p99 without the correction | Requests slower than 50 ms: by hand, wrk2, without the correction |",
              "|---|---|---|---|---|---|---|"]
    ok = []
    for p in freezes:
        begin, end = map(int, p.read_text().split(","))
        m = measured(read_log(out / f"{p.stem}_requests.csv.gz"))
        hand = sorted(end - r[0] if begin <= r[0] < end else 0 for r in m)
        corrected, uncorrected = report(p.stem)
        latency, plain = [r[2] - r[0] for r in m], [r[2] - r[1] for r in m]
        slow = [sum(v > 50_000 for v in values) for values in (hand, latency, plain)]
        difference = corrected[99.0] / ms(hand, 99) - 1
        ok.append(abs(difference) <= LATENCY_OFF)
        lines.append(f"| {p.stem[-1]} | {(end - begin) / 1000:.1f} ms | {ms(hand, 99):.1f} ms | {corrected[99.0]:.1f} ms | {100 * difference:+.1f}% | {uncorrected[99.0]:.1f} ms | {slow[0]}, {slow[1]}, {slow[2]} |")
    lines.append("")
    checks.append((f"After a 1 s freeze, wrk2's p99 is within 5% of the arithmetic ({sum(ok)} of {len(ok)} runs)", all(ok)))

if (out / "busy_pod.csv").exists():
    with open(out / "busy_pod.csv") as f:
        rows = list(csv.DictReader(f))
    names = list(dict.fromkeys(r["condition"] for r in rows))
    value = lambda name, key: [float(r[key]) for r in rows if r["condition"] == name]
    base_work, base_cpu = mean(value(names[0], "work_per_s")), mean(value(names[0], "cpus_used"))
    pct = re.search(r"max_perf_pct (\d+)", (out / "meta.md").read_text()).group(1)
    lines += ["## 3. A busy pod next to the load", "",
              f"A pod with 4 CPUs that only computes; the load is 1000 requests per second to another pod. {len(value(names[0], 'work_per_s'))} repeats of 15 s each, in turn. "
              f"Processor speed limit (`max_perf_pct`): {pct}%.", "",
              "| | Work per second | Difference | Lowest and highest repeat | CPUs used | Clock speed |", "|---|---|---|---|---|---|"]
    for name in names:
        w = value(name, "work_per_s")
        off = [100 * (v / base_work - 1) for v in w]
        lines.append(f"| {name} | {mean(w):.0f} | {mean(off):+.2f}% | {min(off):+.2f}%, {max(off):+.2f}% | {mean(value(name, 'cpus_used')):.3f} | {mean(value(name, 'clock_ghz')):.2f} GHz |")
    lines.append("")
    pinned = names[1]
    checks += [("The busy pod gets as much CPU time with wrk2 as without, within 2%", abs(mean(value(pinned, "cpus_used")) / base_cpu - 1) <= WORK_OFF),
               ("The busy pod does as much work with wrk2 as without, within 2%", abs(mean(value(pinned, "work_per_s")) / base_work - 1) <= WORK_OFF)]

lines += ["## Checks", ""] + [f"- {'PASS' if passed else 'FAIL'}: {text}" for text, passed in checks]
(out / "summary.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
sys.exit(0 if all(passed for _, passed in checks) else 1)
