# Heap need model on the test runs

Split by setup (ml/split.csv): 34 train runs (12 setups, 15369 seconds), 14 test runs (6 setups, 6329 seconds). Every choice was made in cross-validation on the training runs (cv.md) and committed before this run.
Error: average distance between prediction and real need. Extra heap: how far the bound (prediction + margin) lies above the real need, on average. Target for "too low": 1%.

| Method | Error, changing load | Extra heap, changing load | Too low, changing load | Error, steady | Extra, steady | Too low, steady | Too low, all | Worst run | Most it was short |
|---|---|---|---|---|---|---|---|---|---|
| Same as now, fixed margin | 48 MiB | 161 MiB | 3.9% | 0 MiB | 193 MiB | 0.0% | 2.2% | 15.9% | 43 MiB |
| Same as now, ACI 0.01 | 48 MiB | 141 MiB | 1.7% | 0 MiB | 153 MiB | 0.0% | 1.0% | 4.2% | 50 MiB |
| Highest of last 30 s, fixed margin | 56 MiB | 151 MiB | 4.5% | 0 MiB | 150 MiB | 0.0% | 2.5% | 15.7% | 66 MiB |
| Highest of last 30 s, ACI 0.01 | 56 MiB | 162 MiB | 2.0% | 0 MiB | 113 MiB | 0.0% | 1.1% | 4.6% | 65 MiB |
| Highest of last 60 s, fixed margin | 50 MiB | 133 MiB | 2.1% | 0 MiB | 108 MiB | 0.0% | 1.2% | 9.1% | 47 MiB |
| Highest of last 60 s, ACI 0.01 | 50 MiB | 118 MiB | 4.0% | 0 MiB | 69 MiB | 0.0% | 2.3% | 6.9% | 97 MiB |
| Linear model, fixed margin | 28 MiB | 138 MiB | 0.0% | 9 MiB | 131 MiB | 0.0% | 0.0% | 0.2% | 11 MiB |
| Linear model, ACI 0.01 | 28 MiB | 110 MiB | 1.9% | 9 MiB | 94 MiB | 0.0% | 1.1% | 6.0% | 80 MiB |
| LightGBM, fixed margin | 24 MiB | 111 MiB | 0.2% | 1 MiB | 109 MiB | 0.0% | 0.1% | 0.9% | 16 MiB |
| **LightGBM, ACI 0.01** | 24 MiB | 109 MiB | 1.2% | 1 MiB | 72 MiB | 0.0% | 0.7% | 3.1% | 28 MiB |

## Against the fixed rules

| Rule | App | Heap limit it sets, average | Limit really needed, average | Seconds too low |
|---|---|---|---|---|
| JVM default, 25% of the pod's memory | keywords | 541 MiB | 219 MiB | 5.8% |
| JVM default, 25% of the pod's memory | sessions | 529 MiB | 388 MiB | 21.3% |
| Fixed 75% rule | keywords | 1622 MiB | 219 MiB | 0.0% |
| Fixed 75% rule | sessions | 1588 MiB | 388 MiB | 0.0% |
| LightGBM, ACI 0.01 | keywords | 325 MiB | 219 MiB | 0.8% |
| LightGBM, ACI 0.01 | sessions | 478 MiB | 388 MiB | 0.6% |

## Memory outside the heap

| Method | Error | Extra with a 1% margin | Too low |
|---|---|---|---|
| Same as now | 0.9 MiB | 9.9 MiB | 0.0% |
| Highest of last 30 s | 0.7 MiB | 9.9 MiB | 0.0% |
| LightGBM | 0.8 MiB | 8.2 MiB | 0.0% |

## Learning curve

| Training runs | Error on the changing-load test runs, average | Range over 5 picks |
|---|---|---|
| 5 | 37.5 MiB | 30.7 to 48.0 MiB |
| 10 | 33.1 MiB | 24.3 to 43.6 MiB |
| 15 | 25.7 MiB | 22.3 to 28.9 MiB |
| 20 | 27.4 MiB | 25.2 to 31.0 MiB |
| 25 | 25.8 MiB | 24.1 to 27.1 MiB |
| 30 | 24.3 MiB | 22.9 to 25.3 MiB |
| 34 | 24.1 MiB | 24.1 to 24.1 MiB |

## Trained on one app, tested on the other

| Tested on (never trained on) | Same as now | Highest of last 60 s | LightGBM |
|---|---|---|---|
| keywords | 44 MiB | 44 MiB | 45 MiB |
| sessions | 47 MiB | 49 MiB | 47 MiB |

## Inputs that mattered most (share of the trees' gain)

- `need_max60_to_now` 19%
- `need_now_mean30_rel` 11%
- `need_now_mean10_rel` 8%
- `garbage_max60_rel` 7%
- `app_cpu_max_share` 4%
- `app_cpu_mean30_rel` 3%
- `garbage_mean30_rel` 3%
- `requests_mean5_rel` 3%

One prediction takes 0.80 ms on one CPU (cloud machine).
