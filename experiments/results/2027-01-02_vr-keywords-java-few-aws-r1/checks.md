# Checks of run 2027-01-02_vr-keywords-java-few-aws-r1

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
| requests answered | NOTE | 22478 answered of 22478 due, 22479 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.4 s knob at start; t = -90.0 s load step on: +18 requests/s; t = -90.0 s load step on: +18 requests/s; t = 0.0 s load step off: -18 requests/s; t = 18.0 s load step on: +18 requests/s; t = 30.0 s load step off: -18 requests/s; t = 43.0 s load step off: -18 requests/s; t = 60.0 s load step on: +11 requests/s; t = 60.0 s load step on: +18 requests/s; t = 60.0 s load step on: +18 requests/s; t = 124.0 s load step off: -11 requests/s; t = 124.0 s load step off: -18 requests/s; t = 160.1 s resize asked: 800m CPUs / 2Gi; t = 160.2 s cpu limit applied: 0.8 CPUs; t = 160.2 s memory limit applied: 2048 MiB; t = 160.3 s knob asked: 1536 MiB; t = 160.8 s knob set; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 170.0 s load step off: -18 requests/s; t = 219.0 s load step on: +11 requests/s; t = 219.0 s load step on: +18 requests/s; t = 219.0 s load step on: +18 requests/s; t = 230.0 s load step off: -11 requests/s; t = 242.0 s load step on: +11 requests/s; t = 255.0 s load step off: -18 requests/s; t = 255.0 s load step off: -18 requests/s; t = 255.0 s load step off: -11 requests/s; t = 273.0 s load step on: +18 requests/s; t = 290.0 s load step on: +11 requests/s; t = 290.0 s load step on: +18 requests/s; t = 320.0 s knob asked: 512 MiB; t = 320.7 s knob set; t = 320.8 s resize asked: 400m CPUs / 1Gi; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeError: cannot decrease memory limits; t = 330.0 s load step off: -11 requests/s; t = 330.0 s load step off: -18 requests/s; t = 335.0 s kubelet ResizeError: cannot decrease memory limits; t = 346.3 s cpu limit applied: 0.4 CPUs; t = 346.3 s memory limit applied: 1024 MiB; t = 347.0 s kubelet ResizeCompleted; t = 381.0 s load step on: +11 requests/s; t = 381.0 s load step on: +18 requests/s; t = 444.0 s load step off: -11 requests/s; t = 444.0 s load step off: -18 requests/s; t = 455.0 s load step on: +11 requests/s; t = 455.0 s load step on: +18 requests/s; t = 480.0 s load step off: -18 requests/s; t = 480.0 s load step off: -11 requests/s; t = 480.0 s load step off: -18 requests/s |
