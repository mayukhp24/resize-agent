#!/usr/bin/env python3
"""Summary of the steady-load runs (D-025): per setup, the mean of each stretch over its repeats. No sudo.

    python3 scripts/checks/steady/summarize.py experiments/results/2026-12-20_st-*  > summary.md

A run's folder name is st-<app>-<runtime>-<setup>-r<n> (setups: normal = knob following each resize, noknob = knob left alone,
half = half the pilot's load, aws = AWS size). Each run has three stretches of 80 s, measured from 80 s after the start or a resize
(D-024): before (t 80-160, starting size), up (t 240-320, after the resize up) and down (t 400-480, after the resize back).
Per stretch: CPU used (CPUs), p99 latency (ms) and memory in use (MiB), the mean of each run's mean over its repeats, with the
spread between repeats ((max - min) / mean, %). Only runs with status ok are used; the others are listed.
"""
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

STRETCHES = {"before": (80, 160), "up": (240, 320), "down": (400, 480)}
COLS = {"CPU used": "cpu_used_cores", "p99 ms": "lat_p99_ms", "memory MiB": "mem_current_mib"}
SETUPS = ["normal", "noknob", "half", "aws"]


def run_means(folder):
    rows = [r for r in csv.DictReader(open(folder / "run.csv")) if r["phase"] == "measured"]
    out = {}
    for s, (a, b) in STRETCHES.items():
        for name, col in COLS.items():
            v = [float(r[col]) for r in rows if r[col] and a < float(r["t"]) <= b]
            out[(s, name)] = sum(v) / len(v) if v else None
    return out


def main(folders):
    groups, skipped = defaultdict(list), []
    for f in map(Path, folders):
        m = re.search(r"st-(\w+)-(java|python|go)-(\w+)-r\d+\w*$", f.name)
        if not m or not (f / "meta.md").exists():
            continue
        status = next((l[len("- Status: "):] for l in (f / "meta.md").read_text().splitlines() if l.startswith("- Status: ")), "?")
        if status != "ok":
            skipped.append(f"{f.name}: {status}")
            continue
        groups[(m[2], m[1], m[3])].append(run_means(f))
    print("| Runtime | App | Setup | Runs | Stretch | CPU used | p99 ms | memory MiB |")
    print("|---|---|---|---|---|---|---|---|")
    for (rt, app, setup) in sorted(groups, key=lambda k: (k[0], k[1], SETUPS.index(k[2]) if k[2] in SETUPS else 9)):
        runs = groups[(rt, app, setup)]
        for s in STRETCHES:
            cells = []
            for name in COLS:
                v = [r[(s, name)] for r in runs if r[(s, name)] is not None]
                mean = sum(v) / len(v)
                spread = (max(v) - min(v)) / mean * 100 if mean else 0
                fmt = "{:.3f}" if name == "CPU used" else ("{:.2f}" if name == "p99 ms" else "{:.0f}")
                cells.append(f"{fmt.format(mean)} ({spread:.0f}%)")
            print(f"| {rt} | {app} | {setup} | {len(runs)} | {s} | " + " | ".join(cells) + " |")
    if skipped:
        print("\nNot used (status not ok):\n" + "\n".join(f"- {s}" for s in skipped))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
