# Checks of run 2026-12-20_st-keywords-go-normal-r2

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 480 of 480 |
| no second missing: kernel cgroup files | PASS | 480 of 480 |
| no second missing: wrk2 | PASS | 480 of 480 |
| no second missing: laptop clock | PASS | 480 of 480 |
| no second missing: the app's own rows | PASS | 480 of 480 |
| cgroup samples at most 500 ms late | PASS | latest 0.7 ms, median 0.1 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 256800 answered of 256800 due, 256799 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -93.2 s app saw GOMAXPROCS: - -> 2; t = -93.2 s app saw GOMEMLIMIT: - -> 1536; t = -92.3 s knob at start; t = 160.1 s resize asked: 3 CPUs / 3Gi; t = 160.2 s cpu limit applied: 3 CPUs; t = 160.2 s memory limit applied: 3072 MiB; t = 160.3 s knob asked: 2304 MiB; t = 160.3 s knob set; t = 160.3 s app saw GOMEMLIMIT: 1536 -> 2304; t = 160.8 s app saw GOMAXPROCS: 2 -> 3; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 320.0 s knob asked: 1536 MiB; t = 320.0 s knob set; t = 320.0 s app saw GOMEMLIMIT: 2304 -> 1536; t = 320.1 s resize asked: 2 CPUs / 2Gi; t = 320.2 s cpu limit applied: 2 CPUs; t = 320.2 s memory limit applied: 2048 MiB; t = 320.9 s app saw GOMAXPROCS: 3 -> 2; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeCompleted |
