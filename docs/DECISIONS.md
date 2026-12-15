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
- **Status:** active

## D-002: Java knob is ZGC `SoftMaxHeapSize` on a stock JDK  (2026)
- **Decision:** set `SoftMaxHeapSize` live with `jcmd`, with `-Xmx` at the resize ceiling. No patched JVM.
- **Why:** the hard heap max can't change at runtime; prior work (Bruno et al., ISMM 2018) needed a modified JVM. A stock JDK keeps the agent usable anywhere.
- **Status:** active

## D-003: ML = per-second prediction + ACI safety bound  (2026, zeroth review)
- **Decision:** gradient-boosted trees predict peak heap need and peak non-heap overhead over the next 30 s from 1 row/s samples. ACI (Gibbs & Candès, 2021) adds a margin targeting a 1% miss rate.
- **Why:** non-heap overhead moves with load, so no fixed ratio is safe; ACI gives a miss-rate guarantee that holds as the workload shifts.
- **Alternatives considered:** per-run surrogate model predicting p99 for each candidate config (~1,300 rows/language). Kept only as evaluation metrics, not training data.
- **Status:** active

## D-004: Build our own dataset on the laptop  (2026)
- **Decision:** ~40–50 runs × 6–10 min at 1 sample/s (~128k–168k rows), on a kind cluster on the laptop. Split by run. Release on Zenodo.
- **Why:** public cluster traces (Google Borg, Alibaba) only show container totals at coarse intervals and have no in-runtime metrics or resize events. Laptop keeps cost at zero.
- **Note:** rows within a run are highly correlated; the real sample size is about the number of runs.
- **Status:** active, except the cluster tool: kind is superseded by D-009 (kubeadm)

## D-005: Mixed CPU+memory app is evaluation-only  (2026-11)
- **Decision:** train on a CPU-heavy and a memory-heavy app; hold out a mixed app for final evaluation, with no data, tuning or feature choices taken from it.
- **Why:** isolated workloads give results with one clear cause; the held-out app is an honest test of generalisation.
- **Status:** active

## D-006: Feasibility gates before the full sweep  (2026-11)
- **Decision:** knob check → pilot (repeatability within ~10%, learning curve over 5/10/20/40 runs) → full sweep + train → mixed-app test → build agent.
- **Why:** catches a useless knob or noisy measurements in hours instead of after days of collection.
- **Status:** active

## D-007: AWS only for a short validation run  (2026)
- **Decision:** one x86 EC2 instance (e.g. m7i-flex.large), same stack, scaled-down pods, ~5–8 test runs. Test the laptop-trained model without retraining.
- **Why:** shows results aren't laptop artifacts, at low cost.
- **Status:** active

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
