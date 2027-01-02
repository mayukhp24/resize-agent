"""The last seconds of the pair runs whose pod was killed for memory. Looked at after the run (not one of the rules in compare.py). Writes killed.md next to summary.md.

    python3 scripts/checks/pairs/killed.py DATE
"""
import csv
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
MIB = 1024 ** 2


def last_seconds(run, n=5):
    t0 = json.loads((run / "raw/run.json").read_text())["t0"]
    rows = [{k: float(v) for k, v in r.items() if v} for r in csv.DictReader(open(run / "raw/cgroup.csv"))]
    app = {int(m[1]): [float(x) for x in m[0].split(",")[2:]] for m in (re.match(r"(\d{10}),.*", line) for line in (run / "raw/app.log").read_text().splitlines()) if m}
    out = []
    for a, b in list(zip(rows, rows[1:]))[-n:]:
        dt = b["time"] - a["time"]
        out.append((b["time"] - t0, (b["cpu_usage_us_total"] - a["cpu_usage_us_total"]) / dt / 1e6, (b["cpu_throttled_us_total"] - a["cpu_throttled_us_total"]) / dt / 1e3,
                    app.get(round(b["time"]), [float("nan")])[0], b["memory_current_bytes"] / MIB, b["memory_limit_bytes"] / MIB))
    return out


if __name__ == "__main__":
    day = sys.argv[1]
    res = REPO / "experiments/results"
    runs = [r for r in sorted(res.glob(f"{day}_pair-*")) if "OOMKilled" in (r / "meta.md").read_text()]
    lines = ["# Pair runs whose pod was killed for memory", "", "Looked at after the run (`scripts/checks/pairs/killed.py`). Traffic doubles at 150 s, the resize would come at 160 s. The last seconds before the kill, one row per second:"]
    for r in runs:
        lines += ["", f"## {r.name}", "", "| Second | CPUs used of 2 | Throttled | Highest heap use in the second | Pod memory | Pod limit |", "|---|---|---|---|---|---|"]
        lines += [f"| {t:.0f} | {cpu:.2f} | {thr:.0f} ms | {f'{heap:.0f} MiB' if heap == heap else 'not printed any more'} | {mem:.0f} MiB | {lim:.0f} MiB |" for t, cpu, thr, heap, mem, lim in last_seconds(r)]
    (res / f"{day}_pairs" / "killed.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
