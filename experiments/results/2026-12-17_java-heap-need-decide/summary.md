Java with ZGC, 2 rounds with new pods, 600 requests per second, 60 s measured per limit. Values are the average of the rounds.

## Version data-375 (2 CPUs)

Real sweet spot: **704 MiB** (slow at 640 MiB). Data in use 404 MiB, garbage 642 MiB/s, CPU per cleanup 15.6 ms.

| Heap limit | p99 | p99 per round | Fast? | Memory of the pod | Highest heap use | Cleanups per second | Cleanup CPU, share of the pod | Throttled | Data in use | Garbage MiB/s | Cleanup starts at |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 512 MiB | 31.24 ms | 26.52, 35.95 | no | 782 MiB | 555 MiB | 43.39 | 33.8% | 45.56% | 401 MiB | 706 | 97% of the limit |
| 576 MiB | 18.89 ms | 18.14, 19.65 | no | 835 MiB | 554 MiB | 22.44 | 14.6% | 6.78% | 401 MiB | 666 | 90% of the limit |
| 640 MiB | 9.83 ms | 10.52, 9.14 | no | 900 MiB | 608 MiB | 7.99 | 5.7% | 1.86% | 402 MiB | 650 | 90% of the limit |
| 704 MiB | 5.11 ms | 5.01, 5.20 | yes | 871 MiB | 656 MiB | 5.11 | 3.7% | 0.94% | 404 MiB | 642 | 91% of the limit |
| 832 MiB | 4.06 ms | 4.04, 4.08 | yes | 986 MiB | 773 MiB | 2.67 | 2.5% | 0.68% | 404 MiB | 635 | 91% of the limit |
| 1024 MiB | 4.01 ms | 3.98, 4.04 | yes | 1162 MiB | 961 MiB | 1.64 | 1.8% | 0.34% | 410 MiB | 631 | 92% of the limit |
| 1536 MiB | 4.01 ms | 4.02, 4.00 | yes | 1660 MiB | 1453 MiB | 0.72 | 1.8% | 0.36% | 406 MiB | 626 | 93% of the limit |

## Version garbage-1.75 (2 CPUs)

Real sweet spot: **640 MiB** (slow at 512 MiB). Data in use 326 MiB, garbage 1117 MiB/s, CPU per cleanup 13.0 ms.

| Heap limit | p99 | p99 per round | Fast? | Memory of the pod | Highest heap use | Cleanups per second | Cleanup CPU, share of the pod | Throttled | Data in use | Garbage MiB/s | Cleanup starts at |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 512 MiB | 10.09 ms | 9.59, 10.60 | no | 729 MiB | 489 MiB | 24.81 | 12.3% | 2.10% | 322 MiB | 1195 | 89% of the limit |
| 640 MiB | 4.08 ms | 4.07, 4.08 | yes | 896 MiB | 602 MiB | 7.19 | 4.2% | 0.51% | 324 MiB | 1136 | 90% of the limit |
| 704 MiB | 3.97 ms | 3.92, 4.02 | yes | 929 MiB | 670 MiB | 5.52 | 3.3% | 0.37% | 324 MiB | 1125 | 91% of the limit |
| 768 MiB | 3.88 ms | 3.90, 3.86 | yes | 919 MiB | 715 MiB | 4.34 | 2.8% | 0.25% | 326 MiB | 1117 | 91% of the limit |
| 896 MiB | 3.95 ms | 3.95, 3.96 | yes | 1035 MiB | 836 MiB | 2.95 | 2.3% | 0.20% | 326 MiB | 1107 | 92% of the limit |
| 1088 MiB | 3.81 ms | 3.80, 3.81 | yes | 1213 MiB | 1025 MiB | 1.99 | 1.9% | 0.13% | 328 MiB | 1101 | 92% of the limit |
| 1536 MiB | 3.91 ms | 3.91, 3.90 | yes | 1653 MiB | 1459 MiB | 1.13 | 1.9% | 0.17% | 328 MiB | 1093 | 93% of the limit |

## Version cpus-1.75 (1.75 CPUs)

Real sweet spot: **640 MiB** (slow at 576 MiB). Data in use 325 MiB, garbage 636 MiB/s, CPU per cleanup 15.2 ms.

