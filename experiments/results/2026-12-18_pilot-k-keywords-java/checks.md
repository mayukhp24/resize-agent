# Checks of run 2026-12-18_pilot-k-keywords-java

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 495 of 495 |
| no second missing: kernel cgroup files | PASS | 495 of 495 |
| no second missing: wrk2 | PASS | 495 of 495 |
| no second missing: laptop clock | PASS | 495 of 495 |
| no second missing: Java GC CPU | PASS | 495 of 495 |
| no second missing: the app's own rows | PASS | 495 of 495 |
| cgroup samples at most 500 ms late | PASS | latest 3.2 ms, median 0.1 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 165825 answered of 165825 due, 165825 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.1 s knob at start; t = 45.0 s knob asked: 512 MiB; t = 45.5 s knob set; t = 90.0 s knob asked: 320 MiB; t = 90.6 s knob set; t = 135.0 s knob asked: 224 MiB; t = 135.6 s knob set; t = 180.0 s knob asked: 176 MiB; t = 180.8 s knob set; t = 225.0 s knob asked: 144 MiB; t = 225.7 s knob set; t = 270.0 s knob asked: 176 MiB; t = 270.7 s knob set; t = 315.0 s knob asked: 224 MiB; t = 315.7 s knob set; t = 360.0 s knob asked: 320 MiB; t = 360.7 s knob set; t = 405.0 s knob asked: 512 MiB; t = 405.5 s knob set; t = 450.0 s knob asked: 1024 MiB; t = 450.5 s knob set |
