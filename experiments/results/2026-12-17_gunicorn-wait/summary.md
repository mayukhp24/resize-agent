# Gunicorn's slow first worker: the cause and wrk2 patch 0004

Made by `scripts/checks/gunicorn-wait/run.sh`; Python 3.14.6 gunicorn 27.0.1. Latency in ms, median and 90th percentile; "from sent" is what the LOG of 2026-12-17 quoted.

| Test | wrk2 | Phase | Requests | From sent: median | p90 | From due: median | p90 |
|---|---|---|---|---|---|---|---|
| old | 0000-0003 | 1 worker (the first) | 600 | 132.3 | 185.5 | 133.1 | 186.2 |
| old | 0000-0003 | 2 workers (after TTIN) | 600 | 10.1 | 14.1 | 10.9 | 15.0 |
| old | 0000-0003 | 1 worker (the TTIN one, after TTOU) | 601 | 8.8 | 13.3 | 9.7 | 14.2 |
| new | with 0004 | 1 worker (the first) | 600 | 9.2 | 13.6 | 10.2 | 14.6 |
| new | with 0004 | 2 workers (after TTIN) | 600 | 8.2 | 11.1 | 9.1 | 12.1 |
| new | with 0004 | 1 worker (the TTIN one, after TTOU) | 601 | 8.6 | 11.5 | 9.6 | 12.5 |
| old-fresh | 0000-0003 | 1 worker (the TTIN one), fresh load | 595 | 128.3 | 183.5 | 129.2 | 184.6 |

**strace of the first worker** in test old, 1.5 s with 1 worker: 46 connections taken, 47 requests read. The longest waits inside reading a request, on a connection already taken whose request wrk2 had not sent yet:
146.3 ms at 18:05:19.423237, 143.9 ms at 18:05:18.825044, 143.7 ms at 18:05:19.024744, 139.8 ms at 18:05:19.628935, 137.9 ms at 18:05:19.830639.
