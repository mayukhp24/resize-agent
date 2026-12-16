## 1. Rate

What the server counted itself, over 37 s from 2 s after the start. Latency: wrk2's corrected latency from 10 s on.

| Asked for (requests/s) | Server counted | Difference | Fewest and most in one second | Longest gap between two | Latency p50 | Latency p99 | of which sent late, p99 | wrk2's own CPU use |
|---|---|---|---|---|---|---|---|---|
| 100 | 100.00 | +0.00% | 99, 101 | 11.6 ms | 1.01 ms | 1.77 ms | 1.49 ms | 0.013 CPUs |
| 500 | 500.00 | +0.00% | 500, 500 | 2.8 ms | 0.75 ms | 1.37 ms | 1.15 ms | 0.035 CPUs |
| 1000 | 1000.00 | +0.00% | 999, 1001 | 2.2 ms | 0.61 ms | 1.24 ms | 1.11 ms | 0.056 CPUs |
| 2000 | 2000.03 | +0.00% | 1997, 2002 | 2.1 ms | 0.82 ms | 1.80 ms | 1.68 ms | 0.071 CPUs |
| 5000 | 5000.00 | +0.00% | 4995, 5005 | 1.5 ms | 0.86 ms | 1.61 ms | 1.50 ms | 0.120 CPUs |

What our fixes change: the longest time without any request, at the server.

| Requests/s, connections | Even would be | Official wrk2 | Our wrk2 |
|---|---|---|---|
| 100, 10 | 10 ms | 56.7 ms | 11.6 ms |
| 1000, 50 | 1 ms | 6.5 ms | 2.2 ms |

## 2. Latency after a 1 second freeze

1000 requests per second, 30 s of them measured. By hand: a request due x ms after the freeze began has to wait until it ends, so 1000 - x ms; all others take about 0.

| Run | Freeze lasted | p99 by hand | p99 from wrk2 | Difference | p99 without the correction | Requests slower than 50 ms: by hand, wrk2, without the correction |
|---|---|---|---|---|---|---|
| 1 | 1000.3 ms | 699.5 ms | 706.6 ms | +1.0% | 0.7 ms | 950, 963, 50 |
| 2 | 1000.9 ms | 700.2 ms | 704.5 ms | +0.6% | 0.8 ms | 951, 963, 50 |
| 3 | 1000.2 ms | 700.1 ms | 705.0 ms | +0.7% | 0.9 ms | 951, 964, 50 |

## 3. A busy pod next to the load

A pod with 4 CPUs that only computes; the load is 1000 requests per second to another pod. 6 repeats of 15 s each, in turn. Processor speed limit (`max_perf_pct`): 70%.

| | Work per second | Difference | Lowest and highest repeat | CPUs used | Clock speed |
|---|---|---|---|---|---|
| no load | 23791 | +0.00% | -0.08%, +0.05% | 3.996 | 3.59 GHz |
| wrk2 on efficiency cores | 23771 | -0.09% | -0.23%, +0.00% | 3.996 | 3.57 GHz |
| wrk2 anywhere | 23782 | -0.04% | -0.11%, +0.06% | 3.996 | 3.59 GHz |

## Checks

- PASS: The server gets the rate we ask for, within 1%, at 100, 500, 1000, 2000, 5000 requests per second
- PASS: Also in every single second (within 2 requests or 1%)
- PASS: Every request was answered with status 200
- PASS: The request log has exactly as many sent requests as the server counted
- PASS: The p99 from the request log is the p99 wrk2 prints, within 0.1 ms
- PASS: After a 1 s freeze, wrk2's p99 is within 5% of the arithmetic (3 of 3 runs)
- PASS: The busy pod gets as much CPU time with wrk2 as without, within 2%
- PASS: The busy pod does as much work with wrk2 as without, within 2%
