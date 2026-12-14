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
- **Status:** active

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
- **Note:** to make room, Windows device encryption (BitLocker) on C: was turned off; re-encrypt or wipe before the laptop goes for repair or sale. The cluster tool is a separate decision still to be made: kubeadm is agreed in principle, while D-004, `CLAUDE.md` and `SETUP.md` still say kind.
- **Status:** active
