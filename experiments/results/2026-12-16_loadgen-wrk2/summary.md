## 1. Rate

What the server counted itself, over 37 s from 2 s after the start. Latency: wrk2's corrected latency from 10 s on.

| Asked for (requests/s) | Server counted | Difference | Fewest and most in one second | Longest gap between two | Latency p50 | Latency p99 | of which sent late, p99 | wrk2's own CPU use |
|---|---|---|---|---|---|---|---|---|
| 100 | 99.97 | -0.03% | 99, 101 | 11.8 ms | 1.02 ms | 2.02 ms | 1.75 ms | 0.013 CPUs |
| 500 | 500.00 | +0.00% | 499, 501 | 3.5 ms | 0.87 ms | 1.54 ms | 1.34 ms | 0.035 CPUs |
| 1000 | 999.97 | -0.00% | 998, 1001 | 2.5 ms | 0.85 ms | 1.90 ms | 1.79 ms | 0.056 CPUs |
| 2000 | 2000.00 | +0.00% | 1998, 2002 | 1.9 ms | 0.82 ms | 1.79 ms | 1.68 ms | 0.071 CPUs |
| 5000 | 5000.11 | +0.00% | 4995, 5005 | 1.9 ms | 0.87 ms | 1.61 ms | 1.49 ms | 0.119 CPUs |

What our fixes change: the longest time without any request, at the server.

| Requests/s, connections | Even would be | Official wrk2 | Our wrk2 |
|---|---|---|---|
| 100, 10 | 10 ms | 56.7 ms | 11.8 ms |
| 1000, 50 | 1 ms | 6.5 ms | 2.5 ms |

## 2. Latency after a 1 second freeze

1000 requests per second, 30 s of them measured. By hand: a request due x ms after the freeze began has to wait until it ends, so 1000 - x ms; all others take about 0.

| Run | Freeze lasted | p99 by hand | p99 from wrk2 | Difference | p99 without the correction | Requests slower than 50 ms: by hand, wrk2, without the correction |
|---|---|---|---|---|---|---|
| 1 | 1000.9 ms | 700.1 ms | 705.5 ms | +0.8% | 0.9 ms | 951, 965, 50 |
| 2 | 1000.5 ms | 699.7 ms | 706.0 ms | +0.9% | 0.5 ms | 950, 962, 50 |
| 3 | 1000.7 ms | 700.0 ms | 705.0 ms | +0.7% | 0.9 ms | 951, 964, 50 |

## 3. A busy pod next to the load

A pod with 4 CPUs that only computes; the load is 1000 requests per second to another pod. 6 repeats of 15 s each, in turn. Processor speed limit (`max_perf_pct`): 70%.

| | Work per second | Difference | Lowest and highest repeat | CPUs used | Clock speed |
|---|---|---|---|---|---|
| no load | 23785 | +0.00% | -0.16%, +0.13% | 3.995 | 3.59 GHz |
| wrk2 on efficiency cores | 23777 | -0.03% | -0.13%, +0.07% | 3.995 | 3.58 GHz |
| wrk2 anywhere | 23771 | -0.06% | -0.29%, +0.09% | 3.995 | 3.58 GHz |

## Checks

- PASS: The server gets the rate we ask for, within 1%, at 100, 500, 1000, 2000, 5000 requests per second
- PASS: Also in every single second (within 2 requests or 1%)
- PASS: Every request was answered with status 200
- FAIL: The request log has exactly as many sent requests as the server counted
- PASS: The p99 from the request log is the p99 wrk2 prints, within 0.1 ms
- PASS: After a 1 s freeze, wrk2's p99 is within 5% of the arithmetic (3 of 3 runs)
- PASS: The busy pod gets as much CPU time with wrk2 as without, within 2%
- PASS: The busy pod does as much work with wrk2 as without, within 2%
