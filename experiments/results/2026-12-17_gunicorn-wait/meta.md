# Gunicorn's slow first worker: the cause, and wrk2 patch 0004

- Commit: 3d9bc7fab9f8 (`scripts/checks/gunicorn-wait/run.sh`, `summarize.py`)
- Who / where: Claude, for Mayukh, 2026-12-17 23:35 IST, on the **cloud machine of the Claude thread** (4 CPUs, Ubuntu 24.04), not the laptop.
  No Kubernetes, no speed limit: Gunicorn and wrk2 run side by side on the same machine. The question is a yes/no one (does the wait happen, and does the patch remove it), not a measurement of the laptop.
- Versions: Python 3.14.6 (the laptop's pods have 3.14.11), Gunicorn 27.0.1, sync workers. wrk2 at `44a94c1` with `scripts/loadgen/patches/0000` to `0003` ("old", as on the laptop until now) and with `0000` to `0004` ("new").
- App: `scripts/checks/python-gunicorn/worker_probe.py`, HOLD_MIB=150, as in the Python driver test (`experiments/results/2026-12-17_driver-test-python/`).
- Load: 30 requests/s, 6 connections, as in that driver test.
- Command: `bash scripts/checks/gunicorn-wait/run.sh <old wrk2> <new wrk2> <python with gunicorn> experiments/results/2026-12-17_gunicorn-wait`
- Files: `summary.md`; per test `*_requests.csv.gz` (one line per request: due, sent, answered, status), `*_wrk2.txt`, `*_gunicorn.log`;
  `old_first_worker_strace.txt`: every system call of the first worker for 1.5 s with the old wrk2 (`strace -tt -T`, the time spent in each call at the end of its line).

## What it shows
- With the old wrk2, one Gunicorn worker answers in about 130 ms instead of about 9 ms, whichever worker it is: the first one (132 ms) or the one TTIN added when it gets a fresh load (128 ms).
  The TTIN worker looked fast in the driver test only because it took over connections that were already in a good order.
- The strace shows why: the worker takes a connection and then waits up to 146 ms inside reading its request. wrk2 had opened that connection as soon as Gunicorn closed the previous one,
  but sends its request only when it is due (6 connections at 30 requests/s: every 200 ms). Requests already due wait behind it. Gunicorn's sync worker closes every connection after one answer.
- With patch 0004 (connect only when the request is due), the same worker answers in about 9 ms in all three phases.
