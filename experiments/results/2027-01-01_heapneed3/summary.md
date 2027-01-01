# Third test of the heap need formula (D-028 without the small-pod rule)

Rules, formula and situations fixed before the run (`confirm_apps3.py`). Two rounds.

| Situation | Too small at | Sweet spot | Most allowed | Formula | Right? | By the old rule (fast only) |
|---|---|---|---|---|---|---|
| kw-2000docs | 256 | 296 MiB | 370 MiB | 354 MiB | right | right |
| kw-3cpu-450 | 232 | 264 MiB | 330 MiB | 296 MiB | right | right |
| kw-1cpu | 204 | 232 MiB | 290 MiB | 242 MiB | right | right |
| kw-4000docs | 336 | 376 MiB | 470 MiB | 466 MiB | right | right |
| kw-06cpu | 196 | 224 MiB | 280 MiB | 217 MiB | right | right |

Right in 5 of 5, too low in 0. Runs not ok: none

**PASSED**

## Why was the small pod slow once?

0.4 CPUs, 55 requests/s, 256 MiB heap: share of requests slower than 20 ms, per round. In the afternoon of 2027-01-01 it was 11 and 13%.

| Warmup | 15 to 60 s after the change | 60 to 180 s after it |
|---|---|---|
| 90 s (`early`) | 1.0%, 2.5% | 4.4%, 4.4% |
| 420 s (`late`) | 0.3%, 0.2% | 0.9%, 0.4% |

**Not explained by the warmup.**

## kw-2000docs

| Heap limit | p99 | p99 per round | Over 20 ms | Fast? | Cleanups run | Big enough? | Cleanups per second | Data in use | Garbage | App's CPU |
|---|---|---|---|---|---|---|---|---|---|---|
| 1024 MiB | 5.50 ms | 5.54, 5.46 | 0.00% | yes | 1% of the time | yes | 0.99 | 168 MiB | 658 MiB/s | 1.08 of 2 |
| 384 MiB | 5.65 ms | 5.67, 5.63 | 0.00% | yes | 4% of the time | yes | 6.07 | 168 MiB | 673 MiB/s | 1.10 of 2 |
| 336 MiB | 5.75 ms | 5.77, 5.73 | 0.00% | yes | 7% of the time | yes | 9.92 | 168 MiB | 683 MiB/s | 1.11 of 2 |
| 296 MiB | 5.99 ms | 6.02, 5.95 | 0.00% | yes | 17% of the time | yes | 22.92 | 168 MiB | 708 MiB/s | 1.16 of 2 |
| 256 MiB | 41.39 ms | 44.34, 38.44 | 22.74% | no | 90% of the time | no | 53.39 | 168 MiB | 938 MiB/s | 1.24 of 2 |
| 224 MiB | 41.22 ms | 44.30, 38.13 | 22.30% | no | 91% of the time | no | 54.90 | 168 MiB | 946 MiB/s | 1.24 of 2 |

## kw-3cpu-450

| Heap limit | p99 | p99 per round | Over 20 ms | Fast? | Cleanups run | Big enough? | Cleanups per second | Data in use | Garbage | App's CPU |
|---|---|---|---|---|---|---|---|---|---|---|
| 1024 MiB | 5.67 ms | 5.66, 5.68 | 0.00% | yes | 1% of the time | yes | 1.33 | 94 MiB | 988 MiB/s | 1.65 of 3 |
| 336 MiB | 5.90 ms | 5.92, 5.89 | 0.00% | yes | 6% of the time | yes | 7.49 | 98 MiB | 1005 MiB/s | 1.68 of 3 |
| 296 MiB | 5.97 ms | 5.92, 6.01 | 0.00% | yes | 9% of the time | yes | 10.07 | 98 MiB | 1012 MiB/s | 1.69 of 3 |
| 264 MiB | 6.18 ms | 6.19, 6.17 | 0.00% | yes | 12% of the time | yes | 14.38 | 98 MiB | 1022 MiB/s | 1.71 of 3 |
| 232 MiB | 7.88 ms | 7.75, 8.00 | 0.00% | no | 35% of the time | no | 35.23 | 98 MiB | 1060 MiB/s | 1.80 of 3 |
| 200 MiB | 13.05 ms | 12.90, 13.21 | 0.04% | no | 91% of the time | no | 70.49 | 98 MiB | 1309 MiB/s | 1.91 of 3 |

