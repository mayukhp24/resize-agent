"""Run the phases of the processor speed test and write one row per second. Called by run.sh.

    python3 measure.py OUT_FOLDER REQUEST_FILE BUSY_URL NEIGHBOUR_URL SERVER_URL VALUE...

samples.csv: time, limit, phase, the busy pod's CPU time and work so far, clock of its four cores, temperature, overheating count.
"""
import csv
import os
import subprocess
import sys
import time
from pathlib import Path
from urllib.request import urlopen

sys.path.insert(0, str(Path(__file__).parents[2] / "monitoring"))
from cgroup_sampler import find_cgroup, pairs  # noqa: E402

out, request, busy, neighbour, server = Path(sys.argv[1]), Path(sys.argv[2]), *sys.argv[3:6]
values = [int(v) for v in sys.argv[6:]]
CPU = Path("/sys/devices/system/cpu")
LIMIT = CPU / "intel_pstate/max_perf_pct"
CORES = [0, 2, 4, 6]        # where run.sh holds the busy pod
SHORT = 6 if os.environ.get("SHORT") else 1
# name, seconds, load from wrk2, busy CPUs in the neighbour. The order is mirrored, so that a slow drift affects all phases alike.
PHASES = [("alone", 45, False, 0), ("wrk2", 45, True, 0), ("wrk2 + 8 busy CPUs", 360, True, 8), ("wrk2", 45, True, 0), ("alone", 45, False, 0)]
COOL_DOWN, SETTLE = 60, 8

hwmon = next(h for h in Path("/sys/class/hwmon").iterdir() if (h / "name").read_text().strip() == "coretemp")
cgroup = find_cgroup("default", "busy", None)


def setting(url, **kv):
    urlopen(f"{url}/set?" + "&".join(f"{k}={v}" for k, v in kv.items()), timeout=10).read()


def set_limit(value):
    """Ask the root script for this limit and wait until the kernel really has it."""
    if int(LIMIT.read_text()) != value:
        request.write_text(f"{value}\n")
        for _ in range(30):
            time.sleep(0.5)
            if int(LIMIT.read_text()) == value:
                return
        sys.exit(f"the limit is still {LIMIT.read_text().strip()}, not {value}: is the sudo script running?")


def sample():
    clock = sum(int((CPU / f"cpu{c}/cpufreq/scaling_cur_freq").read_text()) for c in CORES) / len(CORES) / 1e6
    return [int(pairs(cgroup / "cpu.stat")["usage_usec"]), f"{clock:.3f}", int((hwmon / "temp1_input").read_text()) // 1000,
            int((CPU / "cpu0/thermal_throttle/package_throttle_count").read_text())]


rows = []
for value in values:
    setting(busy, cpu=0)
    print(f"{time.strftime('%T')} {value}%: cool down for {COOL_DOWN // SHORT} s", flush=True)
    time.sleep(COOL_DOWN // SHORT)
    set_limit(value)
    setting(busy, cpu=4)
    for part, (name, seconds, load, others) in enumerate(PHASES, 1):
        seconds //= SHORT
        setting(neighbour, cpu=others)
        wrk2 = subprocess.Popen(["taskset", "-c", "16-19", str(Path.home() / ".local/bin/wrk2"), "-t1", "-c50", "-R1000",
                                 f"-d{seconds + SETTLE}s", server], stdout=subprocess.DEVNULL) if load else None
        time.sleep(SETTLE)
        start = int(time.time()) + 1
        for second in range(start, start + seconds):
            time.sleep(max(0.0, second - time.time()))
            if int(LIMIT.read_text()) != value:
                sys.exit("the speed limit changed during the test")
            rows.append([second, value, part, name] + sample())
        if wrk2 and wrk2.wait() != 0:
            sys.exit("wrk2 failed")
        print(f"{time.strftime('%T')} {value}% {name}: {rows[-1][5]} GHz, {rows[-1][6]} C", flush=True)
    setting(neighbour, cpu=0)
setting(busy, cpu=0)

work = {}  # the pod prints its running total of work once a second
for line in subprocess.check_output(["kubectl", "logs", "busy", "-c", "go"], text=True).splitlines():
    f = line.split(",")
    if f[0] == "row" and f[1] != "time":
        work[int(f[1])] = int(f[-1])
with open(out / "samples.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["time", "limit_pct", "part", "phase", "cpu_usage_us_total", "clock_ghz", "temperature_c", "overheating_count", "work_total"])
    w.writerows(r + [work.get(r[0], "")] for r in rows)
