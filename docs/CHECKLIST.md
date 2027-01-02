# Project checklist

Every step from here to the viva, grouped by phase. `[x]` means done.

- **When a step is finished, tick it here** in the same PR, and add a one-line row to [TRACKER.md](TRACKER.md).
  This file has no dates: what happened when is in TRACKER.md, and this week's subset is in [STATUS.md](STATUS.md).
- **Add, split or drop steps** in a PR as the plan changes. A step that changes the fixed design (see `CLAUDE.md`)
  needs a [DECISIONS.md](DECISIONS.md) entry first.
- Phases 0 to 11 mostly run in order. Tracks A (college) and B (viva and demo) run alongside them.
- Each phase ends with a `docs/VIVA.md` step: what was built, why, and how to explain it in our own words.

## 0. Setup (done)
- [x] Zeroth review: abstract, literature survey table, research gaps, objectives, SDGs, Gantt chart
- [x] Feasibility check discussed with faculty
- [x] Design fixed: runtimes, knobs, ML + ACI, dataset, baselines (D-001 to D-007)
- [x] Shared GitHub repo with docs and folder layout
- [x] Testbed OS: Ubuntu 26.04.1 LTS dual-booted on the laptop (D-008)
- [x] Claude Code with Remote Control on the laptop, so project threads can run commands there
- [x] Live view of Claude's laptop work: every command and file edit shows in a terminal (`scripts/live/`)
- [x] Cluster plan agreed (D-009)
- [x] Kubernetes 1.37.4 single-node kubeadm cluster, containerd 2.3.8, Flannel; node `omen` Ready
- [x] In-place resize verified: `cpu.max` and `memory.max` follow a resize up and down, no restart
- [x] Kubelet CPU and memory reservations set from an idle measurement (D-010)
- [x] "AWS-size" pod setup decided for the laptop runs and the AWS run (D-011)

