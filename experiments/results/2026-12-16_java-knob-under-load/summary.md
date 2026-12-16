Java with ZGC in a pod with 2 CPUs and 2 GiB. 4 rounds, each with a new pod; 60 s measured per value. The tables show the average of the rounds.

## 300 requests per second

| Heap limit | p50 | p99 | p99 in each round | p99.9 | Memory of the pod | Heap, highest | CPUs used | GC cycles per second | Waiting for CPU (throttled) |
|---|---|---|---|---|---|---|---|---|---|
| 512 MiB | 3.10 ms | 4.05 ms | 4.05, 4.06, 4.03, 4.06 | 4.31 ms | 636 MiB | 462 MiB | 0.726 | 5.56 | 0.00% |
| 768 MiB | 3.08 ms | 4.00 ms | 4.02, 4.00, 3.99, 3.98 | 4.25 ms | 877 MiB | 706 MiB | 0.680 | 1.13 | 0.00% |
| 1024 MiB | 3.06 ms | 4.00 ms | 4.00, 4.03, 3.99, 4.00 | 4.23 ms | 1120 MiB | 952 MiB | 0.678 | 0.63 | 0.00% |
| 1536 MiB | 3.09 ms | 4.00 ms | 3.98, 4.03, 3.99, 4.01 | 4.29 ms | 1612 MiB | 1438 MiB | 0.674 | 0.35 | 0.00% |

512 against 1536 MiB:

| | Difference in each round | Average | Variation between rounds | Average / variation | Counts? |
|---|---|---|---|---|---|
| p99 | +0.07, +0.03, +0.04, +0.05 | +0.05 ms | 0.02 ms | 2.8 | no |
| Memory | -988, -975, -986, -954 | -976 MiB | 11.1 MiB | 87.5 | YES |
| CPUs used (for information) | +0.056, +0.050, +0.053, +0.049 | +0.052 CPUs | 0.002 CPUs | 22.3 | YES |

## 600 requests per second

| Heap limit | p50 | p99 | p99 in each round | p99.9 | Memory of the pod | Heap, highest | CPUs used | GC cycles per second | Waiting for CPU (throttled) |
|---|---|---|---|---|---|---|---|---|---|
| 512 MiB | 2.99 ms | 8.05 ms | 8.81, 8.04, 9.16, 6.17 | 18.24 ms | 658 MiB | 487 MiB | 1.443 | 12.52 | 1.41% |
| 768 MiB | 2.94 ms | 3.99 ms | 4.02, 4.04, 3.99, 3.92 | 12.39 ms | 884 MiB | 712 MiB | 1.323 | 2.44 | 0.32% |
| 1024 MiB | 2.95 ms | 3.97 ms | 3.95, 3.99, 3.98, 3.96 | 12.48 ms | 1132 MiB | 959 MiB | 1.316 | 1.29 | 0.28% |
| 1536 MiB | 2.94 ms | 3.95 ms | 3.96, 3.99, 3.92, 3.92 | 11.08 ms | 1629 MiB | 1455 MiB | 1.310 | 0.65 | 0.27% |

512 against 1536 MiB:

| | Difference in each round | Average | Variation between rounds | Average / variation | Counts? |
|---|---|---|---|---|---|
| p99 | +4.85, +4.06, +5.24, +2.25 | +4.10 ms | 0.67 ms | 6.1 | YES |
| Memory | -982, -979, -973, -946 | -970 MiB | 10.0 MiB | 97.1 | YES |
| CPUs used (for information) | +0.140, +0.132, +0.136, +0.127 | +0.133 CPUs | 0.003 CPUs | 52.6 | YES |

## Answer

- p99 latency changes with the heap limit: **YES** (300 requests/s: no, 600 requests/s: yes)
- Memory changes with the heap limit: **YES**
- Requests that failed or got no answer in the measured time: 0. Requests Java had to hold up because the heap was full (allocation stalls), whole test: 0

**GO: the knob trades memory for latency.**

## Why p99 changes, at 600 requests per second (looked at after the run, not part of the rule)

A pod is throttled when it has used up its 2 CPUs for the current 0.1 s: the kernel then makes it wait. All rounds together:

| Heap limit | Seconds with throttling | p99 in seconds without | p99 in seconds with | Requests slower than 6 ms | of which in seconds with throttling |
|---|---|---|---|---|---|
| 512 MiB | 60% | 4.02 ms | 10.99 ms | 1989 | 94% |
| 768 MiB | 9% | 3.88 ms | 12.82 ms | 476 | 99% |
| 1024 MiB | 8% | 3.88 ms | 13.38 ms | 421 | 97% |
| 1536 MiB | 8% | 3.87 ms | 12.26 ms | 353 | 98% |
