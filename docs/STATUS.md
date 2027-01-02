# Status

_Update at the end of every work session. Newest state at the top; move old "This week" items to LOG.md._

**Last updated:** 2027-01-01 by Mayukh (heap need formula changed after two failed tests, passed the third, D-028)

## Where we are
- Zeroth review: done.
- Design fixed (see DECISIONS.md). Feasibility check discussed with faculty in Nov 2026.
- Testbed OS done: Ubuntu 26.04.1 LTS dual-booted on the laptop (see SETUP.md, D-008); kernel 7.0.0-48-generic, cgroup v2 confirmed.
- Claude Code with Remote Control runs on the laptop, so project threads can work there (see SETUP.md).
- Kubernetes 1.37.4 cluster running on the laptop (D-009): single node `omen`, containerd 2.3.8, Flannel; reservations set (D-010).
- Java heap knob works (D-013: JDK 25, ZGC): `SoftMaxHeapSize` changes live in a pod, before and after an in-place resize,
  with no restart ([results](../experiments/results/2026-12-16_java-softmax-knob/summary.md)).
- **First gate passed for Java** (D-019): under load, too small a heap limit doubled p99 (8.05 against 3.95 ms), and too large a one only wasted memory: 768 MiB was as
  fast as 1536 MiB with about 745 MiB less ([results](../experiments/results/2026-12-16_java-knob-under-load/summary.md)). Still to settle before collecting data: what exactly the ML should predict as "heap need".
- **Heap need, first test** (2026-12-17, [results](../experiments/results/2026-12-17_java-heap-need/summary.md)): the real sweet spot of four versions of a test app was 576 to 1216 MiB. A fixed time between cleanups can't
  find it. A formula that lets the time grow with the data in use and with fewer CPUs fits all four ([after the run](../experiments/results/2026-12-17_java-heap-need/after_the_run.md)), but it was found on the same data.
- **Confirmation run** (2026-12-17, [results](../experiments/results/2026-12-17_java-heap-need-confirm/summary.md)): not confirmed. With its numbers fixed beforehand it was right for 2 of 4 new versions and 0.6 to 0.7% above the
  allowed maximum for the other 2 (too much memory, not too little). The same shape fits all 8 versions with a slightly higher x ([both runs](../experiments/results/2026-12-17_java-heap-need-confirm/after_the_run.md)). The normal version's sweet spot repeated exactly.
- **Heap need decided** (D-020, [deciding run](../experiments/results/2026-12-17_java-heap-need-decide/summary.md)): data in use × (1 + garbage rate × k ÷ (x × CPU left free)). With all its numbers fixed beforehand it was right and steady for
  four more new versions; the other two candidates failed. This is the label the Java ML will learn.
- Python worker knob works (D-014: Python 3.14, Gunicorn 27.0.1): `TTIN` / `TTOU` add and remove workers live, before and after
  an in-place resize, with no restart and no failed request ([results](../experiments/results/2026-12-16_python-gunicorn-workers/summary.md)).
- Go checked (D-015: Go 1.27): `GOMAXPROCS` follows a CPU resize by itself within 1 s. Go never reads the pod's memory limit, but the limit can
  be changed live from inside the app ([results](../experiments/results/2026-12-16_go-gomaxprocs-gomemlimit/summary.md)). Still to decide: `GOGC` for the Go agent.
- All three knob checks in one simple table: [RESULTS.md](RESULTS.md).
- Monitoring runs (D-016): Prometheus, our own cAdvisor and node-exporter at 1 s, a raw cgroup sampler next to them, and a first Grafana dashboard.
  Checked against the kernel's files: no second missing, CPU and memory within 0.5% under load ([results](../experiments/results/2026-12-16_monitoring-accuracy-2/summary.md)).
- Load generator works (D-017): wrk2 with small fixes, on the laptop itself. Rate exact up to 5,000 requests/s, p99 within 1% of the arithmetic after a 1 s freeze
  ([results](../experiments/results/2026-12-16_loadgen-wrk2-2/summary.md)). Found on the way: with turbo free, a busy pod does about 5% less work whenever other cores wake up.
