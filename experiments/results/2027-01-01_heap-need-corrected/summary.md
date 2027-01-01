# The heap need formula on all 25 situations measured

A fit, not a test: the formula was chosen on the first 19 (`correct.py`). Its own test, the last 6, it failed (`2027-01-01_heapneed2/summary.md`).

`heap need = L + g x max(T, cost / (x x S))` with T = 0.15 s and x = 2.93%. D-026 is the same without T.

| Situation | Measured | Data in use | Garbage | CPU left free | Slow at | Sweet spot | Most allowed | D-026 | Right? | D-028 | Right? | Left out | Right? |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base | December | 324 MiB | 635 MiB/s | 0.71 CPUs | 512 | 576 | 720 | 641 MiB | yes | 641 MiB | yes | 640 MiB | yes |
| more-data | December | 641 MiB | 643 MiB/s | 0.71 CPUs | 1088 | 1216 | 1520 | 1176 MiB | yes | 1176 MiB | yes | 1173 MiB | yes |
| more-garbage | December | 326 MiB | 1260 MiB/s | 0.65 CPUs | 768 | 896 | 1120 | 959 MiB | yes | 959 MiB | yes | 955 MiB | yes |
| fewer-cpus | December | 326 MiB | 634 MiB/s | 0.50 CPUs | 704 | 768 | 960 | 754 MiB | yes | 754 MiB | yes | 752 MiB | yes |
| data-450 | December | 486 MiB | 633 MiB/s | 0.72 CPUs | 896 | 1024 | 1280 | 907 MiB | yes | 907 MiB | yes | 893 MiB | **too low** |
| garbage-1.5 | December | 325 MiB | 953 MiB/s | 0.76 CPUs | 512 | 640 | 800 | 751 MiB | yes | 751 MiB | yes | 748 MiB | yes |
| data-450-cpus-1.5 | December | 483 MiB | 631 MiB/s | 0.79 CPUs | 768 | 896 | 1120 | 871 MiB | yes | 871 MiB | yes | 869 MiB | yes |
| base (again) | December | 325 MiB | 635 MiB/s | 0.71 CPUs | 512 | 576 | 720 | 642 MiB | yes | 642 MiB | yes | 640 MiB | yes |
| data-375 | December | 404 MiB | 642 MiB/s | 0.71 CPUs | 640 | 704 | 880 | 777 MiB | yes | 777 MiB | yes | 775 MiB | yes |
| garbage-1.75 | December | 326 MiB | 1117 MiB/s | 0.81 CPUs | 512 | 640 | 800 | 785 MiB | yes | 785 MiB | yes | 782 MiB | yes |
| cpus-1.75 | December | 325 MiB | 636 MiB/s | 0.61 CPUs | 576 | 640 | 800 | 688 MiB | yes | 688 MiB | yes | 686 MiB | yes |
| mixed | December | 433 MiB | 789 MiB/s | 0.53 CPUs | 1024 | 1152 | 1440 | 1051 MiB | yes | 1051 MiB | yes | 1020 MiB | **too low** |
| keywords app | December | 96 MiB | 739 MiB/s | 0.76 CPUs | 224 | 320 | 400 | 270 MiB | yes | 270 MiB | yes | 272 MiB | yes |
| sessions app | December | 584 MiB | 17 MiB/s | 1.91 CPUs | none | 608 | 760 | 652 MiB | yes | 652 MiB | yes | 652 MiB | yes |
| keywords-half | 1 Jan, afternoon | 94 MiB | 385 MiB/s | 1.35 CPUs | 176 | 208 | 260 | 173 MiB | **too low** | 193 MiB | yes | 191 MiB | yes |
| keywords-3cpu | 1 Jan, afternoon | 96 MiB | 753 MiB/s | 1.73 CPUs | 208 | 240 | 300 | 196 MiB | **too low** | 253 MiB | yes | 253 MiB | yes |
| keywords-high | 1 Jan, afternoon | 98 MiB | 892 MiB/s | 0.50 CPUs | 272 | 320 | 400 | 389 MiB | yes | 389 MiB | yes | 387 MiB | yes |
| keywords-aws | 1 Jan, afternoon | 95 MiB | 121 MiB/s | 0.18 CPUs | 320 | 512 | 640 | 230 MiB | **too low** | 230 MiB | **too low** | 229 MiB | **too low** |
| sessions-aws | 1 Jan, afternoon | 205 MiB | 8 MiB/s | 0.36 CPUs | none | 208 | 260 | 254 MiB | yes | 254 MiB | yes | 254 MiB | yes |
| kw-250 | 1 Jan, evening | 96 MiB | 566 MiB/s | 1.05 CPUs | 192 | 216 | 270 | 210 MiB | yes | 224 MiB | yes | 224 MiB | yes |
| kw-3cpu-600 | 1 Jan, evening | 99 MiB | 1332 MiB/s | 0.78 CPUs | 288 | 328 | 410 | 381 MiB | yes | 381 MiB | yes | 383 MiB | yes |
| kw-data-3cpu | 1 Jan, evening | 238 MiB | 589 MiB/s | 2.04 CPUs | none | 272 | 340 | 351 MiB | **too high** | 376 MiB | **too high** | 376 MiB | **too high** |
| kw-data-2cpu | 1 Jan, evening | 240 MiB | 741 MiB/s | 0.80 CPUs | 344 | 400 | 500 | 509 MiB | **too high** | 509 MiB | **too high** | 509 MiB | **too high** |
| kw-08cpu | 1 Jan, evening | 95 MiB | 244 MiB/s | 0.39 CPUs | 208 | 256 | 320 | 221 MiB | yes | 221 MiB | yes | 221 MiB | yes |
| kw-04cpu | 1 Jan, evening | 95 MiB | 121 MiB/s | 0.19 CPUs | none | 256 | 320 | 224 MiB | yes | 224 MiB | yes | 223 MiB | yes |

Right: D-026 20 of 25, **D-028 22 of 25**, D-028 with the situation left out 20 of 25.
