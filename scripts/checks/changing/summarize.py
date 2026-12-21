#!/usr/bin/env python3
"""Summary of the changing-load runs (D-025): did the load follow the plan, and how did each runtime meet each load level
at the small and the big pod size. No sudo.

    python3 scripts/checks/changing/summarize.py experiments/results/2026-12-21_ch-*  > summary.md

A run's folder name is ch-<app>-<runtime>-<pattern>[-aws]-r<n>[b]. The plan comes from the run's own config.toml: a base wrk2 for
the whole run plus [[load.step]] wrk2 runs on top. A row of run.csv at time T holds the load of the second that ends at T
(wrk2's second T - 1), so row t is compared with the plan at t - 1.

1. Per setup: runs (ok / all), requests due, failed and unanswered, seconds whose requests due differ from the plan by more than
   3% + 2 (and how many of them are the first or last second of a load step), and how long the memory decrease took (from
   "resize asked" back to the starting size to "memory limit applied").
2. Per runtime, app and size, per load level (share of R): the per-second p99 latency as mean (as in the steady summary; it
   carries the slow seconds) and median (a typical second), mean CPU used, mean CPU throttled (ms per s) and mean memory in use, with the pod small (starting size, before the resize up and after the memory
   decrease applied) and big (after the resize up applied). Only seconds whose level has held for 3 s or more, so a level change
   doesn't leak into the next level. Only runs with status ok; the others are listed.
"""
import csv
import re
import statistics
import sys
import tomllib
from collections import defaultdict
from pathlib import Path

LEVELS = [(1 / 3, "R/3"), (2 / 3, "2/3 R"), (1.0, "R"), (1.2, "1.2 R")]
NAME = re.compile(r"ch-(\w+)-(java|python|go)-(steps|spikes|waves)(-aws)?-r\d+b?$")


def plan(cfg):
    """{second: requests due} for every second of the run, from the config."""
    load = cfg["load"]
    due = {}
    for s in range(-cfg["warmup_s"], cfg["duration_s"]):
        due[s] = load["rate"] + sum(x["rate"] for x in load.get("step", []) if x["at_s"] <= s < x["at_s"] + x["for_s"])
    return due


def edges(cfg):
    """Seconds that are the first or last second of a load step."""
    out = set()
    for x in cfg["load"].get("step", []):
        out |= {x["at_s"], x["at_s"] + x["for_s"] - 1, x["at_s"] + x["for_s"]}
    return out


def level_of(rate, base):
    r = rate / (3 * base)                      # base = R/3, rounded, so this is close to the share of R
    return min(LEVELS, key=lambda lv: abs(lv[0] - r))[1]


def status_of(folder):
    for line in (folder / "meta.md").read_text().splitlines():
        if line.startswith("- Status: "):
            return line[len("- Status: "):]
    return "?"


def memory_decrease_s(folder, small_mib):
    """Seconds from the resize back to the starting size being asked to its memory limit being applied."""
    asked = applied = None
    for e in csv.DictReader(open(folder / "events.csv")):
        if e["event"].startswith("resize asked") and asked is None and applied is None and f"/ " in e["event"]:
            if e["event"].endswith(small_mib):
                asked = float(e["time"])
        elif asked is not None and e["event"].startswith("memory limit applied"):
            applied = float(e["time"])
            break
    return applied - asked if asked and applied else None


def one_run(folder):
    cfg = tomllib.loads((folder / "config.toml").read_text())
    due, edge = plan(cfg), edges(cfg)
    rows = [r for r in csv.DictReader(open(folder / "run.csv")) if r["phase"] == "measured"]
    small_cpu = float(rows[0]["cpu_limit_cores"])
    small_mem = cfg["pod"]["memory"]
    tot = defaultdict(int)
    off, off_edge = 0, 0
    per = defaultdict(lambda: defaultdict(list))   # (level, size) -> column -> values
    for r in rows:
        t = int(float(r["t"]))
        s = t - 1                                   # the load second this row holds
        for k in ("req_due", "req_failed", "req_unanswered"):
            tot[k] += int(float(r[k] or 0))
        p = due.get(s)
        if p is None:
            continue
        d = int(float(r["req_due"] or 0))
        if abs(d - p) > 0.03 * p + 2:
            off += 1
            off_edge += any(s + k in edge for k in (-1, 0, 1))
        if not (due.get(s - 1) == p and due.get(s - 2) == p):
            continue                                # level held for under 3 s
        size = "small" if abs(float(r["cpu_limit_cores"]) - small_cpu) < 1e-6 else "big"
        lv = level_of(p, cfg["load"]["rate"])
        for col in ("lat_p99_ms", "cpu_used_cores", "cpu_throttled_ms", "mem_current_mib"):
            if r[col] != "":
                per[(lv, size)][col].append(float(r[col]))
    return dict(due=tot["req_due"], failed=tot["req_failed"], unanswered=tot["req_unanswered"], off=off, off_edge=off_edge,
                mem_down_s=memory_decrease_s(folder, small_mem), per=per)


