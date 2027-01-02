# Did the varied Java runs help?

Rules fixed before the runs (`ml/compare_varied.py`, D-030). Before: trained on 34 runs. After: on 62 runs. New settings: 8 runs of brief, long, never trained on.

## 1 and 2. New settings, and the old test runs

| Tested on | Method | Off by | Extra memory with the ACI margin | Too low (target 1%) | Worst run |
|---|---|---|---|---|---|
| new settings | Same as now | 44.4 MiB | 165 MiB | 4.2% | 10.6% |
| new settings | Before | 51.9 MiB | 142 MiB | 6.0% | 14.6% |
| new settings | After | 46.4 MiB | 269 MiB | 3.0% | 6.4% |
| old test runs | Same as now | 47.7 MiB | 141 MiB | 1.7% | 4.2% |
| old test runs | Before | 24.1 MiB | 109 MiB | 1.2% | 3.1% |
| old test runs | After | 23.3 MiB | 120 MiB | 2.0% | 5.3% |

## 3. A new app

| Tested on (never trained on) | Same as now | Before | After |
|---|---|---|---|
| keywords | 43.8 MiB | 44.9 MiB | 41.8 MiB |
| sessions | 47.1 MiB | 47.0 MiB | 68.6 MiB |

## Verdict

1. Better on settings it never saw: **yes**
2. Still good on the old test runs: **yes**
3. Copes with a new app: **no**

**The model trained with the varied runs is used from now on.**
