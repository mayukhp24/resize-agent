"""Does the new heap need formula (D-026) find the sweet spot of the study's own Java apps? Writes summary.md and prints it.

    python3 scripts/checks/java-heap-need/confirm_apps.py DATE      reads experiments/results/<DATE>_heapneed-*-r1 and -r2, writes <DATE>_heapneed/

Fixed before the run (2026-12-31); nothing here is fitted to the new runs:
- The formula and its numbers: ml/heap_need.py. The five situations and their heap limits: scripts/run/make_heapneed.py.
- Each limit is held 60 s; the first 15 s after a change don't count.
- Fast: p99 (average of both rounds) at most 2 ms above the p99 at the largest limit. Sweet spot: the smallest fast limit with every larger one fast too (D-020).
- The formula's answer for a situation: worked out from the data in use, garbage rate and CPU left free of each fast limit and round, then the median. Slow limits
  are left out: there ZGC can run without a break, and the CPU left free says how little was left, not what the app needs.
- Right: above the largest slow limit and at most 25% above the sweet spot. If every limit was fast, only "at most 25% above" can be checked.
- CONFIRMED if it is right in all five situations and every run has status ok. D-020's old formula is shown next to it for comparison.
Expected, from the dataset's runs (formula's limit): keywords-half 170 MiB, keywords-3cpu 193, keywords-aws 229, sessions-aws 253; keywords-high wasn't measured before.

Ran on 2027-01-01: NOT CONFIRMED, 2 of 5 (experiments/results/2027-01-01_heapneed/summary.md). ml/heap_need.py has the corrected formula (D-028) since then, so running
this again gives other answers than that file. The corrected formula's own test is confirm_apps2.py.
"""
import sys
import tomllib
from pathlib import Path
from statistics import mean, median

REPO = Path(__file__).resolve().parents[3]
for p in ("scripts/loadgen", "scripts/monitoring", "ml", "scripts/run"):
    sys.path.insert(0, str(REPO / p))
from heap_need import need, to_limit  # noqa: E402
from make_heapneed import CASES  # noqa: E402
from per_second import percentile, read_log  # noqa: E402
from zgc_log import gc_log  # noqa: E402

SETTLE, SLOWER_MS, MOST_ABOVE = 15, 2.0, 1.25


def steps(run, settle=SETTLE):
    """{limit: numbers} for one run. frozen: the share of requests that took more than 20 ms (confirm_apps2.py); cleaning: the share of the time a
    cleanup was running (confirm_apps3.py). A limit that comes back later in the run gets the average of its steps' p99 and the first step's inputs."""
    import csv
    import json
    cfg, t0 = tomllib.loads((run / "config.toml").read_text()), json.loads((run / "raw/run.json").read_text())["t0"]
    changes = [(0, cfg["start"]["softmax"])] + [(e["at_s"], e["knob"]) for e in cfg["event"]]
    mib = lambda q: int(q.removesuffix("Mi")) if q.endswith("Mi") else int(q.removesuffix("Gi")) * 1024
    rows = {int(r["t"]): r for r in csv.DictReader(open(run / "run.csv"))}
    cycles, log, out = gc_log(run / "raw/gc.log.gz"), read_log(run / "raw/load_requests.csv.gz"), {}
    for (a, knob), (b, _) in zip(changes, changes[1:] + [(cfg["duration_s"], None)]):
        a += settle
        ms = sorted((x[2] - x[0]) / 1000 for x in log if x[2] and t0 + a <= x[0] / 1e6 < t0 + b)
        s = [rows[t] for t in range(a + 1, b + 1)]
        g = [c for c in cycles if t0 + a <= c["start"] < t0 + b]
        gaps = [(y["used_start"] - x["used_end"], y["start"] - x["end"]) for x, y in zip(g, g[1:]) if y["start"] > x["end"]]
        # fewer than two cleanups in the step: the latest rate the run knew
        garbage = sum(p for p, _ in gaps) / sum(q for _, q in gaps) if gaps else float(s[-1]["gc_garbage_mib_s"])
        out.setdefault(mib(knob), []).append(dict(p99=percentile(ms, 99), frozen=sum(x > 20 for x in ms) / len(ms), live=median(float(r["gc_live_mib"]) for r in s), garbage=garbage,
                                                  app_cpu=mean(float(r["cpu_used_cores"]) - float(r["gc_cpu_cores"]) for r in s), cpus=float(s[-1]["cpu_limit_cores"]),
                                                  cycles=len(g) / (b - a), cleaning=sum(c["end"] - c["start"] for c in g if "end" in c) / (b - a),
                                                  throttled=mean(float(r["cpu_throttled_ms"]) for r in s)))
    return {k: v[0] | dict(p99=mean(x["p99"] for x in v)) for k, v in out.items()}


