# Checks of run 2027-01-02_vr-sessions-java-small-r2

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 480 of 480 |
| no second missing: kernel cgroup files | PASS | 480 of 480 |
| no second missing: wrk2 | PASS | 480 of 480 |
| no second missing: laptop clock | PASS | 480 of 480 |
| no second missing: Java GC CPU | PASS | 480 of 480 |
| no second missing: the app's own rows | PASS | 480 of 480 |
| cgroup samples at most 500 ms late | PASS | latest 0.6 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 961909 answered of 961909 due, 961909 sent; 0 failed, 2 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.4 s knob at start; t = -90.0 s load step on: +833 requests/s; t = -90.0 s load step on: +833 requests/s; t = 0.0 s load step off: -833 requests/s; t = 0.0 s load step off: -833 requests/s; t = 36.0 s load step on: +833 requests/s; t = 47.0 s load step on: +500 requests/s; t = 47.0 s load step on: +833 requests/s; t = 65.0 s load step off: -500 requests/s; t = 144.0 s load step off: -833 requests/s; t = 160.1 s resize asked: 3 CPUs / 3Gi; t = 160.2 s cpu limit applied: 3 CPUs; t = 160.2 s memory limit applied: 3072 MiB; t = 160.3 s knob asked: 2304 MiB; t = 160.6 s knob set; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 170.0 s load step on: +833 requests/s; t = 203.0 s load step on: +500 requests/s; t = 230.0 s load step off: -500 requests/s; t = 242.0 s load step off: -833 requests/s; t = 242.0 s load step off: -833 requests/s; t = 303.0 s load step on: +500 requests/s; t = 303.0 s load step on: +833 requests/s; t = 303.0 s load step on: +833 requests/s; t = 320.0 s knob asked: 1024 MiB; t = 320.4 s knob set; t = 320.4 s resize asked: 2 CPUs / 2Gi; t = 320.5 s cpu limit applied: 2 CPUs; t = 320.5 s memory limit applied: 2048 MiB; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeCompleted; t = 330.0 s load step off: -500 requests/s; t = 330.0 s load step off: -833 requests/s; t = 330.0 s load step off: -833 requests/s; t = 369.0 s load step on: +500 requests/s; t = 369.0 s load step on: +833 requests/s; t = 369.0 s load step on: +833 requests/s; t = 393.0 s load step off: -500 requests/s; t = 463.0 s load step off: -833 requests/s; t = 463.0 s load step off: -833 requests/s |
