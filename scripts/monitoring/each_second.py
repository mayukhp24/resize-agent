"""Shared loop of the small samplers: call read() on every full second and write its values as one CSV row.

Like cgroup_sampler.py, it waits for the next full second instead of sleeping 1 s, so small delays don't add up, and it leaves a
visible gap if it falls more than a second behind. Stops on Ctrl-C / SIGTERM, or when read() returns None (what it reads has ended).
"""
import csv
import signal
import time


def each_second(path, header, read):
    stop = []
    for s in (signal.SIGINT, signal.SIGTERM):
        signal.signal(s, lambda *_: stop.append(True))
    rows = 0
    with open(path, "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["time", "late_ms", *header])
        due = int(time.time()) + 1
        while not stop:
            time.sleep(max(0.0, due - time.time()))
            if stop:
                break  # stopped while waiting: no row after the stop
            now = time.time()
            values = read()
            if values is None:
                break
            out.writerow([f"{now:.3f}", round((now - due) * 1000, 1), *values])
            f.flush()
            rows += 1
            due += 1
            if time.time() > due:
                due = int(time.time()) + 1
    return rows
