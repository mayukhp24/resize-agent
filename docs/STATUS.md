# Status

_Update at the end of every work session. Newest state at the top; move old "This week" items to LOG.md._

**Last updated:** 2026-12-13 by Claude (repo scaffold)

## Where we are
- Zeroth review: done.
- Design fixed (see DECISIONS.md). Feasibility check discussed with faculty in Nov 2026.
- Repo created; no code or experiments yet.

## This week's goal
Week-1 proof of concept, to remove the big technical unknowns:
- [ ] kind cluster on Kubernetes 1.35+ running on the laptop, cgroup v2 confirmed
- [ ] Resize a pod in place with `kubectl patch pod ... --subresource resize` and see `memory.max` / `cpu.max` change
- [ ] Java: `jcmd <pid> VM.set_flag SoftMaxHeapSize <bytes>` works inside the pod (JDK image, ZGC)
- [ ] Python: `kill -TTIN` / `-TTOU` changes Gunicorn worker count inside the pod
- [ ] Stage 1 knob check: does `SoftMaxHeapSize` change p99 / memory footprint beyond run-to-run noise?

## Who is on what
| Person | Working on |
|---|---|
| Mayukh | _TBD_ |
| Netra | _TBD_ |

## Blockers
- None recorded yet.

## Next milestones
| Milestone | Target | Contents |
|---|---|---|
| Review I | late Jan 2027 (_confirm date_) | Testbed, pilot, first study results |
| Review II | early Mar 2027 (_confirm date_) | Full sweep, trained model, rule-based agent |
| Review III | late Apr 2027 (_confirm date_) | ML agent, mixed-app evaluation, paper draft |
