"""Which formula tells how much heap a Java app needs, without looking at latency? Writes summary.md and prints it.

The rule, fixed before the run:
- Real sweet spot of a version: the smallest heap limit that is fast, while every larger limit is fast too. Fast means p99 (average of both rounds)
  at most 2 ms above the p99 at the largest limit; 2 ms is the smallest difference wrk2 can show (D-017).
- A formula gives an amount of heap from the app's own numbers. The agent would set the limit to that divided by 0.9, because ZGC starts a cleanup
  when the heap is about 90% full. The formula's answer for a version is the median over all its measured minutes (every limit, both rounds).
- It is right for a version if that limit is above the largest limit that was slow and at most 25% above the sweet spot.
- Each formula has one number to choose: T or x below. It is chosen on the versions "base" and "more-data" (the middle of the values that work for both),
  then checked, unchanged, on "more-garbage" and "fewer-cpus".
- Formula 1: data in use + the garbage made in T seconds.  Formula 2: data in use + the garbage made while the cleanups use x% of the pod's CPUs.
- If formula 1 is right for all four versions, it is used, because it is simpler. Otherwise formula 2 if it is. Otherwise neither.
"""
import csv
import gzip
import re
import sys
from pathlib import Path
from statistics import mean, median

sys.path.insert(0, str(Path(__file__).parents[2] / "loadgen"))
from per_second import percentile, read_log  # noqa: E402

out = Path(sys.argv[1])
SMALLEST_MS, FULL, MOST_ABOVE = 2.0, 0.9, 1.25
FIT, CHECK = ["base", "more-data"], ["more-garbage", "fewer-cpus"]


