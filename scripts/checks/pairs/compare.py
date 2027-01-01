"""After a traffic rise and a resize, is the pod better off if the program is told? Cost and performance of the high-traffic pairs. Writes summary.md and prints it.

    python3 scripts/checks/pairs/compare.py DATE [RESULTS_FOLDER]      reads <DATE>_pair-<case>-<with|without>-r<n>, writes <DATE>_pairs/

Fixed before the run (2027-01-01):
- Cases, rates and times: scripts/run/make_pairs.py. Measured from 280 to 360 s: 120 s after the resize, so that a queue from the rise is gone and the session store (60 s) has turned over.
- One deciding number per case, chosen beforehand (DECIDES). Everything else in the tables is information.
- The change counts if the difference (with - without) has the same sign in all three rounds, its average is at least 3 times the variation between repeats (standard deviation
  of one arm over the rounds, both pooled; as D-019), and it is large enough to matter: p99 more than 2 ms (D-017), answered requests more than 2%.
- p99: all requests due in the stretch that got an answer. In an overloaded pod many get none in time, so there the answered requests per second decide.
- Only runs with status ok. A failed run may be repeated once as r<n>b, which takes its place. A case without three full pairs gets no verdict.
- Price: AWS Fargate, Linux/x86, US East, read 2026-12-31. The pod costs the same in both arms; what changes is how many requests it answers.
Expected: python-keywords-double more answered requests with the third worker (two workers can answer about 275/s, 330 come in); python-keywords-high lower p99;
java-sessions-double open: the data in use (about 1170 MiB) is then larger than the old 1024 MiB heap limit, so Java cleans up without a break, which may or may not slow requests;
java-keywords-double no difference: Java uses a third CPU by itself, and the old heap limit is large enough (about 540 MiB needed by D-026).
"""
import csv
import sys
from pathlib import Path
from statistics import mean, variance

REPO = Path(__file__).resolve().parents[3]
for p in ("scripts/loadgen", "scripts/run"):
    sys.path.insert(0, str(REPO / p))
from make_pairs import ARMS, CASES, ROUNDS  # noqa: E402
from per_second import percentile, read_log  # noqa: E402

FROM, TO, TIMES_NOISE = 280, 360, 3
DECIDES = {"python-keywords-double": "answered", "java-sessions-double": "p99", "python-keywords-high": "p99", "java-keywords-double": "p99"}
CPU_HOUR, GIB_HOUR = 0.000011244 * 3600, 0.000001235 * 3600     # USD; 1 GiB counted as 1 GB
SHOWN = {"answered": ("Answered per second", "{:.1f}"), "p99": ("p99", "{:.2f} ms"), "cpu": ("CPUs used", "{:.2f} of 3"), "memory": ("Memory in use", "{:.0f} MiB"),
         "gc": ("CPU for cleanups", "{:.3f}"), "cost": ("Cost per million answered", "${:.3f}")}


def plain(key):
    """The number format without its unit."""
    return "{" + SHOWN[key][1].split("{")[1].split("}")[0] + "}"


def measure(run):
    import json
    t0 = json.loads((run / "raw/run.json").read_text())["t0"]
    a, b = (t0 + FROM) * 1e6, (t0 + TO) * 1e6
    logs = [run / "raw/load_requests.csv.gz", *sorted(run.glob("raw/load_step*_requests.csv.gz"))]
    log = [x for p in logs for x in read_log(p)]
    ms = sorted((done - due) / 1000 for due, _, done, _ in log if done and a <= due < b)
    answered = sum(a <= done < b and 200 <= status < 400 for _, _, done, status in log) / (TO - FROM)
    rows = [r for r in csv.DictReader(open(run / "run.csv")) if r["phase"] == "measured" and FROM < float(r["t"]) <= TO]
    avg = lambda key: mean(float(r[key]) for r in rows if r[key])
    price = avg("cpu_limit_cores") * CPU_HOUR + avg("mem_limit_mib") / 1024 * GIB_HOUR
    out = dict(answered=answered, p99=percentile(ms, 99) if ms else float("inf"), cpu=avg("cpu_used_cores"), memory=avg("mem_current_mib"), cost=price / (answered * 3600) * 1e6)
    return out | (dict(gc=avg("gc_cpu_cores")) if rows[0].get("gc_cpu_cores") else {})


