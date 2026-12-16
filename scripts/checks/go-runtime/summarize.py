"""Turn one Go resize check run into tables and PASS/FAIL lines. Called by run.sh."""
import csv
import sys
from pathlib import Path

out, blocked, container, restarts, exit_code, reason = Path(sys.argv[1]), *sys.argv[2:7]


def load(name):
    with open(out / name) as f:
        return list(csv.DictReader(f))


events = [(int(r["time"]), r["event"]) for r in load("events.csv")]
app, cgroup, changes = load("app.csv"), load("cgroup.csv"), load("changes.csv")
t = {name: start for start, name in events}

SETTLE = 5  # seconds skipped after each change
ph = {}
for (start, name), (end, _) in zip(events, events[1:]):
    a = [r for r in app if start + SETTLE < int(r["time"]) < end]
    c = [r for r in cgroup if start + SETTLE <= float(r["time"]) < end]
    if len(a) < 2 or len(c) < 2:
        continue
    seconds = float(c[-1]["time"]) - float(c[0]["time"])
    periods = int(c[-1]["cpu_periods"]) - int(c[0]["cpu_periods"])
    quota, period = c[-1]["cpu_max"].split("/")
    a_seconds = int(a[-1]["time"]) - int(a[0]["time"])
    ph[name] = dict(
        cpus=int(quota) / int(period), num_cpu=int(a[-1]["num_cpu"]), maxprocs=int(a[-1]["gomaxprocs"]),
        cpu_used=(int(c[-1]["cpu_usage_us"]) - int(c[0]["cpu_usage_us"])) / 1e6 / seconds,
        throttled=100 * (int(c[-1]["cpu_throttled_periods"]) - int(c[0]["cpu_throttled_periods"])) / periods if periods else 0,
        work=(int(a[-1]["work"]) - int(a[0]["work"])) / a_seconds,
        knob=a[-1]["gomemlimit_mib"], gogc=a[-1]["gogc"], peak=max(int(r["go_memory_peak_mib"]) for r in a),
        limit=int(c[-1]["memory_max_mib"]), used=max(int(r["memory_current_mib"]) for r in c),
        gc=60 * (int(a[-1]["gc_cycles"]) - int(a[0]["gc_cycles"])) / a_seconds)

cpu_steps = [n for n in ph if t[n] < t["switch_to_memory"]]
base = ph["cpu_1"]["work"]
lines = ["Values are from 5 s after each change to the next change. CPU used, throttled, work and GC per minute are averages, "
         "memory used is the highest value, the rest are the last sample. Steps shorter than that are left out. This is not "
         "a performance measurement.", "", "**CPU** (8 goroutines that only compute, pod memory 1024 MiB)", "",
         "| Step | Pod limit (CPUs) | `GOMAXPROCS` | CPUs used | Throttled periods | Work done, first step = 1 |", "|---|---|---|---|---|---|"]
for n in cpu_steps:
    v = ph[n]
    lines.append(f"| {n} | {v['cpus']:g} | {v['maxprocs']} | {v['cpu_used']:.2f} | {v['throttled']:.0f}% | {v['work'] / base:.2f} |")
lines += ["", "**Memory** (300 MiB live, 200 MiB/s of garbage, no CPU load; MiB)", "",
          "| Step | Pod limit (CPUs, memory) | `GOMAXPROCS` | Memory limit set in Go | `GOGC` | Go memory, highest | Container memory, highest | CPUs used | GC cycles/min |",
          "|---|---|---|---|---|---|---|---|---|"]
for n, v in ph.items():
    if n not in cpu_steps and n != "switch_to_memory":
        lines.append(f"| {n} | {v['cpus']:g}, {v['limit']} | {v['maxprocs']} | {v['knob']} | {v['gogc']} | {v['peak']} | {v['used']} | {v['cpu_used']:.2f} | {v['gc']:.0f} |")

# How long Go took to notice: from a new cpu.max to the next GOMAXPROCS change, if that comes before anything else happens.
delays, last = [], None
for r in changes:
    if r["what"] == "cpu.max" and r["old"]:
        last = int(r["time_ms"])
    elif r["what"] == "GOMAXPROCS" and r["old"]:
        if last and int(r["time_ms"]) - last < 5000:
            delays.append(int(r["time_ms"]) - last)
        last = None
