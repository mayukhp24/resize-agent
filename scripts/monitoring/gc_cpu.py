"""Once a second: how much CPU time have Java's cleanup threads used so far, and all its threads together?

JDK 25 doesn't report this for ZGC (the counter sun.threads.total_gc_cpu_time stays 0), so it is read from /proc, where Linux keeps it per thread.
ZGC's threads are the ones whose name starts with Z. Cleanup work done by the app's own threads is not included.
Usage: python3 scripts/monitoring/gc_cpu.py <pod> <out.csv>   (stop it with a signal)
Used by every Java run of the run driver (scripts/run/run.py); first written for the heap need checks (scripts/checks/java-heap-need/).
"""
import os
import signal
import sys
import time
from pathlib import Path

from cgroup_sampler import find_cgroup  # same folder

pids = [p for p in (find_cgroup("default", sys.argv[1], None) / "cgroup.procs").read_text().split() if Path(f"/proc/{p}/comm").read_text().strip() == "java"]
if len(pids) != 1:
    sys.exit(f"expected one Java process, found {pids}")
signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
tick = 1 / os.sysconf("SC_CLK_TCK")
used = {}  # thread id -> (is it a ZGC thread?, CPU seconds); threads that have ended stay in here
with open(sys.argv[2], "w", buffering=1) as f:
    print("time,gc_cpu_s_total,java_cpu_s_total", file=f)
    while True:
        time.sleep(1 - time.time() % 1)
        now = time.time()
        for t in Path(f"/proc/{pids[0]}/task").iterdir():
            try:
                name, rest = (t / "stat").read_text().split("(", 1)[1].rsplit(")", 1)
            except OSError:
                continue  # the thread ended just now
            fields = rest.split()
            used[t.name] = (name.startswith("Z"), (int(fields[11]) + int(fields[12])) * tick)
        print(f"{now:.3f},{sum(s for z, s in used.values() if z):.2f},{sum(s for _, s in used.values()):.2f}", file=f)
