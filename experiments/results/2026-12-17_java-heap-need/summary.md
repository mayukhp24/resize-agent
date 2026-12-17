Java with ZGC, 2 rounds with new pods, 600 requests per second, 60 s measured per limit. Values are the average of the rounds.

## Version base (2 CPUs)

Real sweet spot: **576 MiB** (slow at 512 MiB). Data in use 324 MiB, garbage 635 MiB/s, CPU per cleanup 15.7 ms.

| Heap limit | p99 | p99 per round | Fast? | Memory of the pod | Highest heap use | Cleanups per second | Cleanup CPU, share of the pod | Throttled | Data in use | Garbage MiB/s | Cleanup starts at |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 512 MiB | 8.70 ms | 9.21, 8.20 | no | 698 MiB | 483 MiB | 12.43 | 7.2% | 1.61% | 322 MiB | 662 | 89% of the limit |
| 576 MiB | 5.86 ms | 5.75, 5.98 | yes | 801 MiB | 537 MiB | 6.36 | 4.0% | 1.05% | 324 MiB | 647 | 90% of the limit |
| 640 MiB | 4.21 ms | 4.27, 4.15 | yes | 850 MiB | 589 MiB | 4.13 | 2.9% | 0.63% | 324 MiB | 639 | 90% of the limit |
| 704 MiB | 4.04 ms | 4.09, 4.00 | yes | 853 MiB | 652 MiB | 3.02 | 2.4% | 0.43% | 324 MiB | 635 | 91% of the limit |
| 768 MiB | 4.02 ms | 4.06, 3.97 | yes | 909 MiB | 715 MiB | 2.44 | 2.1% | 0.40% | 326 MiB | 634 | 91% of the limit |
| 896 MiB | 3.96 ms | 3.96, 3.97 | yes | 1018 MiB | 834 MiB | 1.67 | 1.9% | 0.30% | 328 MiB | 631 | 92% of the limit |
| 1536 MiB | 3.99 ms | 3.99, 3.98 | yes | 1639 MiB | 1453 MiB | 0.67 | 1.6% | 0.28% | 328 MiB | 626 | 93% of the limit |

## Version more-data (2 CPUs)

Real sweet spot: **1216 MiB** (slow at 1088 MiB). Data in use 641 MiB, garbage 643 MiB/s, CPU per cleanup 20.0 ms.

| Heap limit | p99 | p99 per round | Fast? | Memory of the pod | Highest heap use | Cleanups per second | Cleanup CPU, share of the pod | Throttled | Data in use | Garbage MiB/s | Cleanup starts at |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 768 MiB | 30.22 ms | 33.18, 27.25 | no | 1051 MiB | 825 MiB | 25.36 | 26.2% | 15.62% | 640 MiB | 663 | 99% of the limit |
| 832 MiB | 27.56 ms | 30.25, 24.88 | no | 1085 MiB | 836 MiB | 22.38 | 21.5% | 10.32% | 640 MiB | 662 | 92% of the limit |
| 896 MiB | 20.11 ms | 21.91, 18.30 | no | 1139 MiB | 865 MiB | 9.27 | 8.2% | 2.25% | 640 MiB | 649 | 92% of the limit |
| 960 MiB | 14.94 ms | 14.85, 15.02 | no | 1123 MiB | 918 MiB | 5.72 | 5.1% | 1.42% | 641 MiB | 643 | 92% of the limit |
| 1088 MiB | 6.16 ms | 6.05, 6.27 | no | 1250 MiB | 1032 MiB | 2.88 | 2.9% | 0.48% | 646 MiB | 635 | 92% of the limit |
| 1216 MiB | 5.10 ms | 4.13, 6.08 | yes | 1372 MiB | 1158 MiB | 2.03 | 2.5% | 0.36% | 646 MiB | 633 | 92% of the limit |
| 1536 MiB | 4.04 ms | 3.98, 4.09 | yes | 1674 MiB | 1448 MiB | 1.10 | 1.9% | 0.21% | 648 MiB | 629 | 93% of the limit |

## Version more-garbage (2 CPUs)

Real sweet spot: **896 MiB** (slow at 768 MiB). Data in use 326 MiB, garbage 1260 MiB/s, CPU per cleanup 11.8 ms.

