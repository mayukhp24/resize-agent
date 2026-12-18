# Checks of run 2026-12-18_pilot-keywords-java-r3b

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 300 of 300 |
| no second missing: kernel cgroup files | PASS | 300 of 300 |
| no second missing: wrk2 | PASS | 300 of 300 |
| no second missing: laptop clock | PASS | 300 of 300 |
| no second missing: Java GC CPU | PASS | 300 of 300 |
| no second missing: the app's own rows | PASS | 300 of 300 |
| cgroup samples at most 500 ms late | PASS | latest 0.2 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 100500 answered of 100500 due, 100500 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.2 s knob at start; t = 100.1 s resize asked: 3 CPUs / 3Gi; t = 100.2 s cpu limit applied: 3 CPUs; t = 100.2 s memory limit applied: 3072 MiB; t = 100.3 s knob asked: 2304 MiB; t = 100.6 s knob set; t = 101.0 s kubelet ResizeStarted; t = 101.0 s kubelet ResizeCompleted; t = 200.0 s knob asked: 1024 MiB; t = 200.4 s knob set; t = 200.4 s resize asked: 2 CPUs / 2Gi; t = 201.0 s kubelet ResizeStarted; t = 201.0 s kubelet ResizeError: cannot decrease memory limits; t = 211.0 s kubelet ResizeError: cannot decrease memory limits; t = 222.0 s kubelet ResizeError: cannot decrease memory limits; t = 234.0 s cpu limit applied: 2 CPUs; t = 234.0 s memory limit applied: 2048 MiB; t = 235.0 s kubelet ResizeCompleted |
