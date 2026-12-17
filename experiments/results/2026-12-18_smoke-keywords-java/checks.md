# Checks of run 2026-12-18_smoke-keywords-java

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 150 of 150 |
| no second missing: kernel cgroup files | PASS | 150 of 150 |
| no second missing: wrk2 | PASS | 150 of 150 |
| no second missing: laptop clock | PASS | 150 of 150 |
| no second missing: Java GC CPU | PASS | 150 of 150 |
| no second missing: the app's own rows | PASS | 150 of 150 |
| cgroup samples at most 500 ms late | PASS | latest 1.4 ms, median 0.1 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| requests answered | NOTE | 50250 answered of 50250 due, 50250 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -32.5 s knob at start; t = 50.1 s resize asked: 3 CPUs / 3Gi; t = 50.2 s cpu limit applied: 3 CPUs; t = 50.2 s memory limit applied: 3072 MiB; t = 50.3 s knob asked: 2304 MiB; t = 50.6 s knob set; t = 51.0 s kubelet ResizeStarted; t = 51.0 s kubelet ResizeCompleted; t = 100.0 s knob asked: 1024 MiB; t = 100.3 s knob set; t = 100.4 s resize asked: 2 CPUs / 2Gi; t = 101.0 s kubelet ResizeStarted; t = 101.0 s kubelet ResizeError: cannot decrease memory limits; t = 114.0 s kubelet ResizeError: cannot decrease memory limits; t = 127.0 s kubelet ResizeError: cannot decrease memory limits; t = 139.4 s cpu limit applied: 2 CPUs; t = 139.4 s memory limit applied: 2048 MiB; t = 140.0 s kubelet ResizeCompleted |
