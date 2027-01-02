# Results summary

The main results so far, in one place. Every number comes from the runs linked in the last row of each table.

## Knob checks: can each runtime be adjusted live after an in-place resize? (2026-12-16)

| | Java | Python | Go |
|---|---|---|---|
| Result | Passed, 9 of 9 checks | Passed, 12 of 12 checks | Passed, 20 of 20 checks |
| Version | JDK 25.0.5.1 (Temurin) | Python 3.14.11, Gunicorn 27.0.1 | Go 1.27.5 |
| What the agent adjusts | Heap limit (`SoftMaxHeapSize`) | Number of Gunicorn workers | Memory limit (`GOMEMLIMIT`) |
| How the agent adjusts it | From outside: `jcmd` sets the flag while Java runs | From outside: signals, `TTIN` adds a worker, `TTOU` removes one | From inside: a small hook in the app that calls `debug.SetMemoryLimit` |
| After a CPU resize, by itself | The JVM sees the new CPU count within 1 s | Nothing changes: Python reports the laptop's 24 CPUs | `GOMAXPROCS` follows within 1 s (never below 2) |
| After a memory resize, by itself | The JVM sees the new memory, but the heap stays under its limit | Nothing changes: workers have to be added to use it | Nothing changes: Go never reads the pod's memory limit |
| When shrinking | Lower the heap limit first, then the pod | Remove workers first, then the pod | Lower the memory limit first, then the pod |
| When growing | Grow the pod first, then the heap limit | Grow the pod first, then add workers | Grow the pod first, then the memory limit |
| Key finding | Pod grown to 2 GiB, the heap stayed under 512 MiB until we raised its limit (then 1426 MiB) | A second worker on the second CPU doubled requests per second (135 to 267) | With the default `GOGC`, Go used only 625 MiB of 2 GiB after the limit was raised; with `GOGC` off, 1748 MiB |
| Watch out | `384m` is read as 384 bytes, with no error: give plain bytes | One worker too many for the memory kills the whole pod | Setting `GOMAXPROCS` by hand stops it following; with `GOGC` off, a limit above the pod's memory gets the pod killed |
| Full results | [summary](../experiments/results/2026-12-16_java-softmax-knob/summary.md) | [summary](../experiments/results/2026-12-16_python-gunicorn-workers/summary.md) | [summary](../experiments/results/2026-12-16_go-gomaxprocs-gomemlimit/summary.md) |

- **Same rule for all three:** change the runtime before shrinking the pod, and the pod before growing the runtime. If the pod
  is shrunk first, Kubernetes holds the resize until the app's memory is under the new limit; it doesn't kill the pod.
- **The Go hook:** Go reads `GOMEMLIMIT` only once, at start, and has no outside tool like Java's `jcmd`. So each Go app gets a few
  extra lines the agent can call while it runs (in the check app: `/set?memlimit=<bytes>` on port 8080,
  [main.go](../scripts/checks/go-runtime/main.go)). The agent can't adjust a Go app that doesn't have the hook (D-015).
- **What this doesn't show:** each check was one run of a small test app, not one of the study's apps. It proves the controls
  work; speed and latency aren't measured yet.

## Monitoring check: are our measurements right, and really once a second? (2026-12-16)

| | Result |
|---|---|
| Outcome | 9 of 9 checks passed in the second run; 8 of 9 in the first (see below) |
| Tools | Prometheus 3.13.7, cAdvisor 0.61.1, node-exporter 1.13.1, Grafana 13.3.3 |
| Compared with | The kernel's own cgroup files, read once a second for 10 minutes while the pod was resized 4 times |
| Missing seconds | None: 606 of 606 scrapes brought a new reading |
| Age of a reading when stored | Usually 0.24 s, at most 0.50 s |
| CPU: largest difference | 0.24% |
| Memory: largest difference | 0.40% (pod using more than 50 MiB) |
| Cost of all four tools together | 0.07 CPUs and 409 MiB of memory, with nobody looking at the dashboard |
| Key finding | Kubernetes' built-in readings are not 1 s data: 5 different readings in a minute, up to 17 s old. Our own cAdvisor fixes that |
| Watch out | cAdvisor doesn't report shared memory, where Java's ZGC heap is counted. Our own sampler does |
| Full results | [second run](../experiments/results/2026-12-16_monitoring-accuracy-2/summary.md), [first run](../experiments/results/2026-12-16_monitoring-accuracy/summary.md), [dashboard picture](../experiments/results/2026-12-16_monitoring-accuracy-2/dashboard.png) |

