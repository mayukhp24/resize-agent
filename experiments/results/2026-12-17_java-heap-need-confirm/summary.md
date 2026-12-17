Java with ZGC, 2 rounds with new pods, 600 requests per second, 60 s measured per limit. Values are the average of the rounds.

## Version data-450 (2 CPUs)

Real sweet spot: **1024 MiB** (slow at 896 MiB). Data in use 486 MiB, garbage 633 MiB/s, CPU per cleanup 22.4 ms.

| Heap limit | p99 | p99 per round | Fast? | Memory of the pod | Highest heap use | Cleanups per second | Cleanup CPU, share of the pod | Throttled | Data in use | Garbage MiB/s | Cleanup starts at |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 640 MiB | 24.93 ms | 24.30, 25.57 | no | 904 MiB | 657 MiB | 33.28 | 27.6% | 22.26% | 480 MiB | 674 | 92% of the limit |
| 768 MiB | 11.70 ms | 12.12, 11.29 | no | 1001 MiB | 731 MiB | 6.31 | 4.8% | 1.44% | 481 MiB | 646 | 91% of the limit |
| 896 MiB | 6.85 ms | 7.82, 5.88 | no | 1109 MiB | 855 MiB | 3.03 | 3.0% | 0.98% | 484 MiB | 636 | 92% of the limit |
| 1024 MiB | 4.12 ms | 4.09, 4.15 | yes | 1154 MiB | 958 MiB | 2.05 | 2.3% | 0.62% | 487 MiB | 633 | 92% of the limit |
| 1152 MiB | 4.07 ms | 4.12, 4.02 | yes | 1277 MiB | 1081 MiB | 1.53 | 2.0% | 0.58% | 489 MiB | 630 | 92% of the limit |
| 1280 MiB | 4.03 ms | 3.98, 4.09 | yes | 1402 MiB | 1206 MiB | 1.24 | 1.8% | 0.40% | 489 MiB | 630 | 92% of the limit |
| 1536 MiB | 4.04 ms | 4.03, 4.05 | yes | 1651 MiB | 1450 MiB | 0.81 | 1.8% | 0.49% | 488 MiB | 627 | 93% of the limit |

## Version garbage-1.5 (2 CPUs)

Real sweet spot: **640 MiB** (slow at 512 MiB). Data in use 325 MiB, garbage 953 MiB/s, CPU per cleanup 14.1 ms.

| Heap limit | p99 | p99 per round | Fast? | Memory of the pod | Highest heap use | Cleanups per second | Cleanup CPU, share of the pod | Throttled | Data in use | Garbage MiB/s | Cleanup starts at |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 512 MiB | 10.02 ms | 10.17, 9.87 | no | 731 MiB | 491 MiB | 21.02 | 10.7% | 2.44% | 323 MiB | 1018 | 89% of the limit |
| 640 MiB | 4.18 ms | 4.36, 4.00 | yes | 880 MiB | 608 MiB | 6.38 | 3.7% | 0.69% | 324 MiB | 970 | 90% of the limit |
| 704 MiB | 4.10 ms | 4.10, 4.10 | yes | 918 MiB | 655 MiB | 4.73 | 3.0% | 0.49% | 325 MiB | 960 | 91% of the limit |
| 768 MiB | 3.97 ms | 3.96, 3.98 | yes | 912 MiB | 711 MiB | 3.65 | 2.6% | 0.30% | 326 MiB | 953 | 91% of the limit |
| 896 MiB | 3.93 ms | 3.96, 3.90 | yes | 1021 MiB | 836 MiB | 2.54 | 2.1% | 0.19% | 326 MiB | 947 | 92% of the limit |
| 1088 MiB | 3.98 ms | 4.00, 3.96 | yes | 1207 MiB | 1023 MiB | 1.72 | 2.0% | 0.26% | 328 MiB | 941 | 92% of the limit |
| 1536 MiB | 3.90 ms | 3.95, 3.84 | yes | 1643 MiB | 1458 MiB | 0.97 | 1.7% | 0.25% | 324 MiB | 937 | 93% of the limit |

## Version data-450-cpus-1.5 (1.5 CPUs)

Real sweet spot: **896 MiB** (slow at 768 MiB). Data in use 483 MiB, garbage 631 MiB/s, CPU per cleanup 22.4 ms.

