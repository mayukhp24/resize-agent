# Changing-load runs, 21 Dec 2026: summary (D-025)

The changing-load half of the dataset, for the Java ML (Python and Go for the public dataset). 90 runs, and all 90 passed every check:
Java 24, Python 42 (session store 5 repeats per setup, D-024), Go 24. Two apps (keyword finder, CPU-heavy; session store, memory-heavy),
three load patterns (steps, spikes, waves) moving the traffic between R/3 and 1.2 R, two pod sizes: normal (2 -> 3 -> 2 CPUs and GiB, R = the pilot's rate)
and AWS size (D-011: 0.4 -> 0.8 -> 0.4 CPUs, 1 -> 2 -> 1 GiB, R = the AWS-size rate). Resized at 160 and 320 s with the program told each time
(heap limit, workers, memory limit), 90 s warmup and 480 s measured. Run list `scripts/run/campaigns/changing-night1.txt`, configs from
`scripts/run/make_changing.py`, unattended from 02:57 to 19:09 IST, laptop (commit b944589 for the first 47 runs, 62d02da after; same run code).
One run was interrupted by a power cut at 11:20 IST and was repeated the same evening; the repeat (`ch-sessions-python-steps-aws-r2b`) is the one in the dataset.

Made with `python3 scripts/checks/changing/summarize.py experiments/results/2026-12-21_ch-*`.

## Did the runs go to plan

| Runtime | App | Size | Pattern | Runs ok | Requests due | Failed | Unanswered | Seconds off plan (at a step edge) | Memory decrease, s |
|---|---|---|---|---|---|---|---|---|---|
| java | keywords | normal | steps | 2 of 2 | 261,382 | 0 | 0 | 12 (12) | 25.9 to 42.9 |
| java | keywords | normal | spikes | 2 of 2 | 233,876 | 0 | 0 | 24 (24) | 23.9 to 25.9 |
| java | keywords | normal | waves | 2 of 2 | 261,638 | 0 | 0 | 8 (8) | 25.9 to 28.9 |
| java | keywords | AWS size | steps | 2 of 2 | 42,082 | 0 | 0 | 4 (4) | 46.5 to 54.7 |
| java | keywords | AWS size | spikes | 2 of 2 | 37,668 | 0 | 4 | 1 (1) | 29.8 to 41.7 |
| java | keywords | AWS size | waves | 2 of 2 | 42,108 | 0 | 1 | 0 (0) | 39.5 to 45.6 |
| java | sessions | normal | steps | 2 of 2 | 466,822 | 0 | 0 | 16 (16) | 0.1 |
| java | sessions | normal | spikes | 2 of 2 | 417,666 | 0 | 0 | 24 (24) | 0.1 |
| java | sessions | normal | waves | 2 of 2 | 467,248 | 0 | 0 | 8 (8) | 0.1 |
| java | sessions | AWS size | steps | 2 of 2 | 156,351 | 0 | 0 | 8 (8) | 0.1 |
| java | sessions | AWS size | spikes | 2 of 2 | 139,910 | 0 | 0 | 21 (21) | 0.1 |
| java | sessions | AWS size | waves | 2 of 2 | 156,511 | 0 | 0 | 3 (3) | 0.1 |
| python | keywords | normal | steps | 2 of 2 | 128,392 | 0 | 9 | 10 (10) | 0.1 |
| python | keywords | normal | spikes | 2 of 2 | 114,890 | 0 | 21 | 24 (24) | 0.1 |
| python | keywords | normal | waves | 2 of 2 | 128,512 | 0 | 13 | 8 (8) | 0.1 |
| python | keywords | AWS size | steps | 2 of 2 | 27,982 | 0 | 0 | 2 (2) | 0.1 |
| python | keywords | AWS size | spikes | 2 of 2 | 25,064 | 0 | 0 | 0 (0) | 0.1 |
| python | keywords | AWS size | waves | 2 of 2 | 28,026 | 0 | 0 | 0 (0) | 0.1 |
| python | sessions | normal | steps | 5 of 5 | 1,167,055 | 0 | 0 | 40 (40) | 0.1 |
| python | sessions | normal | spikes | 5 of 5 | 1,044,164 | 0 | 0 | 60 (60) | 0.1 |
| python | sessions | normal | waves | 5 of 5 | 1,168,120 | 0 | 0 | 20 (20) | 0.1 |
| python | sessions | AWS size | steps | 5 of 5 | 390,877 | 0 | 0 | 20 (20) | 0.1 |
| python | sessions | AWS size | spikes | 5 of 5 | 349,775 | 0 | 0 | 46 (46) | 0.1 |
| python | sessions | AWS size | waves | 5 of 5 | 391,279 | 0 | 0 | 2 (2) | 0.1 |
| go | keywords | normal | steps | 2 of 2 | 415,522 | 0 | 0 | 16 (16) | 0.1 |
| go | keywords | normal | spikes | 2 of 2 | 371,764 | 0 | 0 | 24 (24) | 0.1 |
| go | keywords | normal | waves | 2 of 2 | 415,886 | 0 | 0 | 8 (8) | 0.1 |
| go | keywords | AWS size | steps | 2 of 2 | 77,092 | 0 | 0 | 8 (8) | 0.1 |
| go | keywords | AWS size | spikes | 2 of 2 | 68,986 | 0 | 0 | 18 (18) | 0.1 |
| go | keywords | AWS size | waves | 2 of 2 | 77,148 | 0 | 0 | 0 (0) | 0.1 |
| go | sessions | normal | steps | 2 of 2 | 466,822 | 0 | 0 | 16 (16) | 0.1 |
| go | sessions | normal | spikes | 2 of 2 | 417,666 | 0 | 0 | 24 (24) | 0.1 |
| go | sessions | normal | waves | 2 of 2 | 467,248 | 0 | 0 | 8 (8) | 0.1 |
| go | sessions | AWS size | steps | 2 of 2 | 156,352 | 0 | 0 | 8 (8) | 0.1 |
| go | sessions | AWS size | spikes | 2 of 2 | 139,909 | 0 | 0 | 19 (19) | 0.1 |
| go | sessions | AWS size | waves | 2 of 2 | 156,511 | 0 | 0 | 4 (4) | 0.1 |
| **all** | | | | **90 of 90** | **10,878,304** | **0** | **48** | **514 (514)** | |

## Each load level, small pod and big pod

Per-second p99 latency in ms as mean / median (the mean carries the slow seconds, the median is a typical second), mean CPU used (CPUs), mean CPU throttled (ms per s), mean memory in use (MiB); all patterns and repeats together.

| Runtime | App | Size | Level | p99 small | p99 big | CPU small | CPU big | Throttled small | Throttled big | Memory small | Memory big |
|---|---|---|---|---|---|---|---|---|---|---|---|
| java | keywords | normal | R/3 | 5.63 / 5.61 | 5.67 / 5.65 | 0.443 | 0.441 | 0.0 | 0.0 | 1181 | 1941 |
| java | keywords | normal | 2/3 R | 5.58 / 5.57 | 5.57 / 5.53 | 0.856 | 0.861 | 0.0 | 0.0 | 1159 | 2137 |
| java | keywords | normal | R | 5.66 / 5.60 | 5.68 / 5.55 | 1.275 | 1.280 | 0.0 | 0.0 | 1149 | 2265 |
| java | keywords | normal | 1.2 R | 6.11 / 5.75 | 6.20 / 5.76 | 1.518 | 1.513 | 0.5 | 0.1 | 1157 | 2361 |
| java | keywords | AWS size | R/3 | 8.11 / 5.85 | 5.88 / 5.82 | 0.089 | 0.083 | 5.8 | 0.0 | 637 | 1361 |
| java | keywords | AWS size | 2/3 R | 10.52 / 6.15 | 7.62 / 6.21 | 0.160 | 0.158 | 11.3 | 4.6 | 632 | 1425 |
| java | keywords | AWS size | R | 13.83 / 8.83 | 9.99 / 8.68 | 0.226 | 0.228 | 11.7 | 6.0 | 629 | 1483 |
| java | keywords | AWS size | 1.2 R | 18.64 / 9.09 | 10.12 / 8.78 | 0.269 | 0.263 | 20.2 | 7.4 | 641 | 1597 |
| java | sessions | normal | R/3 | 2.03 / 2.12 | 2.03 / 2.10 | 0.052 | 0.051 | 0.0 | 0.0 | 884 | 998 |
| java | sessions | normal | 2/3 R | 1.97 / 2.00 | 1.98 / 2.02 | 0.086 | 0.082 | 0.0 | 0.0 | 860 | 980 |
| java | sessions | normal | R | 2.01 / 2.01 | 2.00 / 1.98 | 0.108 | 0.103 | 0.0 | 0.0 | 853 | 898 |
| java | sessions | normal | 1.2 R | 1.98 / 1.98 | 1.95 / 1.95 | 0.121 | 0.111 | 0.0 | 0.0 | 801 | 949 |
| java | sessions | AWS size | R/3 | 3.25 / 2.23 | 2.24 / 2.20 | 0.025 | 0.024 | 0.9 | 0.0 | 428 | 517 |
| java | sessions | AWS size | 2/3 R | 4.33 / 2.14 | 2.62 / 2.13 | 0.039 | 0.038 | 3.3 | 3.2 | 422 | 494 |
| java | sessions | AWS size | R | 5.46 / 2.10 | 2.35 / 2.09 | 0.050 | 0.046 | 5.6 | 1.6 | 428 | 486 |
| java | sessions | AWS size | 1.2 R | 6.60 / 2.12 | 2.10 / 2.10 | 0.056 | 0.049 | 5.8 | 0.0 | 398 | 492 |
| python | keywords | normal | R/3 | 10.96 / 10.20 | 11.26 / 10.50 | 0.412 | 0.424 | 0.0 | 0.0 | 230 | 334 |
| python | keywords | normal | 2/3 R | 9.73 / 9.50 | 10.29 / 10.07 | 0.810 | 0.870 | 0.0 | 0.0 | 230 | 333 |
| python | keywords | normal | R | 11.46 / 11.28 | 10.40 / 9.92 | 1.195 | 1.286 | 0.0 | 0.0 | 230 | 334 |
| python | keywords | normal | 1.2 R | 15.26 / 15.24 | 11.68 / 11.65 | 1.425 | 1.508 | 0.0 | 0.0 | 230 | 334 |
| python | keywords | AWS size | R/3 | 10.09 / 9.84 | 10.47 / 10.25 | 0.093 | 0.098 | 0.0 | 0.0 | 125 | 229 |
| python | keywords | AWS size | 2/3 R | 11.46 / 9.84 | 12.63 / 10.31 | 0.178 | 0.218 | 0.0 | 9.0 | 125 | 228 |
| python | keywords | AWS size | R | 16.45 / 15.92 | 13.74 / 10.11 | 0.260 | 0.306 | 0.0 | 36.5 | 125 | 228 |
| python | keywords | AWS size | 1.2 R | 22.62 / 21.67 | 15.19 / 15.18 | 0.309 | 0.330 | 0.6 | 0.0 | 125 | 229 |
| python | sessions | normal | R/3 | 2.20 / 2.23 | 2.20 / 2.25 | 0.106 | 0.120 | 0.0 | 0.0 | 589 | 716 |
| python | sessions | normal | 2/3 R | 2.34 / 2.30 | 2.23 / 2.26 | 0.192 | 0.214 | 0.0 | 0.0 | 582 | 695 |
| python | sessions | normal | R | 2.53 / 2.22 | 2.30 / 2.20 | 0.245 | 0.283 | 0.0 | 0.0 | 582 | 633 |
| python | sessions | normal | 1.2 R | 2.27 / 2.13 | 2.36 / 2.15 | 0.251 | 0.303 | 0.0 | 0.0 | 538 | 701 |
| python | sessions | AWS size | R/3 | 2.31 / 2.26 | 2.32 / 2.23 | 0.033 | 0.038 | 0.0 | 0.0 | 211 | 287 |
| python | sessions | AWS size | 2/3 R | 2.32 / 2.32 | 2.35 / 2.31 | 0.062 | 0.072 | 0.0 | 0.2 | 205 | 287 |
| python | sessions | AWS size | R | 2.28 / 2.27 | 2.30 / 2.25 | 0.087 | 0.101 | 0.0 | 0.2 | 211 | 258 |
| python | sessions | AWS size | 1.2 R | 2.33 / 2.31 | 2.29 / 2.26 | 0.103 | 0.119 | 0.0 | 0.0 | 196 | 294 |
| go | keywords | normal | R/3 | 4.34 / 4.34 | 4.31 / 4.32 | 0.454 | 0.460 | 0.0 | 0.0 | 214 | 213 |
| go | keywords | normal | 2/3 R | 4.73 / 4.58 | 4.25 / 4.25 | 0.878 | 0.881 | 0.0 | 0.0 | 215 | 214 |
| go | keywords | normal | R | 5.07 / 4.96 | 4.64 / 4.51 | 1.270 | 1.307 | 0.0 | 0.0 | 215 | 215 |
| go | keywords | normal | 1.2 R | 6.59 / 6.60 | 4.95 / 5.01 | 1.518 | 1.555 | 0.0 | 0.0 | 216 | 216 |
| go | keywords | AWS size | R/3 | 4.38 / 4.36 | 4.32 / 4.30 | 0.093 | 0.093 | 0.0 | 0.0 | 211 | 211 |
| go | keywords | AWS size | 2/3 R | 4.38 / 4.34 | 4.39 / 4.35 | 0.172 | 0.173 | 0.0 | 0.0 | 211 | 211 |
| go | keywords | AWS size | R | 5.24 / 5.24 | 5.31 / 5.30 | 0.249 | 0.250 | 0.0 | 0.0 | 210 | 210 |
| go | keywords | AWS size | 1.2 R | 5.04 / 4.98 | 5.25 / 5.23 | 0.296 | 0.297 | 0.0 | 0.0 | 212 | 213 |
| go | sessions | normal | R/3 | 1.84 / 1.84 | 1.86 / 1.86 | 0.043 | 0.045 | 0.0 | 0.0 | 989 | 1102 |
| go | sessions | normal | 2/3 R | 1.89 / 1.93 | 1.88 / 1.91 | 0.062 | 0.058 | 0.0 | 0.0 | 945 | 963 |
| go | sessions | normal | R | 1.84 / 1.84 | 1.81 / 1.83 | 0.077 | 0.072 | 0.0 | 0.0 | 962 | 1132 |
| go | sessions | normal | 1.2 R | 1.91 / 1.91 | 1.83 / 1.85 | 0.087 | 0.076 | 0.0 | 0.0 | 942 | 986 |
| go | sessions | AWS size | R/3 | 2.04 / 2.04 | 2.04 / 2.02 | 0.019 | 0.020 | 0.0 | 0.0 | 352 | 361 |
| go | sessions | AWS size | 2/3 R | 1.97 / 1.96 | 1.97 / 1.97 | 0.029 | 0.029 | 0.0 | 0.0 | 318 | 338 |
| go | sessions | AWS size | R | 1.91 / 1.92 | 1.91 / 1.91 | 0.034 | 0.034 | 0.0 | 0.0 | 347 | 386 |
| go | sessions | AWS size | 1.2 R | 1.92 / 1.91 | 1.91 / 1.92 | 0.038 | 0.039 | 0.0 | 0.0 | 330 | 340 |

## What it shows

- **The load went to plan.** 10.9 million requests in the measured parts, 0 errors, 48 unanswered (43 in Python's keyword finder at normal size,
  5 in Java's keyword finder at AWS size). 514 of 43,200 measured seconds were more than 3% + 2 requests off the plan, all of them at the first or
  last second of a load step (a wrk2 takes about 50 ms to start or stop, as in the local test).
- **Every resize took effect.** All within 0.1 s, except the memory decrease of Java's keyword finder, which Kubernetes refused for 24 to 43 s
  (normal size) and 30 to 55 s (AWS size) until Java had handed memory back, as in the steady runs and the pilot.
- **The bigger pod pays off once the traffic is high and the pod is short of CPU.** Keyword finder at 1.2 R, p99 (mean over seconds), small -> big pod:
  Python 15.26 -> 11.68 ms and Go 6.59 -> 4.95 ms at normal size (about 1.5 of 2 CPUs busy); Java no change at normal size (6.11 -> 6.20 ms),
  but 18.64 -> 10.12 ms at AWS size, where the small pod was held back 20 ms in every second (7 ms in the big pod). At R/3 and 2/3 R hardly any change.
  In the AWS-size pod Java's session store went 6.60 -> 2.10 ms at 1.2 R, its typical second (median) staying at 2.1 ms: the bigger pod removes the slow seconds.
- **Go doesn't change in the AWS-size pod.** `GOMAXPROCS` was 2 at both 0.4 and 0.8 CPUs (Go uses at least 2), so the resize gives Go nothing to adjust.
- **Java's memory follows the traffic, which is what the ML has to predict.** Keyword finder in the big normal pod (heap limit 2304 MiB): 1941 MiB in use at
  R/3, 2137 at 2/3 R, 2265 at R, 2361 at 1.2 R; AWS size 1361 to 1597 MiB. In the small pod it stays near the lower heap limit (about 1150 and 635 MiB).
- **Limits:** per-second p99 rests on few requests in the small pods (about 20 to 65 a second for Java's keyword finder at AWS size), so single seconds are noisy;
  the table pools all patterns and repeats. Only resizes of CPU and memory together, with the program told each time.
