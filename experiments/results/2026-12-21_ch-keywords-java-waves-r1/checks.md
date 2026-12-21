# Checks of run 2026-12-21_ch-keywords-java-waves-r1

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 480 of 480 |
| no second missing: kernel cgroup files | PASS | 480 of 480 |
| no second missing: wrk2 | PASS | 480 of 480 |
| no second missing: laptop clock | PASS | 480 of 480 |
| no second missing: Java GC CPU | PASS | 480 of 480 |
| no second missing: the app's own rows | PASS | 480 of 480 |
| cgroup samples at most 500 ms late | PASS | latest 0.3 ms, median 0.1 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 130820 answered of 130819 due, 130819 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.5 s knob at start; t = -90.0 s load step on: +112 requests/s; t = -90.0 s load step on: +112 requests/s; t = 0.0 s load step off: -112 requests/s; t = 10.0 s load step off: -112 requests/s; t = 30.0 s load step on: +112 requests/s; t = 50.0 s load step on: +112 requests/s; t = 70.0 s load step on: +67 requests/s; t = 90.0 s load step off: -67 requests/s; t = 110.0 s load step off: -112 requests/s; t = 130.0 s load step off: -112 requests/s; t = 150.0 s load step on: +112 requests/s; t = 160.1 s resize asked: 3 CPUs / 3Gi; t = 160.2 s cpu limit applied: 3 CPUs; t = 160.2 s memory limit applied: 3072 MiB; t = 160.3 s knob asked: 2304 MiB; t = 160.6 s knob set; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 170.0 s load step on: +112 requests/s; t = 190.0 s load step on: +67 requests/s; t = 210.0 s load step off: -67 requests/s; t = 230.0 s load step off: -112 requests/s; t = 250.0 s load step off: -112 requests/s; t = 270.0 s load step on: +112 requests/s; t = 290.0 s load step on: +112 requests/s; t = 310.0 s load step on: +67 requests/s; t = 320.0 s knob asked: 1024 MiB; t = 320.4 s knob set; t = 320.4 s resize asked: 2 CPUs / 2Gi; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeError: cannot decrease memory limits; t = 330.0 s load step off: -67 requests/s; t = 336.0 s kubelet ResizeError: cannot decrease memory limits; t = 349.3 s cpu limit applied: 2 CPUs; t = 349.3 s memory limit applied: 2048 MiB; t = 350.0 s kubelet ResizeCompleted; t = 350.0 s load step off: -112 requests/s; t = 370.0 s load step off: -112 requests/s; t = 390.0 s load step on: +112 requests/s; t = 410.0 s load step on: +112 requests/s; t = 430.0 s load step on: +67 requests/s; t = 450.0 s load step off: -67 requests/s; t = 470.0 s load step off: -112 requests/s; t = 480.0 s load step off: -112 requests/s |
