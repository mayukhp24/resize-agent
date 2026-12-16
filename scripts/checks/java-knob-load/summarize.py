"""Does SoftMaxHeapSize change p99 latency or memory by more than the variation between rounds? Writes summary.md and prints it.

The rule, fixed before the run: compare the lowest with the highest heap limit. A difference counts if
  1. it has the same sign in all four rounds,
  2. its average is at least 3 times the variation between rounds (standard deviation of one setting over the rounds, all settings pooled), and
  3. for p99, it is also larger than 2 ms, the smallest difference wrk2 can show (D-017).
p99 counts if this holds at one of the two request rates.
The last table (why p99 changes) was added after the run. It explains the result and is not part of the rule.
"""
import csv
import gzip
import re
import sys
from pathlib import Path
from statistics import mean, variance

sys.path.insert(0, str(Path(__file__).parents[2] / "loadgen"))
from per_second import percentile, read_log  # noqa: E402

out = Path(sys.argv[1])
TIMES_NOISE, SMALLEST_MS = 3, 2.0
SLOW_MS = 6  # about twice the usual answer time


def table(path):
    with open(path) as f:
        return list(csv.DictReader(f))


cells = {}  # (rate, knob, round) -> measured values
seconds = {}  # (rate, knob) -> one (was the pod throttled?, [latencies in ms]) for every second between two cgroup samples, all rounds
for w in table(out / "windows.csv"):
    r, knob, rate, start, end = (int(w[k]) for k in ("round", "knob_mib", "rate", "start", "end"))
    log = [x for x in read_log(out / f"round{r}_{knob}_{rate}_requests.csv.gz") if start <= x[0] / 1e6 < end]
    ms = sorted((x[2] - x[0]) / 1000 for x in log if x[2])
    cg = [x for x in table(out / f"round{r}_cgroup.csv") if start <= float(x["time"]) <= end]
    app = [x for x in table(out / f"round{r}_app.csv") if start <= int(x["time"]) <= end]
    total = lambda rows, key: (float(rows[-1][key]) - float(rows[0][key])) / (float(rows[-1]["time"]) - float(rows[0]["time"]))
    for a, b in zip(cg, cg[1:]):
        seconds.setdefault((rate, knob), []).append((int(b["cpu_throttled_us_total"]) > int(a["cpu_throttled_us_total"]),
                                                     [(x[2] - x[0]) / 1000 for x in log if x[2] and float(a["time"]) <= x[0] / 1e6 < float(b["time"])]))
    cells[rate, knob, r] = {
        "p50": percentile(ms, 50), "p99": percentile(ms, 99), "p99.9": percentile(ms, 99.9), "max": ms[-1],
        "bad": sum(not 200 <= x[3] < 400 for x in log), "requests": len(log) / (end - start),
        "memory": mean(int(x["memory_current_bytes"]) for x in cg) / 1048576,
        "heap": max(int(x["heap_peak_mib"]) for x in app), "cycles": total(app, "gc_cycles"),
        "cpus": total(cg, "cpu_usage_us_total") / 1e6, "throttled": total(cg, "cpu_throttled_us_total") / 1e6,
    }
rates = sorted({k[0] for k in cells})
knobs = sorted({k[1] for k in cells})
rounds = sorted({k[2] for k in cells})
low, high = knobs[0], knobs[-1]
stalls = sum(len(re.findall("Allocation Stall", gzip.open(p, "rt").read())) for p in out.glob("round*_gc.log.gz"))