- **The failed check in the first run:** memory was 2.27% off in one of 50 windows, and the limit was 2%. The pod was idle at 8 MiB there, so that
  is a difference of 0.17 MiB. We added "or within 1 MiB" to the rule and ran the whole check again.
- **What this doesn't show:** whether the monitoring slows down the app being measured. That is tested later, next to a real test app.

## Load generator check: can we trust wrk2? (2026-12-16)

| | Result |
|---|---|
| Outcome | 8 of 8 checks passed in the second run; 7 of 8 in the first (see below). Processor speed capped at 70% in both |
| Tool | wrk2 (2019 version with our small fixes), run on the laptop itself on efficiency cores 16 to 19 |
| Rate | Asked for 100, 500, 1,000, 2,000 and 5,000 requests per second: the server counted the same, within 0.03% |
| Latency after a 1 s freeze | p99 of 705 to 707 ms; worked out by hand: 700 ms |
| The same without wrk2's correction | Under 1 ms: the freeze would be almost invisible |
| Effect on a busy pod, speed capped at 70% | Same CPU time, 0.09% less work |
| Effect on a busy pod, normal speed | Same CPU time, **5.4% less work**: the clock drops from about 4.7 to 4.3 GHz |
| Cost of wrk2 | 0.06 CPUs and 7 MiB at 1,000 requests per second |
| Key finding | Turbo makes the laptop's speed depend on what else is running, so the speed has to be capped for measured runs |
| Watch out | Even an instant answer reads as about 1 ms (p99 up to 2 ms), because wrk2's timer works in whole milliseconds |
| Full results | [second run](../experiments/results/2026-12-16_loadgen-wrk2-2/summary.md), [first run](../experiments/results/2026-12-16_loadgen-wrk2/summary.md), [busy pod at normal speed](../experiments/results/2026-12-16_loadgen-wrk2-full-speed/summary.md) |

- **The failed check in the first run:** at 5,000 requests per second our request log had 4 requests fewer than the server's count, out of 200,001. They were sent in
  the last millisecond, after the official end. The log now includes them, and the whole check was run again.
- **What this doesn't show:** how wrk2 behaves with a real app. The test server answers at once.

## Processor speed limit: at which speed does the laptop stay steady? (2026-12-16)

A pod keeps 4 CPUs busy. The table shows how much less work it does when other things run, compared with the same pod alone at the same limit.

| Speed limit | Next to wrk2 | Next to wrk2 and 8 more busy CPUs | Clock alone | Clock in the worst case | Result |
|---|---|---|---|---|---|
| none (100%) | 5.4% less | not recorded | 4.66 GHz | not recorded | too much change |
| 85% | 1.1% less | 19.5% less | 4.26 GHz | 3.43 GHz | fails |
| 80% | the same | 13.9% less | 3.99 GHz | 3.42 GHz | fails |
| 75% | the same | 6.4% less | 3.69 GHz | 3.44 GHz | fails |
| 70% (10 min) | the same | 1.8% less | 3.49 GHz | 3.42 GHz | fails, limit is 1% |
| **65% (10 min)** | **the same** | **0.3% less** | **3.29 GHz** | **3.28 GHz** | **passes, chosen (D-018)** |
| 60% | the same | 0.3% less | 2.99 GHz | 2.99 GHz | passes, but slower |

