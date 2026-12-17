"""Looked at after the run of 2026-12-17, so NOT a test: why formula 2 can't be used as it is, and a formula 3 to be confirmed by a new run.
Reads the same files as summarize.py and writes after_the_run.md next to summary.md.  Usage: python3 after_the_run.py <results folder>
"""
import contextlib
import io
import runpy
import sys
from pathlib import Path
from statistics import mean, median

with contextlib.redirect_stdout(io.StringIO()):  # summarize.py rewrites summary.md with the same content; we want its numbers
    s = runpy.run_path(str(Path(__file__).with_name("summarize.py")), run_name="summarize")
cells, versions, limits, rounds, truth, right, FULL = (s[k] for k in ("cells", "versions", "limits", "rounds", "truth", "right", "FULL"))
f2 = s["formulas"]["Formula 2: data in use + garbage while cleanups use x% of the CPUs"][3]
X2 = 1.8  # the value summary.md chose for formula 2
avg = lambda v, limit, key: mean(cells[v, limit, r][key] for r in rounds)

lines = ["# After the run: looked at afterwards, on the same data, so not a test", "",
         "## 1. Formula 2's answer depends on the heap limit that was set", "",
         f"Formula 2 with x = {X2}%, worked out separately at each limit (average of both rounds). It should give the same answer at every limit.", "",
         "| Version | " + " | ".join(f"limit {i + 1}" for i in range(7)) + " |", "|---|" + "---|" * 7]
for v in versions:
    lines.append(f"| {v} | " + " | ".join(f"{limit}: **{mean(f2(cells[v, limit, r], X2) for r in rounds) / FULL:.0f}**" for limit in limits[v]) + " |")
lines += ["", "The cause: the measured CPU per cleanup grows with the limit, from about 10 to about 50 ms. Java's cleanup threads use a little CPU even between",
          "cleanups, and with few cleanups that part is divided over only a few of them.", ""]

# cleanup CPU = a + k x data in use x cleanups per second, over all measured minutes
pts = [(c["live"] * c["cycles"], c["gc_cpu"]) for c in cells.values()]
mx, my = mean(p[0] for p in pts), mean(p[1] for p in pts)
k = sum((p - mx) * (q - my) for p, q in pts) / sum((p - mx) ** 2 for p, _ in pts)
a = my - k * mx
r2 = 1 - sum((q - a - k * p) ** 2 for p, q in pts) / sum((q - my) ** 2 for _, q in pts)
lines += ["## 2. What one cleanup costs", "",
          "A straight line through all measured minutes: cleanup CPU = a + k × data in use × cleanups per second.", "",
          f"- All versions together: a = {a:.4f} CPUs (the part that is always there), k = **{1e6 * k:.1f} µs of CPU per MiB of data in use, per cleanup**, R² = {r2:.3f}"]
for v in versions:
    vp = [(c["live"] * c["cycles"], c["gc_cpu"]) for key, c in cells.items() if key[0] == v]
    vx, vy = mean(p[0] for p in vp), mean(p[1] for p in vp)
    lines.append(f"- {v} alone: k = {1e6 * sum((p - vx) * (q - vy) for p, q in vp) / sum((p - vx) ** 2 for p, _ in vp):.1f} µs per MiB")

f3 = lambda c, x: c["live"] * (1 + c["garbage"] * k / (x / 100 * c["cpus"]))
answer = lambda v, x: median(f3(c, x) / FULL for key, c in cells.items() if key[0] == v)
grid = [x / 100 for x in range(10, 400)]
fit = [x for x in grid if all(right(v, answer(v, x)) for v in ("base", "more-data"))]
every = [x for x in grid if all(right(v, answer(v, x)) for v in versions)]
X3 = every[len(every) // 2]
picked = fit[len(fit) // 2]
lines += ["", "## 3. Formula 3: the cost of a cleanup grows with the data in use", "",
          "heap need = data in use × (1 + garbage rate × k ÷ (x × CPUs)). It uses only numbers that don't depend on the heap limit, and k is the same for every app",
          "on this laptop and JDK. Said differently: the time between cleanups should be k × data in use ÷ (x × CPUs).", "",
          f"- x that works for base and more-data: {fit[0]:g} to {fit[-1]:g}%. The method agreed before the run would have taken the middle, {picked:g}%:",
          "  " + "; ".join(f"{v} {'right' if right(v, answer(v, picked)) else 'WRONG'}" for v in versions) + ".",
          f"- x that works for all four: {every[0]:g} to {every[-1]:g}%. The middle, **{X3:g}%**, gives:", "",
          "| Version | Real sweet spot | Formula 3's limit, median | Lowest and highest over the minutes | Time between cleanups | Right? |", "|---|---|---|---|---|---|"]
for v in versions:
    each = sorted(f3(c, X3) / FULL for key, c in cells.items() if key[0] == v)
    gap = median(c["live"] * k / (X3 / 100 * c["cpus"]) for key, c in cells.items() if key[0] == v)
    lines.append(f"| {v} | {truth[v][1]} MiB (slow at {truth[v][0]}) | {answer(v, X3):.0f} MiB | {each[0]:.0f} to {each[-1]:.0f} MiB | {gap:.2f} s | {'yes' if right(v, answer(v, X3)) else 'no'} |")
lines += ["", f"**To be confirmed** on versions this data doesn't contain, with k = {1e6 * k:.1f} µs per MiB and x = {X3:g}% fixed before that run."]
(Path(sys.argv[1]) / "after_the_run.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
