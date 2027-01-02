# Checks of run 2027-01-02_vr-sessions-java-reads-aws-r1

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 480 of 480 |
| no second missing: kernel cgroup files | PASS | 480 of 480 |
| no second missing: wrk2 | PASS | 480 of 480 |
| no second missing: laptop clock | PASS | 480 of 480 |
| no second missing: Java GC CPU | PASS | 480 of 480 |
| no second missing: the app's own rows | PASS | 480 of 480 |
| cgroup samples at most 500 ms late | PASS | latest 0.3 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 69933 answered of 69934 due, 69933 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.2 s knob at start; t = -90.0 s load step on: +67 requests/s; t = -90.0 s load step on: +67 requests/s; t = 0.0 s load step off: -67 requests/s; t = 0.0 s load step off: -67 requests/s; t = 17.0 s load step on: +67 requests/s; t = 17.0 s load step on: +67 requests/s; t = 55.0 s load step off: -67 requests/s; t = 55.0 s load step off: -67 requests/s; t = 65.0 s load step on: +67 requests/s; t = 65.0 s load step on: +67 requests/s; t = 113.0 s load step off: -67 requests/s; t = 160.1 s resize asked: 800m CPUs / 2Gi; t = 160.2 s cpu limit applied: 0.8 CPUs; t = 160.2 s memory limit applied: 2048 MiB; t = 160.3 s knob asked: 1536 MiB; t = 160.8 s knob set; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 170.0 s load step on: +67 requests/s; t = 186.0 s load step on: +40 requests/s; t = 211.0 s load step off: -40 requests/s; t = 275.0 s load step off: -67 requests/s; t = 275.0 s load step off: -67 requests/s; t = 320.0 s knob asked: 512 MiB; t = 320.5 s knob set; t = 320.6 s resize asked: 400m CPUs / 1Gi; t = 320.7 s cpu limit applied: 0.4 CPUs; t = 320.7 s memory limit applied: 1024 MiB; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeCompleted; t = 333.0 s load step on: +67 requests/s; t = 333.0 s load step on: +67 requests/s; t = 346.0 s load step off: -67 requests/s; t = 380.0 s load step off: -67 requests/s; t = 451.0 s load step on: +67 requests/s; t = 467.0 s load step on: +40 requests/s; t = 467.0 s load step on: +67 requests/s; t = 480.0 s load step off: -67 requests/s; t = 480.0 s load step off: -40 requests/s; t = 480.0 s load step off: -67 requests/s |