## kw-1cpu

| Heap limit | p99 | p99 per round | Over 20 ms | Fast? | Cleanups run | Big enough? | Cleanups per second | Data in use | Garbage | App's CPU |
|---|---|---|---|---|---|---|---|---|---|---|
| 1024 MiB | 5.83 ms | 5.86, 5.79 | 0.08% | yes | 0% of the time | yes | 0.53 | 94 MiB | 329 MiB/s | 0.56 of 1 |
| 320 MiB | 5.95 ms | 6.06, 5.83 | 0.08% | yes | 2% of the time | yes | 2.73 | 94 MiB | 334 MiB/s | 0.57 of 1 |
| 272 MiB | 6.47 ms | 6.60, 6.34 | 0.17% | yes | 3% of the time | yes | 4.22 | 94 MiB | 337 MiB/s | 0.58 of 1 |
| 232 MiB | 12.96 ms | 15.01, 10.91 | 0.41% | yes | 5% of the time | yes | 8.05 | 94 MiB | 350 MiB/s | 0.59 of 1 |
| 204 MiB | 55.09 ms | 59.22, 50.96 | 40.88% | no | 86% of the time | no | 23.73 | 95 MiB | 418 MiB/s | 0.63 of 1 |
| 180 MiB | 54.50 ms | 59.75, 49.25 | 40.80% | no | 89% of the time | no | 24.53 | 95 MiB | 449 MiB/s | 0.63 of 1 |

## kw-4000docs

| Heap limit | p99 | p99 per round | Over 20 ms | Fast? | Cleanups run | Big enough? | Cleanups per second | Data in use | Garbage | App's CPU |
|---|---|---|---|---|---|---|---|---|---|---|
| 1024 MiB | 5.41 ms | 5.47, 5.35 | 0.00% | yes | 1% of the time | yes | 1.01 | 310 MiB | 441 MiB/s | 0.73 of 2 |
| 528 MiB | 5.56 ms | 5.64, 5.47 | 0.00% | yes | 3% of the time | yes | 4.22 | 310 MiB | 447 MiB/s | 0.74 of 2 |
| 464 MiB | 5.92 ms | 6.05, 5.79 | 0.01% | yes | 7% of the time | yes | 9.59 | 310 MiB | 462 MiB/s | 0.76 of 2 |
| 416 MiB | 6.38 ms | 6.52, 6.23 | 0.00% | yes | 27% of the time | yes | 39.18 | 310 MiB | 562 MiB/s | 0.84 of 2 |
| 376 MiB | 7.29 ms | 8.16, 6.42 | 0.01% | yes | 40% of the time | yes | 56.09 | 310 MiB | 642 MiB/s | 0.87 of 2 |
| 336 MiB | 12.60 ms | 13.42, 11.78 | 0.05% | no | 53% of the time | no | 73.90 | 310 MiB | 730 MiB/s | 0.90 of 2 |

## kw-06cpu

| Heap limit | p99 | p99 per round | Over 20 ms | Fast? | Cleanups run | Big enough? | Cleanups per second | Data in use | Garbage | App's CPU |
|---|---|---|---|---|---|---|---|---|---|---|
| 1024 MiB | 5.83 ms | 5.74, 5.93 | 0.25% | yes | 0% of the time | yes | 0.23 | 94 MiB | 176 MiB/s | 0.30 of 0.6 |
| 320 MiB | 6.02 ms | 5.91, 6.13 | 0.25% | yes | 1% of the time | yes | 1.43 | 94 MiB | 178 MiB/s | 0.31 of 0.6 |
| 264 MiB | 6.03 ms | 6.14, 5.92 | 0.21% | yes | 1% of the time | yes | 2.48 | 94 MiB | 180 MiB/s | 0.31 of 0.6 |
| 224 MiB | 15.99 ms | 21.21, 10.77 | 0.95% | yes | 3% of the time | yes | 5.37 | 94 MiB | 188 MiB/s | 0.32 of 0.6 |
| 196 MiB | 81.08 ms | 81.15, 81.00 | 62.54% | no | 74% of the time | no | 18.03 | 94 MiB | 206 MiB/s | 0.34 of 0.6 |
| 172 MiB | 81.70 ms | 82.18, 81.21 | 62.95% | no | 76% of the time | no | 17.84 | 94 MiB | 206 MiB/s | 0.34 of 0.6 |