def table(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def gc_log(path):
    """One dict per cleanup: start (Unix s), heap used at its start, young used at start and end, young live; old live for major cleanups."""
    cycles, block = {}, None
    for line in gzip.open(path, "rt"):
        m = re.match(r"\[(\d+)ms\] GC\((\d+)\) (?:([YyO]): )?(.*)", line)
        if not m:
            continue
        ms, n, gen, text = int(m[1]), int(m[2]), (m[3] or "").upper(), m[4].strip()  # y: minor, Y: young part of a major cleanup
        c = cycles.setdefault(n, {"start": ms / 1000})
        if text.endswith("Generation Statistics:"):
            block = (n, gen)
        elif text.endswith("Statistics:") or not gen:
            block = None
        nums = [int(x) for x in re.findall(r"(\d+)M \(", text)]
        if text.startswith("Used:") and block is None and gen == "Y" and "heap_start" not in c:
            c["heap_start"] = nums[0]
        if gen == "Y" and text.startswith("Young Generation") and "->" in text:
            c["end"] = ms / 1000
        if block == (n, "Y") and text.startswith("Used:"):
            c["used_start"], c["used_end"] = nums[0], nums[-1]
        elif block == (n, gen) and text.startswith("Live:"):
            c["young_live" if gen == "Y" else "old_live"] = nums[0]
    return [cycles[n] for n in sorted(cycles) if "used_start" in cycles[n]]


cells, gcs = {}, {}
for w in table(out / "windows.csv"):
    v, r, limit, start, end, cpus = w["version"], int(w["round"]), int(w["limit_mib"]), int(w["start"]), int(w["end"]), float(w["cpus"])
    name = f"{v}_round{r}"
    if name not in gcs:
        gcs[name] = gc_log(out / f"{name}_gc.log.gz")
    log = [x for x in read_log(out / f"{name}_{limit}_requests.csv.gz") if start <= x[0] / 1e6 < end]
    ms = sorted((x[2] - x[0]) / 1000 for x in log if x[2])
    inside = [c for c in gcs[name] if start <= c["start"] < end]
    old = [c["old_live"] for c in gcs[name] if "old_live" in c and c["start"] < end]
    # Garbage rate from the time between cleanups only: ZGC's "Allocated" also counts objects it copies, so it is too high when cleanups are frequent.
    gaps = [(b["used_start"] - a["used_end"], b["start"] - a["end"]) for a, b in zip(inside, inside[1:]) if b["start"] > a["end"]]
    garbage = sum(g for g, _ in gaps) / sum(t for _, t in gaps)
    cpu = [x for x in table(out / f"{name}_gc_cpu.csv") if start <= float(x["time"]) <= end]
    cg = [x for x in table(out / f"{name}_cgroup.csv") if start <= float(x["time"]) <= end]
    app = [x for x in table(out / f"{name}_app.csv") if start <= int(x["time"]) <= end]
    rate = lambda rows, key: (float(rows[-1][key]) - float(rows[0][key])) / (float(rows[-1]["time"]) - float(rows[0]["time"]))
    cells[v, limit, r] = {
        "p99": percentile(ms, 99), "bad": sum(not 200 <= x[3] < 400 for x in log) + len(log) - len(ms), "cpus": cpus,
        "memory": mean(int(x["memory_current_bytes"]) for x in cg) / 1048576, "throttled": rate(cg, "cpu_throttled_us_total") / 1e6,
        "heap_peak": max(int(x["heap_peak_mib"]) for x in app), "cycles": len(inside) / (end - start),
        "live": old[-1] + median(c["young_live"] for c in inside), "garbage": garbage,
        "gc_cpu": rate(cpu, "gc_cpu_s_total"), "per_cycle": rate(cpu, "gc_cpu_s_total") / (len(inside) / (end - start)),
        "requests": len(log) / (end - start), "trigger": median(c["heap_start"] for c in inside) / limit,
    }

versions = list(dict.fromkeys(k[0] for k in cells))
limits = {v: sorted({k[1] for k in cells if k[0] == v}) for v in versions}
rounds = sorted({k[2] for k in cells})
avg = lambda v, limit, key: mean(cells[v, limit, r][key] for r in rounds)

truth = {}
for v in versions:
    ref = avg(v, limits[v][-1], "p99")
    fast = {limit: avg(v, limit, "p99") <= ref + SMALLEST_MS for limit in limits[v]}
    slow = [limit for limit in limits[v] if not fast[limit]]
    truth[v] = (max(slow) if slow else None, min(limit for limit in limits[v] if limit > max(slow, default=0)))

formulas = {
    "Formula 1: data in use + T seconds of garbage": ("T", "s", [t / 100 for t in range(1, 301)], lambda c, t: c["live"] + c["garbage"] * t),
    "Formula 2: data in use + garbage while cleanups use x% of the CPUs": ("x", "%", [x / 10 for x in range(1, 301)],
                                                                           lambda c, x: c["live"] + c["garbage"] * c["per_cycle"] / (x / 100 * c["cpus"])),
}


def answer(v, f, value):
    return median(f(c, value) for (cv, _, _), c in cells.items() if cv == v) / FULL


def right(v, limit):
    last_slow, sweet = truth[v]
    return (last_slow is None or limit > last_slow) and limit <= MOST_ABOVE * sweet


lines = [f"Java with ZGC, {len(rounds)} rounds with new pods, 600 requests per second, 60 s measured per limit. Values are the average of the rounds.", ""]
for v in versions:
    c0 = [cells[k] for k in cells if k[0] == v]
    last_slow, sweet = truth[v]
    lines += [f"## Version {v} ({c0[0]['cpus']:g} CPUs)", "",
              f"Real sweet spot: **{sweet} MiB**" + (f" (slow at {last_slow} MiB)" if last_slow else " (no limit was slow, so it may be lower)")
              + f". Data in use {median(c['live'] for c in c0):.0f} MiB, garbage {median(c['garbage'] for c in c0):.0f} MiB/s, CPU per cleanup {1000 * median(c['per_cycle'] for c in c0):.1f} ms.", "",
              "| Heap limit | p99 | p99 per round | Fast? | Memory of the pod | Highest heap use | Cleanups per second | Cleanup CPU, share of the pod | Throttled | Data in use | Garbage MiB/s | Cleanup starts at |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    ref = avg(v, limits[v][-1], "p99")
    for limit in limits[v]:
        lines.append(f"| {limit} MiB | {avg(v, limit, 'p99'):.2f} ms | " + ", ".join(f"{cells[v, limit, r]['p99']:.2f}" for r in rounds)
                     + f" | {'yes' if avg(v, limit, 'p99') <= ref + SMALLEST_MS else 'no'} | {avg(v, limit, 'memory'):.0f} MiB | {avg(v, limit, 'heap_peak'):.0f} MiB | {avg(v, limit, 'cycles'):.2f}"
                     + f" | {100 * avg(v, limit, 'gc_cpu') / c0[0]['cpus']:.1f}% | {100 * avg(v, limit, 'throttled'):.2f}% | {avg(v, limit, 'live'):.0f} MiB | {avg(v, limit, 'garbage'):.0f} | {100 * avg(v, limit, 'trigger'):.0f}% of the limit |")
    lines.append("")

lines += ["## The formulas", ""]
chosen = {}
for title, (sym, unit, grid, f) in formulas.items():
    good = [x for x in grid if all(right(v, answer(v, f, x)) for v in FIT if v in versions)]
    value = good[len(good) // 2] if good else None
    chosen[title] = value is not None and all(right(v, answer(v, f, value)) for v in versions)
    every = [x for x in grid if all(right(v, answer(v, f, x)) for v in versions)]
    lines += [f"### {title}", "",
              (f"{sym} = **{value:g} {unit}**, the middle of the values that work for {' and '.join(FIT)} ({good[0]:g} to {good[-1]:g} {unit})." if good
               else f"No value of {sym} works for both {' and '.join(FIT)}.")
              + (f" Values that would work for all four: {every[0]:g} to {every[-1]:g} {unit} (for information)." if every else " No value works for all four."), ""]
    if value is not None:
        lines += ["| Version | Used for | Real sweet spot | Formula's limit, median | Lowest and highest over the minutes | Right? |", "|---|---|---|---|---|---|"]
        for v in versions:
            each = sorted(f(c, value) / FULL for (cv, _, _), c in cells.items() if cv == v)
            lines.append(f"| {v} | {'choosing ' + sym if v in FIT else 'checking'} | {truth[v][1]} MiB | {answer(v, f, value):.0f} MiB | {each[0]:.0f} to {each[-1]:.0f} MiB | {'YES' if right(v, answer(v, f, value)) else 'no'} |")
        lines.append("")

peak = {v: sorted(avg(v, limit, "heap_peak") / FULL for limit in limits[v]) for v in versions}
bad = sum(c["bad"] for c in cells.values())
f1, f2 = chosen.values()
lines += ["## Answer", "",
          "- The old label, the highest heap use, as a limit: " + "; ".join(f"{v} {peak[v][0]:.0f} to {peak[v][-1]:.0f} MiB" for v in versions) + ". It follows the limit that was set.",
          f"- Requests that failed or got no answer in the measured time: {bad}. Requests per second, lowest minute: {min(c['requests'] for c in cells.values()):.1f}", "",
          "**" + ("Formula 1 is right for all four versions: use it." if f1 else "Formula 2 is right for all four versions, formula 1 isn't: use formula 2."
                  if f2 else "Neither formula is right for all four versions: fix it before collecting data.") + "**"]
(out / "summary.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
