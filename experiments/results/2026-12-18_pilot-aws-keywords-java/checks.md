# Checks of run 2026-12-18_pilot-aws-keywords-java

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 150 of 150 |
| no second missing: kernel cgroup files | PASS | 150 of 150 |
| no second missing: wrk2 | PASS | 150 of 150 |
| no second missing: laptop clock | PASS | 150 of 150 |
| no second missing: Java GC CPU | PASS | 150 of 150 |
| no second missing: the app's own rows | PASS | 150 of 150 |
| cgroup samples at most 500 ms late | PASS | latest 0.3 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 8250 answered of 8250 due, 8250 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -32.9 s knob at start; t = 50.1 s resize asked: 800m CPUs / 2Gi; t = 50.2 s cpu limit applied: 0.8 CPUs; t = 50.2 s memory limit applied: 2048 MiB; t = 50.3 s knob asked: 1536 MiB; t = 50.9 s knob set; t = 51.0 s kubelet ResizeStarted; t = 51.0 s kubelet ResizeCompleted; t = 100.0 s knob asked: 512 MiB; t = 100.7 s knob set; t = 100.7 s resize asked: 400m CPUs / 1Gi; t = 101.0 s kubelet ResizeStarted; t = 101.0 s kubelet ResizeError: cannot decrease memory limits; t = 115.0 s kubelet ResizeError: cannot decrease memory limits; t = 128.0 s kubelet ResizeError: cannot decrease memory limits; t = 142.0 s cpu limit applied: 0.4 CPUs; t = 142.0 s memory limit applied: 1024 MiB; t = 143.0 s kubelet ResizeCompleted |
