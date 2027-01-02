# Checks of run 2027-01-02_vr-keywords-java-long-aws-r2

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
| requests answered | NOTE | 5691 answered of 5691 due, 5691 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.3 s knob at start; t = -90.0 s load step on: +5 requests/s; t = -90.0 s load step on: +5 requests/s; t = 0.0 s load step off: -5 requests/s; t = 13.0 s load step on: +5 requests/s; t = 34.0 s load step on: +3 requests/s; t = 81.0 s load step off: -5 requests/s; t = 81.0 s load step off: -5 requests/s; t = 81.0 s load step off: -3 requests/s; t = 141.0 s load step on: +5 requests/s; t = 141.0 s load step on: +5 requests/s; t = 160.1 s resize asked: 800m CPUs / 2Gi; t = 160.2 s cpu limit applied: 0.8 CPUs; t = 160.2 s memory limit applied: 2048 MiB; t = 160.3 s knob asked: 1536 MiB; t = 160.8 s knob set; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 170.0 s load step off: -5 requests/s; t = 170.0 s load step off: -5 requests/s; t = 191.0 s load step on: +3 requests/s; t = 191.0 s load step on: +5 requests/s; t = 191.0 s load step on: +5 requests/s; t = 259.0 s load step off: -3 requests/s; t = 259.0 s load step off: -5 requests/s; t = 259.0 s load step off: -5 requests/s; t = 297.0 s load step on: +5 requests/s; t = 297.0 s load step on: +5 requests/s; t = 307.0 s load step on: +3 requests/s; t = 320.0 s knob asked: 512 MiB; t = 320.6 s knob set; t = 320.7 s resize asked: 400m CPUs / 1Gi; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeError: cannot decrease memory limits; t = 330.0 s load step off: -3 requests/s; t = 335.0 s kubelet ResizeError: cannot decrease memory limits; t = 347.0 s kubelet ResizeError: cannot decrease memory limits; t = 360.3 s cpu limit applied: 0.4 CPUs; t = 360.3 s memory limit applied: 1024 MiB; t = 361.0 s kubelet ResizeCompleted; t = 392.0 s load step off: -5 requests/s; t = 392.0 s load step off: -5 requests/s; t = 440.0 s load step on: +5 requests/s; t = 480.0 s load step off: -5 requests/s |
