# Checks of run 2027-01-02_vr-keywords-java-few-r1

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
| requests answered | NOTE | 121064 answered of 121062 due, 121062 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.6 s knob at start; t = -90.0 s load step on: +112 requests/s; t = -90.0 s load step on: +112 requests/s; t = 0.0 s load step on: +67 requests/s; t = 20.0 s load step off: -112 requests/s; t = 20.0 s load step off: -112 requests/s; t = 20.0 s load step off: -67 requests/s; t = 39.0 s load step on: +112 requests/s; t = 50.0 s load step off: -112 requests/s; t = 74.0 s load step on: +67 requests/s; t = 74.0 s load step on: +112 requests/s; t = 74.0 s load step on: +112 requests/s; t = 95.0 s load step off: -67 requests/s; t = 95.0 s load step off: -112 requests/s; t = 95.0 s load step off: -112 requests/s; t = 132.0 s load step on: +67 requests/s; t = 132.0 s load step on: +112 requests/s; t = 132.0 s load step on: +112 requests/s; t = 142.0 s load step off: -67 requests/s; t = 160.1 s resize asked: 3 CPUs / 3Gi; t = 160.2 s cpu limit applied: 3 CPUs; t = 160.2 s memory limit applied: 3072 MiB; t = 160.3 s knob asked: 2304 MiB; t = 160.6 s knob set; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 192.0 s load step on: +67 requests/s; t = 202.0 s load step off: -67 requests/s; t = 227.0 s load step off: -112 requests/s; t = 241.0 s load step on: +112 requests/s; t = 259.0 s load step off: -112 requests/s; t = 320.0 s knob asked: 1024 MiB; t = 320.3 s knob set; t = 320.4 s resize asked: 2 CPUs / 2Gi; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeError: cannot decrease memory limits; t = 330.0 s load step on: +112 requests/s; t = 335.0 s kubelet ResizeError: cannot decrease memory limits; t = 345.3 s cpu limit applied: 2 CPUs; t = 345.3 s memory limit applied: 2048 MiB; t = 346.0 s kubelet ResizeCompleted; t = 357.0 s load step off: -112 requests/s; t = 357.0 s load step off: -112 requests/s; t = 402.0 s load step on: +112 requests/s; t = 402.0 s load step on: +112 requests/s; t = 424.0 s load step on: +67 requests/s; t = 441.0 s load step off: -112 requests/s; t = 441.0 s load step off: -67 requests/s; t = 459.0 s load step off: -112 requests/s |
