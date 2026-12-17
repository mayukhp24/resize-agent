# Checks of run 2026-12-17_driver-test-go

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 150 of 150 |
| no second missing: kernel cgroup files | PASS | 150 of 150 |
| no second missing: wrk2 | PASS | 150 of 150 |
| no second missing: laptop clock | PASS | 150 of 150 |
| no second missing: the app's own rows | PASS | 150 of 150 |
| cgroup samples at most 500 ms late | PASS | latest 0.4 ms, median 0.1 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| requests answered | NOTE | 30000 answered of 30000 due, 29999 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -32.4 s app saw GOMAXPROCS: - -> 2; t = -32.4 s app saw GOMEMLIMIT: - -> 768; t = -32.2 s knob at start; t = 50.1 s resize asked: 4 CPUs / 2Gi; t = 50.2 s cpu limit applied: 4 CPUs; t = 50.2 s memory limit applied: 2048 MiB; t = 50.3 s knob asked: 1536 MiB; t = 50.3 s knob set; t = 50.3 s app saw GOMEMLIMIT: 768 -> 1536; t = 51.0 s kubelet ResizeStarted; t = 51.0 s kubelet ResizeCompleted; t = 51.0 s app saw GOMAXPROCS: 2 -> 4; t = 100.0 s knob asked: 768 MiB; t = 100.0 s knob set; t = 100.0 s app saw GOMEMLIMIT: 1536 -> 768; t = 100.1 s resize asked: 2 CPUs / 1Gi; t = 100.2 s cpu limit applied: 2 CPUs; t = 100.2 s memory limit applied: 1024 MiB; t = 100.4 s app saw GOMAXPROCS: 4 -> 2; t = 101.0 s kubelet ResizeStarted; t = 101.0 s kubelet ResizeCompleted |
