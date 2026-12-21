# Checks of run 2026-12-21_ch-keywords-java-waves-aws-r1

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 480 of 480 |
| no second missing: kernel cgroup files | PASS | 480 of 480 |
| no second missing: wrk2 | PASS | 480 of 480 |
| no second missing: laptop clock | PASS | 480 of 480 |
| no second missing: Java GC CPU | PASS | 480 of 480 |
| no second missing: the app's own rows | PASS | 480 of 480 |
| cgroup samples at most 500 ms late | PASS | latest 0.4 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 21054 answered of 21054 due, 21054 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.0 s knob at start; t = -90.0 s load step on: +18 requests/s; t = -90.0 s load step on: +18 requests/s; t = 0.0 s load step off: -18 requests/s; t = 10.0 s load step off: -18 requests/s; t = 30.0 s load step on: +18 requests/s; t = 50.0 s load step on: +18 requests/s; t = 70.0 s load step on: +11 requests/s; t = 90.0 s load step off: -11 requests/s; t = 110.0 s load step off: -18 requests/s; t = 130.0 s load step off: -18 requests/s; t = 150.0 s load step on: +18 requests/s; t = 160.1 s resize asked: 800m CPUs / 2Gi; t = 160.2 s cpu limit applied: 0.8 CPUs; t = 160.2 s memory limit applied: 2048 MiB; t = 160.3 s knob asked: 1536 MiB; t = 160.9 s knob set; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 170.0 s load step on: +18 requests/s; t = 190.0 s load step on: +11 requests/s; t = 210.0 s load step off: -11 requests/s; t = 230.0 s load step off: -18 requests/s; t = 250.0 s load step off: -18 requests/s; t = 270.0 s load step on: +18 requests/s; t = 290.0 s load step on: +18 requests/s; t = 310.0 s load step on: +11 requests/s; t = 320.0 s knob asked: 512 MiB; t = 320.6 s knob set; t = 320.6 s resize asked: 400m CPUs / 1Gi; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeError: cannot decrease memory limits; t = 330.0 s load step off: -11 requests/s; t = 337.0 s kubelet ResizeError: cannot decrease memory limits; t = 350.0 s load step off: -18 requests/s; t = 352.0 s kubelet ResizeError: cannot decrease memory limits; t = 366.3 s memory limit applied: 1024 MiB; t = 366.4 s cpu limit applied: 0.4 CPUs; t = 367.0 s kubelet ResizeCompleted; t = 370.0 s load step off: -18 requests/s; t = 390.0 s load step on: +18 requests/s; t = 410.0 s load step on: +18 requests/s; t = 430.0 s load step on: +11 requests/s; t = 450.0 s load step off: -11 requests/s; t = 470.0 s load step off: -18 requests/s; t = 480.0 s load step off: -18 requests/s |
