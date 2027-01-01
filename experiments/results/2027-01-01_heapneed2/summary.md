# Test of the corrected heap need formula (D-028)

Rules, formula and situations fixed before the run (`confirm_apps2.py`). Two rounds.

| Situation | Slow at | Sweet spot | Corrected formula (D-028) | Right? | D-026 | Right? |
|---|---|---|---|---|---|---|
| kw-250 | 192 | 216 MiB | 224 MiB | yes | 210 MiB | yes |
| kw-3cpu-600 | 288 | 328 MiB | 381 MiB | yes | 381 MiB | yes |
| kw-data-3cpu | none | 272 MiB | 376 MiB | **NO** | 351 MiB | NO |
| kw-data-2cpu | 344 | 400 MiB | 509 MiB | **NO** | 509 MiB | NO |
| kw-08cpu | 208 | 256 MiB | 392 MiB | **NO** | 221 MiB | yes |
| kw-04cpu | none | 256 MiB | 399 MiB | **NO** | 224 MiB | yes |

Runs not ok: none

**NOT CONFIRMED**

## kw-250

| Heap limit | p99 | p99 per round | Over 20 ms | Fast? | Cleanups per second | Held back per second | Data in use | Garbage | App's CPU |
|---|---|---|---|---|---|---|---|---|---|
| 1024 MiB | 5.70 ms | 5.70, 5.71 | 0.00% | yes | 0.74 | 0 ms | 96 MiB | 548 MiB/s | 0.93 of 2 |
| 320 MiB | 5.76 ms | 5.77, 5.74 | 0.00% | yes | 4.64 | 0 ms | 96 MiB | 560 MiB/s | 0.94 of 2 |
| 272 MiB | 5.87 ms | 5.91, 5.83 | 0.01% | yes | 7.00 | 0 ms | 96 MiB | 566 MiB/s | 0.95 of 2 |
| 240 MiB | 6.01 ms | 6.06, 5.96 | 0.00% | yes | 11.36 | 0 ms | 96 MiB | 579 MiB/s | 0.97 of 2 |
| 216 MiB | 6.25 ms | 6.28, 6.22 | 0.00% | yes | 20.80 | 0 ms | 96 MiB | 602 MiB/s | 0.99 of 2 |
| 192 MiB | 30.39 ms | 30.04, 30.75 | 11.76% | no | 73.09 | 466 ms | 96 MiB | 967 MiB/s | 1.10 of 2 |
| 168 MiB | 30.89 ms | 30.80, 30.98 | 12.65% | no | 74.63 | 470 ms | 96 MiB | 967 MiB/s | 1.10 of 2 |

## kw-3cpu-600

| Heap limit | p99 | p99 per round | Over 20 ms | Fast? | Cleanups per second | Held back per second | Data in use | Garbage | App's CPU |
|---|---|---|---|---|---|---|---|---|---|
| 1024 MiB | 5.80 ms | 5.86, 5.75 | 0.00% | yes | 1.90 | 0 ms | 94 MiB | 1318 MiB/s | 2.19 of 3 |
| 512 MiB | 6.04 ms | 6.23, 5.86 | 0.00% | yes | 5.07 | 0 ms | 99 MiB | 1328 MiB/s | 2.21 of 3 |
| 432 MiB | 6.52 ms | 6.55, 6.49 | 0.00% | yes | 6.23 | 0 ms | 99 MiB | 1332 MiB/s | 2.22 of 3 |
| 376 MiB | 7.07 ms | 7.29, 6.86 | 0.00% | yes | 8.51 | 0 ms | 99 MiB | 1340 MiB/s | 2.23 of 3 |
| 328 MiB | 7.30 ms | 7.52, 7.09 | 0.00% | yes | 11.77 | 0 ms | 99 MiB | 1344 MiB/s | 2.25 of 3 |
| 288 MiB | 14.94 ms | 22.03, 7.85 | 0.68% | no | 20.27 | 21 ms | 99 MiB | 1373 MiB/s | 2.30 of 3 |
| 248 MiB | 32.40 ms | 34.31, 30.50 | 11.70% | no | 32.97 | 354 ms | 100 MiB | 1725 MiB/s | 2.37 of 3 |

## kw-data-3cpu

| Heap limit | p99 | p99 per round | Over 20 ms | Fast? | Cleanups per second | Held back per second | Data in use | Garbage | App's CPU |
|---|---|---|---|---|---|---|---|---|---|
| 1024 MiB | 5.80 ms | 5.87, 5.73 | 0.00% | yes | 1.07 | 0 ms | 238 MiB | 549 MiB/s | 0.91 of 3 |
| 512 MiB | 5.82 ms | 5.85, 5.78 | 0.00% | yes | 3.58 | 0 ms | 238 MiB | 554 MiB/s | 0.91 of 3 |
| 432 MiB | 5.89 ms | 5.89, 5.88 | 0.00% | yes | 6.59 | 0 ms | 238 MiB | 563 MiB/s | 0.92 of 3 |
| 376 MiB | 6.12 ms | 6.04, 6.19 | 0.00% | yes | 16.44 | 0 ms | 237 MiB | 589 MiB/s | 0.96 of 3 |
| 328 MiB | 7.38 ms | 7.18, 7.57 | 0.00% | yes | 92.10 | 0 ms | 238 MiB | 986 MiB/s | 1.11 of 3 |
| 296 MiB | 7.67 ms | 7.49, 7.84 | 0.00% | yes | 107.78 | 0 ms | 238 MiB | 1049 MiB/s | 1.12 of 3 |
| 272 MiB | 7.43 ms | 7.17, 7.70 | 0.00% | yes | 117.24 | 0 ms | 238 MiB | 1044 MiB/s | 1.12 of 3 |