def fmt_range(v, f="{:.0f}"):
    v = [x for x in v if x is not None]
    if not v:
        return "-"
    lo, hi = f.format(min(v)), f.format(max(v))
    return lo if lo == hi else f"{lo} to {hi}"


def main(folders):
    runs, notok, counts = defaultdict(list), [], defaultdict(lambda: [0, 0])
    for f in sorted(map(Path, folders)):
        m = NAME.search(f.name)
        if not m or not (f / "meta.md").exists():
            continue
        app, rt, pattern, aws = m[1], m[2], m[3], bool(m[4])
        key = (rt, app, "AWS size" if aws else "normal", pattern)
        counts[key][1] += 1
        st = status_of(f)
        if st != "ok":
            notok.append(f"{f.name}: {st}")
            continue
        counts[key][0] += 1
        runs[key].append(one_run(f))

    order = lambda k: (["java", "python", "go"].index(k[0]), k[1], k[2] != "normal", ["steps", "spikes", "waves"].index(k[3]))
    print("## Did the runs go to plan\n")
    print("| Runtime | App | Size | Pattern | Runs ok | Requests due | Failed | Unanswered | Seconds off plan (at a step edge) | Memory decrease, s |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    T = defaultdict(int)
    for k in sorted(counts, key=order):
        rs = runs.get(k, [])
        due, fail, una = (sum(r[x] for r in rs) for x in ("due", "failed", "unanswered"))
        off, oe = sum(r["off"] for r in rs), sum(r["off_edge"] for r in rs)
        for x, v in (("ok", counts[k][0]), ("all", counts[k][1]), ("due", due), ("failed", fail), ("una", una), ("off", off), ("oe", oe)):
            T[x] += v
        print(f"| {k[0]} | {k[1]} | {k[2]} | {k[3]} | {counts[k][0]} of {counts[k][1]} | {due:,} | {fail} | {una} | {off} ({oe}) | "
              f"{fmt_range([r['mem_down_s'] for r in rs], '{:.1f}')} |")
    print(f"| **all** | | | | **{T['ok']} of {T['all']}** | **{T['due']:,}** | **{T['failed']}** | **{T['una']}** | **{T['off']} ({T['oe']})** | |")

    print("\n## Each load level, small pod and big pod\n")
    print("Per-second p99 latency in ms as mean / median (the mean carries the slow seconds, the median is a typical second), "
          "mean CPU used (CPUs), mean CPU throttled (ms per s), mean memory in use (MiB); all patterns and repeats together.\n")
    print("| Runtime | App | Size | Level | p99 small | p99 big | CPU small | CPU big | Throttled small | Throttled big | Memory small | Memory big |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    pooled = defaultdict(lambda: defaultdict(list))
    for k, rs in runs.items():
        for r in rs:
            for (lv, size), cols in r["per"].items():
                for col, v in cols.items():
                    pooled[(k[0], k[1], k[2], lv)][(size, col)] += v
    for key in sorted(pooled, key=lambda k: (["java", "python", "go"].index(k[0]), k[1], k[2] != "normal",
                                             [n for _, n in LEVELS].index(k[3]))):
        P = pooled[key]
        def cell(size, col, f, agg):
            v = P.get((size, col))
            return f.format(agg(v)) if v else "-"
        print(f"| {key[0]} | {key[1]} | {key[2]} | {key[3]} | "
              f"{cell('small', 'lat_p99_ms', '{:.2f}', statistics.mean)} / {cell('small', 'lat_p99_ms', '{:.2f}', statistics.median)} | "
              f"{cell('big', 'lat_p99_ms', '{:.2f}', statistics.mean)} / {cell('big', 'lat_p99_ms', '{:.2f}', statistics.median)} | "
              f"{cell('small', 'cpu_used_cores', '{:.3f}', statistics.mean)} | {cell('big', 'cpu_used_cores', '{:.3f}', statistics.mean)} | "
              f"{cell('small', 'cpu_throttled_ms', '{:.1f}', statistics.mean)} | {cell('big', 'cpu_throttled_ms', '{:.1f}', statistics.mean)} | "
              f"{cell('small', 'mem_current_mib', '{:.0f}', statistics.mean)} | {cell('big', 'mem_current_mib', '{:.0f}', statistics.mean)} |")
    if notok:
        print("\nNot used (status not ok):\n" + "\n".join(f"- {s}" for s in notok))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
