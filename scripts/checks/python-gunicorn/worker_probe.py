"""Small web app for the Gunicorn worker check. Not one of the study's test apps.

Every worker keeps its own HOLD_MIB of memory and every request is pure CPU work, so each extra worker costs a fixed
amount of memory and can keep at most one CPU busy.
  /      do the CPU work
  /info  what Python sees of the machine and of the pod's limits
"""
import json
import multiprocessing
import os

HELD = b"x" * (int(os.environ["HOLD_MIB"]) * 1024 * 1024)   # loaded by each worker, so not shared between them


def read(path):
    with open(path) as f:
        return f.read().strip()


def info():
    return {
        "os.cpu_count": os.cpu_count(),
        "os.process_cpu_count": os.process_cpu_count(),
        "multiprocessing.cpu_count": multiprocessing.cpu_count(),
        "cgroup cpu.max": read("/sys/fs/cgroup/cpu.max"),
        "cgroup memory.max": read("/sys/fs/cgroup/memory.max"),
    }


def app(environ, start_response):
    if environ["PATH_INFO"] == "/info":
        body = json.dumps(info())
    else:
        body = str(sum(i * i for i in range(200_000)))
    start_response("200 OK", [("Content-Type", "text/plain"), ("Content-Length", str(len(body)))])
    return [body.encode()]
