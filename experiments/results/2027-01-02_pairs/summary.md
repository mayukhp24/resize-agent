# High-traffic pairs: with and without telling the program about the resize

"With" is done by the run scripts, a stand-in for the agent. Traffic rises at 150 s, the pod grows from 2 to 3 CPUs and GiB at 160 s, measured from 280 to 360 s. Cases and rules fixed before the run (`scripts/checks/pairs/compare.py`).

| Case | Deciding number | Without | With | Change | Difference in each round | Result |
|---|---|---|---|---|---|---|
| python-keywords-double | Answered per second | 284.6 | 330.0 | +16% | +46.34, +45.94, +44.00 (variation 0.88) | **BETTER with the change** |
| java-sessions-double | p99 | 1.92 ms | 1.94 ms | +1% | +0.05, +0.01, +0.02 (variation 0.01) | **no difference that counts** |
| python-keywords-high | p99 | 11.56 ms | 9.68 ms | -16% | -2.14, -1.42, -2.07 (variation 0.29) | **no difference that counts** |
| java-keywords-double | p99 | | | | | **only 0 of 3 pairs: no verdict** |

Runs not used: 2027-01-02_pair-java-keywords-double-without-r1, 2027-01-02_pair-java-keywords-double-with-r1, 2027-01-02_pair-java-keywords-double-without-r2, 2027-01-02_pair-java-keywords-double-with-r2, 2027-01-02_pair-java-keywords-double-without-r3, 2027-01-02_pair-java-keywords-double-with-r3

## python-keywords-double

| | Answered per second | p99 | CPUs used | Memory in use | Cost per million answered |
|---|---|---|---|---|---|
| without, average | 284.6 | 29125.07 ms | 1.98 of 3 | 230 MiB | $0.132 |
| without, each round | 283.7, 284.1, 286.0 | 29894.50, 29145.00, 28335.71 | 1.98, 1.98, 1.98 | 230, 230, 230 | 0.132, 0.132, 0.131 |
| with, average | 330.0 | 10.50 ms | 2.43 of 3 | 334 MiB | $0.113 |
| with, each round | 330.0, 330.0, 330.0 | 10.41, 10.96, 10.12 | 2.42, 2.46, 2.41 | 334, 335, 334 | 0.113, 0.113, 0.113 |

## java-sessions-double

| | Answered per second | p99 | CPUs used | Memory in use | CPU for cleanups | Cost per million answered |
|---|---|---|---|---|---|---|
| without, average | 1200.0 | 1.92 ms | 0.18 of 3 | 1510 MiB | 0.043 | $0.031 |
| without, each round | 1200.0, 1200.0, 1200.0 | 1.91, 1.91, 1.93 | 0.18, 0.18, 0.18 | 1513, 1506, 1510 | 0.045, 0.043, 0.041 | 0.031, 0.031, 0.031 |
| with, average | 1200.0 | 1.94 ms | 0.16 of 3 | 1680 MiB | 0.014 | $0.031 |
| with, each round | 1200.0, 1200.0, 1200.0 | 1.96, 1.92, 1.95 | 0.16, 0.16, 0.16 | 1695, 1659, 1687 | 0.015, 0.015, 0.014 | 0.031, 0.031, 0.031 |

## python-keywords-high

| | Answered per second | p99 | CPUs used | Memory in use | Cost per million answered |
|---|---|---|---|---|---|
| without, average | 231.0 | 11.56 ms | 1.65 of 3 | 230 MiB | $0.162 |
| without, each round | 231.0, 231.0, 231.0 | 11.84, 11.09, 11.74 | 1.67, 1.66, 1.63 | 230, 230, 230 | 0.162, 0.162, 0.162 |
| with, average | 231.0 | 9.68 ms | 1.73 of 3 | 334 MiB | $0.162 |
| with, each round | 231.0, 231.0, 231.0 | 9.70, 9.67, 9.67 | 1.73, 1.72, 1.73 | 334, 334, 334 | 0.162, 0.162, 0.162 |