- "The same" means within 0.3%. The processor never got hotter than 59 °C.
- **Key finding:** with 12 busy CPUs this laptop can't hold more than about 3.4 GHz, so a faster setting only looks faster while the laptop is quiet.
- **Full results:** [10-minute test of 70 and 65](../experiments/results/2026-12-16_cpu-speed-limit/summary.md), [short pass over all six](../experiments/results/2026-12-16_cpu-speed-limit-short/summary.md),
  [no limit](../experiments/results/2026-12-16_loadgen-wrk2-full-speed/summary.md) (a different setup: the pod wasn't held on fixed cores).

## Java heap limit under load: does it change speed or memory? (2026-12-16)

**Yes, both, so the Java part goes on (D-019).** A pod with 2 CPUs and 2 GiB, an app with 300 MiB of live data, average of four rounds:

| Heap limit | Share of the pod | Memory of the pod | p99 at 300 requests/s | p99 at 600 requests/s | Cleanups per second at 600 | CPUs used at 600 |
|---|---|---|---|---|---|---|
| 512 MiB | 25%, Java's default share | 636 to 658 MiB | 4.05 ms | **8.05 ms** | 12.52 | 1.44 |
| 768 MiB | 37.5% | 877 to 884 MiB | 4.00 ms | 3.99 ms | 2.44 | 1.32 |
| 1024 MiB | 50% | 1,120 to 1,132 MiB | 4.00 ms | 3.97 ms | 1.29 | 1.32 |
| 1536 MiB | 75%, the fixed rule | 1,612 to 1,629 MiB | 4.00 ms | 3.95 ms | 0.65 | 1.31 |

- **Key finding:** too small a heap costs speed, too large a heap only costs memory. 768 MiB was as fast as 1536 MiB with about 745 MiB less.
- **Why 512 MiB is slow:** Java cleans up more often, the pod runs out of its 2 CPUs for moments, and the kernel makes it wait. 94% of the requests slower than 6 ms came in seconds with such a wait.
- **At 300 requests per second** there is CPU to spare, so the extra cleanups don't slow anything down.
- **What this doesn't show:** other apps. This is one small test app, and the point where it gets slow depends on its live data and its load. The p99 difference was 2.3 to 5.2 ms over the four rounds.
- **Full results:** [summary](../experiments/results/2026-12-16_java-knob-under-load/summary.md)

## Java heap need: which formula finds the sweet spot? (2026-12-17)

**Not settled yet: the formula fixed before the run failed, one found afterwards fits, and needs one more run.** Four versions of a test app, 600 requests per second, seven heap limits each, two rounds.

| Version | Data in use | Garbage | CPUs | Real sweet spot | Slow at | Formula 3's limit (found after the run) |
|---|---|---|---|---|---|---|
| Normal | 324 MiB | 635 MiB/s | 2 | 576 MiB | 512 MiB | 658 MiB |
| More data | 641 MiB | 643 MiB/s | 2 | 1216 MiB | 1088 MiB | 1305 MiB |
| More garbage | 326 MiB | 1,260 MiB/s | 2 | 896 MiB | 768 MiB | 952 MiB |
| Fewer CPUs | 326 MiB | 634 MiB/s | 1.5 | 768 MiB | 704 MiB | 761 MiB |

- **Formula 1, a fixed time between cleanups, fails:** with twice the data, the app needs about twice as much time between cleanups.
- **Formula 2 passed the rule but can't be used:** its answer grows with the limit in force (594 MiB at a 512 limit, 1,294 at 1536, first version).
- **Formula 3:** heap need = data in use × (1 + garbage rate × k ÷ (x × CPUs)), with k = 29.6 µs of CPU per MiB of data in use per cleanup (27 to 31 in the four versions) and x = 1.15%.
  The agent sets the limit to need ÷ 0.9, because ZGC starts cleaning at about 90% of it.
- **Full results:** [summary](../experiments/results/2026-12-17_java-heap-need/summary.md), [after the run](../experiments/results/2026-12-17_java-heap-need/after_the_run.md)

**Confirmation run, same day: not confirmed, by less than 1%.** k and x fixed before the run, four new versions:

| Version | Real sweet spot | Slow at | Most allowed (sweet spot + 25%) | Formula 3 | Right? |
|---|---|---|---|---|---|
| 450 MiB of data | 1024 MiB | 896 MiB | 1280 MiB | 982 MiB | yes |
| 1.5 MiB of garbage | 640 MiB | 512 MiB | 800 MiB | 805 MiB | no, 0.7% too high |
| 450 MiB and 1.5 CPUs | 896 MiB | 768 MiB | 1120 MiB | 1127 MiB | no, 0.6% too high |
| First version again, Firefox closed | 576 MiB | 512 MiB | 720 MiB | 658 MiB | yes |

- Both misses give too much memory, not too little. With x between 1.17 and 1.34% instead of 1.15%, formula 3 is right for all 8 versions of both runs (found afterwards).
- The first version's sweet spot repeated exactly, so the sweet spots can be measured reliably.
- **Full results:** [summary](../experiments/results/2026-12-17_java-heap-need-confirm/summary.md), [both runs together](../experiments/results/2026-12-17_java-heap-need-confirm/after_the_run.md)

**Deciding run, same evening: the variant with the CPU left free wins (D-020).** Three candidates, numbers fixed before the run, four new versions. "Steady": its answer changes by at most 25% between heap limits.

| Version | Real sweet spot | Slow at | Formula 2 | Formula 3 | Variant, CPU left free |
|---|---|---|---|---|---|
| 375 MiB of data | 704 MiB | 640 | 785, unsteady | 792, right | 794, right |
| 1.75 MiB of garbage | 640 MiB | 512 | 812, too high, unsteady | 840, too high | 782, right |
| 1.75 CPUs | 640 MiB | 576 | 703, unsteady | 674, right | 682, right |
| 400 MiB, 1.25 MiB of garbage, 1.75 CPUs | 1152 MiB | 1024 | 989, too low, unsteady | 998, too low | 1097, right |

- **Heap need = data in use × (1 + garbage rate × 29.6 µs ÷ (3.5% × CPU left free))**; the limit is that ÷ 0.9. CPU left free = the pod's CPU limit minus what the app itself uses.
- **Full results:** [summary](../experiments/results/2026-12-17_java-heap-need-decide/summary.md)

## Test apps: do the Java, Python and Go versions do the same work? (2026-12-17)
Two apps, each written in all three languages ([apps](../apps/README.md)): a keyword finder (CPU-heavy) and a session store (memory-heavy). Checked on the cloud machine, not the laptop.

| App | Same requests sent to all three | Same answer in all three |
|---|---|---|
| Keyword finder | 1000 | 1000 |
| Session store | 1000 | 1000 |
| Product search (held out, checked 2026-12-18) | 1000 | 1000 |

- The Java program built inside the pod is byte for byte the same as one built outside it, so every run can show exactly what ran.
- **Full results:** [same answers](../experiments/results/2026-12-17_test-apps-same-answers/meta.md), [product search](../experiments/results/2026-12-18_search-same-answers/meta.md)

## Gunicorn's slow first worker: found and fixed (2026-12-17)
The cause was our load generator, not Gunicorn: it opened each new connection before its request was due, and a Gunicorn worker waits on such a connection. Fixed in wrk2 (patch 0004).
One Gunicorn worker, 30 requests/s, checked on the cloud machine:

| Test | Before the fix (median) | After the fix (median) |
|---|---|---|
| First worker alone | 132.3 ms | 9.2 ms |
| Two workers | 10.1 ms | 8.2 ms |
| Worker added by `TTIN`, alone | 8.8 ms (fresh load: 128.3 ms) | 8.6 ms |

- **Full results:** [summary](../experiments/results/2026-12-17_gunicorn-wait/summary.md)

## Test apps at speed 65: do the request rates fit? (2026-12-18)
Six measured runs on the laptop, one per app and runtime, at the normal pod size (2 → 3 → 2 CPUs). The aim: the keyword finder keeps about two thirds of the pod's CPUs busy.

| App | Runtime | Requests/s | CPU busy, first 50 s at 2 CPUs | Median p99 latency, same 50 s | Failed requests |
|---|---|---|---|---|---|
| Keyword finder | Java | 335 | 63% | 5.5 ms | 0 |
| Keyword finder | Python | 165 | 60% | 9.5 ms | 0 |
| Keyword finder | Go | 535 | 64% | 4.4 ms | 0 |
| Session store | Java | 600 | 6% | 1.9 ms | 0 |
| Session store | Python | 600 | 11% | 10.4 ms | 0 |
| Session store | Go | 600 | 3% | 1.8 ms | 0 |

- The rates hold. The session store needs little CPU by design: it is the memory-heavy app.
- Java's memory shrink waited 39 s, because Kubernetes won't lower the limit while Java still uses more; the other runs shrank at once.
- **Full results:** [keyword finder in Java](../experiments/results/2026-12-18_smoke-keywords-java/meta.md) (the others are next to it in `experiments/results/2026-12-18_smoke-*`)

## Pilot: do repeated runs give the same numbers? (2026-12-18)
Each app ran 3 times in each language, at 2 → 3 → 2 CPUs and GiB, with speed 65 and the app's cores kept to itself (D-023). Rule fixed before: the 3 repeats agree if the highest and
lowest are within 10% of their average (for latency, within 1 ms also counts). 12 checks per setup: CPU, memory, median and p99 latency, before and after each resize.

| App | Runtime | Checks that agree | Biggest spread | Result |
|---|---|---|---|---|
| Keyword finder | Java | 12 of 12 | 6.8% (memory) | repeats |
| Keyword finder | Python | 12 of 12 | 1.6% | repeats |
| Keyword finder | Go | 12 of 12 | 2.0% | repeats |
| Session store | Java | 12 of 12 | 7.8% (CPU) | repeats |
| Session store | Python | 10 of 12 | 12.6% (memory after adding a worker; p99 after removing one) | 2 misses |
| Session store | Go | 11 of 12 | 13.2% (CPU before the resize: 0.011 CPUs) | 1 miss |
| Session store, re-run | Python | 10 of 12 | 17.1% (CPU after adding a worker); 11.7% (p99 before the resize) | 2 other misses |
| Session store, re-run | Go | 12 of 12 | 10.3% (CPU, 0.008 CPUs, passes by the 0.02 CPU floor) | repeats |

- By the rule the pilot's verdict is "not yet". The keyword finder, the app the laptop's noise would show in first, repeats within 2% in CPU and latency in every language.
  In Python, memory keeps climbing for a minute after a worker is added, because the new worker fills its own session store; so that stretch differs between repeats.
- **Re-run of the two session store setups** (rules fixed before: each size held 160 s, measured from 80 s after a resize; CPU also repeats within 0.02 CPUs). Go now repeats
  everywhere. Python's first two misses repeat now, but two other Python checks missed. In all: 70 of 72. Python's session store varies by up to about 17% from run to run.
- **"AWS-size" pod (0.4 CPUs, 1 GiB):** the keyword finder kept 63 to 64% of its CPUs busy in all three languages (55 to 75% asked). The rates hold.
- **Java cleanup cost (k of D-020):** with too small a heap (224 MiB and below), the keyword finder used its whole 2 CPUs and p99 went from 5.4 to about 49 ms. The heap need formula
  would have given it 197 MiB, so it has to be looked at again before the Java labels are made.
- Java took 28 to 34 s to give memory back after a decrease of the keyword finder's pod; every other resize took under 1 s.
- **Full results:** [summary](../experiments/results/2026-12-18_pilot/summary.md), [looked at afterwards](../experiments/results/2026-12-18_pilot/after_the_run.md), [re-run](../experiments/results/2026-12-18_pilot/rerun.md), go / no-go: D-024

## Steady-load runs: what happens after a resize, with the same traffic before and after? (2026-12-20)

80 runs, all ok: Java, Python and Go, the keyword finder (CPU-heavy) and the session store (memory-heavy). The pod grows from 2 to 3 CPUs and GiB and back
(the small "AWS size" pod: 0.4 to 0.8 CPUs, 1 to 2 GiB). Either we tell the program about the new room (heap limit, workers, memory limit), or we leave it alone.

| | Java | Python | Go |
|---|---|---|---|
| Normal pod, pilot load: p99 before → after growing | 5.43 → 5.43 ms | 9.97 → 10.44 ms | 4.40 → 4.11 ms |
| Same, program left alone | 5.39 → 5.38 ms | 10.37 → 9.99 ms | 4.43 → 4.11 ms |
| What the program did by itself | Kept its memory (1131 → 1133 MiB) | Kept 2 workers on 3 CPUs | Used the 3rd CPU (`GOMAXPROCS` 2 → 3) |
| When told | Grew into the new memory (1153 → 2376 MiB) | Added a worker (+104 MiB) | Memory limit raised (not reached) |
| Small AWS-size pod, told: p99 before → after | 13.97 → 5.96 ms (keyword finder), 4.60 → 1.97 ms (session store) | No change | No change |
| Full results | [summary](../experiments/results/2026-12-20_steady/summary.md) | same | same |

- **Main point:** at the pilot's load the pod used about two thirds of its CPUs and was never held back, so an extra CPU hardly mattered. The resize helped
  where the pod was short of CPU: Java in the small pod, held back up to 36 ms every second before, not at all after.
- **Next:** the study plan adds a load at which the pod is short of CPU before the resize, to show where a resize pays off.
- **What this doesn't show:** loads that change over time (the ML's runs, next), CPU-only or memory-only resizes, restart-based resizes.

