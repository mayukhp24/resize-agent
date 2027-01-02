# Cross-validation on the training runs

Split: 62 train runs (26 setups, 28025 seconds), 14 test runs (6 setups, 6329 seconds). The test runs aren't used here. 6 folds, whole setups left out.
The fixed margins are learned from these same rows, so their 1% is by construction; the test runs show the real rate.

| Method | Error, changing load | Extra heap, changing load | Too low, changing load | Error, steady | Extra, steady | Too low, steady | Too low, all | Worst run | Most it was short |
|---|---|---|---|---|---|---|---|---|---|
| Same as now, fixed margin | 37 MiB | 181 MiB | 1.4% | 4 MiB | 203 MiB | 0.0% | 1.0% | 25.7% | 230 MiB |
| Same as now, ACI 0.002 | 37 MiB | 210 MiB | 1.1% | 4 MiB | 190 MiB | 0.0% | 0.8% | 6.4% | 170 MiB |
| Same as now, ACI 0.005 | 37 MiB | 200 MiB | 1.2% | 4 MiB | 174 MiB | 0.0% | 0.9% | 6.4% | 171 MiB |
| Same as now, ACI 0.01 | 37 MiB | 188 MiB | 1.4% | 4 MiB | 155 MiB | 0.0% | 1.0% | 6.6% | 171 MiB |
| Same as now, ACI 0.02 | 37 MiB | 182 MiB | 2.4% | 4 MiB | 128 MiB | 0.0% | 1.7% | 6.9% | 173 MiB |
| Highest of last 30 s, fixed margin | 43 MiB | 172 MiB | 1.4% | 4 MiB | 167 MiB | 0.0% | 1.0% | 17.9% | 157 MiB |
| Highest of last 30 s, ACI 0.002 | 43 MiB | 188 MiB | 1.0% | 4 MiB | 153 MiB | 0.0% | 0.7% | 6.2% | 160 MiB |
| Highest of last 30 s, ACI 0.005 | 43 MiB | 181 MiB | 1.3% | 4 MiB | 140 MiB | 0.0% | 0.9% | 6.2% | 163 MiB |
| Highest of last 30 s, ACI 0.01 | 43 MiB | 179 MiB | 1.7% | 4 MiB | 121 MiB | 0.0% | 1.2% | 7.1% | 171 MiB |
| Highest of last 30 s, ACI 0.02 | 43 MiB | 174 MiB | 2.6% | 4 MiB | 97 MiB | 0.0% | 1.8% | 10.2% | 176 MiB |
| Highest of last 60 s, fixed margin | 44 MiB | 145 MiB | 1.4% | 6 MiB | 123 MiB | 0.0% | 1.0% | 13.5% | 155 MiB |
| Highest of last 60 s, ACI 0.002 | 44 MiB | 157 MiB | 1.6% | 6 MiB | 113 MiB | 0.0% | 1.1% | 6.9% | 146 MiB |
| Highest of last 60 s, ACI 0.005 | 44 MiB | 157 MiB | 1.9% | 6 MiB | 101 MiB | 0.0% | 1.3% | 9.1% | 140 MiB |
| Highest of last 60 s, ACI 0.01 | 44 MiB | 151 MiB | 2.3% | 6 MiB | 84 MiB | 0.0% | 1.6% | 9.7% | 135 MiB |
| Highest of last 60 s, ACI 0.02 | 44 MiB | 152 MiB | 3.1% | 6 MiB | 72 MiB | 0.3% | 2.3% | 9.7% | 155 MiB |
| Linear model, fixed margin | 32 MiB | 144 MiB | 1.4% | 14 MiB | 143 MiB | 0.0% | 1.0% | 20.6% | 232 MiB |
| Linear model, ACI 0.002 | 32 MiB | 167 MiB | 1.0% | 14 MiB | 129 MiB | 0.0% | 0.7% | 6.0% | 187 MiB |
| Linear model, ACI 0.005 | 32 MiB | 166 MiB | 1.2% | 14 MiB | 115 MiB | 0.0% | 0.9% | 6.2% | 195 MiB |
| Linear model, ACI 0.01 | 32 MiB | 159 MiB | 1.6% | 14 MiB | 99 MiB | 0.0% | 1.1% | 6.4% | 206 MiB |
| Linear model, ACI 0.02 | 32 MiB | 170 MiB | 2.7% | 14 MiB | 79 MiB | 0.0% | 1.9% | 8.6% | 225 MiB |
| LightGBM, fixed margin | 28 MiB | 128 MiB | 1.4% | 13 MiB | 142 MiB | 0.0% | 1.0% | 26.3% | 242 MiB |
| LightGBM, ACI 0.002 | 28 MiB | 153 MiB | 1.0% | 13 MiB | 129 MiB | 0.0% | 0.7% | 6.2% | 198 MiB |
| LightGBM, ACI 0.005 | 28 MiB | 157 MiB | 1.2% | 13 MiB | 116 MiB | 0.0% | 0.9% | 6.2% | 207 MiB |
| **LightGBM, ACI 0.01** | 28 MiB | 165 MiB | 1.5% | 13 MiB | 103 MiB | 0.0% | 1.0% | 6.6% | 220 MiB |
| LightGBM, ACI 0.02 | 28 MiB | 169 MiB | 2.4% | 13 MiB | 90 MiB | 0.0% | 1.7% | 12.2% | 186 MiB |

The same LightGBM with inputs in MiB, CPUs and requests instead of ratios: error 34 MiB under changing load.

## Where the model is better: average error per kind of traffic

| Traffic | App | Need, average | Same as now | Linear model | LightGBM |
|---|---|---|---|---|---|
| random traffic | keywords | 221 MiB | 28 MiB | 30 MiB | 28 MiB |
| random traffic | sessions | 287 MiB | 36 MiB | 33 MiB | 32 MiB |
| regular patterns (steps, spikes) | keywords | 209 MiB | 50 MiB | 36 MiB | 28 MiB |
| regular patterns (steps, spikes) | sessions | 337 MiB | 39 MiB | 29 MiB | 24 MiB |
| random traffic, setting few | keywords | 142 MiB | 29 MiB | 26 MiB | 25 MiB |
| random traffic, setting many | keywords | 358 MiB | 39 MiB | 47 MiB | 43 MiB |
| random traffic, setting short | keywords | 164 MiB | 17 MiB | 16 MiB | 15 MiB |
| random traffic, setting big | sessions | 365 MiB | 59 MiB | 50 MiB | 51 MiB |
| random traffic, setting lasting | sessions | 300 MiB | 19 MiB | 26 MiB | 22 MiB |
| random traffic, setting reads | sessions | 248 MiB | 43 MiB | 33 MiB | 31 MiB |
| random traffic, setting small | sessions | 237 MiB | 26 MiB | 23 MiB | 22 MiB |
