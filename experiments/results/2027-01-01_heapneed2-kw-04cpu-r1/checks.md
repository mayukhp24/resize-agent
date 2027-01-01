# Checks of run 2027-01-01_heapneed2-kw-04cpu-r1

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 900 of 900 |
| no second missing: kernel cgroup files | PASS | 900 of 900 |
| no second missing: wrk2 | PASS | 900 of 900 |
| no second missing: laptop clock | PASS | 900 of 900 |
| no second missing: Java GC CPU | PASS | 900 of 900 |
| no second missing: the app's own rows | PASS | 900 of 900 |
| cgroup samples at most 500 ms late | PASS | latest 1.4 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 49500 answered of 49500 due, 49500 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -242.6 s knob at start; t = 180.0 s knob asked: 640 MiB; t = 181.9 s knob set; t = 360.0 s knob asked: 448 MiB; t = 362.2 s knob set; t = 540.0 s knob asked: 352 MiB; t = 541.8 s knob set; t = 720.0 s knob asked: 256 MiB; t = 722.1 s knob set |