| Heap limit | p99 | p99 per round | Fast? | Memory of the pod | Highest heap use | Cleanups per second | Cleanup CPU, share of the pod | Throttled | Data in use | Garbage MiB/s | Cleanup starts at |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 640 MiB | 21.19 ms | 18.89, 23.49 | no | 883 MiB | 641 MiB | 34.83 | 33.3% | 14.18% | 479 MiB | 694 | 92% of the limit |
| 768 MiB | 5.04 ms | 5.87, 4.21 | no | 1006 MiB | 714 MiB | 5.94 | 6.1% | 1.35% | 482 MiB | 645 | 91% of the limit |
| 896 MiB | 3.13 ms | 3.19, 3.07 | yes | 1038 MiB | 841 MiB | 3.02 | 3.8% | 0.64% | 482 MiB | 635 | 92% of the limit |
| 1024 MiB | 3.13 ms | 3.14, 3.12 | yes | 1212 MiB | 958 MiB | 1.99 | 3.0% | 0.35% | 485 MiB | 631 | 92% of the limit |
| 1152 MiB | 3.09 ms | 3.04, 3.13 | yes | 1278 MiB | 1082 MiB | 1.54 | 2.7% | 0.26% | 487 MiB | 631 | 92% of the limit |
| 1280 MiB | 3.08 ms | 3.06, 3.10 | yes | 1399 MiB | 1202 MiB | 1.16 | 2.5% | 0.27% | 488 MiB | 629 | 92% of the limit |
| 1536 MiB | 3.02 ms | 3.02, 3.02 | yes | 1649 MiB | 1449 MiB | 0.81 | 2.4% | 0.34% | 488 MiB | 627 | 93% of the limit |

## Version base (2 CPUs)

Real sweet spot: **576 MiB** (slow at 512 MiB). Data in use 325 MiB, garbage 635 MiB/s, CPU per cleanup 16.0 ms.

| Heap limit | p99 | p99 per round | Fast? | Memory of the pod | Highest heap use | Cleanups per second | Cleanup CPU, share of the pod | Throttled | Data in use | Garbage MiB/s | Cleanup starts at |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 512 MiB | 7.86 ms | 7.30, 8.42 | no | 681 MiB | 478 MiB | 12.64 | 7.2% | 1.20% | 324 MiB | 664 | 89% of the limit |
| 576 MiB | 4.40 ms | 4.35, 4.44 | yes | 802 MiB | 532 MiB | 6.24 | 3.9% | 0.81% | 324 MiB | 646 | 90% of the limit |
| 640 MiB | 4.10 ms | 4.10, 4.10 | yes | 865 MiB | 588 MiB | 4.17 | 2.9% | 0.41% | 325 MiB | 639 | 90% of the limit |
| 704 MiB | 4.03 ms | 4.07, 3.99 | yes | 841 MiB | 651 MiB | 3.00 | 2.4% | 0.36% | 326 MiB | 635 | 91% of the limit |
| 768 MiB | 4.04 ms | 4.03, 4.05 | yes | 905 MiB | 713 MiB | 2.42 | 2.1% | 0.36% | 325 MiB | 634 | 91% of the limit |
| 896 MiB | 3.99 ms | 3.97, 4.00 | yes | 1009 MiB | 835 MiB | 1.70 | 2.0% | 0.20% | 326 MiB | 631 | 92% of the limit |
| 1536 MiB | 3.98 ms | 3.98, 3.99 | yes | 1630 MiB | 1451 MiB | 0.68 | 1.6% | 0.25% | 323 MiB | 626 | 93% of the limit |

## Formula 3 with K = 29.6 µs per MiB and X = 1.15%, fixed before the run

| Version | Real sweet spot | Slow at | Formula 3's limit, median | Lowest and highest over the minutes | Right? |
|---|---|---|---|---|---|
| data-450 | 1024 MiB | 896 | 982 MiB | 972 to 998 MiB | YES |
| garbage-1.5 | 640 MiB | 512 | 805 MiB | 792 to 829 MiB | no |
| data-450-cpus-1.5 | 896 MiB | 768 | 1127 MiB | 1116 to 1170 MiB | no |
| base | 576 MiB | 512 | 658 MiB | 635 to 668 MiB | YES |

## Answer

- Requests that failed or got no answer in the measured time: 0. Requests per second, lowest minute: 600.0
- base on 2026-12-17: sweet spot 576 MiB, slow at 512 MiB. Now: 576 MiB, slow at 512 MiB

**NOT CONFIRMED: formula 3 is wrong for garbage-1.5, data-450-cpus-1.5.**
