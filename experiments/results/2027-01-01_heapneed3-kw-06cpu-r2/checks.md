# Checks of run 2027-01-01_heapneed3-kw-06cpu-r2

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 540 of 540 |
| no second missing: kernel cgroup files | PASS | 540 of 540 |
| no second missing: wrk2 | PASS | 540 of 540 |
| no second missing: laptop clock | PASS | 540 of 540 |
| no second missing: Java GC CPU | PASS | 540 of 540 |
| no second missing: the app's own rows | PASS | 540 of 540 |
| cgroup samples at most 500 ms late | PASS | latest 0.9 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 43195 answered of 43200 due, 43200 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -182.4 s knob at start; t = 90.0 s knob asked: 320 MiB; t = 91.0 s knob set; t = 180.0 s knob asked: 264 MiB; t = 181.4 s knob set; t = 270.0 s knob asked: 224 MiB; t = 271.2 s knob set; t = 360.0 s knob asked: 196 MiB; t = 361.4 s knob set; t = 450.0 s knob asked: 172 MiB; t = 451.5 s knob set |
