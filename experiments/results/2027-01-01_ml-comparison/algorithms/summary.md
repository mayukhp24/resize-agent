# Algorithms compared

Cross-validation on 34 training runs; the test runs aren't used (`ml/compare_algorithms.py`). With the ACI margin, step 0.01. Changing load unless it says steady.

| Algorithm | Error | Extra heap for safety | Too low (target 1%) | Error, steady load | New app: keyword finder | New app: session store |
|---|---|---|---|---|---|---|
| LightGBM | 26.5 MiB | 103 MiB | 1.1% | 7.7 MiB | 49 MiB | 39 MiB |
| XGBoost | 26.7 MiB | 102 MiB | 1.1% | 6.9 MiB | 48 MiB | 39 MiB |
| Neural network | 27.5 MiB | 102 MiB | 1.6% | 7.2 MiB | 75 MiB | 61 MiB |
| Random forest | 29.3 MiB | 108 MiB | 1.5% | 5.9 MiB | 50 MiB | 42 MiB |
| Nearest neighbours | 30.3 MiB | 110 MiB | 1.4% | 6.5 MiB | 47 MiB | 46 MiB |
| Decision tree | 34.4 MiB | 138 MiB | 2.1% | 5.0 MiB | 51 MiB | 43 MiB |
| Linear model | 37.4 MiB | 119 MiB | 2.2% | 21.1 MiB | 147 MiB | 111 MiB |
| Highest of last 60 s | 44.2 MiB | 118 MiB | 2.9% | 5.6 MiB |  |  |
| Same as now | 44.4 MiB | 144 MiB | 1.9% | 4.0 MiB | 50 MiB | 39 MiB |
| Highest of last 30 s | 46.6 MiB | 160 MiB | 2.0% | 4.4 MiB |  |  |