| Heap limit | p99 | p99 per round | Fast? | Memory of the pod | Highest heap use | Cleanups per second | Cleanup CPU, share of the pod | Throttled | Data in use | Garbage MiB/s | Cleanup starts at |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 512 MiB | 15.72 ms | 14.93, 16.51 | no | 684 MiB | 482 MiB | 12.86 | 8.3% | 2.12% | 324 MiB | 663 | 89% of the limit |
| 576 MiB | 8.65 ms | 6.89, 10.40 | no | 786 MiB | 538 MiB | 6.42 | 4.6% | 0.85% | 324 MiB | 647 | 90% of the limit |
| 640 MiB | 4.97 ms | 3.93, 6.00 | yes | 854 MiB | 594 MiB | 4.28 | 3.2% | 0.83% | 325 MiB | 640 | 90% of the limit |
| 704 MiB | 4.06 ms | 3.88, 4.23 | yes | 844 MiB | 650 MiB | 3.11 | 2.7% | 0.54% | 326 MiB | 636 | 91% of the limit |
| 768 MiB | 3.89 ms | 3.84, 3.94 | yes | 908 MiB | 711 MiB | 2.44 | 2.4% | 0.61% | 326 MiB | 634 | 91% of the limit |
| 896 MiB | 3.95 ms | 3.99, 3.91 | yes | 1012 MiB | 836 MiB | 1.77 | 2.1% | 0.44% | 327 MiB | 631 | 92% of the limit |
| 1536 MiB | 3.91 ms | 3.82, 4.01 | yes | 1634 MiB | 1453 MiB | 0.67 | 1.8% | 0.34% | 326 MiB | 627 | 93% of the limit |

## Version mixed (1.75 CPUs)

Real sweet spot: **1152 MiB** (slow at 1024 MiB). Data in use 433 MiB, garbage 789 MiB/s, CPU per cleanup 18.3 ms.

| Heap limit | p99 | p99 per round | Fast? | Memory of the pod | Highest heap use | Cleanups per second | Cleanup CPU, share of the pod | Throttled | Data in use | Garbage MiB/s | Cleanup starts at |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 640 MiB | 33.22 ms | 37.30, 29.13 | no | 894 MiB | 658 MiB | 17.41 | 12.1% | 14.66% | 430 MiB | 841 | 90% of the limit |
| 768 MiB | 22.73 ms | 25.42, 20.04 | no | 1009 MiB | 747 MiB | 5.73 | 4.4% | 3.42% | 430 MiB | 804 | 91% of the limit |
| 896 MiB | 14.45 ms | 15.43, 13.47 | no | 1086 MiB | 860 MiB | 3.24 | 2.9% | 1.87% | 432 MiB | 792 | 92% of the limit |
| 1024 MiB | 6.46 ms | 4.11, 8.81 | no | 1153 MiB | 968 MiB | 2.24 | 2.3% | 1.25% | 432 MiB | 789 | 92% of the limit |
| 1152 MiB | 5.19 ms | 4.07, 6.32 | yes | 1271 MiB | 1082 MiB | 1.77 | 2.1% | 0.81% | 434 MiB | 787 | 92% of the limit |
| 1280 MiB | 4.03 ms | 4.02, 4.04 | yes | 1394 MiB | 1205 MiB | 1.38 | 1.9% | 0.68% | 436 MiB | 785 | 92% of the limit |
| 1536 MiB | 4.05 ms | 4.07, 4.02 | yes | 1645 MiB | 1456 MiB | 0.98 | 1.8% | 0.69% | 437 MiB | 782 | 93% of the limit |

## Formula 3 (X = 1.25%)

| Version | Real sweet spot | Slow at | Answer, median | Right? | Answer at each limit, lowest to highest | Steady? |
|---|---|---|---|---|---|---|
| data-375 | 704 MiB | 640 | 792 MiB | yes | 786 to 818 MiB | yes |
| garbage-1.75 | 640 MiB | 512 | 840 MiB | NO | 836 to 865 MiB | yes |
| cpus-1.75 | 640 MiB | 576 | 674 MiB | yes | 671 to 682 MiB | yes |
| mixed | 1152 MiB | 1024 | 998 MiB | NO | 992 to 1021 MiB | yes |

**fails**

## Variant 3s, CPU left over (X = 3.5%)

| Version | Real sweet spot | Slow at | Answer, median | Right? | Answer at each limit, lowest to highest | Steady? |
|---|---|---|---|---|---|---|
| data-375 | 704 MiB | 640 | 794 MiB | yes | 783 to 833 MiB | yes |
| garbage-1.75 | 640 MiB | 512 | 782 MiB | yes | 775 to 815 MiB | yes |
| cpus-1.75 | 640 MiB | 576 | 682 MiB | yes | 675 to 698 MiB | yes |
| mixed | 1152 MiB | 1024 | 1097 MiB | yes | 1088 to 1151 MiB | yes |

**PASSES**

## Formula 2 (X = 1.8%)

| Version | Real sweet spot | Slow at | Answer, median | Right? | Answer at each limit, lowest to highest | Steady? |
|---|---|---|---|---|---|---|
| data-375 | 704 MiB | 640 | 785 MiB | yes | 713 to 1402 MiB | NO |
| garbage-1.75 | 640 MiB | 512 | 812 MiB | NO | 725 to 1508 MiB | NO |
| cpus-1.75 | 640 MiB | 576 | 703 MiB | yes | 624 to 1383 MiB | NO |
| mixed | 1152 MiB | 1024 | 989 MiB | NO | 837 to 1357 MiB | NO |

**fails**

## Answer

- Requests that failed or got no answer in the measured time: 0. Requests per second, lowest minute: 600.0

**USE: Variant 3s, CPU left over (X = 3.5%)**