## kw-data-2cpu

| Heap limit | p99 | p99 per round | Over 20 ms | Fast? | Cleanups per second | Held back per second | Data in use | Garbage | App's CPU |
|---|---|---|---|---|---|---|---|---|---|
| 1024 MiB | 5.39 ms | 5.41, 5.38 | 0.00% | yes | 1.28 | 0 ms | 240 MiB | 735 MiB/s | 1.20 of 2 |
| 768 MiB | 5.44 ms | 5.45, 5.43 | 0.00% | yes | 1.89 | 0 ms | 240 MiB | 736 MiB/s | 1.20 of 2 |
| 640 MiB | 5.50 ms | 5.51, 5.49 | 0.01% | yes | 2.82 | 0 ms | 240 MiB | 738 MiB/s | 1.20 of 2 |
| 544 MiB | 5.56 ms | 5.55, 5.57 | 0.00% | yes | 4.44 | 0 ms | 240 MiB | 743 MiB/s | 1.21 of 2 |
| 464 MiB | 5.63 ms | 5.64, 5.63 | 0.00% | yes | 6.87 | 0 ms | 240 MiB | 750 MiB/s | 1.22 of 2 |
| 400 MiB | 5.88 ms | 5.90, 5.87 | 0.00% | yes | 14.48 | 0 ms | 240 MiB | 769 MiB/s | 1.25 of 2 |
| 344 MiB | 46.56 ms | 46.97, 46.15 | 29.73% | no | 39.98 | 228 ms | 240 MiB | 894 MiB/s | 1.35 of 2 |

## kw-08cpu

| Heap limit | p99 | p99 per round | Over 20 ms | Fast? | Cleanups per second | Held back per second | Data in use | Garbage | App's CPU |
|---|---|---|---|---|---|---|---|---|---|
| 1024 MiB | 5.95 ms | 5.92, 5.98 | 0.23% | yes | 0.40 | 2 ms | 95 MiB | 242 MiB/s | 0.41 of 0.8 |
| 512 MiB | 5.87 ms | 5.89, 5.85 | 0.32% | yes | 0.84 | 2 ms | 95 MiB | 243 MiB/s | 0.41 of 0.8 |
| 432 MiB | 5.94 ms | 5.91, 5.97 | 0.27% | yes | 1.14 | 2 ms | 95 MiB | 243 MiB/s | 0.41 of 0.8 |
| 368 MiB | 5.92 ms | 5.89, 5.94 | 0.27% | yes | 1.45 | 2 ms | 95 MiB | 244 MiB/s | 0.41 of 0.8 |
| 312 MiB | 8.07 ms | 5.93, 10.22 | 0.50% | yes | 2.11 | 4 ms | 95 MiB | 247 MiB/s | 0.42 of 0.8 |
| 256 MiB | 6.22 ms | 6.23, 6.20 | 0.42% | yes | 3.93 | 3 ms | 94 MiB | 252 MiB/s | 0.42 of 0.8 |
| 208 MiB | 53.73 ms | 58.99, 48.47 | 12.06% | no | 15.47 | 49 ms | 94 MiB | 272 MiB/s | 0.45 of 0.8 |

## kw-04cpu

| Heap limit | p99 | p99 per round | Over 20 ms | Fast? | Cleanups per second | Held back per second | Data in use | Garbage | App's CPU |
|---|---|---|---|---|---|---|---|---|---|
| 1024 MiB | 51.07 ms | 30.46, 71.67 | 1.95% | yes | 0.17 | 23 ms | 94 MiB | 121 MiB/s | 0.22 of 0.4 |
| 640 MiB | 11.42 ms | 16.69, 6.16 | 0.72% | yes | 0.32 | 8 ms | 94 MiB | 121 MiB/s | 0.21 of 0.4 |
| 448 MiB | 16.26 ms | 7.57, 24.95 | 0.91% | yes | 0.53 | 9 ms | 95 MiB | 121 MiB/s | 0.21 of 0.4 |
| 352 MiB | 12.44 ms | 13.21, 11.66 | 0.77% | yes | 0.79 | 7 ms | 95 MiB | 122 MiB/s | 0.21 of 0.4 |
| 256 MiB | 13.12 ms | 6.05, 20.19 | 0.56% | yes | 2.09 | 7 ms | 94 MiB | 124 MiB/s | 0.22 of 0.4 |

