# Checks of run 2026-12-18_smoke-sessions-go

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 150 of 150 |
| no second missing: kernel cgroup files | PASS | 150 of 150 |
| no second missing: wrk2 | PASS | 150 of 150 |
| no second missing: laptop clock | PASS | 150 of 150 |
| no second missing: the app's own rows | PASS | 150 of 150 |
| cgroup samples at most 500 ms late | PASS | latest 0.3 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| requests answered | NOTE | 90001 answered of 90000 due, 90001 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -32.9 s app saw GOMAXPROCS: - -> 2; t = -32.9 s app saw GOMEMLIMIT: - -> 1536; t = -32.7 s knob at start; t = 50.1 s resize asked: 3 CPUs / 3Gi; t = 50.2 s cpu limit applied: 3 CPUs; t = 50.2 s memory limit applied: 3072 MiB; t = 50.2 s app saw GOMAXPROCS: 2 -> 3; t = 50.3 s knob asked: 2304 MiB; t = 50.3 s knob set; t = 50.3 s app saw GOMEMLIMIT: 1536 -> 2304; t = 51.0 s kubelet ResizeStarted; t = 51.0 s kubelet ResizeCompleted; t = 100.0 s knob asked: 1536 MiB; t = 100.0 s knob set; t = 100.0 s app saw GOMEMLIMIT: 2304 -> 1536; t = 100.1 s resize asked: 2 CPUs / 2Gi; t = 100.2 s cpu limit applied: 2 CPUs; t = 100.2 s memory limit applied: 2048 MiB; t = 100.2 s app saw GOMAXPROCS: 3 -> 2; t = 101.0 s kubelet ResizeStarted; t = 101.0 s kubelet ResizeCompleted |
