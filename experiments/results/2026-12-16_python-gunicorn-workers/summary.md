Values are from 5 s after each change to the next change: CPU used and requests per second are averages, the rest are the last sample. Steps shorter than that are left out. The requests per second only show how much work got done; this is not a performance measurement.

| Step | Pod limit (CPUs, MiB) | Workers | CPUs used | Memory used (MiB) | Requests/s |
|---|---|---|---|---|---|
| start | 1, 1024 | 1 | 0.98 | 282 | 137 |
| workers_3 | 1, 1024 | 3 | 1.00 | 795 | 128 |
| workers_1 | 1, 1024 | 1 | 0.98 | 281 | 137 |
| ttou_at_1 | 1, 1024 | 1 | 0.98 | 281 | 137 |
| resize_up | 2, 2048 | 1 | 0.98 | 281 | 135 |
| workers_2 | 2, 2048 | 2 | 1.96 | 538 | 267 |
| burst | 2, 2048 | 3 | 2.00 | 796 | 253 |
| workers_5 | 2, 2048 | 5 | 2.00 | 1310 | 228 |
| pod_first | 2, 2048 | 5 | 2.00 | 1310 | 233 |
| pod_first_waiting | 2, 2048 | 1 | 0.98 | 281 | 136 |
| pod_first_applied | 1, 1024 | 1 | 0.98 | 281 | 137 |
| grow_again | 2, 2048 | 5 | 2.00 | 1310 | 233 |
| workers_first_resize | 2, 2048 | 1 | 0.98 | 282 | 135 |
| workers_first_applied | 1, 1024 | 1 | 0.98 | 281 | 136 |
| workers_3_at_1Gi | 1, 1024 | 3 | 1.00 | 795 | 128 |

- What Python sees at start: `os.cpu_count()` 24, `os.process_cpu_count()` 24; cgroup `cpu.max` 100000 100000, `memory.max` 1073741824
- What Python sees after the resize up: `os.cpu_count()` 24, `os.process_cpu_count()` 24; cgroup `cpu.max` 200000 100000, `memory.max` 2147483648
- 3 `TTIN` signals sent at once added 1 worker(s)
- Pod shrunk first: waited 21 s with no effect until the workers were removed, then applied 23 s later
- Workers removed first: resize applied 22 s after it was requested
- Requests before the last step: 38082 answered, 0 failed

- PASS: TTIN adds workers live: 1 to 3
- PASS: TTOU removes them again, and their memory comes back
- PASS: TTOU with 1 worker left does nothing
- PASS: After the resize up the pod has 2 CPUs, but Gunicorn still has 1 worker and uses at most 1 CPU
- PASS: Python reports the laptop's 24 CPUs before and after the resize
- PASS: A second worker uses the second CPU
- PASS: More workers than CPUs use more memory but no more CPU
- PASS: Pod shrunk first: the resize waits while the workers use more than the new limit
- PASS: Removing workers lets the waiting resize finish
- PASS: Workers removed first, then the pod shrunk: the resize finishes
- PASS: No failed request, restart or OOM kill through all of the above
- PASS: One worker too many for the memory limit kills the whole pod, not just that worker
