# Checks of run 2027-01-02_vr-sessions-java-lasting-r1

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 480 of 480 |
| no second missing: kernel cgroup files | PASS | 480 of 480 |
| no second missing: wrk2 | PASS | 480 of 480 |
| no second missing: laptop clock | PASS | 480 of 480 |
| no second missing: Java GC CPU | PASS | 480 of 480 |
| no second missing: the app's own rows | PASS | 480 of 480 |
| cgroup samples at most 500 ms late | PASS | latest 0.8 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 98211 answered of 98211 due, 98211 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -152.6 s knob at start; t = -150.0 s load step on: +83 requests/s; t = -150.0 s load step on: +83 requests/s; t = 0.0 s load step on: +50 requests/s; t = 14.0 s load step off: -83 requests/s; t = 14.0 s load step off: -50 requests/s; t = 70.0 s load step on: +83 requests/s; t = 125.0 s load step off: -83 requests/s; t = 125.0 s load step off: -83 requests/s; t = 160.1 s resize asked: 3 CPUs / 3Gi; t = 160.2 s cpu limit applied: 3 CPUs; t = 160.2 s memory limit applied: 3072 MiB; t = 160.3 s knob asked: 2304 MiB; t = 160.6 s knob set; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 189.0 s load step on: +50 requests/s; t = 189.0 s load step on: +83 requests/s; t = 189.0 s load step on: +83 requests/s; t = 206.0 s load step off: -50 requests/s; t = 232.0 s load step off: -83 requests/s; t = 232.0 s load step off: -83 requests/s; t = 249.0 s load step on: +83 requests/s; t = 262.0 s load step on: +50 requests/s; t = 262.0 s load step on: +83 requests/s; t = 320.0 s knob asked: 1024 MiB; t = 320.3 s knob set; t = 320.4 s resize asked: 2 CPUs / 2Gi; t = 320.5 s cpu limit applied: 2 CPUs; t = 320.5 s memory limit applied: 2048 MiB; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeCompleted; t = 335.0 s load step off: -50 requests/s; t = 335.0 s load step off: -83 requests/s; t = 396.0 s load step on: +83 requests/s; t = 409.0 s load step off: -83 requests/s; t = 409.0 s load step off: -83 requests/s; t = 436.0 s load step on: +50 requests/s; t = 436.0 s load step on: +83 requests/s; t = 436.0 s load step on: +83 requests/s; t = 480.0 s load step off: -50 requests/s; t = 480.0 s load step off: -83 requests/s; t = 480.0 s load step off: -83 requests/s |
