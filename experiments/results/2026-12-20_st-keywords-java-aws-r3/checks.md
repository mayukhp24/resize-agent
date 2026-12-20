# Checks of run 2026-12-20_st-keywords-java-aws-r3

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 480 of 480 |
| no second missing: kernel cgroup files | PASS | 480 of 480 |
| no second missing: wrk2 | PASS | 480 of 480 |
| no second missing: laptop clock | PASS | 480 of 480 |
| no second missing: Java GC CPU | PASS | 480 of 480 |
| no second missing: the app's own rows | PASS | 480 of 480 |
| cgroup samples at most 500 ms late | PASS | latest 0.9 ms, median 0.1 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 26400 answered of 26400 due, 26400 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.8 s knob at start; t = 160.0 s resize asked: 800m CPUs / 2Gi; t = 160.1 s cpu limit applied: 0.8 CPUs; t = 160.1 s memory limit applied: 2048 MiB; t = 160.2 s knob asked: 1536 MiB; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 161.1 s knob set; t = 320.0 s knob asked: 512 MiB; t = 320.6 s knob set; t = 320.7 s resize asked: 400m CPUs / 1Gi; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeError: cannot decrease memory limits; t = 335.0 s kubelet ResizeError: cannot decrease memory limits; t = 350.0 s kubelet ResizeError: cannot decrease memory limits; t = 363.0 s kubelet ResizeError: cannot decrease memory limits; t = 376.0 s cpu limit applied: 0.4 CPUs; t = 376.0 s memory limit applied: 1024 MiB; t = 377.0 s kubelet ResizeCompleted |
