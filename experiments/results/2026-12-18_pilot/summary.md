# Pilot, 2026-12-18: summary

Rules fixed before the runs: `scripts/checks/pilot/summarize.py` (docstring). Runs: `experiments/results/2026-12-18_pilot-*`, made by `scripts/run/campaign.py scripts/run/campaigns/pilot.txt`.

- Repeatability: **NOT YET**
- AWS-size rates: **confirmed**
- k: **changes**

## 1. Repeatability (3 repeats of each setup)

A metric repeats if (highest - lowest) / mean is at most 10%; for latency, a difference of at most 1 ms also counts.

| Setup | Stretch | Metric | Repeat 1 | Repeat 2 | Repeat 3 | Spread | Repeats? |
|---|---|---|---|---|---|---|---|
| keywords java | | replaced by their redo: 2026-12-18_pilot-keywords-java-r3 (the mains power went off during its measured part, about 16:54 to 16:58 IST; its sampler didn't yet record the charger) | | | | | |
| keywords java | before | CPU used (CPUs) | 1.252 | 1.239 | 1.241 | 1.1% | yes |
| keywords java | before | memory in use (MiB) | 1193 | 1125 | 1142 | 5.8% | yes |
| keywords java | before | median latency (ms) | 4.54 | 4.50 | 4.51 | 0.8% (0.04 ms) | yes |
| keywords java | before | p99 latency (ms) | 5.43 | 5.36 | 5.38 | 1.3% (0.07 ms) | yes |
| keywords java | after increase | CPU used (CPUs) | 1.243 | 1.228 | 1.246 | 1.4% | yes |
| keywords java | after increase | memory in use (MiB) | 2416 | 2349 | 2365 | 2.8% | yes |
| keywords java | after increase | median latency (ms) | 4.53 | 4.50 | 4.50 | 0.6% (0.03 ms) | yes |
| keywords java | after increase | p99 latency (ms) | 5.33 | 5.33 | 5.37 | 0.8% (0.05 ms) | yes |
| keywords java | after decrease | CPU used (CPUs) | 1.256 | 1.242 | 1.256 | 1.2% | yes |
| keywords java | after decrease | memory in use (MiB) | 1272 | 1189 | 1206 | 6.8% | yes |
| keywords java | after decrease | median latency (ms) | 4.52 | 4.49 | 4.51 | 0.8% (0.03 ms) | yes |
| keywords java | after decrease | p99 latency (ms) | 5.38 | 5.36 | 5.43 | 1.3% (0.07 ms) | yes |
| keywords python | | replaced by their redo: 2026-12-18_pilot-keywords-python-r1 (failed: kubectl wait --for=condition=Ready pod/run-python: error: timed out waiting for the condition on pods/run-python; the app did not survive the run: Failed, 0 restarts; merge failed: 't0'); 2026-12-18_pilot-keywords-python-r1b (the run driver crashed at t = 213 s on a negative sleep, a bug in run.py, fixed after it); 2026-12-18_pilot-keywords-python-r2 (failed: kubectl wait --for=condition=Ready pod/run-python: error: timed out waiting for the condition on pods/run-python; the app did not survive the run: Failed, 0 restarts; merge failed: 't0') | | | | | |
| keywords python | before | CPU used (CPUs) | 1.203 | 1.198 | 1.197 | 0.5% | yes |
| keywords python | before | memory in use (MiB) | 230 | 230 | 230 | 0.2% | yes |
| keywords python | before | median latency (ms) | 8.08 | 8.06 | 8.05 | 0.4% (0.03 ms) | yes |
| keywords python | before | p99 latency (ms) | 9.50 | 9.38 | 9.44 | 1.2% (0.12 ms) | yes |
| keywords python | after increase | CPU used (CPUs) | 1.264 | 1.257 | 1.258 | 0.5% | yes |
| keywords python | after increase | memory in use (MiB) | 334 | 334 | 334 | 0.1% | yes |
| keywords python | after increase | median latency (ms) | 8.36 | 8.32 | 8.32 | 0.5% (0.04 ms) | yes |
| keywords python | after increase | p99 latency (ms) | 10.09 | 10.03 | 10.07 | 0.6% (0.06 ms) | yes |
| keywords python | after decrease | CPU used (CPUs) | 1.205 | 1.192 | 1.191 | 1.2% | yes |
| keywords python | after decrease | memory in use (MiB) | 230 | 230 | 230 | 0.1% | yes |
| keywords python | after decrease | median latency (ms) | 8.09 | 8.02 | 8.03 | 0.9% (0.07 ms) | yes |
| keywords python | after decrease | p99 latency (ms) | 9.53 | 9.46 | 9.38 | 1.6% (0.15 ms) | yes |
| keywords go | before | CPU used (CPUs) | 1.281 | 1.280 | 1.280 | 0.1% | yes |
| keywords go | before | memory in use (MiB) | 215 | 215 | 215 | 0.2% | yes |
| keywords go | before | median latency (ms) | 3.13 | 3.13 | 3.14 | 0.1% (0.00 ms) | yes |
| keywords go | before | p99 latency (ms) | 4.45 | 4.41 | 4.37 | 2.0% (0.09 ms) | yes |
| keywords go | after increase | CPU used (CPUs) | 1.302 | 1.302 | 1.302 | 0.1% | yes |
| keywords go | after increase | memory in use (MiB) | 215 | 215 | 215 | 0.1% | yes |
| keywords go | after increase | median latency (ms) | 3.13 | 3.13 | 3.13 | 0.2% (0.00 ms) | yes |
| keywords go | after increase | p99 latency (ms) | 4.12 | 4.13 | 4.13 | 0.3% (0.01 ms) | yes |
| keywords go | after decrease | CPU used (CPUs) | 1.281 | 1.281 | 1.281 | 0.0% | yes |
| keywords go | after decrease | memory in use (MiB) | 215 | 215 | 215 | 0.1% | yes |
| keywords go | after decrease | median latency (ms) | 3.13 | 3.14 | 3.14 | 0.3% (0.01 ms) | yes |
| keywords go | after decrease | p99 latency (ms) | 4.40 | 4.40 | 4.45 | 1.0% (0.04 ms) | yes |
| sessions java | before | CPU used (CPUs) | 0.109 | 0.109 | 0.106 | 3.0% | yes |
| sessions java | before | memory in use (MiB) | 918 | 916 | 949 | 3.6% | yes |
| sessions java | before | median latency (ms) | 0.98 | 0.97 | 1.00 | 2.3% (0.02 ms) | yes |
| sessions java | before | p99 latency (ms) | 1.95 | 1.94 | 1.99 | 2.4% (0.05 ms) | yes |
| sessions java | after increase | CPU used (CPUs) | 0.107 | 0.107 | 0.099 | 7.8% | yes |
| sessions java | after increase | memory in use (MiB) | 1050 | 1047 | 1080 | 3.1% | yes |
| sessions java | after increase | median latency (ms) | 0.99 | 0.99 | 1.01 | 1.9% (0.02 ms) | yes |
| sessions java | after increase | p99 latency (ms) | 1.96 | 1.95 | 1.98 | 1.5% (0.03 ms) | yes |
| sessions java | after decrease | CPU used (CPUs) | 0.107 | 0.106 | 0.109 | 2.7% | yes |
| sessions java | after decrease | memory in use (MiB) | 933 | 922 | 959 | 4.0% | yes |
| sessions java | after decrease | median latency (ms) | 0.98 | 0.97 | 1.01 | 3.9% (0.04 ms) | yes |
| sessions java | after decrease | p99 latency (ms) | 1.95 | 1.93 | 1.99 | 2.6% (0.05 ms) | yes |
| sessions python | | replaced by their redo: 2026-12-18_pilot-sessions-python-r1 (failed: kubectl wait --for=condition=Ready pod/run-python: error: timed out waiting for the condition on pods/run-python; the app did not survive the run: Failed, 0 restarts; merge failed: 't0') | | | | | |
| sessions python | before | CPU used (CPUs) | 0.262 | 0.264 | 0.258 | 2.3% | yes |
| sessions python | before | memory in use (MiB) | 655 | 678 | 682 | 4.1% | yes |
| sessions python | before | median latency (ms) | 3.47 | 3.46 | 3.30 | 4.9% (0.17 ms) | yes |
| sessions python | before | p99 latency (ms) | 11.57 | 11.72 | 12.11 | 4.6% (0.54 ms) | yes |
| sessions python | after increase | CPU used (CPUs) | 0.275 | 0.284 | 0.288 | 4.6% | yes |
| sessions python | after increase | memory in use (MiB) | 821 | 749 | 850 | 12.6% | **no** |
| sessions python | after increase | median latency (ms) | 1.75 | 1.66 | 1.73 | 5.3% (0.09 ms) | yes |
| sessions python | after increase | p99 latency (ms) | 11.50 | 11.51 | 11.80 | 2.6% (0.30 ms) | yes |
| sessions python | after decrease | CPU used (CPUs) | 0.261 | 0.263 | 0.260 | 1.1% | yes |
| sessions python | after decrease | memory in use (MiB) | 614 | 618 | 624 | 1.6% | yes |
| sessions python | after decrease | median latency (ms) | 2.26 | 2.43 | 2.22 | 9.0% (0.21 ms) | yes |
| sessions python | after decrease | p99 latency (ms) | 11.68 | 12.49 | 13.25 | 12.6% (1.57 ms) | **no** |
| sessions go | before | CPU used (CPUs) | 0.074 | 0.085 | 0.084 | 13.2% | **no** |
| sessions go | before | memory in use (MiB) | 1150 | 1145 | 1149 | 0.4% | yes |
| sessions go | before | median latency (ms) | 0.86 | 0.88 | 0.89 | 3.3% (0.03 ms) | yes |
| sessions go | before | p99 latency (ms) | 1.87 | 1.84 | 1.89 | 2.4% (0.04 ms) | yes |
| sessions go | after increase | CPU used (CPUs) | 0.066 | 0.067 | 0.070 | 5.4% | yes |
| sessions go | after increase | memory in use (MiB) | 1185 | 1187 | 1187 | 0.2% | yes |
| sessions go | after increase | median latency (ms) | 0.83 | 0.81 | 0.84 | 3.2% (0.03 ms) | yes |
| sessions go | after increase | p99 latency (ms) | 1.80 | 1.80 | 1.83 | 2.0% (0.04 ms) | yes |
| sessions go | after decrease | CPU used (CPUs) | 0.079 | 0.081 | 0.082 | 3.3% | yes |
| sessions go | after decrease | memory in use (MiB) | 1186 | 1188 | 1188 | 0.2% | yes |
| sessions go | after decrease | median latency (ms) | 0.88 | 0.86 | 0.89 | 2.6% (0.02 ms) | yes |
| sessions go | after decrease | p99 latency (ms) | 1.90 | 1.84 | 1.88 | 3.0% (0.06 ms) | yes |

Seconds from asking for a resize until the pod had its new limits (and knob):

- keywords java: increase settled after 0.6, 0.6, 0.6 s; decrease after 28.1, 28.1, 34.0 s
- keywords python: increase settled after 0.4, 0.3, 0.3 s; decrease after 0.3, 0.3, 0.3 s
- keywords go: increase settled after 0.3, 0.3, 0.3 s; decrease after 0.2, 0.2, 0.2 s
- sessions java: increase settled after 0.6, 0.6, 0.6 s; decrease after 0.5, 0.5, 0.5 s
- sessions python: increase settled after 0.4, 0.3, 0.4 s; decrease after 0.4, 0.4, 0.4 s
- sessions go: increase settled after 0.3, 0.3, 0.3 s; decrease after 0.2, 0.2, 0.2 s

Runs not ok: none

**Verdict: NOT YET** (see the rows marked no; fix the noise source and repeat, CHECKLIST phase 5)

## 2. AWS-size rates (0.4 CPUs / 1 GiB at the start)

The keyword finder should keep 55% to 75% of its CPUs busy in t (10, 50].

| Run | Status | Rate | CPU used / limit | Memory in use (MiB) | Passes? |
|---|---|---|---|---|---|
| 2026-12-18_pilot-aws-keywords-java | ok | 55 | 63% | 642 | yes |
| 2026-12-18_pilot-aws-keywords-python | ok | 35 | 64% | 125 | yes |
| 2026-12-18_pilot-aws-keywords-go | ok | 100 | 64% | 211 | yes |
| 2026-12-18_pilot-aws-sessions-java | ok | 200 | 22% | 416 | for information |
| 2026-12-18_pilot-aws-sessions-python | ok | 200 | 23% | 218 | for information |
| 2026-12-18_pilot-aws-sessions-go | ok | 200 | 10% | 211 | for information |

## 3. k of D-020 on the study's Java apps

| App | Heap limit (MiB) | Cleanup CPU (CPUs) | Data in use L (MiB) | Cleanups / s | L x cleanups / s |
|---|---|---|---|---|---|
| keywords | 1024 | 0.0107 | 93 | 1.00 | 93 |
| keywords | 512 | 0.0253 | 93 | 3.07 | 285 |
| keywords | 320 | 0.0503 | 96 | 7.30 | 701 |
| keywords | 224 | 0.5987 | 96 | 42.47 | 4098 |
| keywords | 176 | 0.5970 | 96 | 47.13 | 4525 |
| keywords | 144 | 0.5990 | 96 | 47.13 | 4525 |
| keywords | 176 | 0.6000 | 97 | 47.30 | 4588 |
| keywords | 224 | 0.6057 | 96 | 42.10 | 4042 |
| keywords | 320 | 0.0403 | 96 | 6.97 | 669 |
| keywords | 512 | 0.0180 | 96 | 2.47 | 237 |
| keywords | 1024 | 0.0213 | 96 | 1.17 | 112 |
| sessions | 1024 | 0.0150 | 584 | 0.17 | 97 |
| sessions | 832 | 0.0153 | 583 | 0.20 | 117 |
| sessions | 704 | 0.0250 | 587 | 1.03 | 607 |
| sessions | 656 | 0.0290 | 584 | 1.30 | 760 |
| sessions | 624 | 0.0310 | 586 | 1.40 | 820 |
| sessions | 608 | 0.0303 | 584 | 1.40 | 817 |
| sessions | 624 | 0.0277 | 584 | 1.30 | 759 |
| sessions | 656 | 0.0287 | 584 | 1.27 | 740 |
| sessions | 704 | 0.0290 | 590 | 1.13 | 669 |
| sessions | 832 | 0.0153 | 583 | 0.20 | 117 |
| sessions | 1024 | 0.0137 | 583 | 0.17 | 97 |

- Both apps together (an a for each app): **k = 138.4 µs** per MiB of data in use, per cleanup (± 10.3 µs, 95%). D-020 used 29.6 µs.
- keywords alone: k = 141.2 µs (± 9.4); garbage 734 MiB/s, CPU left free 0.73: k's part of the heap need, g x k / (x x S), is 85.5% of L with D-020's k
- sessions alone: k = 21.9 µs (± 1.8); garbage 17 MiB/s, CPU left free 1.91: k's part of the heap need, g x k / (x x S), is 0.8% of L with D-020's k

**Verdict: k changes to 138.4 µs (new DECISIONS entry)** (rule: keep if within 15%, 25.2 to 34.0 µs)