- **Measured runs need the processor speed limit at 65%** (D-018; sudo, lost at reboot; command in SETUP.md). It keeps a busy pod's speed steady to 0.3% whatever else runs.
- **Run driver** (2026-12-17, [how it works](../scripts/run/README.md)): one config file does a whole run for Java, Python or Go and writes `meta.md` and one row per second (`run.csv`)
  with the resizes and knob changes marked. Three measured test runs passed every check. Seen on the way ([LOG.md](LOG.md)): a Java memory decrease waited 37.9 s for the kubelet;
  Gunicorn's first worker answered about 12 times slower than later ones (explained and fixed, next point).
- **Test apps** (2026-12-17, [apps](../apps/README.md), D-021): a keyword finder (CPU-heavy) and a session store (memory-heavy), each in Java (Spring Boot), Python (Flask on Gunicorn) and Go.
  The pod builds them from pinned official images, so there are no images of our own. The three versions gave the same answer for
  [1000 of 1000 requests](../experiments/results/2026-12-17_test-apps-same-answers/meta.md) (checked on the cloud machine). Gunicorn's slow first worker was our load generator opening
  connections early; wrk2 patch 0004 fixes it (132 → 9 ms, [check](../experiments/results/2026-12-17_gunicorn-wait/summary.md)). All twelve smoke tries ran on the laptop with status ok ([LOG.md](LOG.md)).
  Measured smoke runs at speed 65 confirmed the normal-size rates (keyword finder 60 to 64% of its CPUs busy; [LOG.md](LOG.md)). The held-out mixed app is written too: a product search with a result cache (D-022), same answers in all three languages.
 Its laptop tries passed (pass/fail checks only).
