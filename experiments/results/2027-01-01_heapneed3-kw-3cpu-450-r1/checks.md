# Checks of run 2027-01-01_heapneed3-kw-3cpu-450-r1

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 360 of 360 |
| no second missing: kernel cgroup files | PASS | 360 of 360 |
| no second missing: wrk2 | PASS | 360 of 360 |
| no second missing: laptop clock | PASS | 360 of 360 |
| no second missing: Java GC CPU | PASS | 360 of 360 |
| no second missing: the app's own rows | PASS | 360 of 360 |
| cgroup samples at most 500 ms late | PASS | latest 1.5 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 161999 answered of 162000 due, 162000 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.3 s knob at start; t = 60.0 s knob asked: 336 MiB; t = 60.4 s knob set; t = 120.0 s knob asked: 296 MiB; t = 120.4 s knob set; t = 180.0 s knob asked: 264 MiB; t = 180.4 s knob set; t = 240.0 s knob asked: 232 MiB; t = 240.4 s knob set; t = 300.0 s knob asked: 200 MiB; t = 300.4 s knob set |
