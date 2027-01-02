# Heap need model on the test runs

Split by setup (ml/split.csv): 62 train runs (26 setups, 28025 seconds), 14 test runs (6 setups, 6329 seconds). Every choice about the model was made in cross-validation on the training runs (cv.md) and committed before this run.
Error: average distance between prediction and real need. Extra heap: how far the bound (prediction + margin) lies above the real need, on average. Target for "too low": 1%.

| Method | Error, changing load | Extra heap, changing load | Too low, changing load | Error, steady | Extra, steady | Too low, steady | Too low, all | Worst run | Most it was short |
|---|---|---|---|---|---|---|---|---|---|
| Same as now, fixed margin | 48 MiB | 175 MiB | 2.2% | 0 MiB | 207 MiB | 0.0% | 1.2% | 8.8% | 29 MiB |
| Same as now, ACI 0.01 | 48 MiB | 186 MiB | 1.4% | 0 MiB | 158 MiB | 0.0% | 0.8% | 3.1% | 46 MiB |
| Highest of last 30 s, fixed margin | 56 MiB | 169 MiB | 3.3% | 0 MiB | 168 MiB | 0.0% | 1.9% | 13.1% | 48 MiB |
| Highest of last 30 s, ACI 0.01 | 56 MiB | 187 MiB | 1.8% | 0 MiB | 122 MiB | 0.0% | 1.0% | 6.0% | 63 MiB |
| Highest of last 60 s, fixed margin | 50 MiB | 147 MiB | 0.9% | 0 MiB | 122 MiB | 0.0% | 0.5% | 2.4% | 32 MiB |
| Highest of last 60 s, ACI 0.01 | 50 MiB | 153 MiB | 2.5% | 0 MiB | 83 MiB | 0.0% | 1.4% | 6.6% | 86 MiB |
| Linear model, fixed margin | 29 MiB | 143 MiB | 0.0% | 7 MiB | 143 MiB | 0.0% | 0.0% | 0.2% | 2 MiB |
| Linear model, ACI 0.01 | 29 MiB | 141 MiB | 2.0% | 7 MiB | 99 MiB | 0.0% | 1.2% | 5.8% | 63 MiB |
| LightGBM, fixed margin | 23 MiB | 130 MiB | 0.0% | 6 MiB | 136 MiB | 0.0% | 0.0% | 0.2% | 0 MiB |
| **LightGBM, ACI 0.01** | 23 MiB | 120 MiB | 2.0% | 6 MiB | 97 MiB | 0.0% | 1.2% | 5.3% | 54 MiB |

## Against the fixed rules

| Rule | App | Heap limit it sets, average | Limit really needed, average | Seconds too low |
|---|---|---|---|---|
| JVM default, 25% of the pod's memory | keywords | 541 MiB | 219 MiB | 5.8% |
| JVM default, 25% of the pod's memory | sessions | 529 MiB | 388 MiB | 21.3% |
| Fixed 75% rule | keywords | 1622 MiB | 219 MiB | 0.0% |
| Fixed 75% rule | sessions | 1588 MiB | 388 MiB | 0.0% |
| LightGBM, ACI 0.01 | keywords | 340 MiB | 219 MiB | 1.4% |
| LightGBM, ACI 0.01 | sessions | 499 MiB | 388 MiB | 0.9% |

## Memory outside the heap

| Method | Error | Extra with a 1% margin | Too low |
|---|---|---|---|
| Same as now | 0.9 MiB | 8.0 MiB | 0.4% |
| Highest of last 30 s | 0.7 MiB | 8.2 MiB | 0.4% |
| LightGBM | 0.9 MiB | 7.4 MiB | 0.3% |

## Learning curve

| Training runs | Error on the changing-load test runs, average | Range over 5 picks |
|---|---|---|
| 5 | 31.6 MiB | 26.3 to 39.7 MiB |
| 10 | 29.0 MiB | 23.4 to 34.4 MiB |
| 20 | 27.7 MiB | 23.6 to 36.0 MiB |
| 30 | 27.4 MiB | 24.8 to 31.4 MiB |
| 40 | 24.0 MiB | 21.4 to 26.5 MiB |
| 50 | 24.5 MiB | 23.4 to 25.9 MiB |
| 62 | 23.3 MiB | 23.3 to 23.3 MiB |

## Trained on one app, tested on the other

| Tested on (never trained on) | Same as now | Highest of last 60 s | LightGBM |
|---|---|---|---|
| keywords | 44 MiB | 44 MiB | 42 MiB |
| sessions | 47 MiB | 49 MiB | 69 MiB |

## Inputs that mattered most (share of the trees' gain)

- `need_max60_to_now` 17%
- `need_now_mean30_rel` 9%
- `need_now_mean10_rel` 7%
- `app_cpu_max_share` 4%
- `garbage_max60_rel` 4%
- `room_share` 4%
- `live_max60_rel` 3%
- `requests_mean5_rel` 3%

One prediction takes 0.61 ms on one CPU (cloud machine).
