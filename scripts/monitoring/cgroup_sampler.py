"""Read one container's numbers straight from the kernel's cgroup files, once a second, into a CSV.

The kernel keeps these files itself, so this is the reference the monitoring stack is checked against. It also records
what cAdvisor doesn't report, above all shmem: ZGC's heap is counted there (docs/SETUP.md, known quirks).
Runs on the laptop, outside the pod, without sudo, so it adds no load inside the pod.

    python3 scripts/monitoring/cgroup_sampler.py --pod NAME [--container C] [--namespace N] --out FILE.csv [--seconds N]

Stops after --seconds, on Ctrl-C / SIGTERM, or when the container ends. One row per second, on the full second.
*_total columns are running totals since the container started: subtract two rows to get the use in between.
"""
import argparse
import csv
import json
import signal
import subprocess
import sys
import time
from pathlib import Path

CGROUPS = Path("/sys/fs/cgroup/kubepods.slice")
MEMORY_STAT = ["anon", "file", "shmem", "kernel", "inactive_file", "active_file"]
MEMORY_EVENTS = ["max", "oom", "oom_kill"]
COLUMNS = (
    ["time", "late_ms", "cpu_limit_cores", "memory_limit_bytes", "cpu_usage_us_total", "cpu_user_us_total",
     "cpu_system_us_total", "cpu_periods_total", "cpu_throttled_periods_total", "cpu_throttled_us_total",
     "memory_current_bytes"]
    + [f"memory_{k}_bytes" for k in MEMORY_STAT]
    + [f"memory_events_{k}_total" for k in MEMORY_EVENTS]
    + ["cpu_pressure_some_us_total", "memory_pressure_some_us_total", "memory_pressure_full_us_total"]
)


def find_cgroup(namespace, pod, container):
    info = json.loads(subprocess.check_output(["kubectl", "get", "pod", pod, "-n", namespace, "-o", "json"]))
    statuses = info["status"].get("containerStatuses", [])
    names = [s["name"] for s in statuses]
    if container is None and len(names) == 1:
        container = names[0]
    if container not in names:
        sys.exit(f"pick one of the pod's containers with --container: {', '.join(names)}")
    cid = next(s["containerID"] for s in statuses if s["name"] == container).removeprefix("containerd://")
    found = list(CGROUPS.rglob(f"cri-containerd-{cid}.scope"))
    if len(found) != 1:
        sys.exit(f"cgroup folder of container {cid[:12]} not found")
    return found[0]


def pairs(path):
    """Files with one 'name value' per line, such as cpu.stat."""
    return dict(line.split() for line in path.read_text().splitlines())


def pressure(path):
    """'some avg10=.. avg60=.. avg300=.. total=N' -> {'some': N, 'full': N}"""
    return {line.split()[0]: line.rsplit("total=", 1)[1] for line in path.read_text().splitlines()}


def read(cg):
    quota, period = (cg / "cpu.max").read_text().split()
    memory_max = (cg / "memory.max").read_text().strip()
    cpu, mem, events = pairs(cg / "cpu.stat"), pairs(cg / "memory.stat"), pairs(cg / "memory.events")
    cpu_psi, mem_psi = pressure(cg / "cpu.pressure"), pressure(cg / "memory.pressure")
    return (
        ["" if quota == "max" else int(quota) / int(period), "" if memory_max == "max" else memory_max,
         cpu["usage_usec"], cpu["user_usec"], cpu["system_usec"],
         cpu.get("nr_periods", 0), cpu.get("nr_throttled", 0), cpu.get("throttled_usec", 0),
         (cg / "memory.current").read_text().strip()]
        + [mem[k] for k in MEMORY_STAT]
        + [events[k] for k in MEMORY_EVENTS]
        + [cpu_psi["some"], mem_psi["some"], mem_psi["full"]]
    )


def main():
    p = argparse.ArgumentParser(description="Sample one container's cgroup files once a second.")
    p.add_argument("--pod", required=True)
    p.add_argument("--container")
    p.add_argument("--namespace", default="default")
    p.add_argument("--out", required=True)
    p.add_argument("--seconds", type=int, default=0, help="0 = until stopped")
    a = p.parse_args()

    cg = find_cgroup(a.namespace, a.pod, a.container)
    stop = []
    for s in (signal.SIGINT, signal.SIGTERM):
        signal.signal(s, lambda *_: stop.append(True))

    with open(a.out, "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(COLUMNS)
        due = int(time.time()) + 1
        rows = 0
        while not stop and (a.seconds == 0 or rows < a.seconds):
            # Wait for the next full second instead of sleeping 1 s, so small delays don't add up and skip a second.
            time.sleep(max(0.0, due - time.time()))
            now = time.time()
            try:
                values = read(cg)
            except (FileNotFoundError, OSError):
                break  # the container has ended
            out.writerow([f"{now:.3f}", round((now - due) * 1000, 1)] + values)
            f.flush()
            rows += 1
            due += 1
            if time.time() > due:  # more than a second behind: leave a visible gap instead of rushing to catch up
                due = int(time.time()) + 1
    print(f"{rows} rows in {Path(a.out).name}")


if __name__ == "__main__":
    main()
