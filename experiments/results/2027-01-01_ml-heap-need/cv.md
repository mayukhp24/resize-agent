# Cross-validation on the training runs

Split: 34 train runs (12 setups, 15369 seconds), 14 test runs (6 setups, 6329 seconds). The test runs aren't used here. 6 folds, whole setups left out.
The fixed margins are learned from these same rows, so their 1% is by construction; the test runs show the real rate.

| Method | Error, changing load | Extra heap, changing load | Too low, changing load | Error, steady | Extra, steady | Too low, steady | Too low, all | Worst run | Most it was short |
|---|---|---|---|---|---|---|---|---|---|
| Same as now, fixed margin | 61 MiB | 237 MiB | 2.1% | 7 MiB | 277 MiB | 0.0% | 1.0% | 10.4% | 164 MiB |
| Same as now, ACI 0.002 | 61 MiB | 257 MiB | 0.9% | 7 MiB | 264 MiB | 0.1% | 0.5% | 5.8% | 103 MiB |
| Same as now, ACI 0.005 | 61 MiB | 244 MiB | 0.7% | 7 MiB | 245 MiB | 0.3% | 0.5% | 5.8% | 105 MiB |
| Same as now, ACI 0.01 | 61 MiB | 235 MiB | 1.9% | 7 MiB | 224 MiB | 0.3% | 1.1% | 5.8% | 109 MiB |
| Same as now, ACI 0.02 | 61 MiB | 235 MiB | 2.7% | 7 MiB | 201 MiB | 0.5% | 1.5% | 6.2% | 118 MiB |
| Highest of last 30 s, fixed margin | 64 MiB | 233 MiB | 1.8% | 9 MiB | 229 MiB | 0.3% | 1.0% | 9.5% | 154 MiB |
| Highest of last 30 s, ACI 0.002 | 64 MiB | 257 MiB | 1.5% | 9 MiB | 217 MiB | 0.3% | 0.8% | 6.2% | 161 MiB |
| Highest of last 30 s, ACI 0.005 | 64 MiB | 245 MiB | 1.9% | 9 MiB | 204 MiB | 0.3% | 1.1% | 6.2% | 172 MiB |
| Highest of last 30 s, ACI 0.01 | 64 MiB | 243 MiB | 2.8% | 9 MiB | 182 MiB | 0.5% | 1.6% | 6.2% | 179 MiB |
| Highest of last 30 s, ACI 0.02 | 64 MiB | 230 MiB | 3.8% | 9 MiB | 156 MiB | 0.6% | 2.1% | 6.6% | 207 MiB |
| Highest of last 60 s, fixed margin | 61 MiB | 189 MiB | 1.5% | 12 MiB | 162 MiB | 0.3% | 0.9% | 10.8% | 165 MiB |
| Highest of last 60 s, ACI 0.002 | 61 MiB | 214 MiB | 0.9% | 12 MiB | 160 MiB | 0.7% | 0.8% | 5.5% | 126 MiB |
| Highest of last 60 s, ACI 0.005 | 61 MiB | 211 MiB | 1.5% | 12 MiB | 149 MiB | 0.9% | 1.1% | 6.2% | 129 MiB |
| Highest of last 60 s, ACI 0.01 | 61 MiB | 199 MiB | 2.5% | 12 MiB | 128 MiB | 0.9% | 1.6% | 6.6% | 167 MiB |
| Highest of last 60 s, ACI 0.02 | 61 MiB | 219 MiB | 3.2% | 12 MiB | 104 MiB | 1.0% | 2.0% | 7.1% | 186 MiB |
| Linear model, fixed margin | 52 MiB | 224 MiB | 1.8% | 26 MiB | 221 MiB | 0.3% | 1.0% | 10.0% | 129 MiB |
| Linear model, ACI 0.002 | 52 MiB | 230 MiB | 1.0% | 26 MiB | 201 MiB | 0.3% | 0.6% | 5.1% | 137 MiB |
| Linear model, ACI 0.005 | 52 MiB | 215 MiB | 1.0% | 26 MiB | 180 MiB | 0.3% | 0.6% | 5.3% | 145 MiB |
| Linear model, ACI 0.01 | 52 MiB | 210 MiB | 1.6% | 26 MiB | 168 MiB | 0.5% | 1.0% | 5.5% | 156 MiB |
| Linear model, ACI 0.02 | 52 MiB | 201 MiB | 2.6% | 26 MiB | 143 MiB | 0.8% | 1.6% | 6.0% | 181 MiB |
| LightGBM, fixed margin | 39 MiB | 194 MiB | 1.8% | 14 MiB | 211 MiB | 0.3% | 1.0% | 12.8% | 82 MiB |
| LightGBM, ACI 0.002 | 39 MiB | 196 MiB | 0.8% | 14 MiB | 205 MiB | 0.3% | 0.5% | 5.1% | 74 MiB |
| LightGBM, ACI 0.005 | 39 MiB | 184 MiB | 0.5% | 14 MiB | 186 MiB | 0.4% | 0.5% | 5.3% | 83 MiB |
| **LightGBM, ACI 0.01** | 39 MiB | 167 MiB | 0.7% | 14 MiB | 161 MiB | 0.6% | 0.6% | 5.5% | 104 MiB |
| LightGBM, ACI 0.02 | 39 MiB | 164 MiB | 0.8% | 14 MiB | 132 MiB | 0.8% | 0.8% | 6.0% | 145 MiB |

The same LightGBM with inputs in MiB, CPUs and requests instead of ratios: error 50 MiB under changing load.