oom_before = [int(r["oom_kill"]) for r in cgroup if float(r["time"]) < t["knob_too_high"]][-1]
lines += ["", f"- What Go sees of the laptop: `runtime.NumCPU()` is {ph['cpu_1']['num_cpu']} in every step",
          f"- `GOMAXPROCS` changed by itself {len(delays)} times, {min(delays)} to {max(delays)} ms after the pod's CPU limit (looked at every 20 ms)",
          f"- Pod shrunk first: waited {t['pod_first_knob_900'] - t['pod_first']} s with no effect until the memory limit was lowered, then applied {t['pod_first_applied'] - t['pod_first_knob_900']} s later",
          f"- Memory limit lowered first: memory was below the new pod limit after {t['knob_first_resize'] - t['knob_first']} s, and the resize was applied {t['knob_first_applied'] - t['knob_first_resize']} s after it was requested", ""]


def cpu(name, limit, maxprocs, used):
    v = ph[name]
    return v["cpus"] == limit and v["maxprocs"] == maxprocs and abs(v["cpu_used"] - used) <= 0.05 * used + 0.02


checks = [
    ("At 1 CPU Go picks GOMAXPROCS 2 (its minimum), not 1 and not the laptop's 24", ph["cpu_1"]["num_cpu"] == 24 and cpu("cpu_1", 1, 2, 1)),
    ("1 to 2 CPUs: GOMAXPROCS stays 2, and the app uses both CPUs", cpu("cpu_2", 2, 2, 2)),
    ("2 to 2.5 CPUs: GOMAXPROCS becomes 3 by itself (rounded up)", cpu("cpu_2.5", 2.5, 3, 2.5)),
    ("2.5 to 4 CPUs: GOMAXPROCS becomes 4 by itself, and the app uses 4 CPUs", cpu("cpu_4", 4, 4, 4)),
    ("4 back to 2 CPUs: GOMAXPROCS goes down by itself too", cpu("cpu_2_again", 2, 2, 2)),
    ("GOMAXPROCS set by hand: it no longer follows, and half of the 4 CPUs stay unused", cpu("pinned_cpu_4", 4, 2, 2)),
    ("SetDefaultGOMAXPROCS switches the following back on", cpu("unpinned_cpu_4", 4, 4, 4)),
    ("AWS-size pods, 0.4 and 0.8 CPU: GOMAXPROCS is 2 in both", cpu("cpu_0.4", 0.4, 2, 0.4) and cpu("cpu_0.8", 0.8, 2, 0.8)),
    ("Every GOMAXPROCS change comes within about 1 s", bool(delays) and max(delays) <= 1100),
    ("Go sets no memory limit for itself at start, and a resize does not change the one we set", ph["mem_start"]["knob"] == "off" and ph["resize_up"]["knob"] == "450"),
    ("Memory limit set live: Go's memory stays within 450 MiB", ph["mem_start"]["peak"] > 500 and ph["knob_450"]["peak"] <= 450),
    ("After the resize up the pod has 2 GiB, but Go stays within the old 450 MiB", ph["resize_up"]["limit"] == 2048 and ph["resize_up"]["peak"] <= 450),
    ("Limit raised to 1800 MiB with the default GOGC=100: Go uses no more than it did without a limit", ph["knob_1800"]["peak"] <= ph["mem_start"]["peak"] + 20),
    ("With GOGC off, Go fills the memory up to the limit, not past it", 1600 < ph["gogc_off"]["peak"] <= 1800),
    ("Pod shrunk first: the resize waits while Go uses more than the new limit, and the CPU part waits too",
     "below current usage" in blocked and ph["pod_first"]["limit"] == 2048 and ph["pod_first"]["maxprocs"] == 4),
    ("Lowering the memory limit lets the waiting resize finish", ph["pod_first_applied"]["limit"] == 1024 and ph["pod_first_applied"]["maxprocs"] == 2),
    ("Memory limit lowered first, then the pod shrunk: the resize finishes", ph["knob_first_applied"]["limit"] == 1024),
    ("A limit below the live data isn't obeyed: Go uses more than it and burns CPU on collecting",
     ph["knob_too_low"]["peak"] > 300 and ph["knob_too_low"]["cpu_used"] > 4 * ph["knob_900_again"]["cpu_used"]),
    ("No restart or OOM kill through all of the above", oom_before == 0 and container == "same" and restarts == "0"),
    ("Limit raised above the pod's memory: the pod is killed", reason == "OOMKilled" and exit_code == "137"),
]
lines += [f"- {'PASS' if passed else 'FAIL'}: {text}" for text, passed in checks]
(out / "summary.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
sys.exit(0 if all(passed for _, passed in checks) else 1)
