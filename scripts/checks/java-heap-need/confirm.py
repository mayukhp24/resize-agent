"""Confirmation of formula 3 on app versions it wasn't found on. Writes summary.md and prints it.

Formula 3 (found after the run of 2026-12-17, see after_the_run.md there):
  heap need = data in use × (1 + garbage rate × K ÷ (X × CPUs)), heap limit = need ÷ 0.9
K and X are fixed here before the run and are not fitted to this data. Real sweet spot, "right" and the median over all measured minutes: as in summarize.py.
Formula 3 is confirmed if it is right for every version. The version "base" repeats the first run: its sweet spot should again be 576 MiB (slow at 512).
"""
import contextlib
import io
import runpy
import sys
from pathlib import Path
from statistics import median

K = 29.6e-6  # s of cleanup CPU per MiB of data in use, per cleanup
X = 1.15     # % of the pod's CPUs that cleanups may use

with contextlib.redirect_stdout(io.StringIO()):  # the measurements and the per-version tables come from summarize.py
    s = runpy.run_path(str(Path(__file__).with_name("summarize.py")), run_name="summarize")
cells, versions, truth, right, FULL = (s[k] for k in ("cells", "versions", "truth", "right", "FULL"))
lines = s["lines"][:s["lines"].index("## The formulas")]
f3 = lambda c: c["live"] * (1 + c["garbage"] * K / (X / 100 * c["cpus"]))
lines += [f"## Formula 3 with K = {1e6 * K:g} µs per MiB and X = {X:g}%, fixed before the run", "",
          "| Version | Real sweet spot | Slow at | Formula 3's limit, median | Lowest and highest over the minutes | Right? |", "|---|---|---|---|---|---|"]
ok = {}
for v in versions:
    each = sorted(f3(c) / FULL for key, c in cells.items() if key[0] == v)
    ok[v] = right(v, median(each))
    lines.append(f"| {v} | {truth[v][1]} MiB | {truth[v][0] or 'none'} | {median(each):.0f} MiB | {each[0]:.0f} to {each[-1]:.0f} MiB | {'YES' if ok[v] else 'no'} |")
bad = sum(c["bad"] for c in cells.values())
lines += ["", "## Answer", "",
          f"- Requests that failed or got no answer in the measured time: {bad}. Requests per second, lowest minute: {min(c['requests'] for c in cells.values()):.1f}",
          "- base on 2026-12-17: sweet spot 576 MiB, slow at 512 MiB. Now: " + (f"{truth['base'][1]} MiB, slow at {truth['base'][0]} MiB" if "base" in versions else "not run"), "",
          "**" + ("CONFIRMED: formula 3 is right for every version." if all(ok.values())
                  else "NOT CONFIRMED: formula 3 is wrong for " + ", ".join(v for v in versions if not ok[v]) + ".") + "**"]
(Path(sys.argv[1]) / "summary.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
