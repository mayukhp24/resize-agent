#!/usr/bin/env python3
"""Build the dataset folder from the run folders (CHECKLIST phase 8, D-012, D-025). No sudo.

    python3 scripts/dataset/build.py

Reads every steady-load run (experiments/results/2026-12-20_st-*), changing-load run (experiments/results/2026-12-21_ch-*) and varied
Java run (experiments/results/*_vr-*, D-030; none yet) whose meta.md says "Status: ok", and writes:

    dataset/steady/<runtime>.csv    every row of every run's run.csv, runs one after the other (warmup and after rows included)
    dataset/mixed/<runtime>.csv     the same for the changing-load runs
    dataset/varied/java.csv         the same for the varied runs, once there are any
    dataset/runs.csv                one row per run: what it was (app, setup or pattern, pod sizes, load, repeat), row counts, source folder

The rows are copied as they are: nothing is filtered, smoothed or relabelled, so each file can be checked against its run folder.
The same command always gives the same files.
"""
import csv
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "experiments" / "results"
OUT = ROOT / "dataset"
KINDS = {"steady": "2026-12-20_st-*", "mixed": "2026-12-21_ch-*", "varied": "*_vr-*"}
NAME = re.compile(r"_(st|ch|vr)-(keywords|sessions)-(java|python|go)-(\w+?)(-aws)?-r(\d+)(b?)$")
RUNTIMES = ["java", "python", "go"]
RUN_COLS = ["run_id", "kind", "runtime", "app", "setup", "pod_size", "program_told", "rate_rps", "connections",
            "cpu_start", "memory_start", "cpu_after_up", "memory_after_up", "resize_up_s", "resize_down_s",
            "warmup_s", "duration_s", "repeat", "rows", "measured_rows", "commit", "source"]


def meta(folder):
    out = {}
    for line in (folder / "meta.md").read_text().splitlines():
        m = re.match(r"- ([^:]+): (.*)", line)
        if m:
            out[m[1]] = m[2]
    return out


def run_info(kind, folder, m, cfg, rows):
    knob_keys = {"knob", "knob_share"}
    up, down = cfg["event"][0], cfg["event"][1]
    if kind == "steady":
        setup, size = m[4], ("aws" if m[4] == "aws" else "normal")
        rate = cfg["load"]["rate"]
    else:
        setup, size = m[4], ("aws" if m[5] else "normal")
        # R, the reference rate: the warmup runs at R (base R/3 plus the steps on during the warmup)
        rate = cfg["load"]["rate"] + sum(s["rate"] for s in cfg["load"].get("step", []) if s["at_s"] <= -1 < s["at_s"] + s["for_s"])
    told = "yes" if knob_keys & set(up) else "no"
    conns = cfg["load"]["connections"] + (sum(s["connections"] for s in cfg["load"].get("step", []) if s["at_s"] <= -1 < s["at_s"] + s["for_s"])
                                          if kind != "steady" else 0)
    mt = meta(folder)
    return dict(run_id=folder.name, kind=kind, runtime=m[3], app=m[2], setup=setup, pod_size=size, program_told=told, rate_rps=rate,
                connections=conns, cpu_start=cfg["pod"]["cpu"], memory_start=cfg["pod"]["memory"], cpu_after_up=up["cpu"],
                memory_after_up=up["memory"], resize_up_s=up["at_s"], resize_down_s=down["at_s"], warmup_s=cfg["warmup_s"],
                duration_s=cfg["duration_s"], repeat=int(m[6]), rows=len(rows), measured_rows=sum(r["phase"] == "measured" for r in rows),
                commit=mt.get("Commit", ""), source=f"experiments/results/{folder.name}")


def main():
    runs = []
    for kind, pattern in KINDS.items():
        per_rt = {rt: [] for rt in RUNTIMES}
        header = {}
        for folder in sorted(RESULTS.glob(pattern)):
            m = NAME.search(folder.name)
            if not m or not (folder / "meta.md").exists() or meta(folder).get("Status") != "ok":
                continue
            with open(folder / "run.csv", newline="") as f:
                reader = csv.DictReader(f)
                rows = list(reader)
                cols = reader.fieldnames
            rt = m[3]
            if rt in header and header[rt] != cols:
                raise SystemExit(f"{folder.name}: columns differ from the other {rt} runs")
            header[rt] = cols
            per_rt[rt].append(rows)
            cfg = tomllib.loads((folder / "config.toml").read_text())
            runs.append(run_info(kind, folder, m, cfg, rows))
        for rt in header:
            (OUT / kind).mkdir(parents=True, exist_ok=True)
            with open(OUT / kind / f"{rt}.csv", "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=header[rt], lineterminator="\n")
                w.writeheader()
                for rows in per_rt[rt]:
                    w.writerows(rows)
            n = sum(len(r) for r in per_rt[rt])
            print(f"dataset/{kind}/{rt}.csv: {len(per_rt[rt])} runs, {n} rows, {len(header[rt])} columns")
    with open(OUT / "runs.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=RUN_COLS, lineterminator="\n")
        w.writeheader()
        w.writerows(runs)
    print(f"dataset/runs.csv: {len(runs)} runs")


if __name__ == "__main__":
    main()