def find(res, day, name, arm, r, bad):
    """The run to use for this round: the repeat if there is one, otherwise the run itself; None if it isn't ok."""
    for run in (res / f"{day}_pair-{name}-{arm}-r{r}{s}" for s in ("b", "")):
        if (run / "meta.md").is_file():
            if any(line == "- Status: ok" for line in (run / "meta.md").read_text().splitlines()):
                return run
            bad.append(run.name)
            return None
    bad.append(f"{day}_pair-{name}-{arm}-r{r} (missing)")
    return None


def verdict(key, rounds):
    """The differences of the deciding number, and whether they count."""
    diff = [w[key] - wo[key] for wo, w in rounds]
    noise = mean(variance(x[i][key] for x in rounds) for i in (0, 1)) ** 0.5
    enough = 2.0 if key == "p99" else 0.02 * mean(wo[key] for wo, _ in rounds)
    same_sign = all(d > 0 for d in diff) or all(d < 0 for d in diff)
    counts = same_sign and abs(mean(diff)) >= TIMES_NOISE * noise and abs(mean(diff)) > enough
    better = (mean(diff) > 0) == (key == "answered")
    return diff, noise, ("BETTER with the change" if better else "WORSE with the change") if counts else "no difference that counts"


def main(day, res):
    top, tables, bad = [], [], []
    for name in CASES:
        rounds = []
        for r in range(1, ROUNDS + 1):
            pair = [find(res, day, name, arm, r, bad) for arm in ARMS]
            if all(pair):
                rounds.append([measure(p) for p in pair])
        key = DECIDES[name]
        if len(rounds) < ROUNDS:
            top.append(f"| {name} | {SHOWN[key][0]} | | | | | **only {len(rounds)} of {ROUNDS} pairs: no verdict** |")
            continue
        diff, noise, says = verdict(key, rounds)
        before, after = (mean(x[i][key] for x in rounds) for i in (0, 1))
        fmt = SHOWN[key][1]
        top.append(f"| {name} | {SHOWN[key][0]} | {fmt.format(before)} | {fmt.format(after)} | {(after / before - 1) * 100:+.0f}% | {', '.join(f'{d:+.2f}' for d in diff)} (variation {noise:.2f}) | **{says}** |")
        keys = [k for k in SHOWN if k in rounds[0][0]]
        tables += [f"## {name}", "", "| | " + " | ".join(SHOWN[k][0] for k in keys) + " |", "|---" * (len(keys) + 1) + "|"]
        for i, arm in enumerate(ARMS):
            tables.append(f"| {arm}, average | " + " | ".join(SHOWN[k][1].format(mean(x[i][k] for x in rounds)) for k in keys) + " |")
            tables.append(f"| {arm}, each round | " + " | ".join(", ".join(plain(k).format(x[i][k]) for x in rounds) for k in keys) + " |")
        tables.append("")
    return "\n".join(["# High-traffic pairs: with and without telling the program about the resize", "",
                      "\"With\" is done by the run scripts, a stand-in for the agent. Traffic rises at 150 s, the pod grows from 2 to 3 CPUs and GiB at 160 s, measured from 280 to 360 s. "
                      "Cases and rules fixed before the run (`scripts/checks/pairs/compare.py`).", "",
                      "| Case | Deciding number | Without | With | Change | Difference in each round | Result |", "|---|---|---|---|---|---|---|", *top, "",
                      f"Runs not used: {', '.join(bad) or 'none'}", "", *tables])


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    results = Path(sys.argv[2]) if len(sys.argv) == 3 else REPO / "experiments/results"
    text = main(sys.argv[1], results)
    out = results / f"{sys.argv[1]}_pairs"
    out.mkdir(exist_ok=True)
    (out / "summary.md").write_text(text + "\n")
    print(text)
