# Checks of run 2027-01-01_heapneed3-kw-4000docs-r2

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 360 of 360 |
| no second missing: kernel cgroup files | PASS | 360 of 360 |
| no second missing: wrk2 | PASS | 360 of 360 |
| no second missing: laptop clock | PASS | 360 of 360 |
| no second missing: Java GC CPU | PASS | 360 of 360 |
| no second missing: the app's own rows | PASS | 360 of 360 |
| cgroup samples at most 500 ms late | PASS | latest 0.7 ms, median 0.1 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 72000 answered of 72000 due, 72000 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.0 s knob at start; t = 60.0 s knob asked: 528 MiB; t = 60.4 s knob set; t = 120.0 s knob asked: 464 MiB; t = 120.4 s knob set; t = 180.0 s knob asked: 416 MiB; t = 180.5 s knob set; t = 240.0 s knob asked: 376 MiB; t = 240.5 s knob set; t = 300.0 s knob asked: 336 MiB; t = 300.5 s knob set |
