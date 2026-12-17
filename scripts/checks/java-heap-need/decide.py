"""Deciding run: which heap need formula becomes the label for the ML? Writes summary.md and prints it.

Fixed before the run (2026-12-17), none of these numbers is fitted to this run's data:
- Formula 2: data in use + garbage rate × (measured cleanup CPU per cleanup) ÷ (X2 × CPUs), X2 = 1.8% (chosen in the first run).
- Formula 3: data in use × (1 + garbage rate × K ÷ (X3 × CPUs)), K = 29.6 µs per MiB, X3 = 1.25% (middle of what fits all 8 versions of the first two runs).
- Variant 3s: as formula 3 with the CPU the app leaves over (pod limit minus the pod's CPU use minus cleanup CPU) instead of all CPUs, XS = 3.5%
  (middle of what fits all 8 versions).
The limit is need ÷ 0.9. Real sweet spot and "right" (median over all minutes above the largest slow limit and at most 25% above the sweet spot): as in summarize.py.
New rule: a label must not follow the limit in force. "Steady" means: worked out separately at each limit (average of both rounds), its highest answer is at most
25% above its lowest.
A candidate passes if it is right AND steady for all four versions. If more than one passes, the simplest is used: formula 3, then variant 3s, then formula 2.
"""
import contextlib
import csv
import io
import runpy
import sys
from pathlib import Path
from statistics import mean, median

X2, K, X3, XS, STEADY = 1.8, 29.6e-6, 1.25, 3.5, 1.25
out = Path(sys.argv[1])
with contextlib.redirect_stdout(io.StringIO()):  # the measurements and the per-version tables come from summarize.py
    s = runpy.run_path(str(Path(__file__).with_name("summarize.py")), run_name="summarize")
cells, versions, limits, rounds, truth, right, FULL = (s[k] for k in ("cells", "versions", "limits", "rounds", "truth", "right", "FULL"))
for w in csv.DictReader(open(out / "windows.csv")):  # the app's own CPU, for variant 3s
    v, r, limit, start, end = w["version"], int(w["round"]), int(w["limit_mib"]), int(w["start"]), int(w["end"])
    cg = [x for x in csv.DictReader(open(out / f"{v}_round{r}_cgroup.csv")) if start <= float(x["time"]) <= end]
    c = cells[v, limit, r]
    c["app_cpu"] = (int(cg[-1]["cpu_usage_us_total"]) - int(cg[0]["cpu_usage_us_total"])) / 1e6 / (float(cg[-1]["time"]) - float(cg[0]["time"])) - c["gc_cpu"]
candidates = {
    f"Formula 3 (X = {X3}%)": lambda c: c["live"] * (1 + c["garbage"] * K / (X3 / 100 * c["cpus"])),
    f"Variant 3s, CPU left over (X = {XS}%)": lambda c: c["live"] * (1 + c["garbage"] * K / (XS / 100 * (c["cpus"] - c["app_cpu"]))),
    f"Formula 2 (X = {X2}%)": lambda c: c["live"] + c["garbage"] * c["per_cycle"] / (X2 / 100 * c["cpus"]),
}
lines = s["lines"][:s["lines"].index("## The formulas")]
passed = []
for title, f in candidates.items():
    lines += [f"## {title}", "", "| Version | Real sweet spot | Slow at | Answer, median | Right? | Answer at each limit, lowest to highest | Steady? |", "|---|---|---|---|---|---|---|"]
    good = True
    for v in versions:
        a = median(f(c) / FULL for key, c in cells.items() if key[0] == v)
        per = [mean(f(cells[v, limit, r]) for r in rounds) / FULL for limit in limits[v]]
        ok, steady = right(v, a), max(per) <= STEADY * min(per)
        good &= ok and steady
        lines.append(f"| {v} | {truth[v][1]} MiB | {truth[v][0] or 'none'} | {a:.0f} MiB | {'yes' if ok else 'NO'} | {min(per):.0f} to {max(per):.0f} MiB | {'yes' if steady else 'NO'} |")
    lines += ["", f"**{'PASSES' if good else 'fails'}**", ""]
    if good:
        passed.append(title)
bad = sum(c["bad"] for c in cells.values())
lines += ["## Answer", "", f"- Requests that failed or got no answer in the measured time: {bad}. Requests per second, lowest minute: {min(c['requests'] for c in cells.values()):.1f}", "",
          "**" + (f"USE: {passed[0]}" + (f" (also passing: {', '.join(passed[1:])})" if passed[1:] else "") if passed else "NONE of the three passes.") + "**"]
(out / "summary.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