## Changing-load runs: the dataset for the ML (2026-12-21)

90 runs, all passed every check: Java 24, Python 42, Go 24. Both apps, with the traffic moving between a third of the usual load and 1.2 times it
(three patterns: steps, spikes, waves), in the normal pod (2 to 3 CPUs and GiB and back) and the small AWS-size pod (0.4 to 0.8 CPUs, 1 to 2 GiB).
The program was told about each resize.

| | Java | Python | Go |
|---|---|---|---|
| Keyword finder at the highest load, p99 small → big pod (normal size) | 6.11 → 6.20 ms | 15.26 → 11.68 ms | 6.59 → 4.95 ms |
| Same, AWS-size pod | 18.64 → 10.12 ms | 22.62 → 15.19 ms | 5.04 → 5.25 ms (no change) |
| Session store at the highest load, AWS-size pod | 6.60 → 2.10 ms | 2.33 → 2.29 ms | 1.92 → 1.91 ms |
| Memory in the big pod as the traffic rises (keyword finder, normal size) | 1941 → 2361 MiB | about 334 MiB (flat) | about 215 MiB (flat) |
| Full results | [summary](../experiments/results/2026-12-21_changing/summary.md) | same | same |

- **Main point:** the bigger pod pays off when the traffic is high and the pod is short of CPU (Python and Go at normal size, Java in the small pod);
  at a third or two thirds of the load it hardly matters. Go gets nothing from the small pod's resize: it uses 2 threads at both 0.4 and 0.8 CPUs.