def judge(name, rounds):
    """The table of one situation and whether the formula is right."""
    limits = sorted(rounds[0], reverse=True)
    p99 = {k: mean(r[k]["p99"] for r in rounds) for k in limits}
    slow = max((k for k in limits if p99[k] > p99[limits[0]] + SLOWER_MS), default=0)
    sweet = min(k for k in limits if k > slow)
    cells = [r[k] for r in rounds for k in limits if k > slow]
    new = median(to_limit(float(need(c["live"], c["garbage"], c["app_cpu"], c["cpus"]))) for c in cells)
    old = median(c["live"] * (1 + c["garbage"] * 29.6e-6 / (0.035 * (c["cpus"] - c["app_cpu"]))) / 0.9 for c in cells)
    ok = lambda x: slow < x <= MOST_ABOVE * sweet
    lines = [f"## {name}", "", "| Heap limit | p99 | p99 per round | Fast? | Cleanups per second | Held back per second | Data in use | Garbage | App's CPU |", "|---|---|---|---|---|---|---|---|---|"]
    for k in limits:
        avg = lambda key: mean(r[k][key] for r in rounds)
        lines.append(f"| {k} MiB | {p99[k]:.2f} ms | {', '.join(f'{r[k]['p99']:.2f}' for r in rounds)} | {'yes' if p99[k] <= p99[limits[0]] + SLOWER_MS else 'no'} | {avg('cycles'):.2f} | "
                     f"{avg('throttled'):.0f} ms | {avg('live'):.0f} MiB | {avg('garbage'):.0f} MiB/s | {avg('app_cpu'):.2f} of {cells[0]['cpus']:g} |")
    row = f"| {name} | {slow or 'none'} | {sweet} MiB | {new:.0f} MiB | {'yes' if ok(new) else '**NO**'} | {old:.0f} MiB | {'yes' if ok(old) else 'NO'} |"
    return lines + [""], row, ok(new)


if __name__ == "__main__":
    day = sys.argv[1]
    res, tables, table, good, bad = REPO / "experiments/results", [], [], True, []
    for name in CASES:
        runs = [res / f"{day}_heapneed-{name}-r{r}" for r in (1, 2)]
        bad += [r.name for r in runs if "Status: ok" not in (r / "meta.md").read_text().replace("*", "")]
        lines, row, ok = judge(name, [steps(r) for r in runs])
        tables, table, good = tables + lines, table + [row], good and ok
    text = ["# Test of the heap need formula on the study's Java apps", "", "Rules, formula and situations fixed before the run (`confirm_apps.py`). Two rounds, 60 s per heap limit.", "",
            "| Situation | Slow at | Sweet spot | New formula (D-026) | Right? | Old formula (D-020) | Right? |", "|---|---|---|---|---|---|---|", *table, "",
            f"Runs not ok: {', '.join(bad) or 'none'}", "", f"**{'CONFIRMED' if good and not bad else 'NOT CONFIRMED'}**", "", *tables]
    out = res / f"{day}_heapneed"
    out.mkdir(exist_ok=True)
    (out / "summary.md").write_text("\n".join(text) + "\n")
    print("\n".join(text))
