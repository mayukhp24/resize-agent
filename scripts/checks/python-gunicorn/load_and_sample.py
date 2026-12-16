"""Send constant load to the Gunicorn pod and write one CSV row per second. Runs on the laptop, outside the pod.

8 clients each send a request, wait for the answer, and send the next one, so there is always work waiting and the
pod uses as much CPU as its workers can. The worker count is the number of child processes of Gunicorn's main process.
Usage: load_and_sample.py <url> <container cgroup folder> <main process id on the host>
"""
import sys
import threading
import time
import urllib.request
from pathlib import Path

url, cgroup, main_pid = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
MIB = 1024 * 1024
done = {"ok": 0, "failed": 0}
lock = threading.Lock()


def client():
    while True:
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                r.read()
            result = "ok"
        except Exception as e:
            result = "failed"
            print(f"{int(time.time())} request failed: {e!r}", file=sys.stderr, flush=True)
            time.sleep(0.2)
        with lock:
            done[result] += 1


def table(name):
    return {k: int(v) for k, v in (line.split() for line in (cgroup / name).read_text().splitlines())}


def sample():
    cpu_quota, period = (cgroup / "cpu.max").read_text().split()
    stat = table("memory.stat")
    return {
        "workers": len(Path(f"/proc/{main_pid}/task/{main_pid}/children").read_text().split()),
        "cpu_limit": int(cpu_quota) / int(period),
        "memory_limit_mib": int((cgroup / "memory.max").read_text()) // MIB,
        "memory_used_mib": int((cgroup / "memory.current").read_text()) // MIB,
        "anon_mib": stat["anon"] // MIB,
        "oom_kill": table("memory.events")["oom_kill"],
    }


for _ in range(8):
    threading.Thread(target=client, daemon=True).start()

print("time,workers,cpu_limit,cpu_used,memory_limit_mib,memory_used_mib,anon_mib,oom_kill,requests_ok,requests_failed")
next_tick = time.time() + 1
last_t, last_cpu, last = time.monotonic(), table("cpu.stat")["usage_usec"], dict(done)
while True:
    time.sleep(max(0, next_tick - time.time()))
    next_tick += 1
    try:
        s, cpu, t = sample(), table("cpu.stat")["usage_usec"], time.monotonic()
    except OSError:       # the container is gone
        break
    with lock:
        now = dict(done)
    print(f"{int(time.time())},{s['workers']},{s['cpu_limit']:g},{(cpu - last_cpu) / 1e6 / (t - last_t):.2f},"
          f"{s['memory_limit_mib']},{s['memory_used_mib']},{s['anon_mib']},{s['oom_kill']},"
          f"{now['ok'] - last['ok']},{now['failed'] - last['failed']}", flush=True)
    last_t, last_cpu, last = t, cpu, now
