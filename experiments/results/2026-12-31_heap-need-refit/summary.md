# The heap need formula, fitted again on all 14 heap limit tests

A fit, not a test: every run here was known when the formula was chosen (`refit.py`). The test is `confirm_apps.py`.

- D-020's formula: no value of x fits all 14.
- One cleanup costs **2.08 ms + 19.1 µs for each MiB of data in use**. D-020 had no fixed part; the keyword finder has little data in use, so the fixed part matters there.
- ZGC starts a cleanup **31.7 MiB + 4.96% of the limit** before the heap is full. D-020 used 10% of the limit, too little for small heaps.
- **x = 2.93%**, the middle of 2.83 to 3.02%, the values that fit all 14.

Left out: the answer when the version itself isn't used to choose the cost or x.

| Version | Data in use | Garbage | CPU left free | Slow at | Sweet spot | Most allowed | New formula | Right? | Left out | Right? |
|---|---|---|---|---|---|---|---|---|---|---|
| base | 324 MiB | 635 MiB/s | 0.71 CPUs | 512 | 576 | 720 | 642 MiB | yes | 642 MiB | yes |
| more-data | 641 MiB | 643 MiB/s | 0.71 CPUs | 1088 | 1216 | 1520 | 1177 MiB | yes | 1165 MiB | yes |
| more-garbage | 326 MiB | 1260 MiB/s | 0.65 CPUs | 768 | 896 | 1120 | 959 MiB | yes | 961 MiB | yes |
| fewer-cpus | 326 MiB | 634 MiB/s | 0.50 CPUs | 704 | 768 | 960 | 754 MiB | yes | 756 MiB | yes |
| data-450 | 486 MiB | 633 MiB/s | 0.72 CPUs | 896 | 1024 | 1280 | 907 MiB | yes | 904 MiB | yes |
| garbage-1.5 | 325 MiB | 953 MiB/s | 0.76 CPUs | 512 | 640 | 800 | 751 MiB | yes | 752 MiB | yes |
| data-450-cpus-1.5 | 483 MiB | 631 MiB/s | 0.79 CPUs | 768 | 896 | 1120 | 871 MiB | yes | 871 MiB | yes |
| base (again) | 325 MiB | 635 MiB/s | 0.71 CPUs | 512 | 576 | 720 | 642 MiB | yes | 642 MiB | yes |
| data-375 | 404 MiB | 642 MiB/s | 0.71 CPUs | 640 | 704 | 880 | 778 MiB | yes | 778 MiB | yes |
| garbage-1.75 | 326 MiB | 1117 MiB/s | 0.81 CPUs | 512 | 640 | 800 | 785 MiB | yes | 805 MiB | NO |
| cpus-1.75 | 325 MiB | 636 MiB/s | 0.61 CPUs | 576 | 640 | 800 | 688 MiB | yes | 688 MiB | yes |
| mixed | 433 MiB | 789 MiB/s | 0.53 CPUs | 1024 | 1152 | 1440 | 1051 MiB | yes | 1052 MiB | yes |
| keywords app | 96 MiB | 753 MiB/s | 0.74 CPUs | 224 | 320 | 400 | 270 MiB | yes | 243 MiB | yes |
| sessions app | 584 MiB | 17 MiB/s | 1.91 CPUs | 0 | 608 | 760 | 652 MiB | yes | 652 MiB | yes |

**Left out, 13 of 14 are right.** The session store was fast at every limit tried, so only "not too much" is checked there.
