A pod that keeps 4 CPUs busy, measured for 535 s at each limit. Work and its differences compare with the same pod alone at the same limit. "wrk2 + 8 busy CPUs" is one stretch of 359 s; the others were measured before and after it.

| Limit | Work per second, alone | With wrk2 | With wrk2 + 8 busy CPUs | End of that against its start | CPUs used, lowest | Clock alone | Clock, heaviest load | Hottest | Overheating events | Result |
|---|---|---|---|---|---|---|---|---|---|---|
| 70% | 23116 | -0.14% | -1.79% | +0.91% | 3.973 | 3.49 GHz | 3.42 GHz | 58 C | 0 | FAIL: work changes |
| 65% | 21803 | -0.04% | -0.30% | -0.54% | 3.992 | 3.29 GHz | 3.28 GHz | 59 C | 0 | PASS |

To pass: work within 1% of the pod alone in every phase, no more than 1% slower at the end of the heaviest phase than at its start, never above 90 C, no overheating event.

**Highest limit that passes: 65%**
