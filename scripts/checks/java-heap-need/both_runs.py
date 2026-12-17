"""Looked at after the confirmation run, so NOT a test: does formula 3's shape fit all eight versions of both runs, and with which x?
Also tries a variant that counts only the CPU the app leaves over (pod CPU limit minus the app's own CPU use).
Usage: python3 both_runs.py <first run folder> <confirmation run folder>   Writes after_the_run.md in the confirmation folder.
"""
import contextlib
import csv
import io
import runpy
import sys
from pathlib import Path
from statistics import median

K = 29.6e-6  # s of cleanup CPU per MiB of data in use (first run, after_the_run.md)
folders = [Path(f) for f in sys.argv[1:3]]
cells, truth, order = {}, {}, []
for n, folder in enumerate(folders):
    sys.argv = ["summarize.py", str(folder)]
    with contextlib.redirect_stdout(io.StringIO()):  # summarize.py rewrites the folder's summary.md with the same content
        s = runpy.run_path(str(Path(__file__).with_name("summarize.py")), run_name="summarize")
    if n == 1:  # confirm.py wrote the confirmation folder's summary.md: put it back
        with contextlib.redirect_stdout(io.StringIO()):
            runpy.run_path(str(Path(__file__).with_name("confirm.py")), run_name="confirm")
    for w in csv.DictReader(open(Path(folder) / "windows.csv")):
        v, r, limit, start, end = w["version"], int(w["round"]), int(w["limit_mib"]), int(w["start"]), int(w["end"])
        cg = [x for x in csv.DictReader(open(Path(folder) / f"{v}_round{r}_cgroup.csv")) if start <= float(x["time"]) <= end]
        c = s["cells"][v, limit, r]
        c["app_cpu"] = (int(cg[-1]["cpu_usage_us_total"]) - int(cg[0]["cpu_usage_us_total"])) / 1e6 / (float(cg[-1]["time"]) - float(cg[0]["time"])) - c["gc_cpu"]
    name = (lambda v: v) if n == 0 else (lambda v: v + " (2nd run)")
    for (v, limit, r), c in s["cells"].items():
        cells[name(v), limit, r] = c
    for v in s["versions"]:
        truth[name(v)] = s["truth"][v]
        order.append(name(v))
FULL, MOST_ABOVE = s["FULL"], s["MOST_ABOVE"]
right = lambda v, limit: (truth[v][0] is None or limit > truth[v][0]) and limit <= MOST_ABOVE * truth[v][1]
mine = lambda v: [c for k, c in cells.items() if k[0] == v]

lines = ["# Both runs together: looked at after the confirmation run, so not a test", "",
         "| Version | CPUs | App's own CPU | Left over | Data in use | Garbage MiB/s | Real sweet spot | Slow at | Time between collections that would be right |",
         "|---|---|---|---|---|---|---|---|---|"]
for v in order:
    cs = mine(v)
    L, g = median(c["live"] for c in cs), median(c["garbage"] for c in cs)
    lo = (truth[v][0] * FULL - L) / g if truth[v][0] else 0
    lines.append(f"| {v} | {cs[0]['cpus']:g} | {median(c['app_cpu'] for c in cs):.2f} | {cs[0]['cpus'] - median(c['app_cpu'] for c in cs):.2f} | {L:.0f} MiB | {g:.0f} | {truth[v][1]} MiB"
                 f" | {truth[v][0] or 'none'} | {lo:.2f} to {(MOST_ABOVE * truth[v][1] * FULL - L) / g:.2f} s |")
shapes = {
    "Formula 3, all CPUs of the pod": lambda c, x: c["live"] * (1 + c["garbage"] * K / (x / 100 * c["cpus"])),
    "Variant, only the CPU the app leaves over": lambda c, x: c["live"] * (1 + c["garbage"] * K / (x / 100 * (c["cpus"] - c["app_cpu"]))),
}
lines += ["", "Which x makes each shape right for the versions (grid of 0.01%):", ""]
for title, f in shapes.items():
    fits = lambda vs: [x / 100 for x in range(10, 800) if all(right(v, median(f(c, x / 100) / FULL for c in mine(v))) for v in vs)]
    first, every = fits([v for v in order if "2nd" not in v]), fits(order)
    span = lambda xs: f"{xs[0]:g} to {xs[-1]:g}%" if xs else "none"
    lines.append(f"- {title}: first run's 4 versions {span(first)}; all 8 versions **{span(every)}**")
x3 = 1.15
lines += ["", f"Formula 3 with the x fixed before the confirmation run ({x3}%), and how far it is from the 25% allowed above the sweet spot:", "",
          "| Version | Real sweet spot | Most allowed | Formula 3 | Right? |", "|---|---|---|---|---|"]
for v in order:
    a = median(shapes["Formula 3, all CPUs of the pod"](c, x3) / FULL for c in mine(v))
    lines.append(f"| {v} | {truth[v][1]} MiB | {MOST_ABOVE * truth[v][1]:.0f} MiB | {a:.0f} MiB | {'yes' if right(v, a) else 'no, ' + format(100 * (a / (MOST_ABOVE * truth[v][1]) - 1), '.1f') + '% over'} |")
(folders[1] / "after_the_run.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
