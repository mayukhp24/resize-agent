"""Does the corrected heap need formula (D-028) find the sweet spot in new situations? Writes summary.md and prints it.

    python3 scripts/checks/java-heap-need/confirm_apps2.py DATE      reads experiments/results/<DATE>_heapneed2-*-r1 and -r2, writes <DATE>_heapneed2/

Fixed before the run (2027-01-01); nothing here is fitted to the new runs:
- The formula and its numbers: ml/heap_need.py. The six situations and their heap limits: scripts/run/make_heapneed2.py.
- The first 15 s after a change of the heap limit don't count (30 s in the small pods).
- Fast, pods with at least 1 CPU: as in confirm_apps.py, p99 (average of both rounds) at most 2 ms above the p99 at the largest limit.
- Fast, pods with less than 1 CPU: the share of requests slower than 20 ms (average of both rounds) at most 1 percentage point above the share at the largest limit. p99
  doesn't work there: the pod runs out of its CPU allowance now and then at any heap limit, each time freezing some requests for 50 ms or more, and p99 is 6 ms or 90 ms
  depending on whether a little less or a little more than 1% were hit (2027-01-01_heapneed/summary.md, keywords-aws at 320 MiB). A healthy request takes about 5 ms.
- Sweet spot: the smallest fast limit with every larger one fast too. The formula's answer: median over the fast limits and rounds, as in confirm_apps.py.
- Right: above the largest slow limit and at most 25% above the sweet spot. If every limit was fast, only "at most 25% above" can be checked.
- CONFIRMED if it is right in all six situations and every run has status ok. If only small pods are wrong, the formula is confirmed for pods with at least 1 CPU.
Expected (formula's limit, from the earlier runs' CPU and garbage per request and 72 MiB for each 1000 documents): kw-250 221 MiB, kw-3cpu-600 372, kw-data-3cpu 371,
kw-data-2cpu 515, kw-08cpu 389, kw-04cpu 416.

Ran on 2027-01-01: NOT CONFIRMED, 2 of 6, all misses too high (experiments/results/2027-01-01_heapneed2/summary.md). The formula tested here also had a rule for pods with less
than 1 CPU (cleanups get 1% of the free CPU, not 2.93%). ml/heap_need.py no longer has it (D-028), so running this again gives other answers for kw-08cpu and kw-04cpu.
"""
import sys
from pathlib import Path
from statistics import mean, median

sys.path.insert(0, str(Path(__file__).resolve().parent))
from confirm_apps import MOST_ABOVE, REPO, SLOWER_MS, steps  # noqa: E402  (also puts ml/ and scripts/run/ on the path)
from heap_need import C0, C1, X, need, to_limit  # noqa: E402
from make_heapneed2 import CASES  # noqa: E402

MORE_FROZEN = 0.01


def judge(name, rounds):
    """The table of one situation, its line in the summary, and whether the formula is right."""
    limits, small = sorted(rounds[0], reverse=True), rounds[0][max(rounds[0])]["cpus"] < 1
    avg = lambda k, key: mean(r[k][key] for r in rounds)
    key, more = ("frozen", MORE_FROZEN) if small else ("p99", SLOWER_MS)
    fast = {k: avg(k, key) <= avg(limits[0], key) + more for k in limits}
    slow = max((k for k in limits if not fast[k]), default=0)
    sweet = min(k for k in limits if k > slow)
    cells = [r[k] for r in rounds for k in limits if k > slow]
    new = median(to_limit(float(need(c["live"], c["garbage"], c["app_cpu"], c["cpus"]))) for c in cells)
    old = median(to_limit(c["live"] + c["garbage"] * (C0 + C1 * c["live"]) / (X * max(c["cpus"] - c["app_cpu"], 0.1 * c["cpus"]))) for c in cells)
    ok = lambda x: slow < x <= MOST_ABOVE * sweet
    lines = [f"## {name}", "", "| Heap limit | p99 | p99 per round | Over 20 ms | Fast? | Cleanups per second | Held back per second | Data in use | Garbage | App's CPU |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for k in limits:
        lines.append(f"| {k} MiB | {avg(k, 'p99'):.2f} ms | {', '.join(f'{r[k]['p99']:.2f}' for r in rounds)} | {100 * avg(k, 'frozen'):.2f}% | {'yes' if fast[k] else 'no'} | {avg(k, 'cycles'):.2f} | "
                     f"{avg(k, 'throttled'):.0f} ms | {avg(k, 'live'):.0f} MiB | {avg(k, 'garbage'):.0f} MiB/s | {avg(k, 'app_cpu'):.2f} of {cells[0]['cpus']:g} |")
    row = f"| {name} | {slow or 'none'} | {sweet} MiB | {new:.0f} MiB | {'yes' if ok(new) else '**NO**'} | {old:.0f} MiB | {'yes' if ok(old) else 'NO'} |"
    return lines + [""], row, ok(new), small


if __name__ == "__main__":
    day = sys.argv[1]
    res, tables, table, right, bad = REPO / "experiments/results", [], [], {True: [], False: []}, []
    for name in CASES:
        runs = [res / f"{day}_heapneed2-{name}-r{r}" for r in (1, 2)]
        bad += [r.name for r in runs if "Status: ok" not in (r / "meta.md").read_text().replace("*", "")]
        small = CASES[name][0].endswith("m")
        lines, row, ok, _ = judge(name, [steps(r, 30 if small else 15) for r in runs])
        tables, table = tables + lines, table + [row]
        right[small].append(ok)
    normal, little = all(right[False]) and not bad, all(right[True]) and not bad
    verdict = "CONFIRMED" if normal and little else "CONFIRMED for pods with at least 1 CPU, NOT for smaller ones" if normal else "NOT CONFIRMED"
    text = ["# Test of the corrected heap need formula (D-028)", "", "Rules, formula and situations fixed before the run (`confirm_apps2.py`). Two rounds.", "",
            "| Situation | Slow at | Sweet spot | Corrected formula (D-028) | Right? | D-026 | Right? |", "|---|---|---|---|---|---|---|", *table, "",
            f"Runs not ok: {', '.join(bad) or 'none'}", "", f"**{verdict}**", "", *tables]
    out = res / f"{day}_heapneed2"
    out.mkdir(exist_ok=True)
    (out / "summary.md").write_text("\n".join(text) + "\n")
    print("\n".join(text))
