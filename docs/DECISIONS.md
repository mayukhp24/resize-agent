# Decisions

Design choices and why. Add a new entry rather than editing an old one; mark superseded ones.

```
## D-NNN: <title>  (YYYY-MM-DD)
- **Decision:**
- **Why:**
- **Alternatives considered:**
- **Status:** active | superseded by D-NNN
```

---

## D-001: Scope is Java, Python and Go  (2026, before zeroth review)
- **Decision:** study three runtimes. Java gets the ML model, Python gets rule-based worker sizing (ML optional), Go is measured only.
- **Why:** keeps the project doable in ~2 months; Go mostly adapts by itself (GOMAXPROCS follows the CPU limit since Go 1.25), so ML adds little there.
- **Alternatives considered:** Node.js as a fourth runtime (dropped for scope).
- **Status:** active, changed by D-012 (the agent also handles Go; Python gets no ML)

## D-002: Java knob is ZGC `SoftMaxHeapSize` on a stock JDK  (2026)
- **Decision:** set `SoftMaxHeapSize` live with `jcmd`, with `-Xmx` at the resize ceiling. No patched JVM.
- **Why:** the hard heap max can't change at runtime; prior work (Bruno et al., ISMM 2018) needed a modified JVM. A stock JDK keeps the agent usable anywhere.
- **Status:** active

## D-003: ML = per-second prediction + ACI safety bound  (2026, zeroth review)
- **Decision:** gradient-boosted trees predict peak heap need and peak non-heap overhead over the next 30 s from 1 row/s samples. ACI (Gibbs & Candès, 2021) adds a margin targeting a 1% miss rate.
- **Why:** non-heap overhead moves with load, so no fixed ratio is safe; ACI gives a miss-rate guarantee that holds as the workload shifts.
- **Alternatives considered:** per-run surrogate model predicting p99 for each candidate config (~1,300 rows/language). Kept only as evaluation metrics, not training data.
- **Status:** active; what "peak heap need" means is defined by D-020

## D-004: Build our own dataset on the laptop  (2026)
- **Decision:** ~40–50 runs × 6–10 min at 1 sample/s (~128k–168k rows), on a kind cluster on the laptop. Split by run. Release on Zenodo.
- **Why:** public cluster traces (Google Borg, Alibaba) only show container totals at coarse intervals and have no in-runtime metrics or resize events. Laptop keeps cost at zero.
- **Note:** rows within a run are highly correlated; the real sample size is about the number of runs.
- **Status:** active, except the cluster tool: kind is superseded by D-009 (kubeadm), and the run count by D-012

## D-005: Mixed CPU+memory app is evaluation-only  (2026-11)
- **Decision:** train on a CPU-heavy and a memory-heavy app; hold out a mixed app for final evaluation, with no data, tuning or feature choices taken from it.
- **Why:** isolated workloads give results with one clear cause; the held-out app is an honest test of generalisation.
- **Status:** active

## D-006: Feasibility gates before the full sweep  (2026-11)
- **Decision:** knob check → pilot (repeatability within ~10%, learning curve over 5/10/20/40 runs) → full sweep + train → mixed-app test → build agent.
- **Why:** catches a useless knob or noisy measurements in hours instead of after days of collection.
- **Status:** active; the learning-curve points are changed by D-012 (20/30/40/50 Java runs)

## D-007: AWS only for a short validation run  (2026)
- **Decision:** one x86 EC2 instance (e.g. m7i-flex.large), same stack, scaled-down pods, ~5–8 test runs. Test the laptop-trained model without retraining.
- **Why:** shows results aren't laptop artifacts, at low cost.
- **Status:** active, extended by D-011

## D-008: Testbed OS is native Ubuntu, dual-booted on the laptop  (2026-12-14)
- **Decision:** run the testbed on Ubuntu 26.04.1 LTS installed natively next to Windows 11 on the laptop's NVMe (100 GiB ext4 root), not inside WSL2 or a VM.
- **Why:** WSL2 runs Linux inside a Hyper-V VM whose memory Windows grows and reclaims on its own and whose CPUs Windows schedules. That puts an extra layer between a pod's cgroup limits and the real hardware, which is exactly what we measure. Native Linux gives a plain cgroup v2 host and matches the Ubuntu-on-EC2 setup for the AWS run (D-007).
- **Alternatives considered:** WSL2 + kind (simpler, but the VM layer above); a second SSD for Linux (extra cost and delay); shrinking Windows with encryption still on (Windows would free only 34 GB).
- **Note:** to make room, Windows device encryption (BitLocker) on C: was turned off; re-encrypt or wipe before the laptop goes for repair or sale. The cluster tool is a separate decision still to be made: kubeadm is agreed in principle, while D-004, `CLAUDE.md` and `SETUP.md` still say kind. Decided on 2026-12-16 in D-009.
- **Status:** active

## D-009: Testbed cluster is single-node kubeadm on Kubernetes 1.37  (2026-12-16)
- **Decision:** replace kind (D-004) with a single-node kubeadm cluster on the Ubuntu testbed:
  - **Kubernetes 1.37** (1.37.4 when planned), held with `apt-mark hold`. Same version for the AWS run (D-007).
    No upgrades during data collection; a patch update only between campaigns, logged in `LOG.md`.
  - **containerd 2.3 LTS** (2.3.8 when planned) and runc, from the upstream release files, not Ubuntu's package.
  - **systemd cgroup driver:** `SystemdCgroup = true` in containerd's runc options; the kubelet reads the driver from containerd.
  - **Flannel** CNI, pod CIDR `10.244.0.0/16`.
  - **One node, named `omen`**, with the control-plane taint removed so test pods run on it. CPU and memory are
    reserved for the system and Kubernetes, sized from idle usage measured after the install.
  - **CPU manager and memory manager** stay at the default `none` policy.
  - **Swap fully off:** the swap file, any zram device and the `/etc/fstab` entry.
  - **Fixed node address:** API server, etcd and kubelet use a private IP (`10.250.0.1`) on a dummy network
    interface, not the Wi-Fi IP. Flannel uses the same interface.
  - **Config as code:** kubeadm and kubelet config files live in `manifests/cluster/`.
  - **Root steps:** Claude writes them as scripts under `scripts/cluster/`; Mayukh reads each one and runs it with
    sudo; Claude checks the result without sudo. No sudoers rule.
