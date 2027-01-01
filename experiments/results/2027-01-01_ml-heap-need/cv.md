# Cross-validation on the training runs

Split: 34 train runs (12 setups, 15369 seconds), 14 test runs (6 setups, 6329 seconds). The test runs aren't used here. 6 folds, whole setups left out.
The fixed margins are learned from these same rows, so their 1% is by construction; the test runs show the real rate.

| Method | Error, changing load | Extra heap, changing load | Too low, changing load | Error, steady | Extra, steady | Too low, steady | Too low, all | Worst run | Most it was short |
|---|---|---|---|---|---|---|---|---|---|
| Same as now, fixed margin | 44 MiB | 161 MiB | 2.1% | 4 MiB | 189 MiB | 0.0% | 1.0% | 9.5% | 47 MiB |
| Same as now, ACI 0.002 | 44 MiB | 162 MiB | 1.6% | 4 MiB | 179 MiB | 0.0% | 0.8% | 6.0% | 53 MiB |
| Same as now, ACI 0.005 | 44 MiB | 154 MiB | 1.8% | 4 MiB | 166 MiB | 0.0% | 0.8% | 6.2% | 62 MiB |
| Same as now, ACI 0.01 | 44 MiB | 144 MiB | 1.9% | 4 MiB | 150 MiB | 0.0% | 0.9% | 6.6% | 77 MiB |
| Same as now, ACI 0.02 | 44 MiB | 138 MiB | 3.4% | 4 MiB | 123 MiB | 0.0% | 1.6% | 6.9% | 114 MiB |
| Highest of last 30 s, fixed margin | 47 MiB | 153 MiB | 2.1% | 4 MiB | 149 MiB | 0.0% | 1.0% | 7.5% | 84 MiB |
| Highest of last 30 s, ACI 0.002 | 47 MiB | 167 MiB | 1.4% | 4 MiB | 144 MiB | 0.0% | 0.6% | 5.3% | 85 MiB |
| Highest of last 30 s, ACI 0.005 | 47 MiB | 164 MiB | 1.6% | 4 MiB | 131 MiB | 0.0% | 0.7% | 6.6% | 93 MiB |
| Highest of last 30 s, ACI 0.01 | 47 MiB | 160 MiB | 2.0% | 4 MiB | 111 MiB | 0.0% | 0.9% | 7.1% | 111 MiB |
| Highest of last 30 s, ACI 0.02 | 47 MiB | 152 MiB | 3.4% | 4 MiB | 88 MiB | 0.0% | 1.6% | 6.9% | 134 MiB |
| Highest of last 60 s, fixed margin | 44 MiB | 131 MiB | 2.1% | 6 MiB | 109 MiB | 0.0% | 1.0% | 13.1% | 39 MiB |
| Highest of last 60 s, ACI 0.002 | 44 MiB | 133 MiB | 2.2% | 6 MiB | 102 MiB | 0.0% | 1.0% | 6.4% | 44 MiB |
| Highest of last 60 s, ACI 0.005 | 44 MiB | 124 MiB | 2.6% | 6 MiB | 86 MiB | 0.0% | 1.2% | 6.6% | 58 MiB |
| Highest of last 60 s, ACI 0.01 | 44 MiB | 118 MiB | 2.9% | 6 MiB | 73 MiB | 0.3% | 1.5% | 6.9% | 75 MiB |
| Highest of last 60 s, ACI 0.02 | 44 MiB | 125 MiB | 3.1% | 6 MiB | 72 MiB | 0.4% | 1.7% | 6.6% | 98 MiB |
| Linear model, fixed margin | 37 MiB | 137 MiB | 2.1% | 21 MiB | 131 MiB | 0.0% | 1.0% | 10.6% | 33 MiB |
| Linear model, ACI 0.002 | 37 MiB | 136 MiB | 1.4% | 21 MiB | 124 MiB | 0.0% | 0.7% | 4.9% | 39 MiB |
| Linear model, ACI 0.005 | 37 MiB | 130 MiB | 1.3% | 21 MiB | 113 MiB | 0.0% | 0.6% | 5.1% | 44 MiB |
| Linear model, ACI 0.01 | 37 MiB | 119 MiB | 2.2% | 21 MiB | 94 MiB | 0.0% | 1.0% | 5.8% | 74 MiB |
| Linear model, ACI 0.02 | 37 MiB | 117 MiB | 2.1% | 21 MiB | 75 MiB | 0.1% | 1.0% | 6.6% | 98 MiB |
| LightGBM, fixed margin | 26 MiB | 105 MiB | 2.1% | 8 MiB | 114 MiB | 0.0% | 1.0% | 16.8% | 61 MiB |
| LightGBM, ACI 0.002 | 26 MiB | 102 MiB | 0.9% | 8 MiB | 100 MiB | 0.0% | 0.4% | 2.9% | 57 MiB |
| LightGBM, ACI 0.005 | 26 MiB | 98 MiB | 1.0% | 8 MiB | 89 MiB | 0.0% | 0.5% | 3.8% | 57 MiB |
| **LightGBM, ACI 0.01** | 26 MiB | 103 MiB | 1.1% | 8 MiB | 81 MiB | 0.0% | 0.5% | 3.8% | 57 MiB |
| LightGBM, ACI 0.02 | 26 MiB | 100 MiB | 1.5% | 8 MiB | 72 MiB | 0.3% | 0.9% | 4.9% | 59 MiB |

The same LightGBM with inputs in MiB, CPUs and requests instead of ratios: error 37 MiB under changing load.
