"""Once a second: how many Gunicorn workers a pod has, and how much memory they hold, into a CSV. No sudo.

    python3 scripts/monitoring/worker_sampler.py --pod NAME [--container C] --out FILE.csv

Reads /proc on the laptop, outside the pod, so it adds no load inside the pod. Gunicorn's main process is the one that is number 1
inside the container; its workers are its children (as in scripts/checks/python-gunicorn/run.sh).
Memory is each process's resident memory (VmRSS). Pages shared between processes count in each of them; the exact share (PSS) would need sudo.
"""
import argparse
from pathlib import Path

from cgroup_sampler import find_cgroup
from each_second import each_second


def main_process(cg):
    """The process that is number 1 inside the container."""
    for pid in (cg / "cgroup.procs").read_text().split():
        status = Path(f"/proc/{pid}/status").read_text()
        nspid = next(line for line in status.splitlines() if line.startswith("NSpid:")).split()
        if nspid[-1] == "1":
            return pid
    raise SystemExit("the container's main process was not found")


def rss_mib(pid):
    for line in Path(f"/proc/{pid}/status").read_text().splitlines():
        if line.startswith("VmRSS:"):
            return int(line.split()[1]) / 1024
    return 0.0


def workers(main):
    return Path(f"/proc/{main}/task/{main}/children").read_text().split()


def main():
    p = argparse.ArgumentParser(description="Sample a Gunicorn pod's workers once a second.")
    p.add_argument("--pod", required=True)
    p.add_argument("--container")
    p.add_argument("--namespace", default="default")
    p.add_argument("--out", required=True)
    a = p.parse_args()
    main_pid = main_process(find_cgroup(a.namespace, a.pod, a.container))

    def read():
        try:
            pids = workers(main_pid)
            sizes = []
            for pid in pids:
                try:
                    sizes.append(rss_mib(pid))
                except OSError:
                    pass  # a worker that ended just now
            return [len(pids), f"{sum(sizes):.1f}", f"{max(sizes, default=0):.1f}", f"{rss_mib(main_pid):.1f}"]
        except OSError:
            return None  # the main process has ended

    rows = each_second(a.out, ["workers", "workers_rss_mib", "worker_rss_max_mib", "main_rss_mib"], read)
    print(f"{rows} rows in {Path(a.out).name}")


if __name__ == "__main__":
    main()