lines = [f"Java with ZGC in a pod with 2 CPUs and 2 GiB. {len(rounds)} rounds, each with a new pod; 60 s measured per value. The tables show the average of the rounds.", ""]
verdict = {}
for rate in rates:
    avg = lambda knob, key: mean(cells[rate, knob, r][key] for r in rounds)
    lines += [f"## {rate} requests per second", "",
              "| Heap limit | p50 | p99 | p99 in each round | p99.9 | Memory of the pod | Heap, highest | CPUs used | GC cycles per second | Waiting for CPU (throttled) |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for knob in knobs:
        lines.append(f"| {knob} MiB | {avg(knob, 'p50'):.2f} ms | {avg(knob, 'p99'):.2f} ms | " + ", ".join(f"{cells[rate, knob, r]['p99']:.2f}" for r in rounds)
                     + f" | {avg(knob, 'p99.9'):.2f} ms | {avg(knob, 'memory'):.0f} MiB | {avg(knob, 'heap'):.0f} MiB | {avg(knob, 'cpus'):.3f} | {avg(knob, 'cycles'):.2f} | {100 * avg(knob, 'throttled'):.2f}% |")
    lines += ["", f"{low} against {high} MiB:", "", "| | Difference in each round | Average | Variation between rounds | Average / variation | Counts? |", "|---|---|---|---|---|---|"]
    for key, name, unit, smallest in (("p99", "p99", "ms", SMALLEST_MS), ("memory", "Memory", "MiB", 0), ("cpus", "CPUs used (for information)", "CPUs", 0)):
        d = [cells[rate, low, r][key] - cells[rate, high, r][key] for r in rounds]
        noise = mean(variance(cells[rate, k, r][key] for r in rounds) for k in knobs) ** 0.5
        counts = (all(x > 0 for x in d) or all(x < 0 for x in d)) and abs(mean(d)) >= TIMES_NOISE * noise and abs(mean(d)) > smallest
        verdict[rate, key] = counts
        digits = 3 if key == "cpus" else 2 if key == "p99" else 0
        lines.append(f"| {name} | " + ", ".join(f"{x:+.{digits}f}" for x in d) + f" | {mean(d):+.{digits}f} {unit} | {noise:.{max(digits, 1)}f} {unit} | {abs(mean(d)) / noise:.1f} | {'YES' if counts else 'no'} |")
    lines.append("")

p99, memory = any(verdict[r, "p99"] for r in rates), all(verdict[r, "memory"] for r in rates)
bad = sum(c["bad"] for c in cells.values())
lines += ["## Answer", "",
          f"- p99 latency changes with the heap limit: **{'YES' if p99 else 'NO'}** (" + ", ".join(f"{r} requests/s: {'yes' if verdict[r, 'p99'] else 'no'}" for r in rates) + ")",
          f"- Memory changes with the heap limit: **{'YES' if memory else 'NO'}**",
          f"- Requests that failed or got no answer in the measured time: {bad}. Requests Java had to hold up because the heap was full (allocation stalls), whole test: {stalls}", "",
          "**" + ("GO: the knob trades memory for latency." if p99 and memory else "ONLY MEMORY: the knob saves memory but doesn't change p99 here. To be discussed before going on."
                  if memory else "NO GO: rethink the Java part." if not p99 else "ONLY P99: unexpected, look into it.") + "**"]
lines += ["", f"## Why p99 changes, at {rates[-1]} requests per second (looked at after the run, not part of the rule)", "",
          "A pod is throttled when it has used up its 2 CPUs for the current 0.1 s: the kernel then makes it wait. All rounds together:", "",
          f"| Heap limit | Seconds with throttling | p99 in seconds without | p99 in seconds with | Requests slower than {SLOW_MS} ms | of which in seconds with throttling |", "|---|---|---|---|---|---|"]
for knob in knobs:
    part = {t: sorted(ms for was, all_ms in seconds[rates[-1], knob] if was == t for ms in all_ms) for t in (False, True)}
    slow = {t: sum(ms > SLOW_MS for ms in part[t]) for t in part}
    lines.append(f"| {knob} MiB | {100 * mean(was for was, _ in seconds[rates[-1], knob]):.0f}% | {percentile(part[False], 99):.2f} ms | {percentile(part[True], 99):.2f} ms | {sum(slow.values())} | {100 * slow[True] / sum(slow.values()):.0f}% |")
(out / "summary.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
