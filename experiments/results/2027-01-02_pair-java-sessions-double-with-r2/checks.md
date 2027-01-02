# Checks of run 2027-01-02_pair-java-sessions-double-with-r2

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 360 of 360 |
| no second missing: kernel cgroup files | PASS | 360 of 360 |
| no second missing: wrk2 | PASS | 360 of 360 |
| no second missing: laptop clock | PASS | 360 of 360 |
| no second missing: Java GC CPU | PASS | 360 of 360 |
| no second missing: the app's own rows | PASS | 360 of 360 |
| cgroup samples at most 500 ms late | PASS | latest 0.2 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 341964 answered of 341965 due, 341964 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.7 s knob at start; t = 150.0 s load step on: +600 requests/s; t = 160.1 s resize asked: 3 CPUs / 3Gi; t = 160.2 s cpu limit applied: 3 CPUs; t = 160.2 s memory limit applied: 3072 MiB; t = 160.3 s knob asked: 2304 MiB; t = 160.6 s knob set; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 360.0 s load step off: -600 requests/s |
