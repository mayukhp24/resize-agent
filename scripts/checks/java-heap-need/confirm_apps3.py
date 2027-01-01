"""Third heap need test: the formula of D-028 without the small-pod rule. Writes summary.md and prints it.

    python3 scripts/checks/java-heap-need/confirm_apps3.py DATE      reads experiments/results/<DATE>_heapneed3-*-r1 and -r2, writes <DATE>_heapneed3/

Fixed before the run (2027-01-01); nothing here is fitted to the new runs:
- The formula and its numbers: ml/heap_need.py. The five situations, their heap limits and the two warmup runs: scripts/run/make_heapneed3.py.
- The first 15 s after a change of the heap limit don't count (30 s in pods with 1 CPU or less).
- Fast, pods with more than 1 CPU: p99 (average of both rounds) at most 2 ms above the p99 at the largest limit, as in confirm_apps.py.
- Fast, pods with 1 CPU or less: the share of requests slower than 20 ms at most 1 percentage point above the share at the largest limit, as in confirm_apps2.py.
- Big enough: fast, and cleanups run at most half of the time. NEW here. In kw-data-3cpu of the second test p99 was still fast at 328 MiB, but cleanups ran 67% of the time and
  used 1.2 CPUs, more than the app itself (0.9). Such a limit saves memory by burning CPU. In all earlier runs cleanups run either at most 34% or at least 67% of the time.
- Sweet spot: the smallest limit that is big enough, with every larger one big enough too. Right: above the largest limit that isn't, at most 25% above the sweet spot.
- PASSED if no situation gets too little memory and at least 4 of the 5 are right. NEW here: the first two tests asked for every situation to be right, which even a formula that is
  right 9 times in 10 fails about every second time. Too little memory makes the app slow, a little too much only costs memory, so only one miss on the high side is allowed.
- The table also says whether each answer is right by the old rule (fast only), so that the three tests can be compared.
Expected (formula's limit): kw-2000docs 350 MiB, kw-3cpu-450 290, kw-1cpu 237, kw-4000docs 460, kw-06cpu 214.

The warmup runs: the share of requests slower than 20 ms at 256 MiB in the 0.4-CPU pod, 15 to 60 s after the change as in the afternoon (11 and 13% then), and 60 to 180 s after it.
Fixed before the run: if `early` has more than 5% in the first stretch in both rounds and `late` less than 2% in both, the short warmup is the reason. Anything else: not explained.
"""
import json
import sys
import tomllib
from pathlib import Path
from statistics import mean, median

sys.path.insert(0, str(Path(__file__).resolve().parent))
from confirm_apps import MOST_ABOVE, REPO, SLOWER_MS, read_log, steps  # noqa: E402  (also puts ml/ and scripts/run/ on the path)
from confirm_apps2 import MORE_FROZEN  # noqa: E402
from heap_need import need, to_limit  # noqa: E402
from make_heapneed3 import CASES, WHY  # noqa: E402

CLEANING, MISSES, SETTLE_SMALL = 0.5, 1, 30


def cores(text):
    return float(text[:-1]) / 1000 if text.endswith("m") else float(text)


