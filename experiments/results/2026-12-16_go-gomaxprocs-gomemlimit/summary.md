Values are from 5 s after each change to the next change. CPU used, throttled, work and GC per minute are averages, memory used is the highest value, the rest are the last sample. Steps shorter than that are left out. This is not a performance measurement.

**CPU** (8 goroutines that only compute, pod memory 1024 MiB)

| Step | Pod limit (CPUs) | `GOMAXPROCS` | CPUs used | Throttled periods | Work done, first step = 1 |
|---|---|---|---|---|---|
| cpu_1 | 1 | 2 | 1.01 | 100% | 1.00 |
| cpu_2 | 2 | 2 | 2.00 | 20% | 2.01 |
| cpu_2.5 | 2.5 | 3 | 2.50 | 100% | 2.38 |
| cpu_4 | 4 | 4 | 4.00 | 46% | 3.69 |
| cpu_2_again | 2 | 2 | 2.00 | 31% | 2.01 |
| pinned_cpu_4 | 4 | 2 | 2.00 | 0% | 2.01 |
| unpinned_cpu_4 | 4 | 4 | 3.99 | 37% | 3.72 |
| cpu_1_again | 1 | 2 | 0.99 | 100% | 1.03 |
| cpu_0.4 | 0.4 | 2 | 0.40 | 100% | 0.40 |
| cpu_0.8 | 0.8 | 2 | 0.80 | 100% | 0.80 |

**Memory** (300 MiB live, 200 MiB/s of garbage, no CPU load; MiB)

| Step | Pod limit (CPUs, memory) | `GOMAXPROCS` | Memory limit set in Go | `GOGC` | Go memory, highest | Container memory, highest | CPUs used | GC cycles/min |
|---|---|---|---|---|---|---|---|---|
| mem_start | 1, 1024 | 2 | off | 100 | 624 | 624 | 0.05 | 38 |
| knob_450 | 1, 1024 | 2 | 450 | 100 | 438 | 437 | 0.06 | 105 |
| resize_up | 4, 2048 | 4 | 450 | 100 | 439 | 438 | 0.06 | 112 |
| knob_1800 | 4, 2048 | 4 | 1800 | 100 | 625 | 625 | 0.06 | 42 |
| gogc_off | 4, 2048 | 4 | 1800 | off | 1748 | 1746 | 0.05 | 5 |
| pod_first | 4, 2048 | 4 | 1800 | off | 1746 | 1746 | 0.05 | 9 |
| pod_first_applied | 1, 1024 | 2 | 900 | off | 872 | 872 | 0.04 | 24 |
| grow_again | 4, 2048 | 4 | 1800 | off | 1743 | 1746 | 0.05 | 5 |
| knob_first_resize | 4, 2048 | 4 | 900 | off | 872 | 874 | 0.06 | 26 |
| knob_first_applied | 1, 1024 | 2 | 900 | off | 872 | 874 | 0.05 | 24 |
| knob_too_low | 1, 1024 | 2 | 200 | off | 365 | 365 | 0.47 | 6038 |
| knob_900_again | 1, 1024 | 2 | 900 | off | 871 | 873 | 0.06 | 24 |

- What Go sees of the laptop: `runtime.NumCPU()` is 24 in every step
- `GOMAXPROCS` changed by itself 8 times, 581 to 861 ms after the pod's CPU limit (looked at every 20 ms)
- Pod shrunk first: waited 20 s with no effect until the memory limit was lowered, then applied 5 s later
- Memory limit lowered first: memory was below the new pod limit after 0 s, and the resize was applied 14 s after it was requested

- PASS: At 1 CPU Go picks GOMAXPROCS 2 (its minimum), not 1 and not the laptop's 24
- PASS: 1 to 2 CPUs: GOMAXPROCS stays 2, and the app uses both CPUs
- PASS: 2 to 2.5 CPUs: GOMAXPROCS becomes 3 by itself (rounded up)
- PASS: 2.5 to 4 CPUs: GOMAXPROCS becomes 4 by itself, and the app uses 4 CPUs
- PASS: 4 back to 2 CPUs: GOMAXPROCS goes down by itself too
- PASS: GOMAXPROCS set by hand: it no longer follows, and half of the 4 CPUs stay unused
- PASS: SetDefaultGOMAXPROCS switches the following back on
- PASS: AWS-size pods, 0.4 and 0.8 CPU: GOMAXPROCS is 2 in both
- PASS: Every GOMAXPROCS change comes within about 1 s
- PASS: Go sets no memory limit for itself at start, and a resize does not change the one we set
- PASS: Memory limit set live: Go's memory stays within 450 MiB
- PASS: After the resize up the pod has 2 GiB, but Go stays within the old 450 MiB
- PASS: Limit raised to 1800 MiB with the default GOGC=100: Go uses no more than it did without a limit
- PASS: With GOGC off, Go fills the memory up to the limit, not past it
- PASS: Pod shrunk first: the resize waits while Go uses more than the new limit, and the CPU part waits too
- PASS: Lowering the memory limit lets the waiting resize finish
- PASS: Memory limit lowered first, then the pod shrunk: the resize finishes
- PASS: A limit below the live data isn't obeyed: Go uses more than it and burns CPU on collecting
- PASS: No restart or OOM kill through all of the above
- PASS: Limit raised above the pod's memory: the pod is killed