- **Why:**
  - kubeadm runs the real kubelet and containerd on the host, the same stack as the EC2 run. kind runs each node
    inside a container, an extra layer between pod cgroups and the hardware (the same reason as D-008).
  - Kubernetes 1.35 goes into maintenance on 28 Dec 2026 and reaches end of life on 28 Feb 2027, before Review III.
    1.38.0 is due on 16 Dec 2026, too new for a measurement testbed. 1.37 is supported until 28 Oct 2027.
    ([patch releases](https://kubernetes.io/releases/patch-releases/), [1.38 schedule](https://www.kubernetes.dev/resources/release/))
  - containerd's [support matrix](https://containerd.io/releases/) lists 2.3.0+ for Kubernetes 1.37, and the 1.37
    kubelet needs containerd 2.0+. Ubuntu 26.04 ships 2.2.2, a branch upstream stopped supporting on 6 Nov 2026;
    2.3 is supported until 30 Apr 2028 ([dates](https://endoflife.date/containerd)).
  - Kubernetes recommends the systemd driver on cgroup v2 hosts; two cgroup managers on one host can disagree
    under resource pressure ([container runtimes](https://kubernetes.io/docs/setup/production-environment/container-runtimes/)).
  - With one node, all pod traffic stays on the host and no NetworkPolicy is needed, so the lightest CNI adds the
    least background load next to the measured pods.
  - In-place resize does not work with the static CPU manager or static memory manager policy.
  - Swap would turn memory pressure into slow paging instead of an OOM kill, blurring the heap and OOM behaviour
    we measure. 22 GiB is enough without it.
  - kubeadm writes the node IP into the API server certificate, the kubeconfig files and etcd's settings. A new
    DHCP address, or Wi-Fi switched off, would take the cluster down. The dummy interface is always up, and
    nothing outside the laptop needs to reach the cluster.
  - The node name `omen` avoids the capitals in the hostname (`mayukh24-HyperX-OMEN`), which Kubernetes would
    lowercase anyway.
  - Scripts keep a person in the loop for every root change. Day-to-day work (kubectl, reading cgroup files)
    should need no root.
- **Alternatives considered:** kind; k3s (bundles its own runtime and defaults); Kubernetes 1.35, 1.36 or 1.38;
  Ubuntu's containerd 2.2.2; Calico (more components); Cilium (eBPF agent plus operator, much heavier); static CPU
  manager for exclusive cores; Kubernetes LimitedSwap; Wi-Fi IP with a DHCP reservation on the router (home
  network only); a scoped sudoers rule or passwordless sudo (install tools like apt, kubeadm and systemctl make
  any useful rule close to full root).
- **Later, not decided here:** how to get true 1 s data (cAdvisor refreshes on its own housekeeping timer, so a
  1 s scrape alone is not enough); CPU placement across the 8 performance and 8 efficiency cores; how app images
  are built and loaded (avoid Docker Engine, which brings a second containerd).
- **Status:** active

## D-010: Kubelet reservations on the laptop  (2026-12-16)
- **Decision:** `systemReserved` 1 CPU / 4 GiB, `kubeReserved` 0.5 CPU / 512 MiB, hard eviction at
  `memory.available` < 500 MiB (other eviction signals at their defaults). Only the pods' cgroup is capped
  (`enforceNodeAllocatable: [pods]`); the desktop and system services are not.
- **Why:** with no reservations Kubernetes counted 22.6 GiB as allocatable while the desktop used several GiB, and with
  swap off an overcommit ends in OOM kills mid-run. An idle measurement (5 min, browser closed, cluster 13 min old)
  showed about 2.4 GiB and 0.07 cores used outside pods; 4 GiB leaves about 1.5 GiB of headroom for the terminal,
  Remote Control and a host-side load generator. Experiments need only a few GiB, so the headroom costs nothing.
  Raising eviction from 100 MiB to 500 MiB lets the kubelet evict a pod before the kernel OOM killer picks a process.
- **Alternatives considered:** 3 GiB system reservation (less headroom); matching the AWS instance size (see D-011:
  pods see their own limits, not the node's, so node-level matching isn't needed); capping `system.slice` too
  (could OOM-kill the desktop).
- **Note:** CPU reservations only affect scheduling and CPU weights, not a hard cap. CPU placement across the
  performance and efficiency cores is still to be decided.
- **Status:** active

## D-011: An "AWS-size" pod setup is part of the laptop runs  (2026-12-16)
- **Decision:** the laptop runs include at least one setup small enough for the AWS validation instance, for example
  400m→800m CPU and 1→2 GiB, and the AWS run (D-007) repeats exactly those setups. Results are compared as each
  machine's change against its own baseline (for example "p99 fell X%"), not as raw latencies.
  Test pods always have explicit CPU and memory limits; worker counts and similar settings are set explicitly, never
  derived from the host CPU count.
- **Why:** runtimes size themselves from their container's limits, so comparability comes from identical pod sizes and
  resize steps, not from identical machines. The free-tier `m7i-flex.large` has 2 vCPU and 8 GiB, and the cluster's
  own pods request about 0.95 CPU, so roughly 1 CPU is left for test pods: a 1→2 CPU resize won't fit there. Flex
  instances don't guarantee full CPU speed all the time, and the CPU models differ, so raw milliseconds aren't
  comparable. Some code reads the host rather than the container (Python's `os.cpu_count()` is 24 on the laptop and
  2 on AWS).
- **Alternatives considered:** shrinking the laptop to 2 CPU / 8 GiB (cuts the training range and still leaves CPU
  model, core types and virtualisation different).
- **Note:** `m7i-flex.large` is free-tier only for AWS accounts created on or after 15 July 2025
  ([EC2 free tier](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-free-tier-usage.html)); check the account
  date before the AWS run.
- **Status:** active

## D-012: Dataset covers all three runtimes; the agent handles all three, ML for Java only  (2026-12-16)
- **Decision:**
  - Java, Python and Go are all measured and collected for the dataset, whether or not the agent gains much on them.
    The dataset is published openly next to the paper (D-004) so others can build on it.
  - The agent works on all three. Java: ML + ACI sets `SoftMaxHeapSize` (D-002, D-003); the ML is trained on the
    dataset. Python and Go: each runtime's built-in mechanisms only, no ML. Python: Gunicorn worker count with
    `TTIN` / `TTOU`. Go: the runtime's own `GOMAXPROCS` update (Go 1.25+), and `GOMEMLIMIT` through
    `debug.SetMemoryLimit`.
  - ML for Python is kept as future work: named in the paper and the report, not built in this project.
  - **Run counts:** Java about 50 runs (pod sizes × load levels × resize up and down, 3 repeats each); Python and Go
    about 20–25 runs each; about 90–100 runs in total, each 6–10 min at 1 row/s. After the pilot, a model is trained on
    20, 30, 40 and 50 Java runs (a learning curve) to confirm that ~50 is enough; the curve is a figure in the paper.
- **Why:** a public dataset is more useful if it covers more than the one runtime the ML targets. That is also why the
  runs get this much care (native Linux, browser closed): the numbers must be accurate enough for others to use.
  Python and Go are not the main use case, so their built-in knobs are enough there. Java carries the ML, so it gets the
  most runs; Python and Go need enough runs to describe their behaviour in the dataset, not to train a model.
- **Changes:** D-001 said Go is measured only and Python's ML is optional. Go now also gets agent rules, and Python gets
  no ML in this project (future work). D-004's ~40–50 runs becomes the per-runtime counts above, and D-006's learning
  curve over 5/10/20/40 runs becomes 20/30/40/50 Java runs.
- **Status:** active

## D-013: Java runs on JDK 25 LTS, Eclipse Temurin image  (2026-12-16)
- **Decision:** all Java pods use `eclipse-temurin:25.0.5.1_2-jdk-noble`, pinned by digest. It is the full JDK, not the
  JRE, because the agent needs `jcmd` inside the container. No version change during data collection.
- **Why:** JDK 25 is the current long-term-support release. Since JDK 24, ZGC has only its generational mode, so there
  is one ZGC to study and no mode flag to explain. Temurin is an unmodified OpenJDK build, which D-002 asks for.
  The heap knob was checked on this exact image on 2026-12-16 (LOG.md).
- **Alternatives considered:** JDK 21 LTS (older; generational ZGC is optional there and off by default); JDK 28 (adds
  opt-in adaptive heap sizing for ZGC, JEP 546; not a long-term-support release, and it would mix a second controller
  with our knob). JEP 546 is related work to cover in the paper.
- **Status:** active

## D-014: Python runs on Python 3.14 and Gunicorn 27.0.1; worker count stays the knob  (2026-12-16)
- **Decision:** all Python pods use `python:3.14.11-slim-trixie`, pinned by digest, and `gunicorn==27.0.1`, pinned by
  hash. It is the standard Python build (with the GIL). No version change during data collection. The knob check passed, so
  the agent changes the worker count with `TTIN` / `TTOU` as planned (D-012).
- **Why:** Python 3.14 gets normal bug fixes until October 2027, past the end of the project. 3.15 came out in October
  2026; its extra age gives 3.14 better-tested libraries for the test apps. Gunicorn 27.0.1 is the newest release
  (12 Nov 2026), and the breaking change in 27.0.0 only rejects some unusual request headers. The check on 2026-12-16 ran on
  exactly these versions (LOG.md).
- **Alternatives considered:** Python 3.15 (newest, about two months old); Python 3.13 (security fixes only since
  October 2026); the free-threaded Python build (threads could then use several CPUs in one process, which would remove
  the need for the knob we study); Gunicorn's own control tool `gunicornc` (since 25.1; can also add and remove workers, but
  signals work on every Gunicorn version and need no extra socket).
- **Not decided here:** Gunicorn's worker type for the test apps (the check used the default, `sync`), and how the app images
  are built (the check installed Gunicorn when the pod started).
- **Status:** active

## D-015: Go runs on Go 1.27; `GOMAXPROCS` is left to Go, the memory limit is the knob  (2026-12-16)
- **Decision:** all Go apps are built with Go 1.27.5 (`golang:1.27.5-trixie`, pinned by digest) and have `go 1.27` in
  their `go.mod`. No version change during data collection. The knob check passed, so the plan in D-012 stands:
  - **CPU:** the agent does nothing. Go changes `GOMAXPROCS` itself. Our pods and apps must never set `GOMAXPROCS`,
    because that switches the automatic update off.
  - **Memory:** the agent sets the limit through a small hook inside the app that calls `debug.SetMemoryLimit`.
- **Why:** 1.27 (Aug 2026) is the current release. Go supports a release until two newer ones are out
  ([policy](https://go.dev/doc/devel/release)), and new ones come about every six months, so 1.27 should be supported until
  about August 2027, past the end of the project. 1.26 would lose support when 1.28 comes out, around February 2027. The
  `go` line matters because Go only follows the pod's CPU limit if it says 1.25 or newer
  ([docs](https://pkg.go.dev/runtime#GOMAXPROCS)). Go doesn't read the pod's memory limit at all; a
  [proposal](https://github.com/golang/go/issues/75164) to do so is still open. The check on 2026-12-16 ran on exactly this version (LOG.md).
- **Alternatives considered:** Go 1.26 (see above); waiting for 1.28 (not out yet); the `automemlimit` library (sets the limit from
  the pod's memory, but it would be a second controller next to our agent).
- **Not decided here:** `GOGC`. With the default (`GOGC=100`) Go collects when the heap has doubled, so it may leave new memory
  unused however high the limit is. With `GOGC=off` the memory limit alone decides, like `SoftMaxHeapSize` in Java, but a limit
  set too high then gets the pod killed. To be decided before the Go rule is written (CHECKLIST phase 7).
- **Status:** active

## D-016: Monitoring is Prometheus, our own cAdvisor and node-exporter at 1 s, plus a raw cgroup sampler  (2026-12-16)
- **Decision:**
  - **Tools:** Prometheus 3.13.7 (long-term support), cAdvisor 0.61.1 and node-exporter 1.13.1, all pinned by digest, in their own
    namespace `monitoring`. Grafana 13.3.3 draws the live dashboard. No version change during data collection.
  - **Install:** plain manifests in `manifests/monitoring/`, installed with `kubectl apply -k`. No Helm, no operator.
  - **True 1 s samples:** Prometheus scrapes every 1 s. cAdvisor reads the cgroup files every 0.5 s
    (`--housekeeping_interval=500ms`), with its random waiting (`--jitter_factor=0`) and its slowing down for quiet containers
    (`--allow_dynamic_housekeeping=false`) switched off.
  - **Raw cgroup sampler** (`scripts/monitoring/cgroup_sampler.py`) runs next to Prometheus in every run. It is the reference, and the
    only source of `shmem`, where ZGC's heap is counted: cAdvisor doesn't report it.
  - **No CPU limits** on the monitoring pods, only memory limits (about 2.6 GiB in total).
- **Why:**
  - The cAdvisor inside the kubelet isn't enough. Asked once a second for a minute, it gave 5 different readings, 10 to 18 s apart.
  - cAdvisor's defaults aren't enough either: it stretches every wait by a random 0 to 100% (`jitter_factor`, in its source code but not
    on its options page), so "1 s" really means 1 to 2 s. At 0.5 s without jitter, every 1 s scrape finds a new reading.
  - The check on 2026-12-16 (LOG.md): over 10 minutes with 4 resizes no second was missing, readings were at most 0.5 s old, and CPU and
    memory agreed with the kernel's files within 0.5% (windows with real load, or above 50 MiB). All four pods together used 0.07 CPUs.
  - These are the standard tools for Kubernetes, so others can repeat our setup. Plain manifests keep every setting visible and leave out
    what we don't need (alerting, operator, kube-state-metrics).
  - A CPU limit could pause a monitoring pod in the middle of a reading, and the sample would come late.
- **Alternatives considered:** the kubelet's own cAdvisor with a shorter interval (changes the kubelet, which also uses these readings to
  decide on resizes and evictions); the `kube-prometheus-stack` Helm chart (many more parts); only the raw sampler (accurate, but our own
  tool, with no dashboard); Prometheus 3.17 (newest, but supported for about 6 weeks; 3.13 for a year, to about July 2027).
- **Not decided here:** on which cores the monitoring runs (CHECKLIST phase 3); whether Grafana stays off during measured runs; which of
  the two sources fills each column of the dataset.
- **Status:** active

## D-017: The load generator is wrk2 with small fixes, run on the laptop itself  (2026-12-16)
- **Decision:**
  - **Tool:** wrk2, built from the newest commit of the [official version](https://github.com/giltene/wrk2) (`44a94c1`, 2019) plus the patch
    files in `scripts/loadgen/patches/`. `scripts/loadgen/build.sh` builds it in a throwaway pod and puts it in `~/.local/bin`.
  - **Where:** directly on the laptop, not in a pod, held on efficiency cores 16 to 19 with `taskset`, one thread.
  - **How:** always through `scripts/loadgen/load.sh`, which also saves one line per request and one row per second.
- **Why wrk2:**
  - It sends at a fixed rate and counts each request's latency from the moment it was *due*. If the app stalls, the requests that had to wait
    count as slow. A tool that counts from the moment of sending misses them (called coordinated omission). In our check, after a 1 s
    freeze, the p99 is 705 to 707 ms with this correction and under 1 ms without it.
  - It keeps a fixed number of connections. Tools that open more when the app gets slow would change the app's memory, which we measure.
- **Why the patches:**
  - `0000`: a one-character build fix. Without it wrk2 stops at start when built with a current linker.
  - `0001`: when a send is slightly overdue, wrk2 can sleep for up to 1 s instead of sending. Known bug
    ([#158](https://github.com/giltene/wrk2/pull/158), not merged). We confirmed it by reading the code, not by reproducing it.
  - `0002`: wrk2 starts its connections 5 ms apart whatever the rate, so requests come in clumps
    ([#100](https://github.com/giltene/wrk2/pull/100), same idea). At 100 requests/s the longest gap went from 57 ms to 12 ms (10 ms is perfectly even).
  - `0003`: ours. wrk2 prints one summary at the end, but we resize in the middle of a run and need latency for every second. The patch adds
    a log with each request's due, sent and answered time, kept in memory and written at the end.
  - `0004` (added 2026-12-17): ours. When the app closes a connection after each answer, as Gunicorn's `sync` workers do, wrk2 reconnected at once but sent
    on it only when the next request was due, up to connections ÷ rate later. A `sync` worker that takes such a connection waits on it while requests that are
    already due queue behind it. This made Gunicorn's first worker answer in about 131 ms instead of about 10 ms (CHECKLIST phase 4). The patch opens the new connection
    when the request is due, as a proxy in front of Gunicorn would. With it the median was 9.2 ms instead of 132.3 ms in the
    [cloud check](../experiments/results/2026-12-17_gunicorn-wait/meta.md). Java and Go keep connections open, so it changes nothing for them.
    `wrk2 -v` shows `4.0.0-44a94c1+resize-agent.3`.
- **Why on the laptop and not in a pod:** it stays outside the pods' CPU and memory budget (D-010 left room for it), holding it on chosen cores is one
  command, and the results go straight to a file. The efficiency cores leave the faster cores to the app. In our check, holding it there made no
  measurable difference (4 of 24 CPUs busy); it is a precaution for bigger runs.
- **Checked** on 2026-12-16 (LOG.md): rate within 0.03% from 100 to 5,000 requests/s in both runs, p99 within 1% of the arithmetic, 0.06 CPUs at 1,000 requests/s.
  A busy pod next to it keeps its full CPU time. It does as much work as without wrk2 (0.09% less) only if the processor speed is capped; with turbo
  free it does 5.4% less.
- **Limits:** wrk2's timer works in whole milliseconds, so even an instant answer reads as about 1 ms (p99 up to 2 ms). Differences smaller than that can't be
  trusted. If the app can't keep up, wrk2 falls behind the rate, because each connection waits for its answer; the per-second file shows it (`sent` below `due`).
- **Alternatives considered:** k6 (named in SETUP.md until now) and Vegeta (both can add connections or workers when the app slows down); the wrk2
  copy in [DeathStarBench](https://github.com/delimitrou/DeathStarBench) (can write latencies to a file, but without the time of each request);
  wrk2 in a pod.
- **Not decided here:** the number of connections and the rates for each test app; the processor speed limit for measured runs (CHECKLIST phase 3).
  Not tried yet with Gunicorn, whose default workers close the connection after every answer.
- **Status:** active

## D-018: Measured runs use a processor speed limit of 65%  (2026-12-16)
- **Decision:** before every measured run on the laptop, `max_perf_pct` is set to 65 (the performance cores then run at 3.3 GHz). Between campaigns it goes back to 100. It
  needs sudo and is lost at a reboot, so the run driver must check the value and refuse to start if it is wrong. Power profile: `performance`, as now.
- **Why:** without a limit, the speed of a pod depends on what else is running. A pod with 4 busy CPUs did 5.4% less work as soon as wrk2 ran next to it (D-017), although it got the
  same CPU time. That would look like an effect of a resize. We want the highest limit at which this doesn't happen.
- **How chosen:** six values, with the pod alone, next to wrk2, and next to wrk2 plus 8 more busy CPUs. To pass, its work had to stay within 1%. With 12 busy CPUs
  the clock ended at about 3.4 GHz for every limit from 70 to 85, so any limit above that can't be held. In the 10-minute test 70 lost 1.8%, 65 lost 0.3%.
  Heat plays no part: 59 °C at most. The likely reason is a limit on the processor's power, which we didn't measure.
- **Price:** about 28% less work than at full speed. Acceptable, because we compare runs with each other and not with other machines (D-011).
- **Alternatives considered:** 70 (only just too high; fine with 4 busy CPUs, not with 12); 60 (also steady, but slower for nothing); switching turbo off (the processor's normal speed is
  2.2 GHz, much slower); no limit and more repeats (the effect isn't random noise, so repeats don't remove it).
- **On AWS** we probably can't set this. There we rely on repeats, with the baseline measured right next to each run (D-011).
- **Limits:** tested with up to 12 busy CPUs. The limit is a percentage, and CPUs 8 to 11 are allowed 5.2 GHz where the other performance cores are allowed 5.0, so they stay about 4% faster:
  pods that are compared should run on the same cores (CHECKLIST phase 3).
- **Status:** active

## D-019: Go for the Java part: the heap limit changes both memory and latency  (2026-12-16)
- **Decision:** the first gate (D-006) is passed for Java. `SoftMaxHeapSize` stays the knob (D-002), and the pilot can be prepared.
- **The question:** under load, does changing the heap limit change p99 latency or memory by more than the variation from run to run? If not, an agent that sets it would be useless.
- **The rule, fixed and committed (`acf0141`) before the run:** compare 512 with 1536 MiB. A difference counts if it has the same sign in all four rounds and its average is at least 3 times
  the variation between rounds. For p99 it must also be more than 2 ms, the smallest difference wrk2 can show (D-017). p99 may change at either load, memory has to change at both.
- **What we found** ([results](../experiments/results/2026-12-16_java-knob-under-load/summary.md)), in a pod with 2 CPUs and 2 GiB and an app with 300 MiB of live data:
  - **Memory:** about 970 MiB less at 512 than at 1536 MiB, at both loads, about 90 times the variation.
  - **p99 at 600 requests/s** (1.3 to 1.4 of 2 CPUs used): 8.05 ms at 512 against 3.95 ms at 1536 MiB, 6 times the variation.
  - **p99 at 300 requests/s** (about 0.7 CPUs used): no difference (4.05 and 4.00 ms).
  - **768 and 1024 MiB were as fast as 1536** (3.99, 3.97 and 3.95 ms at 600 requests/s). 768 needs about 745 MiB less memory.
- **Why p99 changes:** with a small heap Java has to clean up more often (12.5 times a second against 0.65), which costs about 0.13 CPUs more. The pod then runs out of its 2 CPUs for moments and
  the kernel makes it wait. At 512 MiB, 94% of the requests slower than 6 ms came in seconds with such a wait; in the other seconds p99 was 4.02 ms, almost as at 1536 MiB.
- **What it means for the project:**
  - There is a limit above which more heap brings nothing and below which latency suffers, here somewhere between 512 and 768 MiB. The agent's job is to find it.
  - Java's default of 25% would be too small for this app at the higher load, and the fixed 75% rule wastes memory. Both are baselines (CLAUDE.md), so the comparison makes sense.
  - CPU and heap belong together: the cost of a small heap shows only when the CPU is short. Throttling has to be recorded in every run.
  - **Open:** ZGC fills the heap up to its limit, so the highest heap use follows the limit (about 460 and 1,440 MiB with the same app and load). "Peak heap need" (D-003) therefore needs a
    definition that doesn't depend on the limit in force. To be decided before the data collection (CHECKLIST phase 8).
- **Limits:** one small test app, one amount of live data, one pod size. `ZUncommitDelay` was 10 s instead of 300 s. The size of the p99 difference is uncertain (2.3 to 5.2 ms over the rounds). Most of
  the variation is at 512 MiB itself (6.17 to 9.16 ms); judged by that alone, the difference is still about 3 times the variation.
- **Status:** active

## D-020: Java's "heap need" is worked out from the data in use, the garbage rate and the CPU left free  (2026-12-17)
- **Decision:** the label the Java ML learns (D-003) is defined as
  `heap need = L × (1 + g × k ÷ (x × S))`, and the heap limit that goes with it is heap need ÷ 0.9.
  - **L**, data in use (MiB): what ZGC found alive, from its log (old generation at the last major collection + young generation at the current one).
  - **g**, garbage rate (MiB/s): how fast the young generation fills between two collections, from the same log.
  - **S**, CPU left free (CPUs): the pod's CPU limit minus the app's own CPU use (the pod's CPU use minus the CPU of ZGC's threads).
  - **k = 29.6 µs** of CPU per MiB of data in use, per collection, measured on this laptop at speed 65 with JDK 25. **x = 3.5%**.
  - The label for a second is the highest heap need over the next 30 s; the safety margin still comes from ACI. Everything else in D-003 stands.
- **Why:** the highest heap use follows the limit in force (D-019). We need the smallest heap that keeps the app fast. A collection costs CPU in proportion to the data in use, and it can only use
  the CPU the app leaves free. So the heap must hold enough garbage that collections are rare enough for that CPU. All four inputs stay the same whatever heap limit is set.
- **How chosen** (three runs on 2026-12-17, 12 versions of a test app, 600 requests/s, seven heap limits each, two rounds; LOG.md):
  1. [First run](../experiments/results/2026-12-17_java-heap-need/summary.md): the rule and both formulas fixed before. Formula 1 (fixed time between collections) failed; formula 2 (measured CPU per collection) passed, but its
     answer followed the limit in force. Formula 3 (CPU cost from the data in use, all CPUs of the pod) found [afterwards](../experiments/results/2026-12-17_java-heap-need/after_the_run.md).
  2. [Confirmation run](../experiments/results/2026-12-17_java-heap-need-confirm/summary.md): formula 3 with its numbers fixed was 0.6 and 0.7% above the allowed maximum for 2 of 4 new versions: not confirmed. Looking at both runs
     [afterwards](../experiments/results/2026-12-17_java-heap-need-confirm/after_the_run.md) gave a slightly higher x for formula 3 and the variant with the CPU left free (this decision).
  3. [Deciding run](../experiments/results/2026-12-17_java-heap-need-decide/summary.md): all three candidates fixed before the run, four new versions, two rules (right, and steady across heap limits within 25%). **Only this variant passed both
     for all four.** Formula 3 gave too little heap for the version with 400 MiB of data, more garbage and 1.75 CPUs (998 MiB where 1024 was still slow). Formula 2 wasn't steady
     (for example 713 to 1,402 MiB for one version).
- **Alternatives considered:** the highest heap use (D-019); formulas 1, 2 and 3 above; picking the sweet spot by trying limits while the app runs (too slow, and the load changes).
- **Limits:**
  - One small test app, one request rate, one laptop. The sweet spots are only known to the nearest limit tried (64 to 128 MiB apart).
  - k depends on the processor and the JDK: measure it again on AWS (CHECKLIST).
  - When the app uses nearly all of its CPU, S goes towards 0 and the need grows without end. The feature pipeline needs a rule for that (CHECKLIST).
  - The variant was found after the confirmation run; it then passed once, on four versions it hadn't seen. The held-out mixed app (D-005) is the real test.
- **Status:** the formula is superseded by D-026 (what "heap need" means stays)

## D-021: Test apps: a keyword finder and a session store in each language, built inside the pod from pinned official images  (2026-12-17)
- **Decision:**
  - **Apps** (CHECKLIST phase 4, D-005): a CPU-heavy **keyword finder** (`/keywords`: split a document into words, count and score them, answer with the 10 best)
    and a memory-heavy **session store** (`/sessions`: save a new session, read a few saved ones; sessions expire after a set time, so the data in use follows the load).
    The same two apps in Java, Python and Go, in `apps/` ([README](../apps/README.md)).
  - **Web stacks**, the usual one for each language (Mayukh chose "usual frameworks" on 2026-12-17): Spring Boot 4.2.1 (Spring MVC on Tomcat), Flask 3.1.3 on
    Gunicorn 27.0.1 with `sync` workers, Go's standard `net/http`.
  - **Same data and answers:** all three make their documents and sessions from the same random numbers (SplitMix64, same seeds), so the same request gets the same
    answer in every language. Every setting comes from `APP_ARGS` and must be given; nothing is left to a default.
  - **No images of our own:** the pod gets the source through a ConfigMap and an init container builds it before the app starts, from pinned official images
    (by digest): `maven:3.9.16-eclipse-temurin-25-noble` for Java, the Python image with `pip install --require-hashes --only-binary=:all:`, the Go image with
    `go build -trimpath`. The app itself runs on the image of D-013, D-014 or D-015. Maven's downloads and Go's build cache are kept on the laptop in
    `/var/cache/resize-agent` (a `hostPath` volume), so only the first build downloads. Python's wheels too, since 2026-12-18, after a Wi-Fi switch broke the pods'
    DNS during the pilot (LOG 2026-12-18): runs then need no internet at all. The build prints the SHA-256 of the jar or binary, and the driver saves the build log with the run.
- **Why these apps:** each has one clear cause (CPU for one, memory for the other), so a resize of that resource should matter. The session store's data in use
  changes over the next 30 s whenever the load changes, which gives the Java ML something real to predict (D-003, D-020). They do the kind of work real services do
  (a ranking endpoint, an in-process session cache), not loops that only burn CPU.
- **Why build in the pod:** no registry and no Docker on the laptop (D-009 asked to avoid a second containerd), and no import step after every change. What runs is exactly
  the source in the commit the run names: the jar is reproducible (fixed build timestamp) and was byte for byte the same built inside and outside the Maven image,
  and Python's packages are pinned by hash. The build happens before the run starts, so it doesn't touch the measurements.
- **Checked** in the cloud sandbox on 2026-12-17: the three versions of each app gave the same answer for 1000 of 1000 requests
  ([check](../experiments/results/2026-12-17_test-apps-same-answers/meta.md)). On the laptop on 2026-12-17/18, all twelve smoke tries (`--try`) ran with status ok, and the jar and the Go binary
  had the same SHA-256 there as in the cloud (LOG 2026-12-17).
- **Alternatives considered:** images built with Docker, `nerdctl` + BuildKit or `buildah` and imported into containerd (an extra tool, and an import after every change);
  Jib or `ko` (they push to a registry); plain servers (the JDK's built-in HTTP server, plain WSGI on Gunicorn: nothing to download, but Java's non-heap memory
  stays almost flat, and that is what the ML's second target predicts); `gthread` workers for Gunicorn (a kept-open connection stays on one worker, which defeats `TTIN`, LOG 2026-12-17).
- **Limits:** the init container counts towards the pod's size (Guaranteed QoS needs requests = limits in every container), so the build uses the pod's CPUs and the
  first build takes longer on a small pod. The cache folder is written by root from inside the pods. The per-request CPU differs between languages, so the request
  rate is set per runtime (`scripts/run/configs/smoke-*.toml`, from the laptop tries at speed 65).
- **Status:** active

## D-022: The held-out mixed app is a product search with a result cache  (2026-12-18)
- **Decision:** the mixed CPU + memory app of D-005 is `search` in `apps/` ([README](../apps/README.md)), in Java, Python and Go like the training apps. At start it makes a catalogue of
  products (titles of words). Each request is one of `queries` searches of 2 or 3 words, popular ones far more often (the smaller of two random draws). A cached answer costs almost nothing.
  Otherwise the app scans the whole catalogue, keeps the 10 best products and caches the answer with a page of `result_kib` KiB for `ttl_s` seconds.
  First settings: `items=20000 words=12 vocab=50000 queries=10000 result_kib=64 ttl_s=60`.
- **Why this app:** it needs CPU and memory at once, and they are linked: more load fills the cache (more memory) and makes hits more likely (less CPU per request). Neither training app
  behaves like that, so it tests whether the ML and the agent generalise. Search with a result cache is a common real service. Same answers in all three languages, as for the training apps.
- **How the settings were chosen without looking at the app:** `queries` from the arithmetic of the popularity draw alone (no run): with 10,000 searches, the expected hit rate goes from about
  17% to 72% between 3,000 and 30,000 requests per `ttl_s` (50 to 500 requests/s for 60 s), so the cache matters across the loads we use. With 100,000 searches it would stay under 17%.
- **Held-out rules:** only correctness and the run driver's pass/fail checks are looked at. Its per-second numbers are not looked at, and it is not tuned on, until the final evaluation (phase 10). Its
  request rate for the evaluation is set then by the same rule as the training apps' (about two thirds of the pod's CPUs). The smoke configs' rates are guesses made without its numbers.
- **Checked** in the cloud on 2026-12-18: [1000 of 1000 same answers](../experiments/results/2026-12-18_search-same-answers/meta.md) in Java, Python and Go, and cached answers expire after `ttl_s`.
- **Alternatives considered:** the two training apps' work in one request (both effects, but simply added up); a service that keeps a growing list of results (memory only grows).
- **Status:** active

## D-023: Test pods get performance cores to themselves; a run hygiene list the driver enforces  (2026-12-18)
- **Decision (cores):** the app is held with `taskset` on CPUs 0, 2, 4 and 6, one thread of each of performance cores 0 to 3 (0 and 2 for "AWS-size" pods). Everything
  else is kept off those four cores, their twin threads 1, 3, 5 and 7 included: system services, the desktop and our own programs (Claude, the samplers, wrk2), and the
  burstable and best-effort pods (monitoring, Kubernetes' own pods) may only use CPUs 8 to 23 (`systemctl set-property --runtime <slice> AllowedCPUs=8-23`).
  Test pods are Guaranteed pods, which sit directly under `kubepods.slice` and are not limited. wrk2 stays on 16 to 19 (D-017). Nothing of ours runs on 8 to 11
  on purpose: they are about 4% faster (D-018), and compared runs use the same cores.
- **Decision (run hygiene):** before every measured run the driver checks, and refuses to start otherwise: speed limit 65 and power profile `performance` (D-018), on the charger,
  the app's cores and their twins set aside as above, no browser open, no software update running and the apt timers stopped and snaps held, no automatic suspend on the
  charger, no other pod in `default`. meta.md records what was checked. Runs in a row go through `scripts/run/campaign.py` with 60 s between them. The Remote Control
  session that starts a campaign stays idle while it runs. The root steps are `scripts/cluster/08-measured-runs.sh`, once after each boot; they last until the next reboot.
- **Why:** Linux puts a waking task on a free performance core first. A task on the twin thread of the app's core shares that core with the app and slows it, so without
  this the app's speed would depend on whatever else happened to run, which a resize experiment would read as an effect. Moving the rest off is cheaper than reserving
  cores in Kubernetes: the kubelet's static CPU manager can't be used with in-place resize (D-009). The others need about 0.3 CPUs when idle (LOG 2026-12-16), and they keep 16.
- **Checked** on 2026-12-18 (read-only, through Remote Control): CPUs n and n+1 are twins for n = 0, 2, ..., 14; 16 to 23 are single efficiency cores. After the commands, the
  five groups above show `cpuset.cpus.effective` 8-23, Firefox too, and CPUs 0 to 7 were 99.4 to 100% idle over 5 s.
- **Alternatives considered:** `taskset` alone, as in the smoke runs (other tasks can still land on the app's cores and twins); `isolcpus` at boot (needs a kernel option and a
  reboot, and the kernel then stops balancing the app's own threads across its cores); the static CPU manager (no in-place resize).
- **Limits:** the kernel's own per-CPU work and interrupts still run on CPUs 0 to 7. The pilot (CHECKLIST phase 5) shows whether what is left is small enough.
- **Added on the pilot day** (LOG 2026-12-18): the laptop sampler records the charger every second, and a run with any measured second on battery fails its checks (the power went off
  twice during the pilot). Campaigns started after a power cut wait for 2 minutes of unbroken mains power.
- **Status:** active

## D-024: Pilot: go for the dataset after a re-run; Python's session store gets 5 repeats  (2026-12-18)
- **Decision:** by the rule fixed before the pilot, 69 of 72 checks repeat within 10% and 3 don't, so its verdict is "not yet". Mayukh chose (19:19 IST) to fix the 3 misses rather
  than skip them or go on with them written down. The two session store setups that missed (Python, Go) run again, 3 repeats each, with two changes fixed before the re-run in
  `scripts/checks/pilot/rerun.py` (configs `pilot2-sessions-*.toml`, list `scripts/run/campaigns/pilot-rerun.txt`):
  1. Each size is held 160 s instead of 100, and after a resize the stretch starts 80 s later (a session lives 60 s, plus 20 s), so it is measured once the sessions have turned
     over. Reason: the two Python misses fall in the minute after a worker change, while the memory is still moving (below).
  2. CPU used also repeats if the repeats differ by at most 0.02 CPUs, as latency already does within 1 ms. Reason: 0.02 CPUs is 1% of the pod's 2 CPUs and a twentieth of the
     smallest CPU change any run makes (0.4 CPUs at AWS size); a percentage alone is too strict for an app that uses 0.08 CPUs.
  The other four setups passed under the pilot's own rule and are not re-run. The pilot is GO if all 24 re-run checks repeat and all 6 runs are ok.
- **Re-run result** (19:22 to 21:44 IST, with a power cut and a reboot in between; [re-run summary](../experiments/results/2026-12-18_pilot/rerun.md)): all 6 runs ok
  (one more set aside for the power cut and redone). **Go's session store: 12 of 12 repeat.** **Python's session store: 10 of 12.** Both of its first misses now repeat
  (memory after the increase 6.6%, p99 after the decrease 5.1%), but two other checks missed: p99 before the resize (11.73 to 13.19 ms, 11.7%, 1.46 ms) and CPU after the
  increase (0.250 to 0.298 CPUs, 17.1%, one repeat lower through the whole stretch). The whole pilot: 70 of 72. Because Python's misses moved to other checks when the first
  ones were fixed, they look like this app's own run-to-run variation rather than one cause; repeating it until it passes is ruled out.
- **Go (Mayukh chose on a card, 2026-12-18 21:58 IST):** go to the dataset (CHECKLIST phase 8) with the setup of D-023 and the re-run's measuring rules. Python's session
  store spread (up to 17.1% between repeats, in different checks each time) is a limit of the data, and the dataset runs each Python session store setup **5 times instead of 3**,
  so its averages and confidence intervals are tighter. The alternative, looking for the cause in Python first, could take hours with no fix guaranteed.
- **What the pilot ran** (15:08 to 19:03 IST, LOG 2026-12-18): keyword finder and session store in Java, Python and Go, 3 repeats each in rotation, 2 → 3 → 2 CPUs and GiB,
  90 s warmup and 300 s measured; the 6 "AWS-size" setups once each; one k run per Java app. All the runs it needed came out ok
  ([summary](../experiments/results/2026-12-18_pilot/summary.md), [looked at afterwards](../experiments/results/2026-12-18_pilot/after_the_run.md)).
- **What the pilot showed:** every keyword finder cell repeats within 2% in all three languages (CPU, memory, median and p99, before and after each resize). That app keeps two thirds of its CPUs
  busy, so it is the one the laptop's noise would show in first. Java's session store repeats within 7.8%. The misses are all in the session store:
  - Python, memory after the increase: 749 to 850 MiB (12.6%). The memory climbs through the whole stretch while the new worker fills its own store, so its mean depends on how
    the requests spread over the workers.
  - Python, p99 after the decrease: 11.68 to 13.25 ms (12.6%, 1.57 ms), while the two remaining workers grow again.
  - Go, CPU before the resize: 0.074 to 0.085 CPUs (13.2%), 0.011 CPUs in all, one repeat lower for the whole stretch; cause not found.
  The first two come from how the app and Gunicorn behave after a worker change, not from the laptop.
- **"AWS-size" rates confirmed:** the keyword finder kept 63% (Java, 55 requests/s), 64% (Python, 35) and 64% (Go, 100) of its CPUs busy; the rule asked for 55 to 75%.
- **k of D-020:** by the rule fixed before (keep 29.6 µs if within 15%), it doesn't hold for the study's Java apps. The rule's number, 138.4 µs, is not taken: it comes from heap limits
  at which ZGC ran nonstop and the keyword finder used its whole 2 CPUs (p99 about 49 ms against 5.4), so it measures the CPU ZGC could get, not what a cleanup costs. At the other
  steps a cleanup cost about 53 µs per MiB of data in use in the keyword finder and 22 µs in the session store (found afterwards). D-020 stays as it is for now and is looked at
  again before the Java labels are made (CHECKLIST phase 8). The dataset doesn't wait for it: every Java run keeps its inputs (data in use, garbage rate, CPU left free) per second
  in `run.csv` and the full GC log, so the labels are worked out afterwards.
- **Alternatives considered:** go to the dataset with the 3 misses written down as limits (my recommendation on the card); drop the 3 checks (rejected: removing checks after
  seeing them fail is cherry-picking); look deeper into the session store before any dataset run (puts the 19 to 20 Dec dataset date at risk).
- **Limits:** three repeats per setup at one load and one pod size. The fix for Python rests on an explanation that fits the numbers but wasn't tested on its own. In the study,
  a difference smaller than about 17% in Python's session store (CPU, memory or p99) can be run-to-run variation.
- **Status:** active

## D-025: Dataset runs come in two kinds, steady and changing load; changing loads are extra wrk2 runs on top of a base  (2026-12-20)
- **Decision (Mayukh, 01:56 to 02:09 IST):** every runtime gets two kinds of runs, and both go into the public dataset (D-012):
  1. **Steady load + resize** (the study, CHECKLIST phase 6): does the runtime use the new CPUs and memory, and does latency improve? The load stays the same
     before and after the resize, so a change comes from the resize alone (as in the pilot).
  2. **Changing load + resize** (the dataset for the ML, phase 8): the Java ML is trained on these. Python and Go get them too: ML for Python is future
     work (D-012), and others may use Go's.
  The nights are kept to one kind each. **Night 1 (20 Dec) = steady, all three runtimes**, 60 runs, about 11 h (`scripts/run/campaigns/steady-night1.txt`).
  The changing-load runs follow on a later night (`scripts/run/campaigns/changing-night1.txt`, 90 runs with the AWS-size ones, about 16 h; see below).
- **Steady runs:** per runtime and app, four setups: (1) normal size at the pilot's rate with the knob following each resize, (2) the same with the knob left alone
  (the "no change" baseline: what the runtime does by itself; the study's main question), (3) normal size at half the pilot's rate, knob following, (4) AWS size
  (D-011), knob following. Night 1 runs 1, 2 and 4 (Mayukh, 02:26 IST); 3 follows on another day (`steady-half.txt`, 20 runs). 2 -> 3 -> 2 CPUs and GiB at 160 and 320 s
  (AWS size 400m -> 800m -> 400m, 1 -> 2 -> 1 GiB), 90 s warmup and 480 s measured as in the pilot re-run, knob following each resize as in the pilot. 3 repeats,
  Python's session store 5 (D-024): 80 runs in all, 60 of them on night 1.
- **Changing loads:** wrk2 sends one steady rate, so a run has a base wrk2 at R/3 for the whole run and one more wrk2 for each load step on top (`[[load.step]]`,
  `scripts/run/README.md`), giving levels R/3, 2/3 R, R and 1.2 R, where R is the pilot's rate. Three patterns (`scripts/run/make_changing.py`): steps (held 30 to
  50 s), spikes (10 s to 1.2 R, 20 s dips to R/3) and waves (a staircase up and down, 120 s a wave); load changes stay 10 s or more away from the resizes.
  Same resizes as the steady runs, at normal size and at AWS size (added 2026-12-21: the ML is tested at AWS size, so it also trains there; R is then
  the AWS-size rate of `steady-*-aws.toml`). No knob-left-alone runs here. The same pattern in every repeat, so repeats can be compared.
  List (2026-12-21): 2 rounds of 36 (18 setups x 2 sizes) = 72 runs, then Python's session store rounds 3 to 5 = 90 runs, most important first, so the
  campaign can stop after any round (stop file) and go on another night.
- **Why:** with a steady load the next 30 s look like the last 30 s, so the ML would have nothing to predict (CHECKLIST phase 8). Extra wrk2 runs leave wrk2
  itself as checked in D-017; a patch that changes its rate during a run would need that check again. The highest level, 1.2 R, keeps the keyword finder at
  about 80% of 2 CPUs (pilot: 1.32 CPUs at R), and the session store's memory well inside 2 GiB (pilot peaks at R: Java 1053 MiB, Python 961, Go 1188).
- **Checked** (local test in the cloud container, wrk2 resize-agent.3 against a small test server, 2026-12-20): base 100 requests/s with three overlapping steps;
  44 of 50 seconds matched the plan exactly; a step's first second was 1 to 4% short and its last 4 to 9% over: a wrk2 takes about 50 ms to start
  ([local test](../experiments/results/2026-12-20_load-steps-local/meta.md)).
  The real rate is in run.csv (`req_due`) either way.
- **Ran** 2026-12-21: 90 of 90 ok ([summary](../experiments/results/2026-12-21_changing/summary.md)). One run (`ch-sessions-python-steps-aws-r2`) failed the charger
  check fixed before (D-023) in a power cut and was repeated as r2b the same evening. Mayukh chose to leave the failed run out of the dataset (it failed a check
  set beforehand, not on its numbers); it stays in the git history (51a9c30).
- **Limits:** a step's first and last second are a little off, as above. The steady list resizes CPU and memory together; the study plan (phase 6) may add
  CPU-only and memory-only resizes. Java needs about 50 runs (D-012): 24 steady plus 24 changing-load runs (12 normal size, 12 AWS size) = 48.
- **Status:** active

## D-026: The heap need formula gets a fixed cost per cleanup and ZGC's real starting point  (2026-12-31)
- **Decision:** the label of the Java ML is still the heap need of D-020 (the smallest heap that keeps the app fast), but its formula changes:
  `heap need = L + g × (C0 + C1 × L) ÷ (x × S)` and `heap limit = (heap need + 31.7 MiB) ÷ (1 − 0.0496)`, with L, g and S as in D-020,
  C0 = 2.08 ms of CPU per cleanup, C1 = 19.1 µs per MiB of data in use, x = 2.93%. In code: `ml/heap_need.py`.
- **Why:** D-020's formula gave the keyword finder 197 MiB, and it was already slow at 224 MiB (D-024). Training on it would have taught the model wrong answers. Two causes:
  1. A cleanup has a fixed cost that doesn't depend on the data in use. D-020 left it out. The keyword finder has only 96 MiB in use, so for it the fixed part matters.
  2. ZGC starts a cleanup about 32 MiB + 5% of the limit before the heap is full, not 10%. For small limits 10% is too little.
- **Evidence** ([refit](../experiments/results/2026-12-31_heap-need-refit/summary.md)): on the 14 heap limit tests we have (12 versions of 2026-12-17 and the two study apps), no value of x makes D-020's formula
  right for all; the new one is, with x from 2.83 to 3.02%. With each test left out of the fit in turn, it is right for 13 of 14; the miss is 805 MiB where 800 was allowed (too much memory, not too little).
- **Not confirmed yet:** all these runs were known when the formula was chosen. A new run with everything fixed before it is ready: 5 situations of the study's apps that were never tried,
  2 rounds, about 1 h 45 min (`scripts/run/campaigns/heapneed.txt`, judged by `scripts/checks/java-heap-need/confirm_apps.py`). If it fails, the labels and the model are made again.
- **How the label is worked out** (`ml/labels.py`): the highest need over the next 30 s, with g and the app's CPU averaged over 10 s.
  - *Little CPU left:* S counts as at least 10% of the pod's CPUs. Without that the need grows without end (the open point of D-020). The 10% is our choice, not measured.
  - *Resizes:* the need is worked out for the CPUs the pod has at t, also if a resize follows within the 30 s. The agent is told about a resize and asks the model again; it doesn't have to forecast it.
  - *Old readings:* the GC log gives L only at a major cleanup, sometimes half a minute apart. Afterwards we know the next reading too, so the label uses a straight line between them. Against the
    sessions really alive (known from the requests), this lowers the average error from 18 to 4 MiB under changing load ([check](../experiments/results/2026-12-31_ml-heap-need/label_check.md)).
- **Alternatives considered:** D-020 with a new k (no value fits); the fixed cost with D-020's 10% (ZGC's real starting point can be measured, so there is no need to guess it).
- **Limits:** C0 and C1 belong to this processor and JDK 25: measure again on AWS.
- **Status:** failed its confirming run on 2027-01-01, right in 2 of 5 situations ([result](../experiments/results/2027-01-01_heapneed/summary.md)); the formula is corrected by D-028. How the label is worked out stays.

## D-027: How the Java ML is trained and tested  (2026-12-31)
- **Decision:**
  - **Model:** LightGBM, 300 small trees. It predicts how many times the need of now the next 30 s will need, not MiB, so it works at any size.
  - **Inputs:** only what an agent can read next to the app, all as ratios, shares and times (`ml/features.py`). Left out: clock speed and temperature (they describe this laptop), latency and
    the load generator's counts (an agent doesn't have them), the app's name, and what follows the heap limit in force (heap used, cleanups per second), because the agent will set other limits than our runs did.
  - **Split by setup, not only by run:** repeats of a setup have the same traffic and nearly the same numbers, so a test run whose repeat was trained on isn't new. 34 runs train,
    14 test: the `waves` pattern and the half-load runs (`ml/split.csv`). Cross-validation on the training runs also leaves whole setups out. All choices came from it and were committed before the test runs were used.
  - **ACI** with step 0.01. The truth is known only 30 s later, so it learns 30 s late.
  - **Proposed: no ML for the memory outside the heap** (the second model of D-003). "Highest of the last 30 s" plus a 10 MiB margin is as good.
- **Why no second model:** that memory hardly moves in our runs. On the test runs the simple rule is 0.7 MiB off on average, LightGBM 0.8 MiB. A model that adds nothing is one more thing to explain and to break.
- **Result** ([summary](../experiments/results/2027-01-01_ml-heap-need/summary.md), labels of D-028), changing-load test runs: LightGBM is off by 24 MiB on average, the simple guesses by 48 to 56. With ACI its margin costs 109 MiB
  against 118 to 162 MiB for the simple guesses with ACI. It was too low in 0.7% of all test seconds (target 1%), 1.2% in the changing-load ones and 3.1% in the worst run, never by more than 28 MiB.
  - **The test runs were used twice:** on 2026-12-31 with D-026's labels ([summary](../experiments/results/2026-12-31_ml-heap-need/summary.md): also 24 MiB off, too low in 1.1%) and on 2027-01-01 with D-028's. Nothing in the model, its inputs or ACI was changed
    in between. The formula did change, but it was chosen on the heap limit tests, not on these scores.
  - **ACI against a fixed margin:** about equal under changing load on the test runs (109 and 111 MiB extra, too low in 1.2% and 0.2%); under steady load ACI needs 72 MiB instead of 109. In cross-validation the fixed margin's worst run was
    too low in 16.8% of its seconds, ACI's in 3.8%. ACI stays.
- **Limits:**
  - **Random traffic** (2027-01-02, D-030; `ml/models/` is now the model trained with the varied runs too): the halved error holds for the regular patterns only. With random jumps the model is hardly better than "same as now" (28 against 28 MiB and 32 against 36, [cross-validation](../experiments/results/2027-01-02_ml-varied/cv.md)).
  - **An app it has never seen:** trained on one app and tested on the other, it is no better than "same as now" (45 against 44 MiB, 47 against 47). Two apps are too few to learn what holds for every app. The mixed app (D-005) may show no
    gain from the ML; ACI still protects it. More kinds of Java apps or app settings in training would help, more repeats wouldn't: the error hardly falls after 15 runs.
  - Most of the gain is in the session store (30 MiB off against 91 in the normal-size pod); for the keyword finder it is small (36 against 40).
  - A traffic jump can't be seen coming from the past. The margin has to cover it, for every method.
  - "Too low" is judged by the heap need formula (D-028), not by latency. That comes with the agent on the cluster (phases 9 and 10).
- **Alternatives considered:** a linear model (28 MiB off, second best); XGBoost (the same kind of model); neural networks (18 different setups are far too few).
- **Status:** active. Mayukh agreed to leave out the second model by merging PR 32 (2026-12-31). Model and numbers made again with D-028's labels on 2027-01-01.

## D-028: The heap need formula always leaves room for 0.15 s of garbage  (2027-01-01)
- **Decision:** `heap need = L + g × max(T, (C0 + C1 × L) ÷ (x × S))` with T = 0.15 s. C0, C1, x = 2.93% and the step from heap need to heap limit stay as in D-026. In code: `ml/heap_need.py`.
- **Why:** D-026's formula failed the test that was fixed before it ([10 runs](../experiments/results/2027-01-01_heapneed/summary.md)): right in 2 of 5 situations, and all three misses gave too little memory.
  D-026 only asked whether cleanups take too much CPU. With little data in use one cleanup is cheap, so it allowed more of them than ZGC can keep up with. Just below the right limit
  they don't get a bit more frequent, they jump: on the keyword finder from 16 to 102 a second (3 CPUs, 240 and 208 MiB) and from 19 to 118 (half load, 208 and 176 MiB), each starting as the last one ends.
  The new T keeps room for 0.15 s of garbage whatever the CPU. Any T from 0.11 to 0.20 s is right for the same situations.
- **Tried and dropped: a stricter rule for small pods.** The first version of this decision also allowed cleanups only 1% of the free CPU, not 2.93%, in pods with less than 1 CPU, because the 0.4-CPU pod was slow at
  320 MiB in that test. That version had its own test the same evening and **failed it, right in 2 of 6, all four misses too high** ([12 runs](../experiments/results/2027-01-01_heapneed2/summary.md)). Both small pods were fast at 256 MiB, where the rule asked for 392 and
  399. The same pod, load and limit (0.4 CPUs, 55 requests/s, 256 MiB) had 11 to 13% slow requests in the afternoon and 0.1 to 1% in the evening. So the rule rested on a slowdown that didn't come back.
- **Evidence** ([all 25 situations](../experiments/results/2027-01-01_heap-need-corrected/summary.md)): without the small-pod rule the formula is right in 22 of 25, D-026 in 20. With each situation left out of the choice of T and x in turn, 20 of 25. The misses: that one afternoon run (too low),
  and the keyword finder with three times the data: 509 MiB where 500 was allowed, and 376 where 340 was.
- **Confirmed by a third test** ([14 runs](../experiments/results/2027-01-01_heapneed3/summary.md); `scripts/run/campaigns/heapneed3.txt`, judged by `confirm_apps3.py`, both fixed before it ran): **right in 5 of 5 new situations, never too low.** All 25 above were known when
  this version was chosen; these 5 weren't. All five are the keyword finder: 0.6, 1, 2 and 3 CPUs, 80 to 450 requests/s,
  1, 2 and 4 times the dataset's documents. The session store wasn't in it.
- **Two changes in how the third test is judged,** made after seeing the second test and before the third:
  - A limit must be *big enough*, not only fast: cleanups may run at most half of the time. In the 3-CPU pod with more data, p99 was still fast at 328 MiB, but cleanups ran 67% of the time and used 1.2 CPUs, more than the app.
    That saves memory by burning CPU. The third test also shows the verdict by the old rule: 5 of 5 as well, so neither change decided it.
  - It passes if no answer is too low and at least 4 of 5 are right. Asking for every situation fails even a formula that is right 9 times in 10 about every second time.
- **Pods with 1 CPU or less are judged by frozen requests,** not by p99: at most 1 percentage point more requests over 20 ms than at the largest limit. They run out of their CPU allowance now and then at any limit, and p99 then jumps
  between 6 and 90 ms from round to round.
- **Alternatives considered:** T added to the cleanup time instead of the larger of the two (also right in 22 of 25 at best, and only for a narrow range of T and x together).
- **Limits:** the small pod's slowdown in the afternoon stays unexplained. Repeated with the same 90 s warmup it had 1 to 4% slow requests, with 420 s 0.2 to 0.9%, never the 11 to 13% of the afternoon; by the rule fixed beforehand
  the warmup isn't shown to be the reason. One of the 5 answers was close to the maximum (466 MiB, 470 allowed). T, C0 and C1 belong to this processor and JDK 25: measure again on AWS.
- **Status:** active

## D-029: High-traffic pairs: the same traffic rise and resize, with and without telling the program  (2027-01-01)
- **Decision:** 4 cases, each with the program left alone and told, 3 rounds: 24 runs, about 4 hours (`scripts/run/make_pairs.py`, list `pairs.txt`). In every run the pilot's rate R holds until
  t = 150 s, then the traffic rises; the pod grows from 2 to 3 CPUs and GiB at 160 s; measured from 280 to 360 s. "Told" is done by the run scripts, a stand-in for the agent.

  | Case | Traffic after the rise | Deciding number | Expected before the run |
  |---|---|---|---|
  | Python keyword finder | 2 R (330/s) | answered requests per second | more: two workers manage about 275/s |
  | Java session store | 2 R (1200/s) | p99 | open: the data in use (about 1170 MiB) outgrows the old 1024 MiB heap limit |
  | Python keyword finder | 1.4 R (231/s) | p99 | lower |
  | Java keyword finder | 2 R (670/s) | p99 | no difference: Java uses the CPU by itself and the old heap limit is large enough |
- **Why:** the steady runs (D-025) have this comparison only at R, where the pod was never short, so they can't show whether the agent would pay off. The changing-load runs reach 1.2 R, but always with the program told.
- **The rule, fixed before the run** (`scripts/checks/pairs/compare.py`): as D-019, the difference has the same sign in all three rounds and is at least 3 times the variation between repeats; p99 must differ by more than
  2 ms, answered requests by more than 2%. One deciding number per case. All four results are reported, also if the change brings nothing.
- **Alternatives considered:** high traffic from the start (an overloaded pod then builds up a queue for minutes, which hides the effect of the resize); adding Go (it adapts by itself, D-015); the AWS-size pod (later, if these show an effect).
- **Limits:** the cases were chosen because the pod should be short in them, so they show what the change can bring, not what it brings on average. One resize up, three repeats. The agent's own cost isn't in it.
- **Result** (2027-01-02, [summary](../experiments/results/2027-01-02_pairs/summary.md)), 18 of 24 runs usable:
  - Python keyword finder, double traffic: **better when told**, 330.0 against 284.6 answered requests per second (+16%). Left alone it can't keep up, and its p99 is about 29 s against 10.5 ms.
  - Python keyword finder, 1.4 times the traffic: p99 11.56 against 9.68 ms. By the rule that is no difference that counts: 1.9 ms, and 2 was asked.
  - Java session store, double traffic: no difference, p99 1.92 against 1.94 ms. The guess that outgrowing the old heap limit would hurt was wrong: cleanups used three times the CPU (0.043 against 0.014 CPUs), but there was CPU to spare.
  - Java keyword finder, double traffic: **no verdict, all 6 pods were killed for memory** 2 to 3 seconds after the rise, before the resize, told or not ([last seconds](../experiments/results/2027-01-02_pairs/killed.md)).
    The 2 CPUs were used up, cleanups couldn't keep up, and the heap went from 950 MiB through its 1 GiB soft limit to about 1.8 GiB. `SoftMaxHeapSize` is only a wish, and `-Xmx` is set to the later size of 3 GiB (D-002), so nothing stops the heap before the pod's 2 GiB.
- **What follows for the agent:** a Java pod whose `-Xmx` is above its memory limit can be killed by a traffic jump, and an agent that decides once a second has 2 to 3 seconds to act. Its design (phase 7) has to deal with that.
  Tried in the cloud the same day ([tries](../experiments/results/2027-01-02_memory-kill-cloud/meta.md)): a lower soft limit or a second cleanup thread doesn't stop the kill, a hard limit (`-Xmx` 1.6 GiB) does.
- **Status:** done

## D-030: 36 more Java runs with other app settings, so the ML sees more kinds of behaviour  (2027-01-01)
- **Decision:** the two training apps run once more, each with 4 or 5 other settings, in both pod sizes, with 2 random traffics each: 9 × 2 × 2 = 36 runs, about 6 h 30 min, one night
  (`scripts/run/make_varied.py`, list `varied.txt`). Mayukh chose this on 2027-01-01; starting the night needs their go.

  | App | Setting | What is different from the dataset |
  |---|---|---|
  | Keyword finder | few | 300 documents, not 1000: little data in use |
  | Keyword finder | many | 4000 documents (2000 at AWS size): much data in use, and garbage |
  | Keyword finder | short | 2,500 words a document, not 10,000: many small requests |
  | Keyword finder | **long (test only)** | 40,000 words a document: few big requests, garbage in bursts |
  | Session store | small | sessions of 2 KiB, not 16: many requests |
  | Session store | big | sessions of 64 KiB, kept 20 s |
  | Session store | reads | 400 sessions read per request, not 4, kept 30 s: more CPU and moving data (on the laptop about 30% of the CPU, less than planned) |
  | Session store | **brief (test only)** | sessions kept 10 s, not 60: the data follows the traffic quickly |
  | Session store | lasting | sessions kept 120 s: the data follows the traffic slowly |
- **Why:** trained on one app the model is no better than "same as now" on the other (D-027). Each app has one setting in the dataset, so the model knows two kinds of behaviour: data in use that never moves, and data in use
  that follows the last 60 s of traffic with almost no garbage. More repeats don't help, the error hardly falls after 15 runs. Traffic is random from a fixed seed, because the three old patterns are the same in every run.
- **The rules, fixed before the run** (`ml/compare_varied.py`), nothing tuned on the new runs:
  1. Better on new settings: a lower error than today's model on the 8 runs with the settings "long" and "brief", which no model trains on.
  2. Still good on the old test runs: error at most 10% higher, too low in at most 1 percentage point more of the seconds.
  3. Copes with a new app: trained on one app, at least 10% better than "same as now" on the other, both ways.
  The new model is used if 1 and 2 hold. We say that it copes with new apps only if 3 holds too. All numbers are reported, also if nothing improves.
- **Alternatives considered:** a third training app that mixes CPU and memory (too close to the held-out app, D-005); more repeats (no gain expected); leaving the weak point as a limit (possible, if this brings nothing).
- **Limits:** it may not help: they are still the same two apps. One run per setting, size and traffic, so these runs are for the ML, not for comparing latency. The settings were sized with short tries in the cloud, so the first
  runs on the laptop have to be checked by hand. Nothing was taken from the held-out search app.
- **Result** (2027-01-02, [the rules](../experiments/results/2027-01-02_ml-varied/varied.md), [new model](../experiments/results/2027-01-02_ml-varied/summary.md)): all 36 runs ok. **Rules 1 and 2 hold, rule 3 doesn't.** So the model trained on all 62 training runs is used from now on, and we don't say that it copes with new apps.

  | Tested on | Same as now | Model before | Model after |
  |---|---|---|---|
  | New settings (8 runs) | 44.4 MiB off | 51.9 | **46.4** |
  | Old changing-load test runs | 47.7 | 24.1 | **23.3** |
  | Keyword finder, trained on the session store | 43.8 | 44.9 | 41.8 |
  | Session store, trained on the keyword finder | 47.1 | 47.0 | 68.6 |
- **What the rules didn't ask, and we report:**
  - On the new settings the new model is better than the old one, but **not better than "same as now"** (46.4 against 44.4 MiB). Its margin is large there, 269 MiB against 165, and it is too low in 3.0% of the seconds (4.2% for "same as now"; target 1%).
  - On the old test runs it is too low in 2.0% of the changing-load seconds, before 1.2%. Over all test seconds 1.2%, before 0.7%.
  - **The reason is the traffic more than the app.** In cross-validation the model is 24 to 28 MiB off with regular patterns ("same as now": 39 to 50), and 28 to 32 with random traffic ("same as now": 28 to 36) ([table](../experiments/results/2027-01-02_ml-varied/cv.md)). A random jump can't be foreseen from the past.
- **Status:** done
