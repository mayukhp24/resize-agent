# Pilot re-run, 2026-12-18: the two session store setups

Rules fixed before the runs: `scripts/checks/pilot/rerun.py` (docstring). Runs: `experiments/results/2026-12-18_pilot2-*`, made by `scripts/run/campaign.py scripts/run/campaigns/pilot-rerun.txt`. Why the re-run: `after_the_run.md`, D-024.

Each size held 160 s; after a resize, measured from 80 s on. A metric repeats if (highest - lowest) / mean is at most 10%; for latency a difference of at most 1 ms also counts, for CPU one of at most 0.02 CPUs.

| Setup | Stretch | Metric | Repeat 1 | Repeat 2 | Repeat 3 | Spread | Repeats? |
|---|---|---|---|---|---|---|---|
| sessions python | | replaced by their redo: 2026-12-18_pilot2-sessions-python-r3 (failed: check failed: on the charger in every measured second (D-023) (on battery in 36 of 480 seconds)) | | | | | |
| sessions python | before | CPU used (CPUs) | 0.252 | 0.263 | 0.261 | 4.2% (0.011 CPUs) | yes |
| sessions python | before | memory in use (MiB) | 686 | 663 | 666 | 3.4% | yes |
| sessions python | before | median latency (ms) | 2.58 | 2.40 | 2.24 | 14.1% (0.34 ms) | yes |
| sessions python | before | p99 latency (ms) | 12.31 | 11.73 | 13.19 | 11.7% (1.46 ms) | **no** |
| sessions python | after increase | CPU used (CPUs) | 0.250 | 0.298 | 0.281 | 17.1% (0.047 CPUs) | **no** |
| sessions python | after increase | memory in use (MiB) | 855 | 806 | 801 | 6.6% | yes |
| sessions python | after increase | median latency (ms) | 1.63 | 1.59 | 1.59 | 2.7% (0.04 ms) | yes |
| sessions python | after increase | p99 latency (ms) | 12.09 | 11.79 | 12.07 | 2.5% (0.30 ms) | yes |
| sessions python | after decrease | CPU used (CPUs) | 0.261 | 0.261 | 0.264 | 1.1% (0.003 CPUs) | yes |
| sessions python | after decrease | memory in use (MiB) | 659 | 673 | 658 | 2.3% | yes |
| sessions python | after decrease | median latency (ms) | 2.40 | 2.40 | 2.11 | 12.8% (0.30 ms) | yes |
| sessions python | after decrease | p99 latency (ms) | 13.77 | 13.08 | 13.64 | 5.1% (0.69 ms) | yes |
| sessions go | before | CPU used (CPUs) | 0.076 | 0.083 | 0.080 | 8.5% (0.007 CPUs) | yes |
| sessions go | before | memory in use (MiB) | 1167 | 1167 | 1164 | 0.3% | yes |
| sessions go | before | median latency (ms) | 0.87 | 0.88 | 0.87 | 1.6% (0.01 ms) | yes |
| sessions go | before | p99 latency (ms) | 1.87 | 1.88 | 1.88 | 0.9% (0.02 ms) | yes |
| sessions go | after increase | CPU used (CPUs) | 0.065 | 0.066 | 0.067 | 3.4% (0.002 CPUs) | yes |
| sessions go | after increase | memory in use (MiB) | 1188 | 1190 | 1187 | 0.2% | yes |
| sessions go | after increase | median latency (ms) | 0.82 | 0.82 | 0.83 | 0.4% (0.00 ms) | yes |
| sessions go | after increase | p99 latency (ms) | 1.80 | 1.80 | 1.80 | 0.4% (0.01 ms) | yes |
| sessions go | after decrease | CPU used (CPUs) | 0.075 | 0.078 | 0.084 | 10.3% (0.008 CPUs) | yes |
| sessions go | after decrease | memory in use (MiB) | 1188 | 1190 | 1187 | 0.2% | yes |
| sessions go | after decrease | median latency (ms) | 0.87 | 0.88 | 0.88 | 1.5% (0.01 ms) | yes |
| sessions go | after decrease | p99 latency (ms) | 1.87 | 1.87 | 1.89 | 0.7% (0.01 ms) | yes |

Seconds from asking for a resize until the pod had its new limits (and knob):

- sessions python: increase settled after 0.4, 0.3, 0.4 s; decrease after 0.4, 0.4, 0.3 s
- sessions go: increase settled after 0.3, 0.3, 0.3 s; decrease after 0.2, 0.2, 0.2 s

Runs not ok: none

**Verdict for these two setups: NOT YET** (see the rows marked no)
