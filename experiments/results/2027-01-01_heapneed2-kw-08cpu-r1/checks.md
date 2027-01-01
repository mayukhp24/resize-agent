# Checks of run 2027-01-01_heapneed2-kw-08cpu-r1

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 630 of 630 |
| no second missing: kernel cgroup files | PASS | 630 of 630 |
| no second missing: wrk2 | PASS | 630 of 630 |
| no second missing: laptop clock | PASS | 630 of 630 |
| no second missing: Java GC CPU | PASS | 630 of 630 |
| no second missing: the app's own rows | PASS | 630 of 630 |
| cgroup samples at most 500 ms late | PASS | latest 0.3 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 69300 answered of 69300 due, 69300 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -182.3 s knob at start; t = 90.0 s knob asked: 512 MiB; t = 91.1 s knob set; t = 180.0 s knob asked: 432 MiB; t = 180.9 s knob set; t = 270.0 s knob asked: 368 MiB; t = 270.9 s knob set; t = 360.0 s knob asked: 312 MiB; t = 360.8 s knob set; t = 450.0 s knob asked: 256 MiB; t = 451.0 s knob set; t = 540.0 s knob asked: 208 MiB; t = 540.9 s knob set |
