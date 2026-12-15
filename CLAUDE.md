# Project brief for Claude sessions

Read `docs/STATUS.md` first, then `docs/DECISIONS.md`. Add to `docs/LOG.md` when you run or fix something, and a one-line dated row to `docs/TRACKER.md` when something is finished.

## Project
"Resize-Aware Runtimes": SRM final-year research major project, 2026–27, by Mayukh Patra and Netra Gupta.
Question: after a Kubernetes in-place pod resize (stable in K8s 1.35), do Java, Python and Go runtimes actually use the new resources?
Deliverables: (1) empirical study, (2) rule-based resize-aware agent, (3) ML + ACI enhancement for Java, (4) open dataset.

## Fixed design (presented at zeroth review; don't change without a DECISIONS.md entry)
- Java: ZGC, stock JDK, knob `SoftMaxHeapSize` set live via `jcmd <pid> VM.set_flag`. `-Xmx` set at the resize ceiling.
- ML: gradient-boosted trees (LightGBM/XGBoost) predict peak heap need and peak non-heap overhead over the next 30 s,
  from 1-sample-per-second rows. ACI (adaptive conformal inference, target miss rate 1%) adds the safety margin.
- Python: Gunicorn worker count via `TTIN`/`TTOU`. Go: `GOMEMLIMIT`, measured only, no ML.
- Dataset: ~40–50 runs × 6–10 min at 1 row/s (~128k–168k rows). Split train/test **by run**, never by row.
- Workloads: CPU-heavy and memory-heavy apps for training; a mixed CPU+memory app is held out for evaluation only.
- Baselines: no change, restart-based resize, JVM default 25%, fixed 75% rule, static bound.

## Constraints
- Testbed: Mayukh's laptop only (i7-14650HX, 24 GB DDR5, RTX 5060 mobile), native Ubuntu 26.04 (D-008),
  single-node kubeadm cluster on K8s 1.37 with containerd 2.3 (D-009), cgroup v2.
- Claude can't type the sudo password on the laptop: root steps go in `scripts/cluster/` for Mayukh to review and run (D-009).
- Mayukh watches laptop work live: a hook logs every Bash command and file edit to `~/resize-agent-logs/live.log`
  (`scripts/live/README.md`). On the laptop, give each Bash call a `description` that says in plain words what it does
  and why ("Read the heap flag in the pod to check the resize took effect"), and run one step per call.
- AWS: one short validation run only (single EC2 instance), keep cost low.
- Timeline: about 2 months.

## Working rules
- Branch per task, PR into `main`. Never push to `main`.
- Don't invent results. Numbers in docs must come from a run under `experiments/results/`.
- Feature leakage: features use only data available before the decision; future values are labels only.
