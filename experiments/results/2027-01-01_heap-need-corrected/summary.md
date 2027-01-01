# The heap need formula, corrected after its test failed

A fit, not a test: the correction was chosen on these runs (`correct.py`). The test is `confirm_apps2.py`, on new runs.

## Why the formula of D-026 asked for too little

At a heap limit that is a little too small, the keyword app's cleanups don't get a bit more frequent, they jump: ZGC starts the next one as soon as the last one ends.
D-026 only asked whether cleanups take too much CPU. With little data in use one cleanup is so cheap that the formula allowed more of them per second than ZGC can keep up with.

| Situation | Smallest fast limit | Cleanups per second there | Largest slow limit | Cleanups per second there |
|---|---|---|---|---|
| keywords-half | 208 MiB | 19.4 | 176 MiB | 117.7 |
| keywords-3cpu | 240 MiB | 15.7 | 208 MiB | 102.1 |
| keywords-high | 320 MiB | 8.3 | 272 MiB | 22.4 |
| keywords-aws | 512 MiB | 0.4 | 320 MiB | 1.0 |
| sessions-aws | 208 MiB | 1.8 | none |  |

## The corrected formula on all 19

`heap need = L + g x max(T, cost / (x x S))` with T = 0.15 s, x = 2.93% (unchanged), and x = 1% for pods with less than 1 CPU.

| Situation | Data in use | Garbage | CPU left free | Slow at | Sweet spot | Most allowed | D-026 | Right? | Corrected | Right? | T that would be right | x that would be right |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base | 324 MiB | 635 MiB/s | 0.71 CPUs | 512 | 576 | 720 | 641 MiB | yes | 641 MiB | yes | 0.00 to 0.51 s | 2.27 to 5.72% |
| more-data | 641 MiB | 643 MiB/s | 0.71 CPUs | 1088 | 1216 | 1520 | 1176 MiB | yes | 1176 MiB | yes | 0.00 s or more | 1.69 to 3.61% |
| more-garbage | 326 MiB | 1260 MiB/s | 0.65 CPUs | 768 | 896 | 1120 | 959 MiB | yes | 959 MiB | yes | 0.00 to 0.55 s | 2.30 to 4.35% |
| fewer-cpus | 326 MiB | 634 MiB/s | 0.50 CPUs | 704 | 768 | 960 | 754 MiB | yes | 754 MiB | yes | 0.00 to 0.87 s | 1.90 to 3.38% |
| data-450 | 486 MiB | 633 MiB/s | 0.72 CPUs | 896 | 1024 | 1280 | 907 MiB | yes | 907 MiB | yes | 0.00 s or more | 1.44 to 3.02% |
| garbage-1.5 | 325 MiB | 953 MiB/s | 0.76 CPUs | 512 | 640 | 800 | 751 MiB | yes | 751 MiB | yes | 0.00 to 0.42 s | 2.59% or more |
| data-450-cpus-1.5 | 483 MiB | 631 MiB/s | 0.79 CPUs | 768 | 896 | 1120 | 871 MiB | yes | 871 MiB | yes | 0.00 to 0.86 s | 1.66 to 4.28% |
| base (again) | 325 MiB | 635 MiB/s | 0.71 CPUs | 512 | 576 | 720 | 642 MiB | yes | 642 MiB | yes | 0.00 to 0.51 s | 2.27 to 5.72% |
| data-375 | 404 MiB | 642 MiB/s | 0.71 CPUs | 640 | 704 | 880 | 777 MiB | yes | 777 MiB | yes | 0.00 to 0.62 s | 2.22 to 5.18% |
| garbage-1.75 | 326 MiB | 1117 MiB/s | 0.81 CPUs | 512 | 640 | 800 | 785 MiB | yes | 785 MiB | yes | 0.00 to 0.36 s | 2.83% or more |
| cpus-1.75 | 325 MiB | 636 MiB/s | 0.61 CPUs | 576 | 640 | 800 | 688 MiB | yes | 688 MiB | yes | 0.00 to 0.63 s | 2.16 to 4.57% |
| mixed | 433 MiB | 789 MiB/s | 0.53 CPUs | 1024 | 1152 | 1440 | 1051 MiB | yes | 1051 MiB | yes | 0.00 s or more | 1.73 to 3.07% |
| keywords app | 96 MiB | 739 MiB/s | 0.76 CPUs | 224 | 320 | 400 | 270 MiB | yes | 270 MiB | yes | 0.00 to 0.34 s | 1.51% or more |
| sessions app | 584 MiB | 17 MiB/s | 1.91 CPUs | 0 | 608 | 760 | 652 MiB | yes | 652 MiB | yes | 0.00 s or more | 0.20% or more |
| keywords-half (new) | 94 MiB | 385 MiB/s | 1.35 CPUs | 176 | 208 | 260 | 173 MiB | NO | 193 MiB | yes | 0.11 to 0.31 s | 0.92% or more |
| keywords-3cpu (new) | 96 MiB | 753 MiB/s | 1.73 CPUs | 208 | 240 | 300 | 196 MiB | NO | 253 MiB | yes | 0.10 to 0.20 s | 1.09% or more |
| keywords-high (new) | 98 MiB | 892 MiB/s | 0.50 CPUs | 272 | 320 | 400 | 389 MiB | yes | 389 MiB | yes | 0.00 to 0.28 s | 2.81% or more |
| keywords-aws (new) | 95 MiB | 121 MiB/s | 0.18 CPUs | 320 | 512 | 640 | 230 MiB | NO | 416 MiB | yes | 0.00 s or more | 0.56 to 1.51% |
| sessions-aws (new) | 205 MiB | 8 MiB/s | 0.36 CPUs | 0 | 208 | 260 | 254 MiB | yes | 264 MiB | NO | none | 1.33% or more |

Right: D-026 16 of 19, corrected **18 of 19**. T = 0.11 to 0.20 s is right for all 17 situations with at least 1 CPU.
