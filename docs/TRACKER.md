# Progress tracker

A dated record of what has been done, for our own reference and to show faculty.
One row per piece of work that was finished (or a decision that was made). Oldest first: **add new rows at the bottom.**
Dates are India time (IST). Keep each row to one line; the details go in `LOG.md`, `DECISIONS.md` or `SETUP.md`.

| Date | What was done | Who | Details |
|---|---|---|---|
| Nov 2026 | Zeroth review done and design fixed; feasibility check discussed with faculty | Mayukh, Netra | [DECISIONS.md](DECISIONS.md) D-001 to D-007 |
| 2026-12-13 | Shared GitHub repo set up: folder layout, docs, project brief | Mayukh | [LOG.md](LOG.md) |
| 2026-12-14 | Timeline set to about one month, aiming for mid-January 2027 | Mayukh | |
| 2026-12-14 | Testbed decided: native Ubuntu dual-booted on the laptop, not WSL2 | Mayukh | [DECISIONS.md](DECISIONS.md) D-008 |
| 2026-12-14 | Ubuntu 26.04.1 LTS installer USB written (Rufus, ISO mode) | Mayukh | [SETUP.md](SETUP.md) |
| 2026-12-14 | Tried to free disk space in Windows: Shrink gave 34 GB, then 0 | Mayukh | [LOG.md](LOG.md) |
| 2026-12-15 | Windows device encryption (BitLocker) on C: turned off so the disk could be shrunk | Mayukh | [SETUP.md](SETUP.md) |
| 2026-12-15 | Found the real blocker (NTFS `$Bitmap` errors), fixed with `chkdsk /f`, freed 100 GB | Mayukh | [LOG.md](LOG.md) |
| 2026-12-15 | Ubuntu 26.04.1 LTS installed alongside Windows (100 GiB), fully updated | Mayukh | [SETUP.md](SETUP.md) |
| 2026-12-15 | Dual-boot verified: GRUB menu boots both Ubuntu and Windows | Mayukh | [SETUP.md](SETUP.md) |
| 2026-12-16 | Claude Code + Remote Control set up on Ubuntu; project threads can now run commands on the laptop | Mayukh | [SETUP.md](SETUP.md) |
| 2026-12-16 | Kernel recorded (7.0.0-48-generic) and cgroup v2 confirmed on the testbed | Mayukh | [SETUP.md](SETUP.md) |
| 2026-12-16 | Kubernetes cluster plan agreed: single-node kubeadm, K8s 1.37, containerd 2.3, Flannel, swap off, fixed IP | Mayukh | [DECISIONS.md](DECISIONS.md) D-009 |
| 2026-12-16 | Kubernetes 1.37.4 cluster installed on the laptop (kubeadm, containerd 2.3.8, Flannel); node `omen` Ready | Mayukh | [SETUP.md](SETUP.md), [LOG.md](LOG.md) |
| 2026-12-16 | In-place pod resize verified: `cpu.max` and `memory.max` followed a resize up and down, no restart | Mayukh | [LOG.md](LOG.md) |
| 2026-12-16 | Kubelet reservations set from an idle measurement: pods capped at 18.2 GiB, 22.5 CPUs allocatable | Mayukh | [DECISIONS.md](DECISIONS.md) D-010 |
| 2026-12-16 | Decided an "AWS-size" pod setup in the laptop runs, repeated on AWS for comparison | Mayukh | [DECISIONS.md](DECISIONS.md) D-011 |
| 2026-12-16 | Scope confirmed: dataset covers Java, Python and Go; agent handles all three, ML for Java only | Mayukh | [DECISIONS.md](DECISIONS.md) D-012 |
| 2026-12-16 | Project checklist written: every remaining step to the viva, by phase, done steps ticked | Mayukh | [CHECKLIST.md](CHECKLIST.md) |
| 2026-12-16 | Live view added: every Claude command and file edit on the laptop shows in a terminal as it happens | Mayukh | [scripts/live/README.md](../scripts/live/README.md) |
| 2026-12-16 | Project flowcharts drawn: a simple one to explain the project to anyone, and a detailed reference one | Mayukh | [FLOWCHART.md](FLOWCHART.md), [REFERENCE_FLOWCHART.md](REFERENCE_FLOWCHART.md) |
| 2026-12-16 | Java version chosen for the project: JDK 25 LTS (Eclipse Temurin) | Mayukh | [DECISIONS.md](DECISIONS.md) D-013 |
| 2026-12-16 | Java heap limit changed live in a running pod, before and after an in-place resize, no restart (9 of 9 checks) | Mayukh | [results](../experiments/results/2026-12-16_java-softmax-knob/summary.md) |
| 2026-12-16 | Viva notes started, with likely questions on the Java knob | Mayukh | [VIVA.md](VIVA.md) |
| 2026-12-16 | Python versions chosen for the project: Python 3.14 and Gunicorn 27.0.1 | Mayukh | [DECISIONS.md](DECISIONS.md) D-014 |
| 2026-12-16 | Gunicorn workers added and removed live in a running pod, before and after an in-place resize, no restart (12 of 12 checks) | Mayukh | [results](../experiments/results/2026-12-16_python-gunicorn-workers/summary.md) |
| 2026-12-16 | Go version chosen for the project: Go 1.27 | Mayukh | [DECISIONS.md](DECISIONS.md) D-015 |
| 2026-12-16 | Go follows a live CPU resize by itself within 1 s; its memory limit has to be changed from inside the app, which works live (20 of 20 checks) | Mayukh | [results](../experiments/results/2026-12-16_go-gomaxprocs-gomemlimit/summary.md) |
| 2026-12-16 | One simple table of the Java, Python and Go knob check results, including the Go memory hook | Mayukh | [RESULTS.md](RESULTS.md) |
| 2026-12-16 | Monitoring decided and installed: Prometheus, our own cAdvisor and node-exporter at 1 s, plus a raw cgroup sampler | Mayukh | [DECISIONS.md](DECISIONS.md) D-016 |
| 2026-12-16 | Monitoring checked against the kernel's own files: no second missing, CPU and memory within 0.5% under load (9 of 9 checks in the second run) | Mayukh | [results](../experiments/results/2026-12-16_monitoring-accuracy-2/summary.md) |
| 2026-12-16 | First live Grafana dashboard: a pod's CPU and memory against its limits, throttling, laptop temperature | Mayukh | [picture](../experiments/results/2026-12-16_monitoring-accuracy-2/dashboard.png) |
| 2026-12-16 | containerd's control socket given back to root (it belonged to the normal user since the install) | Mayukh | [SETUP.md](SETUP.md), known quirks |
| 2026-12-16 | Load generator decided and built: wrk2 with small fixes, run on the laptop itself, with latency for every second | Mayukh | [DECISIONS.md](DECISIONS.md) D-017 |
| 2026-12-16 | Load generator checked: exact rate up to 5,000 requests/s, p99 within 1% of the hand calculation after a 1 s freeze (8 of 8 checks in the second run) | Mayukh | [results](../experiments/results/2026-12-16_loadgen-wrk2-2/summary.md) |
| 2026-12-16 | Found that turbo makes a busy pod about 5% slower when other cores wake up; capping the processor speed removes it | Mayukh | [results](../experiments/results/2026-12-16_loadgen-wrk2-full-speed/summary.md) |
| 2026-12-16 | Processor speed limit for measured runs chosen by test: 65%, the highest that keeps a busy pod steady (D-018) | Mayukh | [results](../experiments/results/2026-12-16_cpu-speed-limit/summary.md) |
| 2026-12-16 | Java heap limit tested under load: it changes both memory and p99 latency, so the Java part goes on (D-019) | Mayukh | [results](../experiments/results/2026-12-16_java-knob-under-load/summary.md) |
| 2026-12-17 | Tested formulas for Java's heap need on four app versions: a fixed time between cleanups fails; one formula fits all four, to be confirmed | Mayukh | [results](../experiments/results/2026-12-17_java-heap-need/summary.md) |
| 2026-12-17 | Confirmation run of the heap need formula: not confirmed, 2 of 4 new versions just over the allowed maximum; the normal version's sweet spot repeated exactly | Mayukh | [results](../experiments/results/2026-12-17_java-heap-need-confirm/summary.md) |
| 2026-12-17 | Deciding run: Java's heap need defined as data in use × (1 + garbage rate × k ÷ (x × CPU left free)), the only candidate right and steady for all four new versions (D-020) | Mayukh | [results](../experiments/results/2026-12-17_java-heap-need-decide/summary.md) |
| 2026-12-17 | Run driver built: one config file does a whole run for Java, Python or Go; three measured test runs passed every check (no second missing, speed limit held) | Mayukh | [how it works](../scripts/run/README.md), [LOG.md](LOG.md) |
| 2026-12-17 | Gunicorn's slow first worker explained: wrk2 opened connections before their requests were due; wrk2 fix (patch 0004) brings one worker from 132 to 9 ms | Mayukh | [results](../experiments/results/2026-12-17_gunicorn-wait/summary.md), D-017 |
| 2026-12-17 | Test apps written: a keyword finder (CPU) and a session store (memory) in Java, Python and Go, built inside the pod (D-021); same answer in all three for 1000 of 1000 requests | Mayukh | [apps](../apps/README.md), [results](../experiments/results/2026-12-17_test-apps-same-answers/meta.md) |
| 2026-12-18 | All twelve smoke tries of the test apps ran on the laptop with status ok (6 normal size, 6 "AWS-size"; speed 65, every knob read back); keyword rates set from them | Mayukh | [LOG.md](LOG.md) |
| 2026-12-18 | Measured smoke runs of the six test apps at speed 65: all ok; the keyword finder keeps 60 to 64% of the pod's CPUs busy, so its rates hold | Mayukh | [LOG.md](LOG.md), [Java run](../experiments/results/2026-12-18_smoke-keywords-java/meta.md) |
| 2026-12-18 | Held-out mixed app written: a product search with a result cache in Java, Python and Go (D-022); same answers in all three for 1000 of 1000 requests | Mayukh | [results](../experiments/results/2026-12-18_search-same-answers/meta.md) |
| 2026-12-18 | Test pods get performance cores 0 to 3 to themselves and the run driver checks a run hygiene list before every measured run (D-023); pilot runs, rules and list written | Mayukh | D-023, [run list](../scripts/run/campaigns/pilot.txt) |
| 2026-12-18 | Pilot run (6 setups × 3 repeats, AWS-size and k runs): keyword finder repeats within 2%, 69 of 72 checks within 10%; AWS-size rates confirmed; D-020's k doesn't hold for the keyword finder (D-024) | Mayukh | [summary](../experiments/results/2026-12-18_pilot/summary.md), D-024 |
| 2026-12-18 | Pilot re-run of the session store with longer stretches (D-024), through a power cut and a reboot: Go now repeats in all 12 checks, Python in 10 of 12; whole pilot 70 of 72. Go for the dataset, Python's session store with 5 repeats | Mayukh | [re-run](../experiments/results/2026-12-18_pilot/rerun.md), D-024 |
| 2026-12-20 | Changing loads built (extra wrk2 runs on top of a base load, 3 patterns, 18 configs) and tested locally; unattended campaigns that wait for the browser and the charger (D-025) | Mayukh | [local test](../experiments/results/2026-12-20_load-steps-local/meta.md), D-025 |
| 2026-12-20 | Steady-load runs, 80 of 80 ok (Java, Python, Go; program told / left alone / half load / AWS size): at the pilot's load an extra CPU hardly changed latency; in the small pod Java's p99 fell from 14 to 6 ms | Mayukh | [summary](../experiments/results/2026-12-20_steady/summary.md), D-025 |
| 2026-12-21 | Changing-load runs, 90 of 90 ok (Java, Python, Go; 3 traffic patterns; normal and AWS-size pod): the bigger pod lowers p99 at high traffic when the pod is short of CPU; Java's memory follows the traffic. Dataset now 170 runs | Mayukh | [summary](../experiments/results/2026-12-21_changing/summary.md), D-025 |
| 2026-12-22 | Dataset folder: the per-second rows of all 170 runs gathered in `dataset/`, one file per runtime for steady and mixed loads (81,600 measured rows), with a run index and a README of the columns | Mayukh | [dataset/README.md](../dataset/README.md) |
| 2026-12-22 | Both flowcharts brought up to date: everything up to the 170 dataset runs done, both go/no-go gates passed, the study and the ML training data next | Mayukh | [FLOWCHART.md](FLOWCHART.md), [REFERENCE_FLOWCHART.md](REFERENCE_FLOWCHART.md) |
| 2026-12-31 | Java heap need formula fixed: it now fits all 14 heap limit tests (the old one can't); confirming run for the laptop written, not run yet | Mayukh | [refit](../experiments/results/2026-12-31_heap-need-refit/summary.md), D-026 |
| 2026-12-31 | First ML model for Java (LightGBM + ACI margin): half the error of the simple guesses on unseen traffic (24 against 48 MiB), too low in 1.1% of the test seconds (target 1%); no gain yet on an app it never saw | Mayukh | [summary](../experiments/results/2026-12-31_ml-heap-need/summary.md), D-027 |
| 2027-01-01 | Viva answers added: why the ML is worth it when the pod costs the same either way, whether the agent shrinks the pod, and the environmental benefit | Mayukh | [VIVA.md](VIVA.md), Q7 to Q9 of the ML part |
| 2027-01-01 | Confirming run of the heap need formula on the laptop (10 runs, all ok): not confirmed, right in 2 of 5 new situations, the misses gave too little memory | Mayukh | [results](../experiments/results/2027-01-01_heapneed/summary.md) |
| 2027-01-01 | Cause found and the formula corrected: room for 0.15 s of garbage, and a stricter rule for small pods; a new confirming run written | Mayukh | [table](../experiments/results/2027-01-01_heap-need-corrected/summary.md), D-028 |
| 2027-01-01 | Second confirming run (12 runs, all ok): not confirmed, right in 2 of 6, all misses too high. The small-pod rule is dropped; without it the formula is right in 22 of all 25 situations. Third test written | Mayukh | [results](../experiments/results/2027-01-01_heapneed2/summary.md), [table](../experiments/results/2027-01-01_heap-need-corrected/summary.md), D-028 |
| 2027-01-01 | Third test of the heap need formula (14 runs, all ok): **passed**, right in 5 of 5 new situations, never too little memory | Mayukh | [results](../experiments/results/2027-01-01_heapneed3/summary.md), D-028 |
| 2027-01-01 | High-traffic runs prepared, not run yet: Java and Python after a traffic rise and a resize, with and without telling the program; 24 runs, about 4 hours, rules fixed before the run | Mayukh | D-029, [pairs.txt](../scripts/run/campaigns/pairs.txt) |
| 2027-01-01 | Final numbers of the first Java ML model, with the formula that passed: 24 MiB off on unseen changing traffic (best simple guess 48), too low in 0.7% of all test seconds (target 1%); still no gain on an app it never saw | Mayukh | [summary](../experiments/results/2027-01-01_ml-heap-need/summary.md), D-027 |
| 2027-01-01 | 36 more Java runs prepared, not run yet: the two apps with 9 other settings, so the ML sees more kinds of behaviour; how they are judged is fixed beforehand | Mayukh | D-030, [varied.txt](../scripts/run/campaigns/varied.txt) |

What comes next is in [STATUS.md](STATUS.md).
| 2027-01-02 | 36 varied Java runs, all ok (dataset now 206 runs). Model trained again with them: better on settings it never saw (46 against 52 MiB off) and as good as before on the old test runs (23 against 24), but no better than "same as now" when the traffic is random (46 against 44), and it doesn't cope with a new app | Mayukh | [result](../experiments/results/2027-01-02_ml-varied/varied.md), D-030 |
| 2027-01-02 | 24 high-traffic runs: telling the program about the resize gives Python 16% more answered requests at double traffic, makes no difference for Java's session store; Java's keyword finder was killed for memory before the resize in all 6 runs | Mayukh | [summary](../experiments/results/2027-01-02_pairs/summary.md), D-029 |
