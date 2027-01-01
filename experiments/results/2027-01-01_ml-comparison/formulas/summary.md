# Heap need formulas compared

`ml/compare_formulas.py`. L data in use, g garbage rate, S CPU left free; C0 = 2.08 ms, C1 = 19.1 us per MiB. Limit = (need + 31.7) / 0.9504 unless it says otherwise.

| Formula | Heap need | Right, all 30 | Right on situations new to it | Too low | Too high | Average limit | LightGBM's error | Same as now |
|---|---|---|---|---|---|---|---|---|
| 1: first (D-020) | `L x (1 + g x 29.6 us / (3.5% x S)),  limit = need / 0.9` | 20 | 8 of 18 | 10 | 0 | 275 MiB | 20.8 MiB | 35.6 MiB |
| 2: fixed cost added (D-026) | `L + g x (C0 + C1 x L) / (2.93% x S)` | 25 | 11 of 16 | 3 | 2 | 315 MiB | 28.1 MiB | 44.9 MiB |
| 3: small-pod rule (D-028, dropped) | `as 4, but 1% instead of 2.93% in pods under 1 CPU` | 24 | 6 of 11 | 0 | 6 | 359 MiB | 38.5 MiB | 60.9 MiB |
| 4: in use now (D-028) | `L + g x max(0.15 s, (C0 + C1 x L) / (2.93% x S))` | 27 | 5 of 5 | 1 | 2 | 321 MiB | 26.5 MiB | 44.4 MiB |

Average limit and errors: changing-load training runs, cross-validation. Each formula's errors are against its own answers, so they say how predictable it is, not how right.
