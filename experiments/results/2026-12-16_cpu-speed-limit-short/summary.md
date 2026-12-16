A pod that keeps 4 CPUs busy, measured for 83 s at each limit. Work and its differences compare with the same pod alone at the same limit. "wrk2 + 8 busy CPUs" is one stretch of 59 s; the others were measured before and after it.

| Limit | Work per second, alone | With wrk2 | With wrk2 + 8 busy CPUs | End of that against its start | CPUs used, lowest | Clock alone | Clock, heaviest load | Hottest | Overheating events | Result |
|---|---|---|---|---|---|---|---|---|---|---|
| 85% | 28152 | -1.08% | -19.48% | -0.08% | 3.990 | 4.26 GHz | 3.43 GHz | 57 C | 0 | FAIL: work changes |
| 80% | 26332 | -0.07% | -13.88% | +0.28% | 3.992 | 3.99 GHz | 3.42 GHz | 57 C | 0 | FAIL: work changes |
| 75% | 24385 | +0.29% | -6.35% | -0.09% | 3.992 | 3.69 GHz | 3.44 GHz | 57 C | 0 | FAIL: work changes |
| 70% | 23091 | -0.11% | -1.21% | -0.19% | 3.992 | 3.50 GHz | 3.44 GHz | 57 C | 0 | FAIL: work changes |
| 65% | 21749 | +0.20% | +0.02% | +0.08% | 3.992 | 3.30 GHz | 3.29 GHz | 57 C | 0 | PASS |
| 60% | 19813 | +0.25% | -0.28% | +0.22% | 3.993 | 2.99 GHz | 2.99 GHz | 55 C | 0 | PASS |

To pass: work within 1% of the pod alone in every phase, no more than 1% slower at the end of the heaviest phase than at its start, never above 90 C, no overheating event.

**Highest limit that passes: 65%**
