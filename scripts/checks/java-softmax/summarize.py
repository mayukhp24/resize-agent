"""Turn one SoftMaxHeapSize check run into a table and PASS/FAIL lines. Called by run.sh."""
import csv, sys
from datetime import datetime
from pathlib import Path

out, suffix_value, above, blocked, container, restarts = Path(sys.argv[1]), *sys.argv[2:7]
events = [(int(r["time"]), r["event"]) for r in csv.DictReader(open(out / "events.csv"))]
probe = [{"t": datetime.fromisoformat(r["time"]).timestamp(),
          **{k: int(v) for k, v in r.items() if k != "time"}} for r in csv.DictReader(open(out / "probe.csv"))]
cgroup = list(csv.DictReader(open(out / "cgroup.csv")))

SETTLE = 5  # seconds skipped after each change
ph = {}
for (start, name), (end, _) in zip(events, events[1:]):
    p = [r for r in probe if start + SETTLE <= r["t"] < end]
    c = [r for r in cgroup if start + SETTLE <= int(r["time"]) < end]
    if not p or not c:
        continue
    span = p[-1]["t"] - p[0]["t"]
    ph[name] = dict(
        knob=p[-1]["softmax_mib"], cpus=p[-1]["cpus"], container=p[-1]["container_mib"], xmx=p[-1]["xmx_mib"],
        peak=max(r["heap_peak_mib"] for r in p), committed=p[-1]["heap_committed_mib"],
        gc=60 * (p[-1]["gc_cycles"] - p[0]["gc_cycles"]) / span if span else 0,
        limit=int(c[-1]["memory_max_mib"]), cpu=c[-1]["cpu_max"], used=int(c[-1]["memory_current_mib"]),
        shmem=int(c[-1]["shmem_mib"]), anon=int(c[-1]["anon_mib"]))

lines = ["Values are from 5 s after each change to the next change: heap peak is the highest, the rest are the last "
         "sample (GC per minute is the average). MiB unless stated.", "",
         "| Phase | Pod limit | JVM sees (CPUs, memory) | `-Xmx` | Knob | Heap peak | Heap committed | Container memory | of which shmem / anon | GC cycles/min |",
         "|---|---|---|---|---|---|---|---|---|---|"]
for name, v in ph.items():
    lines.append(f"| {name} | {v['limit']} | {v['cpus']}, {v['container']} | {v['xmx']} | {v['knob']} | {v['peak']} | "
                 f"{v['committed']} | {v['used']} | {v['shmem']} / {v['anon']} | {v['gc']:.0f} |")

t = dict((n, s) for s, n in events)
checks = [
    ("Knob lowered live: heap peak stays under 256 MiB", ph["start_512"]["peak"] > 256 >= ph["knob_256"]["peak"]),
    ("'384m' is read as 384 bytes, without an error", suffix_value == "384"),
    ("A value above -Xmx is rejected", "violates" in above),
    ("After the resize up the JVM sees 2 CPUs and 2048 MiB", (ph["resize_up"]["cpus"], ph["resize_up"]["container"]) == (2, 2048)),
    ("...but the heap stays under the old 512 MiB knob", ph["resize_up"]["peak"] <= 512),
    ("Knob raised after the resize: heap grows past the old 1 GiB limit, stays under 1536 MiB", 1024 < ph["knob_1536"]["peak"] <= 1536),
    ("Resize down waits while Java uses more than the new limit", "below current usage" in blocked and ph["resize_down"]["limit"] == 2048),
    ("Lowering the knob lets the waiting resize finish", ph["limit_1024"]["limit"] == 1024),
    ("Same container, no restarts, no OOM kill", container == "same" and restarts == "0" and cgroup[-1]["oom_kill"] == "0"),
]
lines += ["", f"Knob lowered to waiting resize applied: {t['limit_1024'] - t['knob_512_again']} s", ""]
lines += [f"- {'PASS' if ok else 'FAIL'}: {text}" for text, ok in checks]
(out / "summary.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
sys.exit(0 if all(ok for _, ok in checks) else 1)
