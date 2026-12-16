"""Turn one Gunicorn worker check run into a table and PASS/FAIL lines. Called by run.sh."""
import csv
import json
import sys
from pathlib import Path

out, burst, blocked, container, restarts, exit_code, reason = Path(sys.argv[1]), *sys.argv[2:8]
events = [(int(r["time"]), r["event"]) for r in csv.DictReader(open(out / "events.csv"))]
samples = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(open(out / "samples.csv"))]
info = {name: json.load(open(out / f"info_{name}.json")) for name in ("start", "resized")}
t = {name: start for start, name in events}

SETTLE = 5  # seconds skipped after each change
ph = {}
for (start, name), (end, _) in zip(events, events[1:]):
    rows = [r for r in samples if start + SETTLE <= r["time"] < end]
    if not rows:
        continue
    last = rows[-1]
    ph[name] = dict(
        workers=int(last["workers"]), cpu_limit=last["cpu_limit"], limit=int(last["memory_limit_mib"]),
        cpu=sum(r["cpu_used"] for r in rows) / len(rows), used=int(last["memory_used_mib"]),
        rps=sum(r["requests_ok"] for r in rows) / len(rows))

lines = ["Values are from 5 s after each change to the next change: CPU used and requests per second are averages, the "
         "rest are the last sample. Steps shorter than that are left out. The requests per second only show how much "
         "work got done; this is not a performance measurement.", "",
         "| Step | Pod limit (CPUs, MiB) | Workers | CPUs used | Memory used (MiB) | Requests/s |", "|---|---|---|---|---|---|"]
for name, v in ph.items():
    lines.append(f"| {name} | {v['cpu_limit']:g}, {v['limit']} | {v['workers']} | {v['cpu']:.2f} | {v['used']} | {v['rps']:.0f} |")

before_end = [r for r in samples if r["time"] < t["one_too_many"]]
failed, ok = (int(sum(r[k] for r in before_end)) for k in ("requests_failed", "requests_ok"))
oom_before = int(before_end[-1]["oom_kill"])
seen = [(i["os.cpu_count"], i["os.process_cpu_count"], i["cgroup cpu.max"], i["cgroup memory.max"]) for i in info.values()]
lines += ["",
          f"- What Python sees at start: `os.cpu_count()` {seen[0][0]}, `os.process_cpu_count()` {seen[0][1]}; cgroup `cpu.max` {seen[0][2]}, `memory.max` {seen[0][3]}",
          f"- What Python sees after the resize up: `os.cpu_count()` {seen[1][0]}, `os.process_cpu_count()` {seen[1][1]}; cgroup `cpu.max` {seen[1][2]}, `memory.max` {seen[1][3]}",
          f"- 3 `TTIN` signals sent at once added {burst} worker(s)",
          f"- Pod shrunk first: waited {t['pod_first_waiting'] - t['pod_first']} s with no effect until the workers were removed, then applied {t['pod_first_applied'] - t['pod_first_waiting']} s later",
          f"- Workers removed first: resize applied {t['workers_first_applied'] - t['workers_first_resize']} s after it was requested",
          f"- Requests before the last step: {ok} answered, {failed} failed", ""]

checks = [
    ("TTIN adds workers live: 1 to 3", ph["workers_3"]["workers"] == 3),
    ("TTOU removes them again, and their memory comes back", ph["workers_1"]["workers"] == 1 and ph["workers_1"]["used"] < ph["start"]["used"] + 20),
    ("TTOU with 1 worker left does nothing", ph["ttou_at_1"]["workers"] == 1),
    ("After the resize up the pod has 2 CPUs, but Gunicorn still has 1 worker and uses at most 1 CPU",
     ph["resize_up"]["cpu_limit"] == 2 and ph["resize_up"]["workers"] == 1 and ph["resize_up"]["cpu"] <= 1.05),
    ("Python reports the laptop's 24 CPUs before and after the resize", all(s[:2] == (24, 24) for s in seen)),
    ("A second worker uses the second CPU", ph["workers_2"]["workers"] == 2 and ph["workers_2"]["cpu"] > 1.8),
    ("More workers than CPUs use more memory but no more CPU", ph["workers_5"]["used"] > 2 * ph["workers_2"]["used"] and ph["workers_5"]["cpu"] <= 2.05),
    ("Pod shrunk first: the resize waits while the workers use more than the new limit", "below current usage" in blocked and ph["pod_first"]["limit"] == 2048),
    ("Removing workers lets the waiting resize finish", ph["pod_first_applied"]["limit"] == 1024),
    ("Workers removed first, then the pod shrunk: the resize finishes", ph["workers_first_applied"]["limit"] == 1024),
    ("No failed request, restart or OOM kill through all of the above", failed == 0 and oom_before == 0 and container == "same" and restarts == "0"),
    ("One worker too many for the memory limit kills the whole pod, not just that worker", reason == "OOMKilled" and exit_code == "137"),
]
lines += [f"- {'PASS' if passed else 'FAIL'}: {text}" for text, passed in checks]
(out / "summary.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
sys.exit(0 if all(passed for _, passed in checks) else 1)
