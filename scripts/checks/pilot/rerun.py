#!/usr/bin/env python3
"""The pilot's re-run of the two session store setups that missed (D-024), with every rule fixed here BEFORE the runs.

    python3 scripts/checks/pilot/rerun.py <date>      e.g. 2026-12-18; reads experiments/results/<date>_pilot2-sessions-{python,go}-r{1,2,3}
                                                      and writes experiments/results/<date>_pilot/rerun.md

In the pilot (summary.md), 3 of 72 checks missed, all in the session store: Python's memory after the increase and p99 after the decrease,
and Go's CPU before the resize (0.011 CPUs). Two changes, decided from why they missed (after_the_run.md), not by trying rules on the numbers:

1. Longer stretches, measured once the sessions have turned over. A session lives ttl_s = 60 s, so for about a minute after a worker
   change Python's memory and latency are still moving. The re-run holds each size for 160 s (pilot2-sessions-*.toml, resizes at
   t = 160 and 320, 480 s measured) and measures:
   - before:          t in (20, 160]
   - after increase:  from 80 s after the increase (60 s for every session to be replaced, plus 20 s), or 20 s after the pod has its
                      new limits and knob if that is later, to t = 320
   - after decrease:  the same after the decrease, to t = 480
2. A floor for CPU, as latency has one: CPU used also repeats if the highest and lowest differ by at most 0.02 CPUs. 0.02 CPUs is 1% of
   the pod's 2 CPUs and a twentieth of the smallest CPU change any run makes (0.4 CPUs at AWS size), so below it a difference means
   nothing for the study or the agent; a percentage alone is too strict for an app that uses 0.08 CPUs.
Everything else as in summarize.py: CPU used and memory in use (mean), median and p99 latency over every request due in the stretch;
a metric repeats if (highest - lowest) / mean is at most 10%, for latency a difference of at most 1 ms also counts.
GO for these two setups: all 24 checks repeat and all 6 runs have status ok. A run that failed before its load started is kept and its
redo (rNb) counts instead, as in the pilot. The pilot's other four setups passed under the pilot's own rule and are not re-run.
Added 2026-12-18 20:20 IST, before any redo ran and decided from the laptop's power alone: the mains power went off at about 20:14 IST
during the re-run. A run whose status says it was on battery (the charger check of D-023 failed) is kept and replaced by its redo too.
"""
import csv
import gzip
import json
import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from summarize import LIMIT, LAT_MS, METRICS, REPO, load_started, mean_of, percentile, rows, settled, status  # noqa: E402

CPU_FLOOR = 0.02
UP, DOWN, END, TURNOVER, SETTLE = 160, 320, 480, 80, 20
SETUPS = [("sessions", "python"), ("sessions", "go")]


