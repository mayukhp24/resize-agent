# Checks of run 2027-01-02_vr-sessions-java-big-aws-r2

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 480 of 480 |
| no second missing: kernel cgroup files | PASS | 480 of 480 |
| no second missing: wrk2 | PASS | 480 of 480 |
| no second missing: laptop clock | PASS | 480 of 480 |
| no second missing: Java GC CPU | PASS | 480 of 480 |
| no second missing: the app's own rows | PASS | 480 of 480 |
| cgroup samples at most 500 ms late | PASS | latest 0.9 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 69818 answered of 69817 due, 69818 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.6 s knob at start; t = -90.0 s load step on: +50 requests/s; t = -90.0 s load step on: +50 requests/s; t = 48.0 s load step off: -50 requests/s; t = 48.0 s load step off: -50 requests/s; t = 59.0 s load step on: +30 requests/s; t = 59.0 s load step on: +50 requests/s; t = 59.0 s load step on: +50 requests/s; t = 117.0 s load step off: -30 requests/s; t = 160.1 s resize asked: 800m CPUs / 2Gi; t = 160.2 s cpu limit applied: 0.8 CPUs; t = 160.2 s memory limit applied: 2048 MiB; t = 160.3 s knob asked: 1536 MiB; t = 160.8 s knob set; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 170.0 s load step on: +30 requests/s; t = 183.0 s load step off: -30 requests/s; t = 195.0 s load step off: -50 requests/s; t = 210.0 s load step off: -50 requests/s; t = 221.0 s load step on: +50 requests/s; t = 221.0 s load step on: +50 requests/s; t = 235.0 s load step off: -50 requests/s; t = 254.0 s load step on: +50 requests/s; t = 320.0 s knob asked: 512 MiB; t = 320.5 s knob set; t = 320.6 s resize asked: 400m CPUs / 1Gi; t = 320.7 s cpu limit applied: 0.4 CPUs; t = 320.7 s memory limit applied: 1024 MiB; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeCompleted; t = 330.0 s load step off: -50 requests/s; t = 369.0 s load step on: +50 requests/s; t = 429.0 s load step on: +30 requests/s; t = 480.0 s load step off: -50 requests/s; t = 480.0 s load step off: -50 requests/s; t = 480.0 s load step off: -30 requests/s |
