# Both runs together: looked at after the confirmation run, so not a test

| Version | CPUs | App's own CPU | Left over | Data in use | Garbage MiB/s | Real sweet spot | Slow at | Time between collections that would be right |
|---|---|---|---|---|---|---|---|---|
| base | 2 | 1.29 | 0.71 | 324 MiB | 635 | 576 MiB | 512 | 0.22 to 0.51 s |
| more-data | 2 | 1.29 | 0.71 | 641 MiB | 643 | 1216 MiB | 1088 | 0.53 to 1.13 s |
| more-garbage | 2 | 1.35 | 0.65 | 326 MiB | 1260 | 896 MiB | 768 | 0.29 to 0.54 s |
| fewer-cpus | 1.5 | 1.00 | 0.50 | 326 MiB | 634 | 768 MiB | 704 | 0.49 to 0.85 s |
| data-450 (2nd run) | 2 | 1.28 | 0.72 | 486 MiB | 633 | 1024 MiB | 896 | 0.51 to 1.05 s |
| garbage-1.5 (2nd run) | 2 | 1.24 | 0.76 | 325 MiB | 953 | 640 MiB | 512 | 0.14 to 0.41 s |
| data-450-cpus-1.5 (2nd run) | 1.5 | 0.71 | 0.79 | 483 MiB | 631 | 896 MiB | 768 | 0.33 to 0.83 s |
| base (2nd run) | 2 | 1.29 | 0.71 | 325 MiB | 635 | 576 MiB | 512 | 0.21 to 0.51 s |

Which x makes each shape right for the versions (grid of 0.01%):

- Formula 3, all CPUs of the pod: first run's 4 versions 0.96 to 1.34%; all 8 versions **1.17 to 1.34%**
- Variant, only the CPU the app leaves over: first run's 4 versions 2.77 to 3.98%; all 8 versions **3.08 to 3.98%**

Formula 3 with the x fixed before the confirmation run (1.15%), and how far it is from the 25% allowed above the sweet spot:

| Version | Real sweet spot | Most allowed | Formula 3 | Right? |
|---|---|---|---|---|
| base | 576 MiB | 720 MiB | 658 MiB | yes |
| more-data | 1216 MiB | 1520 MiB | 1305 MiB | yes |
| more-garbage | 896 MiB | 1120 MiB | 951 MiB | yes |
| fewer-cpus | 768 MiB | 960 MiB | 760 MiB | yes |
| data-450 (2nd run) | 1024 MiB | 1280 MiB | 982 MiB | yes |
| garbage-1.5 (2nd run) | 640 MiB | 800 MiB | 805 MiB | no, 0.7% over |
| data-450-cpus-1.5 (2nd run) | 896 MiB | 1120 MiB | 1127 MiB | no, 0.6% over |
| base (2nd run) | 576 MiB | 720 MiB | 658 MiB | yes |
