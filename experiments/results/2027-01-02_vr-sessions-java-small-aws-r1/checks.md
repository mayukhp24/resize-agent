# Checks of run 2027-01-02_vr-sessions-java-small-aws-r1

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
| requests answered | NOTE | 489856 answered of 489856 due, 489856 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.1 s knob at start; t = -90.0 s load step on: +400 requests/s; t = -90.0 s load step on: +400 requests/s; t = 0.0 s load step on: +240 requests/s; t = 25.0 s load step off: -400 requests/s; t = 25.0 s load step off: -240 requests/s; t = 46.0 s load step on: +240 requests/s; t = 46.0 s load step on: +400 requests/s; t = 108.0 s load step off: -240 requests/s; t = 150.0 s load step off: -400 requests/s; t = 160.1 s resize asked: 800m CPUs / 2Gi; t = 160.2 s cpu limit applied: 0.8 CPUs; t = 160.2 s memory limit applied: 2048 MiB; t = 160.3 s knob asked: 1536 MiB; t = 160.8 s knob set; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 170.0 s load step off: -400 requests/s; t = 181.0 s load step on: +240 requests/s; t = 181.0 s load step on: +400 requests/s; t = 181.0 s load step on: +400 requests/s; t = 223.0 s load step off: -240 requests/s; t = 223.0 s load step off: -400 requests/s; t = 223.0 s load step off: -400 requests/s; t = 243.0 s load step on: +400 requests/s; t = 279.0 s load step on: +240 requests/s; t = 279.0 s load step on: +400 requests/s; t = 297.0 s load step off: -240 requests/s; t = 297.0 s load step off: -400 requests/s; t = 320.0 s knob asked: 512 MiB; t = 320.6 s knob set; t = 320.7 s resize asked: 400m CPUs / 1Gi; t = 320.8 s cpu limit applied: 0.4 CPUs; t = 320.8 s memory limit applied: 1024 MiB; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeCompleted; t = 330.0 s load step on: +240 requests/s; t = 330.0 s load step on: +400 requests/s; t = 350.0 s load step off: -240 requests/s; t = 350.0 s load step off: -400 requests/s; t = 368.0 s load step off: -400 requests/s; t = 418.0 s load step on: +240 requests/s; t = 418.0 s load step on: +400 requests/s; t = 418.0 s load step on: +400 requests/s; t = 442.0 s load step off: -240 requests/s; t = 442.0 s load step off: -400 requests/s; t = 442.0 s load step off: -400 requests/s; t = 462.0 s load step on: +400 requests/s; t = 462.0 s load step on: +400 requests/s; t = 480.0 s load step off: -400 requests/s; t = 480.0 s load step off: -400 requests/s |