- **Pilot** (2026-12-18, phase 5, [summary](../experiments/results/2026-12-18_pilot/summary.md), D-023, D-024): test pods get performance cores to themselves and the run driver checks a hygiene
  list before each run (D-023). 6 setups × 3 repeats ran unattended. The keyword finder repeats within 2% in all three languages; 69 of 72 checks within 10%, the 3 misses all in the
  session store (Python memory and p99 after a worker change, Go CPU by 0.011 CPUs). "AWS-size" rates confirmed. D-020's k doesn't hold for the keyword finder: the label formula is
  looked at again before the labels are made. Mayukh chose to fix the 3 misses: the re-run (rules fixed before, D-024) passed for Go (12 of 12); Python's session store still
  missed 2 other checks (up to 17%), so 70 of 72 in all. **Go for the dataset** (D-024, Mayukh's choice): Python's session store gets 5 repeats per setup.
- **Steady-load runs** (2026-12-20, D-025, [summary](../experiments/results/2026-12-20_steady/summary.md)): 80 of 80 ok, unattended, no power cut. Java, Python and Go, both apps,
  with the program told about the resize, left alone, at half load, and in the AWS-size pod. At the pilot's load an extra CPU hardly changed latency (the pods were never held back);
  left alone, Go used the third CPU by itself, Python kept 2 workers and Java kept its memory. In the small pod Java's p99 fell from 14 to 6 ms after the resize.
- **Changing-load runs** (2026-12-21, D-025, [summary](../experiments/results/2026-12-21_changing/summary.md)): 90 of 90 ok, unattended. Java, Python and Go, both apps,
  traffic moving between R/3 and 1.2 R in 3 patterns, normal and AWS-size pod. The bigger pod lowers p99 when the traffic is high and the pod short of CPU
  (Python 15.3 -> 11.7 ms, Go 6.6 -> 5.0 ms at normal size; Java 18.6 -> 10.1 ms in the small pod); Java's memory follows the traffic, which the ML has to predict.
  The dataset now has 170 runs (80 steady + 90 changing); Java 48.
  Next: the study plan (a load at which the pod is short of CPU), the dataset schema and labels (D-020 to look at again), then the ML.
- **ML for Java, first model** (2026-12-31, D-026, D-027, [how it works](../ml/README.md)): the heap need formula of D-026 failed its confirming run on 2027-01-01
  (2 of 5 right, [result](../experiments/results/2027-01-01_heapneed/summary.md)) and the corrected one failed too (2 of 6, [result](../experiments/results/2027-01-01_heapneed2/summary.md)). Without its small-pod rule it is right in 22 of all 25 situations (D-028, [table](../experiments/results/2027-01-01_heap-need-corrected/summary.md)), and it passed the third test, 5 of 5 ([result](../experiments/results/2027-01-01_heapneed3/summary.md)).
  Labels and model are made again with it. **Final numbers** on the 14 test runs: under unseen changing traffic LightGBM is off by 24 MiB against 48 for the best simple guess; with ACI it is too low in 1.2% of those seconds
  and in 0.7% of all (target 1%) ([summary](../experiments/results/2027-01-01_ml-heap-need/summary.md)).
  Weak point: no gain on an app it wasn't trained on.
- **36 varied Java runs** (2027-01-02, D-030): all ok, the dataset now has 206 runs, Java 84. The model trained with them passes the rules fixed for using it, but it **doesn't cope with a new app**, and with random traffic it is no better than "same as now"
  (46 against 44 MiB on settings it never saw). The halved error above holds for regular traffic patterns ([result](../experiments/results/2027-01-02_ml-varied/varied.md)). Next: the Java agent, first with a fixed rule, then with the model.
- **High-traffic pairs** (2027-01-02, D-029, [summary](../experiments/results/2027-01-02_pairs/summary.md)): telling the program pays off for Python at double traffic (+16% answered requests), makes no difference for Java's session store, and Java's keyword finder got no verdict:
  **its pod was killed for memory 2 to 3 s after the traffic doubled**, before the resize. The Java agent has to deal with that.
- Viva notes: [VIVA.md](VIVA.md), the three knob checks, the monitoring, the load generator, the speed limit, the Java heap limit under load, the run driver, the test apps and the pilot so far.
- Dated history of what's been done: [TRACKER.md](TRACKER.md). Every remaining step: [CHECKLIST.md](CHECKLIST.md).

## This week's goal
Week-1 proof of concept, to remove the big technical unknowns:
- [x] Native Linux on the laptop (Ubuntu 26.04.1 LTS, dual-boot)
- [x] Kubernetes 1.37 cluster running on the laptop (kubeadm, D-009; `scripts/cluster/`)
- [x] Resize a pod in place with `kubectl patch pod ... --subresource resize` and see `memory.max` / `cpu.max` change (`06-check-resize.sh`)
- [x] Set kubelet CPU/memory reservations from an idle measurement with the browser closed (D-010)
- [x] Java: `jcmd <pid> VM.set_flag SoftMaxHeapSize <bytes>` works inside the pod (`scripts/checks/java-softmax/`)
- [x] Python: `kill -TTIN` / `-TTOU` changes Gunicorn worker count inside the pod (`scripts/checks/python-gunicorn/`)
- [x] Go: `GOMAXPROCS` follows a CPU resize, and `debug.SetMemoryLimit` works live inside the pod (`scripts/checks/go-runtime/`)
- [x] Monitoring at true 1 s samples, checked against the kernel's cgroup files (`manifests/monitoring/`, `scripts/checks/monitoring/`)
- [x] Load generator at a constant rate with correct latency for every second (`scripts/loadgen/`, `scripts/checks/loadgen/`)
- [x] Stage 1 knob check: `SoftMaxHeapSize` changes p99 and memory by more than the variation between rounds (`scripts/checks/java-knob-load/`, D-019)

## Who is on what
| Person | Working on |
|---|---|
| Mayukh | Testbed, the three knob checks, the monitoring, the load generator, the processor speed limit and the Java knob check under load done |
| Netra | _TBD_ |

## Blockers
- None recorded yet.

## Next milestones
| Milestone | Target | Contents |
|---|---|---|
| Review I | late Jan 2027 (_confirm date_) | Testbed, pilot, first study results |
| Review II | early Mar 2027 (_confirm date_) | Full sweep, trained model, rule-based agent |
| Review III | late Apr 2027 (_confirm date_) | ML agent, mixed-app evaluation, paper draft |
