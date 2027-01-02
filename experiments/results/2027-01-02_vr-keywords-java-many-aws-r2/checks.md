# Checks of run 2027-01-02_vr-keywords-java-many-aws-r2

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
| requests answered | NOTE | 20045 answered of 20045 due, 20045 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.4 s knob at start; t = -90.0 s load step on: +18 requests/s; t = -90.0 s load step on: +18 requests/s; t = 0.0 s load step on: +11 requests/s; t = 17.0 s load step off: -18 requests/s; t = 17.0 s load step off: -11 requests/s; t = 66.0 s load step on: +11 requests/s; t = 66.0 s load step on: +18 requests/s; t = 108.0 s load step off: -11 requests/s; t = 108.0 s load step off: -18 requests/s; t = 124.0 s load step on: +18 requests/s; t = 137.0 s load step off: -18 requests/s; t = 149.0 s load step on: +11 requests/s; t = 149.0 s load step on: +18 requests/s; t = 160.1 s resize asked: 800m CPUs / 2Gi; t = 160.2 s cpu limit applied: 0.8 CPUs; t = 160.2 s memory limit applied: 2048 MiB; t = 160.3 s knob asked: 1536 MiB; t = 160.9 s knob set; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 172.0 s load step off: -11 requests/s; t = 196.0 s load step off: -18 requests/s; t = 196.0 s load step off: -18 requests/s; t = 226.0 s load step on: +18 requests/s; t = 241.0 s load step on: +11 requests/s; t = 241.0 s load step on: +18 requests/s; t = 288.0 s load step off: -18 requests/s; t = 288.0 s load step off: -11 requests/s; t = 288.0 s load step off: -18 requests/s; t = 320.0 s knob asked: 512 MiB; t = 320.7 s knob set; t = 320.7 s resize asked: 400m CPUs / 1Gi; t = 320.8 s cpu limit applied: 0.4 CPUs; t = 320.8 s memory limit applied: 1024 MiB; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeCompleted; t = 330.0 s load step on: +18 requests/s; t = 330.0 s load step on: +18 requests/s; t = 374.0 s load step off: -18 requests/s; t = 374.0 s load step off: -18 requests/s; t = 450.0 s load step on: +11 requests/s; t = 450.0 s load step on: +18 requests/s; t = 450.0 s load step on: +18 requests/s; t = 466.0 s load step off: -11 requests/s; t = 466.0 s load step off: -18 requests/s; t = 466.0 s load step off: -18 requests/s |
