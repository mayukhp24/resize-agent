"""Does wrk2 take CPU away from a busy pod? Called by run.sh.

The busy pod only computes and counts its work. In turn, several times: no load, wrk2 on its usual efficiency cores, and wrk2
wherever Linux puts it. The load goes to another pod (the test server), so the busy pod has nothing extra to do.

    python3 busy_pod.py OUT.csv SERVER_URL RATE CONNECTIONS SECONDS REPEATS
"""
import csv
import os
import subprocess
import sys
import time
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).parents[2] / "monitoring"))
from cgroup_sampler import find_cgroup, pairs  # noqa: E402

out, url, rate, connections, seconds, repeats = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), int(sys.argv[6])
POD = "go-runtime"
wrk2 = [os.environ.get("WRK2", str(Path.home() / ".local/bin/wrk2")), "--threads", "1", "--connections", connections, "--rate", rate,
        "--duration", f"{seconds + 3}s", url]
CONDITIONS = {"no load": None, "wrk2 on efficiency cores": ["taskset", "-c", "16-19"] + wrk2, "wrk2 anywhere": wrk2}

cg = find_cgroup("default", POD, None)
pid = int((cg / "cgroup.procs").read_text().split()[0])


def cpu_seconds():
    return int(pairs(cg / "cpu.stat")["usage_usec"]) / 1e6


def busy_threads(before):
    """CPU number of every thread that ran for more than 0.1 s since the last call, and the counters for the next call."""
    now, cpus = {}, []
    for task in Path(f"/proc/{pid}/task").iterdir():
        fields = (task / "stat").read_text().rsplit(")", 1)[1].split()
        now[task.name] = int(fields[11]) + int(fields[12])
        if task.name in before and now[task.name] - before[task.name] > 10:
            cpus.append(int(fields[36]))
    return now, cpus


runs = []
for repeat in range(1, repeats + 1):
    for name, command in CONDITIONS.items():
        load = subprocess.Popen(command, stdout=subprocess.DEVNULL) if command else None
        time.sleep(2)
        start, used, ticks, clocks, efficiency = time.time(), cpu_seconds(), {}, [], []
        while time.time() - start < seconds:
            ticks, cpus = busy_threads(ticks)
            clocks += [int(Path(f"/sys/devices/system/cpu/cpu{c}/cpufreq/scaling_cur_freq").read_text()) / 1e6 for c in cpus]
            efficiency += [c >= 16 for c in cpus]
            time.sleep(0.5)
        end = time.time()
        cpus_used = (cpu_seconds() - used) / (end - start)
        if load and load.wait() != 0:
            sys.exit("wrk2 failed")
        time.sleep(1)
        runs.append([repeat, name, start, end, cpus_used, mean(clocks), mean(efficiency)])
        print(f"{repeat}/{repeats} {name}: {cpus_used:.3f} CPUs, {mean(clocks):.2f} GHz", flush=True)

work = {}  # the pod prints its running total of work once a second
for line in subprocess.check_output(["kubectl", "logs", POD, "-c", "go"], text=True).splitlines():
    f = line.split(",")
    if f[0] == "row" and f[1] != "time":
        work[int(f[1])] = int(f[-1])
with open(out, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["repeat", "condition", "start", "end", "cpus_used", "clock_ghz", "share_on_efficiency_cores", "work_per_s"])
    for r in runs:
        a, b = int(r[2]) + 1, int(r[3]) - 1
        w.writerow(r[:2] + [f"{r[2]:.3f}", f"{r[3]:.3f}", f"{r[4]:.4f}", f"{r[5]:.3f}", f"{r[6]:.3f}", f"{(work[b] - work[a]) / (b - a):.1f}"])
