# Checks of run 2027-01-01_heapneed2-kw-3cpu-600-r1

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 420 of 420 |
| no second missing: kernel cgroup files | PASS | 420 of 420 |
| no second missing: wrk2 | PASS | 420 of 420 |
| no second missing: laptop clock | PASS | 420 of 420 |
| no second missing: Java GC CPU | PASS | 420 of 420 |
| no second missing: the app's own rows | PASS | 420 of 420 |
| cgroup samples at most 500 ms late | PASS | latest 0.3 ms, median 0.1 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 252000 answered of 252000 due, 252001 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.5 s knob at start; t = 60.0 s knob asked: 512 MiB; t = 60.4 s knob set; t = 120.0 s knob asked: 432 MiB; t = 120.4 s knob set; t = 180.0 s knob asked: 376 MiB; t = 180.4 s knob set; t = 240.0 s knob asked: 328 MiB; t = 240.5 s knob set; t = 300.0 s knob asked: 288 MiB; t = 300.5 s knob set; t = 360.0 s knob asked: 248 MiB; t = 360.5 s knob set |
