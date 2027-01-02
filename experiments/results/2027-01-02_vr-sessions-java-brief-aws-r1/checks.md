# Checks of run 2027-01-02_vr-sessions-java-brief-aws-r1

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 480 of 480 |
| no second missing: kernel cgroup files | PASS | 480 of 480 |
| no second missing: wrk2 | PASS | 480 of 480 |
| no second missing: laptop clock | PASS | 480 of 480 |
| no second missing: Java GC CPU | PASS | 480 of 480 |
| no second missing: the app's own rows | PASS | 480 of 480 |
| cgroup samples at most 500 ms late | PASS | latest 0.7 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 394767 answered of 394767 due, 394767 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.5 s knob at start; t = -90.0 s load step on: +300 requests/s; t = -90.0 s load step on: +300 requests/s; t = 0.0 s load step on: +180 requests/s; t = 14.0 s load step off: -180 requests/s; t = 45.0 s load step off: -300 requests/s; t = 45.0 s load step off: -300 requests/s; t = 69.0 s load step on: +300 requests/s; t = 97.0 s load step off: -300 requests/s; t = 115.0 s load step on: +180 requests/s; t = 115.0 s load step on: +300 requests/s; t = 115.0 s load step on: +300 requests/s; t = 160.1 s resize asked: 800m CPUs / 2Gi; t = 160.2 s cpu limit applied: 0.8 CPUs; t = 160.2 s memory limit applied: 2048 MiB; t = 160.3 s knob asked: 1536 MiB; t = 160.9 s knob set; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 170.0 s load step off: -180 requests/s; t = 170.0 s load step off: -300 requests/s; t = 193.0 s load step on: +180 requests/s; t = 193.0 s load step on: +300 requests/s; t = 220.0 s load step off: -180 requests/s; t = 258.0 s load step off: -300 requests/s; t = 294.0 s load step on: +300 requests/s; t = 320.0 s knob asked: 512 MiB; t = 320.6 s knob set; t = 320.6 s resize asked: 400m CPUs / 1Gi; t = 320.7 s cpu limit applied: 0.4 CPUs; t = 320.7 s memory limit applied: 1024 MiB; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeCompleted; t = 354.0 s load step on: +180 requests/s; t = 426.0 s load step off: -300 requests/s; t = 426.0 s load step off: -180 requests/s; t = 480.0 s load step off: -300 requests/s |