def stretch_numbers(run):
    info = json.loads((run / "raw/run.json").read_text())
    t0, data = info["t0"], rows(run)
    up, down = settled(run, t0, UP), settled(run, t0, DOWN)
    bounds = {"before": (20, UP),
              "after increase": (None if up is None else max(up + SETTLE, UP + TURNOVER), DOWN),
              "after decrease": (None if down is None else max(down + SETTLE, DOWN + TURNOVER), END)}
    with gzip.open(run / "raw/load_requests.csv.gz", "rt", newline="") as f:
        reqs = [tuple(map(int, r)) for r in list(csv.reader(f))[1:]]
    out = {}
    for name, (a, b) in bounds.items():
        if a is None or a >= b:
            out[name] = None
            continue
        rs = [r for r in data if r["phase"] == "measured" and a < float(r["t"]) <= b]
        lat = sorted((done - due) / 1000 for due, sent, done, code in reqs if (t0 + a) * 1e6 <= due < (t0 + b) * 1e6 and done)
        out[name] = {"seconds": len(rs), "CPU used": mean_of(rs, "cpu_used_cores"), "memory in use": mean_of(rs, "mem_current_mib"),
                     "median latency": percentile(lat, 50) if lat else float("nan"), "p99 latency": percentile(lat, 99) if lat else float("nan")}
    return out, up, down


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    day = sys.argv[1]
    lines = [f"# Pilot re-run, {day}: the two session store setups", "",
             "Rules fixed before the runs: `scripts/checks/pilot/rerun.py` (docstring). Runs: `experiments/results/" + day + "_pilot2-*`, made by "
             "`scripts/run/campaign.py scripts/run/campaigns/pilot-rerun.txt`. Why the re-run: `after_the_run.md`, D-024.", "",
             f"Each size held 160 s; after a resize, measured from {TURNOVER} s on. A metric repeats if (highest - lowest) / mean is at most {LIMIT:.0%}; "
             f"for latency a difference of at most {LAT_MS:g} ms also counts, for CPU one of at most {CPU_FLOOR:g} CPUs.", "",
             "| Setup | Stretch | Metric | Repeat 1 | Repeat 2 | Repeat 3 | Spread | Repeats? |", "|---|---|---|---|---|---|---|---|"]
    every, bad_runs, waits = True, [], []
    for app, rt in SETUPS:
        runs, replaced = [], []
        for i in (1, 2, 3):
            tries = [REPO / f"experiments/results/{day}_pilot2-{app}-{rt}-r{i}{x}" for x in ("", "b", "c", "d")]
            tries = [t for t in tries if (t / "meta.md").exists()] or tries[:1]
            use = tries[-1]
            for t in tries[:-1]:
                if load_started(t) and "charger" not in status(t):
                    use = t
                    break
                replaced.append(f"{t.name} ({status(t)})")
            runs.append(use)
        if replaced:
            lines.append(f"| {app} {rt} | | replaced by their redo: {'; '.join(replaced)} | | | | | |")
        missing = [r.name for r in runs if not (r / "run.csv").exists()]
        if missing:
            lines.append(f"| {app} {rt} | | missing: {', '.join(missing)} | | | | | **no** |")
            every = False
            continue
        bad_runs += [f"{r.name} ({status(r)})" for r in runs if status(r) != "ok"]
        got = [stretch_numbers(r) for r in runs]
        waits.append(f"{app} {rt}: increase settled after " + ", ".join(f"{g[1] - UP:.1f}" if g[1] is not None else "never" for g in got)
                     + " s; decrease after " + ", ".join(f"{g[2] - DOWN:.1f}" if g[2] is not None else "never" for g in got) + " s")
        for stretch in ("before", "after increase", "after decrease"):
            for metric, unit, is_lat in METRICS:
                v = [g[0][stretch][metric] if g[0][stretch] else float("nan") for g in got]
                if any(x != x for x in v):
                    ok, spread = False, "n/a"
                else:
                    gap, m = max(v) - min(v), st.mean(v)
                    floor = LAT_MS if is_lat else CPU_FLOOR if metric == "CPU used" else None
                    ok = (m > 0 and gap / m <= LIMIT) or (floor is not None and gap <= floor)
                    spread = f"{100 * gap / m:.1f}%" + (f" ({gap:.2f} ms)" if is_lat else f" ({gap:.3f} CPUs)" if metric == "CPU used" else "")
                every &= ok
                fmt = (lambda x: f"{x:.3f}") if unit == "CPUs" else (lambda x: f"{x:.0f}") if unit == "MiB" else (lambda x: f"{x:.2f}")
                lines.append(f"| {app} {rt} | {stretch} | {metric} ({unit}) | " + " | ".join(fmt(x) for x in v) + f" | {spread} | {'yes' if ok else '**no**'} |")
    go = every and not bad_runs
    lines += ["", "Seconds from asking for a resize until the pod had its new limits (and knob):", ""] + [f"- {w}" for w in waits]
    lines += ["", f"Runs not ok: {', '.join(bad_runs) or 'none'}", "",
              f"**Verdict for these two setups: {'GO' if go else 'NOT YET'}** " + ("(every metric repeats in every stretch, all runs ok)" if go else "(see the rows marked no)"), ""]
    out = REPO / f"experiments/results/{day}_pilot/rerun.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
