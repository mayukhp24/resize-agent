# Checks of run 2026-12-18_pilot-k-sessions-java

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 495 of 495 |
| no second missing: kernel cgroup files | PASS | 495 of 495 |
| no second missing: wrk2 | PASS | 495 of 495 |
| no second missing: laptop clock | PASS | 495 of 495 |
| no second missing: Java GC CPU | PASS | 495 of 495 |
| no second missing: the app's own rows | PASS | 495 of 495 |
| cgroup samples at most 500 ms late | PASS | latest 0.3 ms, median 0.1 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 297000 answered of 297000 due, 297000 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.7 s knob at start; t = 45.0 s knob asked: 832 MiB; t = 45.4 s knob set; t = 90.0 s knob asked: 704 MiB; t = 90.3 s knob set; t = 135.0 s knob asked: 656 MiB; t = 135.3 s knob set; t = 180.0 s knob asked: 624 MiB; t = 180.3 s knob set; t = 225.0 s knob asked: 608 MiB; t = 225.3 s knob set; t = 270.0 s knob asked: 624 MiB; t = 270.3 s knob set; t = 315.0 s knob asked: 656 MiB; t = 315.4 s knob set; t = 360.0 s knob asked: 704 MiB; t = 360.3 s knob set; t = 405.0 s knob asked: 832 MiB; t = 405.3 s knob set; t = 450.0 s knob asked: 1024 MiB; t = 450.3 s knob set |