def judge(name, rounds, small):
    """The table of one situation, its line in the summary, and the answer: right, too low or too high."""
    limits, avg = sorted(rounds[0], reverse=True), lambda k, key: mean(r[k][key] for r in rounds)
    key, more = ("frozen", MORE_FROZEN) if small else ("p99", SLOWER_MS)
    fast = {k: avg(k, key) <= avg(limits[0], key) + more for k in limits}
    enough = {k: fast[k] and avg(k, "cleaning") <= CLEANING for k in limits}
    below = {n: max((k for k in limits if not ok[k]), default=0) for n, ok in (("new", enough), ("old", fast))}
    sweet = {n: min(k for k in limits if k > b) for n, b in below.items()}
    cells = [r[k] for r in rounds for k in limits if k > below["new"]]
    limit = median(to_limit(float(need(c["live"], c["garbage"], c["app_cpu"], c["cpus"]))) for c in cells)
    how = lambda n: "too low" if limit <= below[n] else "too high" if limit > MOST_ABOVE * sweet[n] else "right"
    lines = [f"## {name}", "", "| Heap limit | p99 | p99 per round | Over 20 ms | Fast? | Cleanups run | Big enough? | Cleanups per second | Data in use | Garbage | App's CPU |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for k in limits:
        each = ", ".join(f"{r[k]['p99']:.2f}" for r in rounds)
        lines.append(f"| {k} MiB | {avg(k, 'p99'):.2f} ms | {each} | {100 * avg(k, 'frozen'):.2f}% | {'yes' if fast[k] else 'no'} | {100 * avg(k, 'cleaning'):.0f}% of the time | {'yes' if enough[k] else 'no'} | "
                     f"{avg(k, 'cycles'):.2f} | {avg(k, 'live'):.0f} MiB | {avg(k, 'garbage'):.0f} MiB/s | {avg(k, 'app_cpu'):.2f} of {cells[0]['cpus']:g} |")
    bold = lambda x: x if x == "right" else f"**{x}**"
    row = f"| {name} | {below['new'] or 'none'} | {sweet['new']} MiB | {MOST_ABOVE * sweet['new']:.0f} MiB | {limit:.0f} MiB | {bold(how('new'))} | {how('old')} |"
    return lines + [""], row, how("new")


def frozen_after(run, start, end):
    """Share of requests slower than 20 ms, sent from start to end seconds after the last change of the heap limit."""
    t0, at = json.loads((run / "raw/run.json").read_text())["t0"], tomllib.loads((run / "config.toml").read_text())["event"][-1]["at_s"]
    ms = [(x[2] - x[0]) / 1000 for x in read_log(run / "raw/load_requests.csv.gz") if x[2] and t0 + at + start <= x[0] / 1e6 < t0 + at + end]
    return sum(x > 20 for x in ms) / len(ms)


if __name__ == "__main__":
    day = sys.argv[1]
    res, tables, table, answers, bad = REPO / "experiments/results", [], [], [], []
    folder = lambda name, r: res / f"{day}_heapneed3-{name}-r{r}"
    bad = [folder(n, r).name for n in (*CASES, *WHY) for r in (1, 2) if "Status: ok" not in (folder(n, r) / "meta.md").read_text().replace("*", "")]
    for name, case in CASES.items():
        small = cores(case[0]) <= 1
        lines, row, how = judge(name, [steps(folder(name, r), SETTLE_SMALL if small else 15) for r in (1, 2)], small)
        tables, table, answers = tables + lines, table + [row], answers + [how]
    passed = not bad and "too low" not in answers and answers.count("right") >= len(answers) - MISSES
    first, rest = ({n: [frozen_after(folder(n, r), a, b) for r in (1, 2)] for n in WHY} for a, b in ((15, 60), (60, 180)))
    warmup = min(first["early"]) > 0.05 and max(first["late"]) < 0.02
    pct = lambda xs: ", ".join(f"{100 * x:.1f}%" for x in xs)
    text = ["# Third test of the heap need formula (D-028 without the small-pod rule)", "", "Rules, formula and situations fixed before the run (`confirm_apps3.py`). Two rounds.", "",
            "| Situation | Too small at | Sweet spot | Most allowed | Formula | Right? | By the old rule (fast only) |", "|---|---|---|---|---|---|---|", *table, "",
            f"Right in {answers.count('right')} of {len(answers)}, too low in {answers.count('too low')}. Runs not ok: {', '.join(bad) or 'none'}", "", f"**{'PASSED' if passed else 'NOT PASSED'}**", "",
            "## Why was the small pod slow once?", "", "0.4 CPUs, 55 requests/s, 256 MiB heap: share of requests slower than 20 ms, per round. In the afternoon of 2027-01-01 it was 11 and 13%.", "",
            "| Warmup | 15 to 60 s after the change | 60 to 180 s after it |", "|---|---|---|",
            *(f"| {WHY[n][6]} s (`{n}`) | {pct(first[n])} | {pct(rest[n])} |" for n in WHY), "", f"**{'The short warmup is the reason.' if warmup else 'Not explained by the warmup.'}**", "", *tables]
    out = res / f"{day}_heapneed3"
    out.mkdir(exist_ok=True)
    (out / "summary.md").write_text("\n".join(text) + "\n")
    print("\n".join(text))
