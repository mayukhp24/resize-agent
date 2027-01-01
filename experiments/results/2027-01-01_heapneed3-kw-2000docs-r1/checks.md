# Checks of run 2027-01-01_heapneed3-kw-2000docs-r1

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 360 of 360 |
| no second missing: kernel cgroup files | PASS | 360 of 360 |
| no second missing: wrk2 | PASS | 360 of 360 |
| no second missing: laptop clock | PASS | 360 of 360 |
| no second missing: Java GC CPU | PASS | 360 of 360 |
| no second missing: the app's own rows | PASS | 360 of 360 |
| cgroup samples at most 500 ms late | PASS | latest 0.6 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 107992 answered of 108000 due, 108000 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.5 s knob at start; t = 60.0 s knob asked: 384 MiB; t = 60.4 s knob set; t = 120.0 s knob asked: 336 MiB; t = 120.4 s knob set; t = 180.0 s knob asked: 296 MiB; t = 180.5 s knob set; t = 240.0 s knob asked: 256 MiB; t = 240.6 s knob set; t = 300.0 s knob asked: 224 MiB; t = 300.6 s knob set |
