# Checks of run 2027-01-01_heapneed-sessions-aws-r1

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 420 of 420 |
| no second missing: kernel cgroup files | PASS | 420 of 420 |
| no second missing: wrk2 | PASS | 420 of 420 |
| no second missing: laptop clock | PASS | 420 of 420 |
| no second missing: Java GC CPU | PASS | 420 of 420 |
| no second missing: the app's own rows | PASS | 420 of 420 |
| cgroup samples at most 500 ms late | PASS | latest 1.1 ms, median 0.1 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 84001 answered of 84000 due, 84000 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.7 s knob at start; t = 60.0 s knob asked: 320 MiB; t = 61.0 s knob set; t = 120.0 s knob asked: 272 MiB; t = 121.1 s knob set; t = 180.0 s knob asked: 256 MiB; t = 181.0 s knob set; t = 240.0 s knob asked: 240 MiB; t = 241.0 s knob set; t = 300.0 s knob asked: 224 MiB; t = 301.0 s knob set; t = 360.0 s knob asked: 208 MiB; t = 361.0 s knob set |
