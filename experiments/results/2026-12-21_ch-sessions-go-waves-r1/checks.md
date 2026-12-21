# Checks of run 2026-12-21_ch-sessions-go-waves-r1

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 480 of 480 |
| no second missing: kernel cgroup files | PASS | 480 of 480 |
| no second missing: wrk2 | PASS | 480 of 480 |
| no second missing: laptop clock | PASS | 480 of 480 |
| no second missing: the app's own rows | PASS | 480 of 480 |
| cgroup samples at most 500 ms late | PASS | latest 0.6 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 233623 answered of 233624 due, 233623 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.8 s app saw GOMAXPROCS: - -> 2; t = -92.8 s app saw GOMEMLIMIT: - -> 1536; t = -92.6 s knob at start; t = -90.0 s load step on: +200 requests/s; t = -90.0 s load step on: +200 requests/s; t = 0.0 s load step off: -200 requests/s; t = 10.0 s load step off: -200 requests/s; t = 30.0 s load step on: +200 requests/s; t = 50.0 s load step on: +200 requests/s; t = 70.0 s load step on: +120 requests/s; t = 90.0 s load step off: -120 requests/s; t = 110.0 s load step off: -200 requests/s; t = 130.0 s load step off: -200 requests/s; t = 150.0 s load step on: +200 requests/s; t = 160.1 s resize asked: 3 CPUs / 3Gi; t = 160.2 s cpu limit applied: 3 CPUs; t = 160.2 s memory limit applied: 3072 MiB; t = 160.3 s knob asked: 2304 MiB; t = 160.3 s knob set; t = 160.3 s app saw GOMEMLIMIT: 1536 -> 2304; t = 160.4 s app saw GOMAXPROCS: 2 -> 3; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 170.0 s load step on: +200 requests/s; t = 190.0 s load step on: +120 requests/s; t = 210.0 s load step off: -120 requests/s; t = 230.0 s load step off: -200 requests/s; t = 250.0 s load step off: -200 requests/s; t = 270.0 s load step on: +200 requests/s; t = 290.0 s load step on: +200 requests/s; t = 310.0 s load step on: +120 requests/s; t = 320.0 s knob asked: 1536 MiB; t = 320.0 s knob set; t = 320.0 s app saw GOMEMLIMIT: 2304 -> 1536; t = 320.1 s resize asked: 2 CPUs / 2Gi; t = 320.2 s cpu limit applied: 2 CPUs; t = 320.2 s memory limit applied: 2048 MiB; t = 320.5 s app saw GOMAXPROCS: 3 -> 2; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeCompleted; t = 330.0 s load step off: -120 requests/s; t = 350.0 s load step off: -200 requests/s; t = 370.0 s load step off: -200 requests/s; t = 390.0 s load step on: +200 requests/s; t = 410.0 s load step on: +200 requests/s; t = 430.0 s load step on: +120 requests/s; t = 450.0 s load step off: -120 requests/s; t = 470.0 s load step off: -200 requests/s; t = 480.0 s load step off: -200 requests/s |