- **For the ML:** Java's memory rises and falls with the traffic, so there is something to predict (with a steady load the next 30 s look like the last 30 s).
- **Dataset quality:** 10.9 million requests, 0 errors, 48 unanswered; the load matched the plan except at the first or last second of a load step.
- **What this doesn't show:** CPU-only or memory-only resizes, restart-based resizes, the program left alone under changing traffic.

## Does the heap need formula hold in new situations? (2027-01-01)

**Yes, in its third version.** The first two failed. "Right" means above the largest heap limit that was slow and at most 25% above the smallest fast one. The rules were fixed before each test.

| Test on new situations | Right | Misses |
|---|---|---|
| 1. D-026's formula | 2 of 5 | 3 too low |
| 2. Corrected, with a stricter rule for small pods | 2 of 6 | 4 too high |
| **3. Corrected, without that rule** | **5 of 5** | none |

- **On the 25 situations measured before test 3:** its formula is right in 22, the one of test 1 in 20. That is a fit, because these runs were used to choose it.
- **Why test 1 failed:** a little below the right limit Java's cleanups jump from about 16 to about 100 a second and never stop. The formula didn't know that.
- **Why test 2 failed:** the small-pod rule came from a slowdown in the afternoon that didn't come back in the evening. With three times the data the answers were also 2% and 11% above the maximum.
- **What test 3 doesn't show:** anything about the session store; all five situations were the keyword finder. One answer was close to the maximum (466 MiB, 470 allowed).
- **Full results:** [test 1](../experiments/results/2027-01-01_heapneed/summary.md), [test 2](../experiments/results/2027-01-01_heapneed2/summary.md), [test 3](../experiments/results/2027-01-01_heapneed3/summary.md), [the 25 before it](../experiments/results/2027-01-01_heap-need-corrected/summary.md)

## Java ML, first model: can it tell the heap need of the next 30 seconds? (2027-01-01)

*This is the model before the varied runs. The traffic here follows regular patterns; for random traffic see the next section.*

**Yes for traffic it hasn't seen, not yet for an app it hasn't seen.** Trained on 34 Java runs, tested on 14 others (a traffic pattern and a load it never saw). The "need" comes from the formula that passed its test (D-028). Changing-load test runs:

| Method | Off by, on average | Extra memory with the ACI margin | Too low (target 1%) |
|---|---|---|---|
| Same as now | 48 MiB | 141 MiB | 1.7% |
| Highest of the last 60 s | 50 MiB | 118 MiB | 4.0% |
| Linear model | 28 MiB | 110 MiB | 1.9% |
| **LightGBM** | **24 MiB** | **109 MiB** | **1.2%** |

| Heap limit rule, all test runs | Keyword finder | Session store |
|---|---|---|
| Limit really needed, average | 219 MiB | 388 MiB |
| LightGBM + ACI | 325 MiB, too low in 0.8% of the seconds | 478 MiB, too low in 0.6% |
| Fixed 75% rule | 1622 MiB, never too low | 1588 MiB, never too low |
| JVM default 25% | 541 MiB, too low in 5.8% | 529 MiB, too low in 21.3% |

- Over all test seconds, steady load included, LightGBM + ACI was too low in 0.7%, in the worst run in 3.1%, and never by more than 28 MiB.
- **Where the gain is:** mostly in the session store (30 MiB off instead of 91 in the normal-size pod). For the keyword finder in the same pod it is small (36 instead of 40).
- **ACI against a fixed margin:** under changing load they were about equal here (109 and 111 MiB extra; too low in 1.2% and 0.2%). ACI's gain is under steady load: 72 MiB extra instead of 109, never too low.
- **Weak point:** trained on one app and tested on the other, it is no better than "same as now".
- **What this doesn't show:** latency. "Too low" is judged by the heap need formula. And the 14 test runs were used once before, on 2026-12-31 with the old formula's labels; the scores were nearly the same and nothing in the model was changed after them.
- **Full results:** [model](../experiments/results/2027-01-01_ml-heap-need/summary.md), [formula](../experiments/results/2027-01-01_heapneed3/summary.md)

## Java ML with 36 more varied runs: does it cope with new settings and a new app? (2027-01-02)

**New settings: better than before, but no better than the simple guess. New app: no.** The same two apps ran with 9 other settings and random traffic; two of the settings were kept for testing. The rules were fixed before the runs (D-030).

| Off by, on average | Same as now | Model before (34 runs) | Model now (62 runs) |
|---|---|---|---|
| Settings it never saw, random traffic | 44 MiB | 52 MiB | 46 MiB |
| Old test runs, regular patterns | 48 MiB | 24 MiB | 23 MiB |
| Keyword finder, trained only on the session store | 44 MiB | 45 MiB | 42 MiB |
| Session store, trained only on the keyword finder | 47 MiB | 47 MiB | 69 MiB |

- **Main point:** the model halves the error when the traffic follows a regular pattern. With random jumps it is hardly better than "same as now", because nothing in the past announces them.
- **The price:** on the settings it never saw, the ACI margin is 269 MiB (165 for "same as now"), and it is too low in 3.0% of the seconds (4.2%; target 1%). On the old test runs too low in 2.0% of the changing-load seconds (1.2% before) and in 1.2% of all.
- **Number of runs:** 27.7 MiB off after training on 20 runs, 24.0 on 40, 23.3 on all 62. More of the same runs would hardly help.
- **What this doesn't show:** latency, and the held-out app, which nobody has looked at yet.
- **Full results:** [the rules](../experiments/results/2027-01-02_ml-varied/varied.md), [the new model](../experiments/results/2027-01-02_ml-varied/summary.md), [by kind of traffic](../experiments/results/2027-01-02_ml-varied/cv.md)

## Does telling the program about a resize pay off at high traffic? (2027-01-02)

**For Python yes, for Java's session store no, for Java's keyword finder we can't say yet.** The traffic rises at 150 s, the pod grows from 2 to 3 CPUs and GiB at 160 s, measured from 280 to 360 s. Average of three rounds:

| App, traffic after the rise | Program left alone | Program told | Result by the rule (D-029) |
|---|---|---|---|
| Python keyword finder, double | 284.6 answered/s, p99 about 29 s | 330.0 answered/s, p99 10.5 ms | better, +16% answered |
| Python keyword finder, 1.4 times | p99 11.56 ms | p99 9.68 ms | no difference that counts (2 ms was asked) |
| Java session store, double | p99 1.92 ms | p99 1.94 ms | no difference |
| Java keyword finder, double | pod killed | pod killed | no verdict |

- **Main point:** Python needs the extra worker to use the third CPU. At double traffic that makes the same pod cheaper per request: $0.113 instead of $0.132 per million answered (AWS Fargate prices).
- **Java's killed pods:** all 6 ran out of memory 2 to 3 seconds after the traffic doubled, before the resize. Java's soft heap limit didn't hold, and the hard one is set for the later, bigger pod.
- **What this doesn't show:** the agent itself (the run scripts did the telling), and pods that aren't short of CPU or memory.
- **Full results:** [summary](../experiments/results/2027-01-02_pairs/summary.md), [the killed pods](../experiments/results/2027-01-02_pairs/killed.md)
