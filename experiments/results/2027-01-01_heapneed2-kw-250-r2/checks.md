# Checks of run 2027-01-01_heapneed2-kw-250-r2

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 420 of 420 |
| no second missing: kernel cgroup files | PASS | 420 of 420 |
| no second missing: wrk2 | PASS | 420 of 420 |
| no second missing: laptop clock | PASS | 420 of 420 |
| no second missing: Java GC CPU | PASS | 420 of 420 |
| no second missing: the app's own rows | PASS | 420 of 420 |
| cgroup samples at most 500 ms late | PASS | latest 2.0 ms, median 0.1 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 105000 answered of 105000 due, 105000 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.6 s knob at start; t = 60.0 s knob asked: 320 MiB; t = 60.4 s knob set; t = 120.0 s knob asked: 272 MiB; t = 120.4 s knob set; t = 180.0 s knob asked: 240 MiB; t = 180.4 s knob set; t = 240.0 s knob asked: 216 MiB; t = 240.4 s knob set; t = 300.0 s knob asked: 192 MiB; t = 300.5 s knob set; t = 360.0 s knob asked: 168 MiB; t = 360.6 s knob set |
