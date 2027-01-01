# Checks of run 2027-01-01_heapneed-keywords-3cpu-r1

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 420 of 420 |
| no second missing: kernel cgroup files | PASS | 420 of 420 |
| no second missing: wrk2 | PASS | 420 of 420 |
| no second missing: laptop clock | PASS | 420 of 420 |
| no second missing: Java GC CPU | PASS | 420 of 420 |
| no second missing: the app's own rows | PASS | 420 of 420 |
| cgroup samples at most 500 ms late | PASS | latest 1.3 ms, median 0.1 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 140700 answered of 140700 due, 140700 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.2 s knob at start; t = 60.0 s knob asked: 288 MiB; t = 60.3 s knob set; t = 120.0 s knob asked: 240 MiB; t = 120.4 s knob set; t = 180.0 s knob asked: 208 MiB; t = 180.4 s knob set; t = 240.0 s knob asked: 192 MiB; t = 240.4 s knob set; t = 300.0 s knob asked: 176 MiB; t = 300.4 s knob set; t = 360.0 s knob asked: 160 MiB; t = 360.4 s knob set |
