# Checks of run 2027-01-02_vr-keywords-java-many-r2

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
| requests answered | NOTE | 104071 answered of 104071 due, 104073 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.5 s knob at start; t = -90.0 s load step on: +100 requests/s; t = -90.0 s load step on: +100 requests/s; t = 0.0 s load step on: +60 requests/s; t = 52.0 s load step off: -100 requests/s; t = 52.0 s load step off: -100 requests/s; t = 52.0 s load step off: -60 requests/s; t = 111.0 s load step on: +60 requests/s; t = 111.0 s load step on: +100 requests/s; t = 111.0 s load step on: +100 requests/s; t = 126.0 s load step off: -60 requests/s; t = 126.0 s load step off: -100 requests/s; t = 126.0 s load step off: -100 requests/s; t = 141.0 s load step on: +100 requests/s; t = 160.1 s resize asked: 3 CPUs / 3Gi; t = 160.2 s cpu limit applied: 3 CPUs; t = 160.2 s memory limit applied: 3072 MiB; t = 160.3 s knob asked: 2304 MiB; t = 160.6 s knob set; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 170.0 s load step off: -100 requests/s; t = 193.0 s load step on: +100 requests/s; t = 193.0 s load step on: +100 requests/s; t = 221.0 s load step on: +60 requests/s; t = 239.0 s load step off: -100 requests/s; t = 239.0 s load step off: -60 requests/s; t = 252.0 s load step on: +60 requests/s; t = 252.0 s load step on: +100 requests/s; t = 266.0 s load step off: -60 requests/s; t = 266.0 s load step off: -100 requests/s; t = 320.0 s knob asked: 1024 MiB; t = 320.3 s knob set; t = 320.4 s resize asked: 2 CPUs / 2Gi; t = 320.5 s cpu limit applied: 2 CPUs; t = 320.5 s memory limit applied: 2048 MiB; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeCompleted; t = 330.0 s load step off: -100 requests/s; t = 345.0 s load step on: +100 requests/s; t = 345.0 s load step on: +100 requests/s; t = 374.0 s load step off: -100 requests/s; t = 374.0 s load step off: -100 requests/s; t = 448.0 s load step on: +60 requests/s; t = 448.0 s load step on: +100 requests/s; t = 448.0 s load step on: +100 requests/s; t = 480.0 s load step off: -60 requests/s; t = 480.0 s load step off: -100 requests/s; t = 480.0 s load step off: -100 requests/s |
