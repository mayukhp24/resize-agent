# Status

_Update at the end of every work session. Newest state at the top; move old "This week" items to LOG.md._

**Last updated:** 2026-12-16 by Mayukh (Java, Python and Go knobs all work live in a resized pod)

## Where we are
- Zeroth review: done.
- Design fixed (see DECISIONS.md). Feasibility check discussed with faculty in Nov 2026.
- Testbed OS done: Ubuntu 26.04.1 LTS dual-booted on the laptop (see SETUP.md, D-008); kernel 7.0.0-48-generic, cgroup v2 confirmed.
- Claude Code with Remote Control runs on the laptop, so project threads can work there (see SETUP.md).
- Kubernetes 1.37.4 cluster running on the laptop (D-009): single node `omen`, containerd 2.3.8, Flannel; reservations set (D-010).
- Java heap knob works (D-013: JDK 25, ZGC): `SoftMaxHeapSize` changes live in a pod, before and after an in-place resize,
  with no restart ([results](../experiments/results/2026-12-16_java-softmax-knob/summary.md)). Its effect on latency is not measured yet.
- Python worker knob works (D-014: Python 3.14, Gunicorn 27.0.1): `TTIN` / `TTOU` add and remove workers live, before and after
  an in-place resize, with no restart and no failed request ([results](../experiments/results/2026-12-16_python-gunicorn-workers/summary.md)).
- Go checked (D-015: Go 1.27): `GOMAXPROCS` follows a CPU resize by itself within 1 s. Go never reads the pod's memory limit, but the limit can
  be changed live from inside the app ([results](../experiments/results/2026-12-16_go-gomaxprocs-gomemlimit/summary.md)). Still to decide: `GOGC` for the Go agent.
- All three knob checks in one simple table: [RESULTS.md](RESULTS.md).
- Viva notes: [VIVA.md](VIVA.md), Java, Python and Go knob checks so far.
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
- [ ] Stage 1 knob check: does `SoftMaxHeapSize` change p99 / memory footprint beyond run-to-run noise?

## Who is on what
| Person | Working on |
|---|---|
| Mayukh | Testbed and the Java, Python and Go knob checks done; monitoring at 1 s samples next |
| Netra | _TBD_ |

## Blockers
- None recorded yet.

## Next milestones
| Milestone | Target | Contents |
|---|---|---|
| Review I | late Jan 2027 (_confirm date_) | Testbed, pilot, first study results |
| Review II | early Mar 2027 (_confirm date_) | Full sweep, trained model, rule-based agent |
| Review III | late Apr 2027 (_confirm date_) | ML agent, mixed-app evaluation, paper draft |
