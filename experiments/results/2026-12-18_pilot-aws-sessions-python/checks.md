# Checks of run 2026-12-18_pilot-aws-sessions-python

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 150 of 150 |
| no second missing: kernel cgroup files | PASS | 150 of 150 |
| no second missing: wrk2 | PASS | 150 of 150 |
| no second missing: laptop clock | PASS | 150 of 150 |
| no second missing: Gunicorn workers | PASS | 150 of 150 |
| cgroup samples at most 500 ms late | PASS | latest 0.3 ms, median 0.1 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 30000 answered of 30000 due, 30000 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -32.3 s knob at start; t = 50.1 s resize asked: 800m CPUs / 2Gi; t = 50.2 s cpu limit applied: 0.8 CPUs; t = 50.2 s memory limit applied: 2048 MiB; t = 50.3 s knob asked: 2; t = 50.4 s knob set; t = 51.0 s kubelet ResizeStarted; t = 51.0 s kubelet ResizeCompleted; t = 100.0 s knob asked: 1; t = 100.2 s knob set; t = 100.2 s resize asked: 400m CPUs / 1Gi; t = 100.3 s cpu limit applied: 0.4 CPUs; t = 100.3 s memory limit applied: 1024 MiB; t = 101.0 s kubelet ResizeStarted; t = 101.0 s kubelet ResizeCompleted |
