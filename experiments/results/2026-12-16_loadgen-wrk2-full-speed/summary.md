## 3. A busy pod next to the load

A pod with 4 CPUs that only computes; the load is 1000 requests per second to another pod. 6 repeats of 15 s each, in turn. Processor speed limit (`max_perf_pct`): 100%.

| | Work per second | Difference | Lowest and highest repeat | CPUs used | Clock speed |
|---|---|---|---|---|---|
| no load | 30485 | -0.00% | -0.21%, +0.26% | 3.995 | 4.66 GHz |
| wrk2 on efficiency cores | 28850 | -5.36% | -5.84%, -4.77% | 3.995 | 4.33 GHz |
| wrk2 anywhere | 28755 | -5.67% | -6.26%, -5.22% | 3.995 | 4.29 GHz |

## Checks

- PASS: The busy pod gets as much CPU time with wrk2 as without, within 2%
- FAIL: The busy pod does as much work with wrk2 as without, within 2%
