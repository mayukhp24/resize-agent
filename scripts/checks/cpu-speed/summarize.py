"""Pick the highest speed limit that keeps the busy pod steady. Writes summary.md and prints it.

The limits were agreed with Mayukh before the run; "clearly below 100 C" was fixed as 90 C when this was written, also before the run.
"""
import csv
import sys
from pathlib import Path
from statistics import mean

out = Path(sys.argv[1])
WORK_OFF, SINK, HOTTEST = 0.01, 0.01, 90
with open(out / "samples.csv") as f:
    rows = list(csv.DictReader(f))
# The pod prints its work a fraction of a second after the full second, so the last row of each phase already contains the switch to the
# next one. Leave it out. (Found in the short pass of 2026-12-16: the last phase seemed to lose 38% of one second.)
rows = [a for a, b in zip(rows, rows[1:]) if (a["limit_pct"], a["part"]) == (b["limit_pct"], b["part"])]
values = sorted({int(r["limit_pct"]) for r in rows}, reverse=True)
phases = list(dict.fromkeys(r["phase"] for r in rows))
HEAVY = phases[-1]


def speed(rs):
    """Work per second over consecutive rows."""
    return (int(rs[-1]["work_total"]) - int(rs[0]["work_total"])) / (int(rs[-1]["time"]) - int(rs[0]["time"]))


lines = [f"A pod that keeps 4 CPUs busy, measured for {len(rows) // len(values)} s at each limit. Work and its differences compare with the same pod alone at the same limit. "
         f"\"{HEAVY}\" is one stretch of {sum(r['phase'] == HEAVY for r in rows) // len(values)} s; the others were measured before and after it.", "",
         "| Limit | Work per second, alone | With wrk2 | With wrk2 + 8 busy CPUs | End of that against its start | CPUs used, lowest | Clock alone | Clock, heaviest load | Hottest | Overheating events | Result |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
passed = []
for value in values:
    mine = [r for r in rows if int(r["limit_pct"]) == value]
    parts = {}
    for r in mine:
        parts.setdefault(r["part"], []).append(r)
    by_phase = {p: [rs for rs in parts.values() if rs[0]["phase"] == p] for p in phases}
    work = {p: mean(speed(rs) for rs in by_phase[p]) for p in phases}
    off = {p: work[p] / work["alone"] - 1 for p in phases}
    heavy = by_phase[HEAVY][0]
    minute = min(60, len(heavy) // 3)
    sink = speed(heavy[-minute:]) / speed(heavy[:minute]) - 1
    cpus = min((int(rs[-1]["cpu_usage_us_total"]) - int(rs[0]["cpu_usage_us_total"])) / 1e6 / (int(rs[-1]["time"]) - int(rs[0]["time"])) for rs in parts.values())
    clock = lambda p: mean(float(r["clock_ghz"]) for rs in by_phase[p] for r in rs)
    hottest = max(int(r["temperature_c"]) for r in mine)
    events = int(mine[-1]["overheating_count"]) - int(mine[0]["overheating_count"])
    why = [text for bad, text in [(any(abs(v) > WORK_OFF for v in off.values()), "work changes"), (sink < -SINK, "gets slower"),
                                  (hottest > HOTTEST, "too hot"), (events > 0, "overheated")] if bad]
    if not why:
        passed.append(value)
    lines.append(f"| {value}% | {work['alone']:.0f} | {100 * off['wrk2']:+.2f}% | {100 * off[HEAVY]:+.2f}% | {100 * sink:+.2f}% | {cpus:.3f} | {clock('alone'):.2f} GHz | "
                 f"{clock(HEAVY):.2f} GHz | {hottest} C | {events} | {'PASS' if not why else 'FAIL: ' + ', '.join(why)} |")
lines += ["", f"To pass: work within {100 * WORK_OFF:.0f}% of the pod alone in every phase, no more than {100 * SINK:.0f}% slower at the end of the heaviest phase than at its start, "
          f"never above {HOTTEST} C, no overheating event.", "",
          f"**Highest limit that passes: {max(passed)}%**" if passed else "**No limit passes.**"]
(out / "summary.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
