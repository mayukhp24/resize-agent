# Checks of run 2027-01-01_heapneed3-early-r1

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 300 of 300 |
| no second missing: kernel cgroup files | PASS | 300 of 300 |
| no second missing: wrk2 | PASS | 300 of 300 |
| no second missing: laptop clock | PASS | 300 of 300 |
| no second missing: Java GC CPU | PASS | 300 of 300 |
| no second missing: the app's own rows | PASS | 300 of 300 |
| cgroup samples at most 500 ms late | PASS | latest 0.5 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 16500 answered of 16500 due, 16500 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.6 s knob at start; t = 60.0 s knob asked: 320 MiB; t = 61.8 s knob set; t = 120.0 s knob asked: 256 MiB; t = 121.8 s knob set |
