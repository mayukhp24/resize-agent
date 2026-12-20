# Checks of run 2026-12-20_st-sessions-go-normal-r1

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 480 of 480 |
| no second missing: kernel cgroup files | PASS | 480 of 480 |
| no second missing: wrk2 | PASS | 480 of 480 |
| no second missing: laptop clock | PASS | 480 of 480 |
| no second missing: the app's own rows | PASS | 480 of 480 |
| cgroup samples at most 500 ms late | PASS | latest 0.6 ms, median 0.1 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 288000 answered of 288000 due, 287999 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -93.1 s app saw GOMAXPROCS: - -> 2; t = -93.1 s app saw GOMEMLIMIT: - -> 1536; t = -93.0 s knob at start; t = 160.0 s resize asked: 3 CPUs / 3Gi; t = 160.1 s cpu limit applied: 3 CPUs; t = 160.1 s memory limit applied: 3072 MiB; t = 160.2 s knob asked: 2304 MiB; t = 160.2 s knob set; t = 160.3 s app saw GOMEMLIMIT: 1536 -> 2304; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 161.0 s app saw GOMAXPROCS: 2 -> 3; t = 320.0 s knob asked: 1536 MiB; t = 320.0 s knob set; t = 320.0 s app saw GOMEMLIMIT: 2304 -> 1536; t = 320.1 s resize asked: 2 CPUs / 2Gi; t = 320.1 s app saw GOMAXPROCS: 3 -> 2; t = 320.2 s cpu limit applied: 2 CPUs; t = 320.2 s memory limit applied: 2048 MiB; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeCompleted |
