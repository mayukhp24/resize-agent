# Heap need model on the test runs

Split by setup (ml/split.csv): 34 train runs (12 setups, 15369 seconds), 14 test runs (6 setups, 6329 seconds). Every choice was made in cross-validation on the training runs (cv.md) and committed before this run.
Error: average distance between prediction and real need. Extra heap: how far the bound (prediction + margin) lies above the real need, on average. Target for "too low": 1%.

| Method | Error, changing load | Extra heap, changing load | Too low, changing load | Error, steady | Extra, steady | Too low, steady | Too low, all | Worst run | Most it was short |
|---|---|---|---|---|---|---|---|---|---|
| Same as now, fixed margin | 48 MiB | 170 MiB | 2.8% | 1 MiB | 202 MiB | 0.0% | 1.6% | 11.5% | 34 MiB |
| Same as now, ACI 0.01 | 48 MiB | 148 MiB | 1.5% | 1 MiB | 162 MiB | 0.0% | 0.8% | 3.3% | 63 MiB |
| Highest of last 30 s, fixed margin | 57 MiB | 171 MiB | 3.5% | 1 MiB | 171 MiB | 0.0% | 2.0% | 12.6% | 46 MiB |
| Highest of last 30 s, ACI 0.01 | 57 MiB | 164 MiB | 1.7% | 1 MiB | 118 MiB | 0.0% | 1.0% | 3.5% | 59 MiB |
| Highest of last 60 s, fixed margin | 51 MiB | 143 MiB | 1.1% | 1 MiB | 119 MiB | 0.0% | 0.6% | 2.4% | 44 MiB |
| Highest of last 60 s, ACI 0.01 | 51 MiB | 131 MiB | 3.7% | 1 MiB | 71 MiB | 0.0% | 2.1% | 6.9% | 104 MiB |
| Linear model, fixed margin | 30 MiB | 156 MiB | 0.0% | 8 MiB | 150 MiB | 0.0% | 0.0% | 0.2% | 11 MiB |
| Linear model, ACI 0.01 | 30 MiB | 116 MiB | 1.9% | 8 MiB | 105 MiB | 0.0% | 1.1% | 6.0% | 94 MiB |
| LightGBM, fixed margin | 24 MiB | 138 MiB | 0.1% | 3 MiB | 135 MiB | 0.0% | 0.0% | 0.4% | 20 MiB |
| **LightGBM, ACI 0.01** | 24 MiB | 100 MiB | 2.0% | 3 MiB | 82 MiB | 0.0% | 1.1% | 5.1% | 102 MiB |

## Against the fixed rules

| Rule | App | Heap limit it sets, average | Limit really needed, average | Seconds too low |
|---|---|---|---|---|
| JVM default, 25% of the pod's memory | keywords | 541 MiB | 201 MiB | 5.8% |
| JVM default, 25% of the pod's memory | sessions | 529 MiB | 388 MiB | 21.3% |
| Fixed 75% rule | keywords | 1622 MiB | 201 MiB | 0.0% |
| Fixed 75% rule | sessions | 1588 MiB | 388 MiB | 0.0% |
| LightGBM, ACI 0.01 | keywords | 292 MiB | 201 MiB | 1.8% |
| LightGBM, ACI 0.01 | sessions | 490 MiB | 388 MiB | 0.5% |

## Memory outside the heap

| Method | Error | Extra with a 1% margin | Too low |
|---|---|---|---|
| Same as now | 0.9 MiB | 9.9 MiB | 0.0% |
| Highest of last 30 s | 0.7 MiB | 9.9 MiB | 0.0% |
| LightGBM | 0.8 MiB | 8.6 MiB | 0.0% |

## Learning curve

| Training runs | Error on the changing-load test runs, average | Range over 5 picks |
|---|---|---|
| 5 | 39.4 MiB | 30.7 to 50.6 MiB |
| 10 | 34.5 MiB | 24.5 to 45.5 MiB |
| 15 | 25.9 MiB | 23.9 to 29.2 MiB |
| 20 | 26.8 MiB | 23.8 to 29.9 MiB |
| 25 | 25.8 MiB | 24.4 to 27.4 MiB |
| 30 | 24.5 MiB | 23.9 to 25.3 MiB |
| 34 | 24.0 MiB | 24.0 to 24.0 MiB |

## Trained on one app, tested on the other

| Tested on (never trained on) | Same as now | Highest of last 60 s | LightGBM |
|---|---|---|---|
| keywords | 45 MiB | 47 MiB | 46 MiB |
| sessions | 47 MiB | 49 MiB | 48 MiB |

## Inputs that mattered most (share of the trees' gain)

- `need_max60_to_now` 16%
- `need_now_mean30_rel` 10%
- `garbage_max60_rel` 8%
- `app_cpu_max_share` 6%
- `garbage_mean30_rel` 5%
- `need_now_mean10_rel` 4%
- `requests_min60_rel` 3%
- `garbage_min60_rel` 3%

One prediction takes 0.58 ms on one CPU (cloud machine).