| Heap limit | p99 | p99 per round | Fast? | Memory of the pod | Highest heap use | Cleanups per second | Cleanup CPU, share of the pod | Throttled | Data in use | Garbage MiB/s | Cleanup starts at |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 512 MiB | 24.10 ms | 25.31, 22.88 | no | 753 MiB | 523 MiB | 29.10 | 14.3% | 9.48% | 324 MiB | 1282 | 89% of the limit |
| 640 MiB | 11.59 ms | 12.14, 11.04 | no | 904 MiB | 634 MiB | 8.42 | 4.5% | 1.20% | 324 MiB | 1270 | 90% of the limit |
| 704 MiB | 8.88 ms | 8.33, 9.42 | no | 958 MiB | 687 MiB | 6.31 | 3.6% | 1.04% | 326 MiB | 1265 | 91% of the limit |
| 768 MiB | 7.42 ms | 7.31, 7.54 | no | 950 MiB | 760 MiB | 5.08 | 3.0% | 0.82% | 326 MiB | 1260 | 91% of the limit |
| 896 MiB | 4.37 ms | 4.40, 4.34 | yes | 1047 MiB | 841 MiB | 3.43 | 2.4% | 0.46% | 328 MiB | 1254 | 92% of the limit |
| 1088 MiB | 4.18 ms | 4.10, 4.25 | yes | 1219 MiB | 1027 MiB | 2.33 | 2.0% | 0.50% | 328 MiB | 1252 | 92% of the limit |
| 1536 MiB | 4.19 ms | 4.15, 4.24 | yes | 1700 MiB | 1459 MiB | 1.58 | 1.7% | 0.30% | 330 MiB | 1249 | 93% of the limit |

## Version fewer-cpus (1.5 CPUs)

Real sweet spot: **768 MiB** (slow at 704 MiB). Data in use 326 MiB, garbage 634 MiB/s, CPU per cleanup 16.9 ms.

| Heap limit | p99 | p99 per round | Fast? | Memory of the pod | Highest heap use | Cleanups per second | Cleanup CPU, share of the pod | Throttled | Data in use | Garbage MiB/s | Cleanup starts at |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 512 MiB | 25.39 ms | 27.16, 23.62 | no | 716 MiB | 506 MiB | 13.33 | 9.3% | 6.17% | 325 MiB | 661 | 89% of the limit |
| 640 MiB | 14.20 ms | 13.45, 14.95 | no | 862 MiB | 604 MiB | 4.39 | 3.8% | 2.06% | 325 MiB | 640 | 90% of the limit |
| 704 MiB | 6.81 ms | 3.90, 9.71 | no | 861 MiB | 654 MiB | 3.27 | 3.1% | 1.21% | 324 MiB | 636 | 91% of the limit |
| 768 MiB | 5.42 ms | 3.79, 7.05 | yes | 910 MiB | 711 MiB | 2.51 | 2.8% | 1.43% | 326 MiB | 634 | 91% of the limit |
| 896 MiB | 4.00 ms | 3.77, 4.23 | yes | 1057 MiB | 834 MiB | 1.81 | 2.4% | 0.92% | 328 MiB | 631 | 92% of the limit |
| 1024 MiB | 3.74 ms | 3.75, 3.73 | yes | 1138 MiB | 958 MiB | 1.33 | 2.2% | 0.89% | 330 MiB | 630 | 92% of the limit |
| 1536 MiB | 3.76 ms | 3.75, 3.77 | yes | 1640 MiB | 1453 MiB | 0.68 | 1.9% | 0.98% | 340 MiB | 627 | 93% of the limit |

## The formulas

### Formula 1: data in use + T seconds of garbage

No value of T works for both base and more-data. No value works for all four.

### Formula 2: data in use + garbage while cleanups use x% of the CPUs

x = **1.8 %**, the middle of the values that work for base and more-data (1.6 to 1.9 %). Values that would work for all four: 1.6 to 1.9 % (for information).

| Version | Used for | Real sweet spot | Formula's limit, median | Lowest and highest over the minutes | Right? |
|---|---|---|---|---|---|
| base | choosing x | 576 MiB | 667 MiB | 593 to 1368 MiB | YES |
| more-data | choosing x | 1216 MiB | 1110 MiB | 1049 to 1389 MiB | YES |
| more-garbage | checking | 896 MiB | 821 MiB | 727 to 1432 MiB | YES |
| fewer-cpus | checking | 768 MiB | 802 MiB | 646 to 1494 MiB | YES |

## Answer

- The old label, the highest heap use, as a limit: base 537 to 1614 MiB; more-data 917 to 1609 MiB; more-garbage 581 to 1621 MiB; fewer-cpus 562 to 1614 MiB. It follows the limit that was set.
- Requests that failed or got no answer in the measured time: 0. Requests per second, lowest minute: 600.0

**Formula 2 is right for all four versions, formula 1 isn't: use formula 2.**