## 1. Testbed housekeeping
- [ ] Install `crictl` (`cri-tools`) and record its version in SETUP.md
- [ ] Add `10.250.0.1 omen` to `/etc/hosts` to silence the kubeadm warning (optional)
- [x] Give containerd's socket back to root (SETUP.md, known quirks)
- [ ] Delete the stray branch `claude/project-thread-0cscx6` (never merged)
- [ ] Re-run `claude auth login` on the laptop before the CLI sign-in expires (date in SETUP.md)
- [ ] Windows clock check after the next Windows boot (fix in SETUP.md if it's wrong)
- [ ] Decide whether the API server should listen on `10.250.0.1` only (now it also answers on the Wi-Fi address)
- [ ] Agree who owns which phase (Mayukh / Netra) and record it in STATUS.md; reviews assess each member's own part

## 2. Proof of concept: do the knobs work? (first gate, D-006)
- [x] Decide how app images are built and loaded into containerd without Docker Engine (D-009 "later"): no images of our own, the pod builds the app from pinned official images (D-021)
- [x] Pick the JDK version and image: JDK 25 LTS, Eclipse Temurin (D-013)
- [x] Java: `jcmd <pid> VM.set_flag SoftMaxHeapSize <bytes>` works inside a pod (ZGC, `-Xmx` at the resize ceiling)
- [x] Java: record what the JVM sees before and after a resize (CPU count, max heap, container memory limit)
- [x] Pick the Python and Gunicorn versions: Python 3.14, Gunicorn 27.0.1 (D-014)
- [x] Python: `kill -TTIN` / `kill -TTOU` changes the Gunicorn worker count inside a pod, before and after a resize
- [x] Python: record what Gunicorn and `os.cpu_count()` see after a resize (the host's 24, never the pod's limit)
- [x] Pick the Go version: Go 1.27 (D-015)
- [x] Go: `GOMAXPROCS` follows a CPU resize by itself, and `GOMEMLIMIT` stays as it was set (Go never reads the pod's memory limit)
- [x] Go: the memory limit changes live from inside the app (`debug.SetMemoryLimit`), before and after a resize
- [x] Monitoring stack: Prometheus, cAdvisor and node-exporter with a 1 s scrape; manifests in `manifests/monitoring/` (D-016)
- [x] Decide how to get true 1 s samples (cAdvisor housekeeping interval vs scrape interval, sample age; D-009 "later"): our own cAdvisor, reading every 0.5 s (D-016)
- [x] Raw cgroup sampler at 1 s (`memory.current`, `memory.stat`, `memory.events`, `cpu.stat`, current limits), cross-checked against Prometheus
- [x] Load generator: wrk2 at a constant request rate, with latency for every second; rate, latency and effect on a busy pod checked (D-017)
- [x] Knob check under load: `SoftMaxHeapSize` changes both memory and p99 latency by more than the variation between rounds. Go (D-019)
- [ ] VIVA.md: in-place resize, the cgroup v2 files, what each runtime sees after a resize, the knob check result

## 3. Measurement pipeline
- [ ] In-runtime metrics at 1 s. Java: heap used and committed, GC cycles and pauses, non-heap memory (Native Memory
      Tracking). Python: worker count, memory per worker. Go: `runtime/metrics` (heap, GC, `GOMAXPROCS`, `GOMEMLIMIT`)
- [x] Decide where test pods and monitoring run across the 8 performance and 8 efficiency cores (D-009 "later"). The load generator is
      decided: on the laptop itself, CPUs 16 to 19 (D-017). CPUs 8 to 11 are about 4% faster than the other performance cores, so compared pods need the same cores (D-018).
      Done 2026-12-18 (D-023): the app on 0, 2, 4, 6; everything else, monitoring included, on 8 to 23
- [x] Choose the processor speed limit for measured runs: 65%, the highest that keeps a busy pod steady whatever else runs (D-018)
- [x] Log CPU frequency and temperature during runs, and let the run driver refuse to start unless the speed limit is 65 and the power profile is `performance`
      (`scripts/monitoring/host_sampler.py`, `scripts/run/run.py`)
- [ ] Decide where the raw request logs of long runs are kept (zipped, about 6 MB for 10 minutes at 1,000 requests/s): git gets the per-second files either way
- [x] Run hygiene list, checked before every measured run: browser and other apps closed, on the charger, same power
      profile, no other test pods, Remote Control idle. Done 2026-12-18 (D-023): the run driver checks it and refuses to start otherwise
- [x] Run driver: one config file deploys the app, starts load and sampling, resizes at a set time, applies the policy, collects, tears down (`scripts/run/`).
      Policy for now: knob values, or a share of the new memory limit, at set times; the agent plugs in later (phase 7)
- [x] Each run writes `experiments/results/<date>_<name>/` with `meta.md` naming the commit, and one merged 1 s CSV (`run.csv`)
- [x] Resize events and knob changes logged with timestamps in the same CSV (and to the millisecond in `events.csv`; the kubelet's own resize events too)
- [x] Checks on every run: missing seconds, sample age, speed limit held, pod survived (`scripts/run/merge.py`)
- [ ] Checks on every run: the cgroup sampler against Prometheus (still to add to `merge.py`)
- [ ] Measure the overhead of the monitoring stack itself next to a test pod: does the pod get less work done? (Its own use is known: 0.07 CPUs, about 410 MiB; LOG 2026-12-16)
- [ ] Grafana dashboard to watch runs live (kept off during measured runs if its overhead shows up). First version done: pod CPU and memory against
      the limits, throttling, pressure, clock speed, temperature. Still to add: heap, GC, workers
- [ ] VIVA.md: how one run works end to end, why 1 s data, the noise sources and how we control them

## 4. Test apps (D-005)
- [x] Java (Spring Boot): a CPU-heavy app and a memory-heavy app (`apps/`, D-021)
- [x] Python (Gunicorn): a CPU-heavy app and a memory-heavy app
- [x] Python: find out why Gunicorn's first worker answers in about 131 ms and the workers added by `TTIN` in about 11 ms, with the same CPU use per request
      ([driver test](../experiments/results/2026-12-17_driver-test-python/meta.md), LOG 2026-12-17). It would distort every Python run, so before the Python pilot.
      Found: wrk2 opened each new connection before its request was due, and a `sync` worker waits on it; fixed by wrk2 patch 0004 (D-017, [check](../experiments/results/2026-12-17_gunicorn-wait/meta.md))
- [x] Go: a CPU-heavy app and a memory-heavy app. `go.mod` must say Go 1.25 or newer, and nothing may set `GOMAXPROCS`, or Go stops
      following the CPU limit (D-015); include the memory-limit hook (`/set?memlimit=`, as the run driver expects)
- [x] Every test app that prints its own per-second rows prints them just after the full second (the Go check app's ticker doesn't, so its rows can be a second late; `scripts/run/README.md`)
- [x] Mixed CPU+memory app for each of Java, Python and Go: written and smoke-tested only. No data, tuning or
      feature choices from it until the final evaluation (D-005). A product search with a result cache (D-022): same answers in all three,
      one laptop try per runtime passed (pass/fail checks only)
- [x] Pod manifests: explicit CPU and memory limits, explicit worker counts, `resizePolicy` per resource (D-011), plus "AWS-size" variants
      (`scripts/run/apps/*-app.yaml`, `scripts/run/configs/smoke-*.toml`; all twelve tried on the laptop)
- [x] Image and app versions recorded in SETUP.md
- [x] Request rate and connections for each app and runtime, normal size, set at speed 65 so that about two thirds of the pod's CPUs are busy: confirmed in measured runs
      (keyword finder 60 to 64%; LOG 2026-12-18)
- [x] The same for the "AWS-size" pod: confirmed in the pilot's measured runs (keyword finder 63 to 64%; D-024)
- [x] Rebuild wrk2 from the merged commit before measured runs: `wrk2 -v` shows `resize-agent.3`
- [x] VIVA.md: what each app stresses, and why the mixed app is held out

## 5. Pilot (second gate, D-006)
- [x] Short repeated runs per app at one setting: results repeat within ~10%. 69 of 72 checks did; after the session store re-run 70 of 72: Python's session store varies up to 17% (D-024)
- [x] Java: measure D-020's k again on the study's Java apps (they hold many small objects; k was measured on 1 KiB arrays). Outside the 15% allowed; D-020 to be looked at again (phase 8)
- [x] Fix any noise source found (background load, throttling, core placement) and repeat until they do. The keyword finder repeats within 2% in every language; the session
      store's misses came from the app after a worker change, not the laptop. Re-run with longer stretches: Go fixed, Python still varies, so it gets 5 repeats in the dataset (D-024)
- [x] Pilot written up in LOG.md; go / no-go for the full study in DECISIONS: go (D-024)
- [x] VIVA.md: what "repeatable" means here and how it was checked

## 6. Empirical study: do runtimes use resized resources? (deliverable 1)
- [ ] Study plan: runtime × app × resize (CPU up/down, memory up/down, both) × load level, repeats per cell, metrics; includes the "AWS-size" setup (D-011).
      At least one load that keeps about two thirds of the pod's CPUs busy: at one third, the Java heap limit made no difference to p99 (D-019).
      Record throttling in every run, and choose `ZUncommitDelay` (10 s in the checks, Java's default is 300 s)
      Go needs a resize past 2 CPUs: up to there `GOMAXPROCS` is always 2 (LOG 2026-12-16)
- [x] Steady-load resize runs, all three runtimes, both apps: knob following, knob left alone (the "no change" baseline), half load, AWS size; 80 runs, all ok
      ([summary](../experiments/results/2026-12-20_steady/summary.md), D-025). Found: at the pilot's load the pods were never throttled, so the study plan needs a load at which they are
- [x] High-traffic pairs: the traffic rises, the pod grows, and the program is told or left alone (Java, Python; D-029). The steady runs compare this only at a load where the pod isn't short.
      Ran 2027-01-02 ([summary](../experiments/results/2027-01-02_pairs/summary.md)): Python better when told (+16% answered at double traffic), Java's session store no difference, Java's keyword finder killed for memory before the resize, so no verdict
- [ ] Reference runs: no resize, and restart-based resize (new pod at the new size)
- [ ] Java: heap, GC, CPU use and latency after each in-place resize
- [ ] Python: worker count, CPU use and latency after each in-place resize
- [ ] Go: `GOMAXPROCS`, GC, memory and latency after each in-place resize
- [ ] Memory decrease below current usage: what Kubernetes and each runtime do (resize stays pending, OOM kill, ...)
- [ ] Analysis scripts: tables and plots with confidence intervals over repeats
- [ ] Findings written up (becomes the study section of the paper and the report)
- [ ] VIVA.md: the main finding per runtime, with numbers from `experiments/results/`

## 7. Resize-aware agent with rules, for all three runtimes (deliverable 2, D-012)
- [ ] Agent design: how it notices a resize (pod status or cgroup files), where it runs (sidecar or one per node), how
      it reaches the process (`jcmd`, signals), what permissions it needs; DECISIONS entry
- [ ] Java rule: set `SoftMaxHeapSize` from the new memory limit by a fixed rule, never above `-Xmx`
- [ ] Java: decide how to keep a traffic jump from getting the pod killed. `-Xmx` is above the pod's memory until it grows, and the heap ran through its soft limit to the pod's 2 GiB in 2 to 3 s ([runs](../experiments/results/2027-01-02_pairs/killed.md), D-029); DECISIONS entry, and measure Java's keyword finder at high traffic again
- [ ] Python, built-in mechanism only, no ML (ML for Python is future work): set the Gunicorn worker count from the new CPU and memory limits with `TTIN` / `TTOU`.
      Read the limits from the cgroup files, not `os.cpu_count()`. One signal at a time, then count the workers, because signals sent
      together get lost. Never more workers than the memory limit fits: one too many kills the whole pod (LOG 2026-12-16)
- [ ] Go, built-in mechanisms only, no ML: Go 1.25+ updates `GOMAXPROCS` itself after a CPU resize; after a memory
      resize the agent updates `GOMEMLIMIT`, which a running process can only change from inside
      (`debug.SetMemoryLimit`), so the Go apps need a small hook for it. First decide `GOGC`: with the default 100, Go may leave new
      memory unused however high the limit is; with it off, a limit set too high gets the pod killed (D-015); DECISIONS entry
- [ ] Send a CPU decrease in its own patch: asked together with a memory decrease, it waited 37.9 s with it while the kubelet refused the memory part
      ("cannot decrease memory limits", [driver test](../experiments/results/2026-12-17_driver-test-java/meta.md), LOG 2026-12-17)
- [ ] Safety: bounds, rate limit, every action logged. Order of steps: on a decrease the runtime shrinks first, then the pod;
      on an increase the pod grows first, then the runtime. Wait until `memory.max` has really changed: Kubernetes took up to
      23 s to apply a decrease, even in the right order (LOG 2026-12-16). Java: send the
      knob in plain bytes and read it back, because `jcmd` takes `384m` as 384 bytes without an error (LOG 2026-12-16)
- [ ] Tests: unit tests for the rules, an end-to-end test on the cluster
- [ ] Agent's own CPU and memory overhead measured
- [ ] Agent vs the baselines on the CPU-heavy and memory-heavy apps of each runtime
- [ ] VIVA.md: the agent's design, and the reason behind each rule

## 8. Dataset collection (D-004, deliverable 4)
- [x] Define "peak heap need" so that it doesn't depend on the heap limit in force. The highest heap use can't be the label: with the same app and load it was about
      460 MiB under a 512 MiB limit and about 1,440 MiB under 1536 MiB, because ZGC fills what it is allowed (D-019). DECISIONS entry.
      Done 2026-12-17 in three runs (LOG.md): data in use × (1 + garbage rate × k ÷ (x × CPU left free)), D-020
- [x] Rule for the heap need when the app leaves almost no CPU free: it counts as at least 10% of the pod's CPUs (D-026)
- [x] Look at D-020 again before the labels are made (D-024): on the keyword finder its k came out outside the 15% allowed, and it gave a heap limit (197 MiB) at which the app was slow
      (224 MiB already was). A cleanup cost 53 µs per MiB of data in use there and 22 µs in the session store; possibly a fixed part per cleanup
      ([pilot, afterwards](../experiments/results/2026-12-18_pilot/after_the_run.md)). Check any new formula on sweet spots of the study's apps, fixed before, as in D-020.
      New formula 2026-12-31 (D-026); it failed its confirming run on 2027-01-01, 2 of 5 right ([result](../experiments/results/2027-01-01_heapneed/summary.md)). Corrected the same day (D-028), failed again, 2 of 6 ([result](../experiments/results/2027-01-01_heapneed2/summary.md)),
      and made simpler. That version passed the third test, 5 of 5 ([result](../experiments/results/2027-01-01_heapneed3/summary.md))
- [x] Dataset loads that change over time (rising, falling, spikes, repeating patterns): with a steady load the next 30 s look like the last 30 s, and the ML has nothing to predict
      Built 2026-12-20 (D-025): `[[load.step]]`, extra wrk2 runs on top of a base; 3 patterns, 36 configs with the AWS-size ones (`make_changing.py`).
      Ran 2026-12-21: 90 of 90 ok ([summary](../experiments/results/2026-12-21_changing/summary.md))
- [ ] Measure k (cleanup CPU per MiB of data in use) again on AWS before using the heap need formula (D-020) there: it depends on the processor
- [x] Schema: columns, units, run id, per-runtime columns (`dataset/README.md`), and the Java labels (peak heap need and peak non-heap
      overhead over the next 30 s), written down in `ml/README.md`
- [x] Run count decided: Java about 50 runs, Python and Go about 20–25 each, about 90–100 in total (D-012)
- [ ] Run plan written: for Java, pod sizes × load levels × resize up and down, 3 repeats each; the Python and Go
      runs chosen the same way at a smaller scale; "AWS-size" setups included (D-011). Python's session store: 5 repeats per setup (D-024).
      Measure from 80 s after a resize where the session store is compared across runs (the pilot re-run's rule)
- [x] Full sweep at 1 row/s, 6–10 min per run, on the CPU-heavy and memory-heavy apps (2026-12-20 and 21, D-025: 80 steady + 90 changing-load runs, 8 min measured each):
  - [x] Java, about 50 runs: 48 (24 steady + 24 changing)
  - [x] Python, about 20–25 runs: 74 (32 + 42; the session store 5 repeats per setup, D-024)
  - [x] Go, about 20–25 runs: 48 (24 + 24)
- [x] Learning curve (D-012): as the Java runs come in after the pilot, train on 20, 30, 40 and 50 runs to confirm
      that ~50 is enough; the curve goes in the paper as a figure.
      2027-01-02, with 62 training runs: 27.7 MiB off after 20, 24.0 after 40, 23.3 with all ([table](../experiments/results/2027-01-02_ml-varied/summary.md)): past 40 hardly any gain
- [ ] Learning curve drawn as a figure for the paper
- [ ] Checks on every run; failed runs marked in the run list, not deleted
- [x] Train / test split by run, never by row; the split list committed (`ml/split.csv`; stricter, by setup: D-027)
- [x] VIVA.md: why we split by run, and why rows inside one run aren't independent samples

## 9. ML + ACI for Java (deliverable 3)
- [x] Feature pipeline (`ml/features.py`, `ml/labels.py`): features from data before the decision only, labels from the next 30 s (leakage rule in `CLAUDE.md`).
      No clock speed or temperature as features: they describe this laptop, and the model has to work on AWS too
- [x] Leakage test (`ml/test_leakage.py`): an automated check that no feature at time t uses data after t
- [x] Simple predictors the model must beat: last value, rolling maximum, fixed share of the pod's memory, and a linear model (D-027)
- [x] LightGBM model for peak heap need, tuned with cross-validation grouped by setup; peak non-heap overhead needs no model, a simple rule is as good (D-027)
- [x] Make labels and model again with the corrected formula (D-028): done 2027-01-01 ([summary](../experiments/results/2027-01-01_ml-heap-need/summary.md))
- [x] Decide whether to add Java runs with other app settings: trained on one app, the model doesn't beat the simple guess on the other (D-027). Mayukh, 2027-01-01: yes (D-030)
- [x] Run the 36 varied Java runs (`scripts/run/campaigns/varied.txt`): 2027-01-02, all ok
- [x] Judge them with `ml/compare_varied.py` (rules fixed before the run) and use the new model if it passes; describe the runs in `dataset/README.md`.
      Passed the two rules for using it, failed the one for a new app ([result](../experiments/results/2027-01-02_ml-varied/varied.md), D-030)
- [x] ACI safety margin (Gibbs & Candès, 2021) at a 1% target miss rate; actual miss rate and margin size measured on test runs
- [x] Ablation: ACI vs a fixed safety margin
- [ ] Prediction + margin turned into a `SoftMaxHeapSize` value that fits inside the container limit
- [ ] ML agent: the model inside the Java agent, deciding once a second; its overhead measured
- [ ] VIVA.md: gradient-boosted trees, ACI in plain words, the feature list, how leakage is prevented

## 10. Final evaluation
- [ ] Java: ML agent vs rule-based agent vs baselines (no change, restart-based resize, JVM default 25%, fixed 75% rule, static bound) on the test runs
- [ ] Python and Go: agent (built-in mechanisms) vs no change vs restart-based resize on the test runs
- [ ] Held-out mixed apps (Java, Python, Go): first data collected from them, same comparison (D-005)
- [ ] Metrics: p99 latency, throughput, memory used vs limit, OOM kills, GC CPU time, ACI miss rate
- [ ] AWS validation run (D-007, D-011):
  - [ ] Check the AWS account's creation date: `m7i-flex.large` is free tier only for accounts created on or after 15 July 2025
  - [ ] Billing alert set before launching anything
  - [ ] One instance on Ubuntu with the same Kubernetes and containerd versions, built with `scripts/cluster/`
  - [ ] The "AWS-size" setups, ~5–8 test runs, with the laptop-trained model and no retraining
  - [ ] Compared as each machine's change against its own baseline, not raw latencies
  - [ ] Results committed; instance terminated and volumes deleted; bill checked
- [ ] Threats to validity written down (one laptop, mixed core types, synthetic apps, ...)
- [ ] Future work written down, starting with ML for Python worker sizing (D-012)
- [ ] VIVA.md: headline results and their limits

## 11. Public dataset and code release (deliverable 4, D-004, D-012)
The dataset is published next to the paper so others can build on it; this is why the runs need native Linux and a quiet laptop.
- [ ] Contents fixed: every run of all three runtimes, the 1 s CSVs and each run's `meta.md`; failed runs marked, not dropped
      2026-12-22: `dataset/` built from the 170 ok runs (`scripts/dataset/build.py`, README with schema and units); the one run that failed a check (power cut) left out by Mayukh's choice (D-025)
- [ ] Cleaned: no hostnames, user names or home network addresses
- [ ] Documentation (README / datasheet): what was measured and how, hardware and software versions, schema and units,
      how runs vary, the train / test split, known limits
- [ ] License chosen for the data (for example CC BY 4.0) and stated in the dataset and the repo
- [ ] Example loader: a short script or notebook that reads the data and redraws one figure from the paper
- [ ] On Zenodo with a DOI; the DOI cited in the paper, the report and the README
- [ ] Code: README run instructions complete, a release tagged to match the dataset version; decide whether the repo goes public, and its code license
- [ ] Reproduce one run from a fresh cluster by following SETUP.md alone

## A. College track (alongside)
### Reviews
- [ ] Confirm the review dates and what each review needs with the guide (STATUS.md milestones)
- [ ] Confirm the title is final (the college has a title-change window before Review I)
- [ ] Review I: slides, review report, demo (testbed, pilot, first study results)
- [ ] Review II: slides, review report, demo (full study, trained model, rule-based agent)
- [ ] Review III: slides, review report, demo (ML agent, mixed-app evaluation, paper draft)
- [ ] At every review: the project's TRL, its SDG contribution, and each member's own work

### Literature survey
- [ ] 15–20 papers from reputed journals in the college's table format (title, methodology, gaps), kept in `docs/LITERATURE.md`
- [ ] Kept current: new work on in-place resize, container-aware runtimes, conformal prediction
- [ ] Read JEP 546 (adaptive heap sizing for ZGC, opt-in, JDK 28) and write down how our Java agent differs from it

### Publication (mandatory)
- [ ] Journal chosen from the college journal list (scope, indexing, fees, review time checked)
- [ ] Paper drafted from the study and evaluation results; it describes and links the dataset (check the journal's data-availability rules)
- [ ] Guide's review and revisions
- [ ] Submitted; submission proof kept
- [ ] Reviewers answered; final version; acceptance or publication proof for the report
- [ ] Public presentation: project expo or conference talk

### Report
- [ ] Report template and formatting rules from the college
- [ ] Chapters: introduction, literature survey, design, implementation, study, ML, evaluation, conclusion
- [ ] Plagiarism check, guide's sign-off, submission

## B. Viva preparation and live demo (alongside)
- [x] Start `docs/VIVA.md`: one section per phase, filled in as each phase ends (see the last step of each phase)
- [ ] Likely viva questions with short answers: every DECISIONS.md choice, the limits, what we'd do next
- [ ] Numbers sheet: every figure we quote, linked to its run under `experiments/results/`
- [ ] Demo dashboard in Grafana: pod limits, memory, heap, latency and agent actions on one screen. A live graph to show the faculty (Mayukh, 2026-12-17):
      for demos only, never open during measured runs and never used to make results (a browser drawing it takes CPU on the same laptop)
- [ ] `docs/DEMO.md` demo script and one command to start it: resize a pod live, show the runtime without the agent, then with it
- [ ] Demo rehearsed end to end and timed; a screen recording kept as a fallback
- [ ] Each of us runs one full experiment from SETUP.md alone, to be able to explain every step
- [ ] Mock viva: each member answers questions on any part of the project
