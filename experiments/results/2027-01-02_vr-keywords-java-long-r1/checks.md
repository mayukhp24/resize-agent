# Checks of run 2027-01-02_vr-keywords-java-long-r1

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 480 of 480 |
| no second missing: kernel cgroup files | PASS | 480 of 480 |
| no second missing: wrk2 | PASS | 480 of 480 |
| no second missing: laptop clock | PASS | 480 of 480 |
| no second missing: Java GC CPU | PASS | 480 of 480 |
| no second missing: the app's own rows | PASS | 480 of 480 |
| cgroup samples at most 500 ms late | PASS | latest 2.3 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 30670 answered of 30669 due, 30669 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.4 s knob at start; t = -90.0 s load step on: +30 requests/s; t = -90.0 s load step on: +30 requests/s; t = 0.0 s load step off: -30 requests/s; t = 42.0 s load step off: -30 requests/s; t = 101.0 s load step on: +18 requests/s; t = 101.0 s load step on: +30 requests/s; t = 101.0 s load step on: +30 requests/s; t = 116.0 s load step off: -18 requests/s; t = 116.0 s load step off: -30 requests/s; t = 116.0 s load step off: -30 requests/s; t = 128.0 s load step on: +18 requests/s; t = 128.0 s load step on: +30 requests/s; t = 128.0 s load step on: +30 requests/s; t = 160.1 s resize asked: 3 CPUs / 3Gi; t = 160.2 s cpu limit applied: 3 CPUs; t = 160.2 s memory limit applied: 3072 MiB; t = 160.3 s knob asked: 2304 MiB; t = 160.6 s knob set; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 170.0 s load step off: -18 requests/s; t = 170.0 s load step off: -30 requests/s; t = 170.0 s load step off: -30 requests/s; t = 195.0 s load step on: +30 requests/s; t = 274.0 s load step off: -30 requests/s; t = 285.0 s load step on: +30 requests/s; t = 309.0 s load step on: +18 requests/s; t = 309.0 s load step on: +30 requests/s; t = 320.0 s knob asked: 1024 MiB; t = 320.3 s knob set; t = 320.4 s resize asked: 2 CPUs / 2Gi; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeError: cannot decrease memory limits; t = 330.0 s load step off: -30 requests/s; t = 330.0 s load step off: -18 requests/s; t = 330.0 s load step off: -30 requests/s; t = 335.0 s kubelet ResizeError: cannot decrease memory limits; t = 347.0 s kubelet ResizeError: cannot decrease memory limits; t = 353.0 s load step on: +30 requests/s; t = 353.0 s load step on: +30 requests/s; t = 361.3 s cpu limit applied: 2 CPUs; t = 361.3 s memory limit applied: 2048 MiB; t = 362.0 s kubelet ResizeCompleted; t = 371.0 s load step off: -30 requests/s; t = 391.0 s load step on: +30 requests/s; t = 440.0 s load step off: -30 requests/s; t = 480.0 s load step off: -30 requests/s |
