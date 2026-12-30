# Cross-validation on the training runs

Split: 34 train runs (12 setups, 15369 seconds), 14 test runs (6 setups, 6329 seconds). The test runs aren't used here. 6 folds, whole setups left out.
The fixed margins are learned from these same rows, so their 1% is by construction; the test runs show the real rate.

| Method | Error, changing load | Extra heap, changing load | Too low, changing load | Error, steady | Extra, steady | Too low, steady | Too low, all | Worst run | Most it was short |
|---|---|---|---|---|---|---|---|---|---|
| Same as now, fixed margin | 45 MiB | 170 MiB | 2.1% | 4 MiB | 199 MiB | 0.0% | 1.0% | 9.3% | 37 MiB |
| Same as now, ACI 0.002 | 45 MiB | 172 MiB | 1.4% | 4 MiB | 190 MiB | 0.0% | 0.6% | 5.5% | 42 MiB |
| Same as now, ACI 0.005 | 45 MiB | 165 MiB | 1.5% | 4 MiB | 179 MiB | 0.0% | 0.7% | 6.0% | 51 MiB |
| Same as now, ACI 0.01 | 45 MiB | 151 MiB | 1.6% | 4 MiB | 158 MiB | 0.0% | 0.8% | 6.4% | 88 MiB |
| Same as now, ACI 0.02 | 45 MiB | 137 MiB | 3.5% | 4 MiB | 128 MiB | 0.0% | 1.6% | 6.9% | 130 MiB |
| Highest of last 30 s, fixed margin | 48 MiB | 173 MiB | 2.1% | 6 MiB | 170 MiB | 0.0% | 1.0% | 8.6% | 64 MiB |
| Highest of last 30 s, ACI 0.002 | 48 MiB | 180 MiB | 1.2% | 6 MiB | 157 MiB | 0.0% | 0.6% | 4.6% | 68 MiB |
| Highest of last 30 s, ACI 0.005 | 48 MiB | 171 MiB | 1.6% | 6 MiB | 139 MiB | 0.0% | 0.7% | 5.8% | 86 MiB |
| Highest of last 30 s, ACI 0.01 | 48 MiB | 159 MiB | 2.0% | 6 MiB | 117 MiB | 0.0% | 1.0% | 7.1% | 107 MiB |
| Highest of last 30 s, ACI 0.02 | 48 MiB | 151 MiB | 3.6% | 6 MiB | 91 MiB | 0.0% | 1.7% | 6.9% | 134 MiB |
| Highest of last 60 s, fixed margin | 46 MiB | 141 MiB | 2.1% | 8 MiB | 121 MiB | 0.0% | 1.0% | 11.9% | 70 MiB |
| Highest of last 60 s, ACI 0.002 | 46 MiB | 146 MiB | 2.0% | 8 MiB | 107 MiB | 0.0% | 0.9% | 6.6% | 80 MiB |
| Highest of last 60 s, ACI 0.005 | 46 MiB | 135 MiB | 2.4% | 8 MiB | 90 MiB | 0.0% | 1.1% | 6.9% | 108 MiB |
| Highest of last 60 s, ACI 0.01 | 46 MiB | 135 MiB | 2.3% | 8 MiB | 78 MiB | 0.3% | 1.2% | 6.2% | 116 MiB |
| Highest of last 60 s, ACI 0.02 | 46 MiB | 142 MiB | 3.2% | 8 MiB | 81 MiB | 0.4% | 1.7% | 7.3% | 136 MiB |
| Linear model, fixed margin | 40 MiB | 153 MiB | 2.1% | 21 MiB | 147 MiB | 0.0% | 1.0% | 12.2% | 39 MiB |
| Linear model, ACI 0.002 | 40 MiB | 153 MiB | 1.5% | 21 MiB | 140 MiB | 0.0% | 0.7% | 5.1% | 42 MiB |
| Linear model, ACI 0.005 | 40 MiB | 145 MiB | 1.5% | 21 MiB | 126 MiB | 0.0% | 0.7% | 5.3% | 59 MiB |
| Linear model, ACI 0.01 | 40 MiB | 131 MiB | 1.9% | 21 MiB | 101 MiB | 0.0% | 0.9% | 6.0% | 100 MiB |
| Linear model, ACI 0.02 | 40 MiB | 126 MiB | 2.7% | 21 MiB | 79 MiB | 0.1% | 1.3% | 6.4% | 123 MiB |
| LightGBM, fixed margin | 28 MiB | 133 MiB | 2.1% | 7 MiB | 142 MiB | 0.0% | 1.0% | 16.2% | 51 MiB |
| LightGBM, ACI 0.002 | 28 MiB | 127 MiB | 0.8% | 7 MiB | 127 MiB | 0.0% | 0.4% | 4.9% | 51 MiB |
| LightGBM, ACI 0.005 | 28 MiB | 112 MiB | 1.3% | 7 MiB | 106 MiB | 0.0% | 0.6% | 6.0% | 82 MiB |
| **LightGBM, ACI 0.01** | 28 MiB | 101 MiB | 1.6% | 7 MiB | 88 MiB | 0.0% | 0.7% | 6.6% | 104 MiB |
| LightGBM, ACI 0.02 | 28 MiB | 113 MiB | 2.4% | 7 MiB | 77 MiB | 0.3% | 1.3% | 6.9% | 108 MiB |

The same LightGBM with inputs in MiB, CPUs and requests instead of ratios: error 37 MiB under changing load.
