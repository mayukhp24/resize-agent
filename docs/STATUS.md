# Status

_Update at the end of every work session. Newest state at the top; move old "This week" items to LOG.md._

**Last updated:** 2026-12-16 by Mayukh (Kubernetes cluster plan agreed, D-009)

## Where we are
- Zeroth review: done.
- Design fixed (see DECISIONS.md). Feasibility check discussed with faculty in Nov 2026.
- Repo created; no code or experiments yet.
- Testbed OS done: Ubuntu 26.04.1 LTS dual-booted on the laptop (see SETUP.md, D-008); kernel 7.0.0-48-generic, cgroup v2 confirmed.
- Claude Code with Remote Control runs on the laptop, so project threads can work there (see SETUP.md).
- Kubernetes cluster plan agreed (D-009): single-node kubeadm, K8s 1.37, containerd 2.3, Flannel. Not installed yet.
- Dated history of what's been done: [TRACKER.md](TRACKER.md).

## This week's goal
Week-1 proof of concept, to remove the big technical unknowns:
- [x] Native Linux on the laptop (Ubuntu 26.04.1 LTS, dual-boot)
- [ ] Kubernetes 1.37 cluster running on the laptop (kubeadm, D-009; install scripts in `scripts/cluster/`, pre-checks passed)
- [ ] Resize a pod in place with `kubectl patch pod ... --subresource resize` and see `memory.max` / `cpu.max` change
- [ ] Java: `jcmd <pid> VM.set_flag SoftMaxHeapSize <bytes>` works inside the pod (JDK image, ZGC)
- [ ] Python: `kill -TTIN` / `-TTOU` changes Gunicorn worker count inside the pod
- [ ] Stage 1 knob check: does `SoftMaxHeapSize` change p99 / memory footprint beyond run-to-run noise?

## Who is on what
| Person | Working on |
|---|---|
| Mayukh | Testbed: Ubuntu and Claude Code done; Kubernetes plan agreed, install next |
| Netra | _TBD_ |

## Blockers
- None recorded yet.

## Next milestones
| Milestone | Target | Contents |
|---|---|---|
| Review I | late Jan 2027 (_confirm date_) | Testbed, pilot, first study results |
| Review II | early Mar 2027 (_confirm date_) | Full sweep, trained model, rule-based agent |
| Review III | late Apr 2027 (_confirm date_) | ML agent, mixed-app evaluation, paper draft |
