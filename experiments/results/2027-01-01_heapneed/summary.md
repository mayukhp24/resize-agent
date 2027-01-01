# Test of the heap need formula on the study's Java apps

Rules, formula and situations fixed before the run (`confirm_apps.py`). Two rounds, 60 s per heap limit.

| Situation | Slow at | Sweet spot | New formula (D-026) | Right? | Old formula (D-020) | Right? |
|---|---|---|---|---|---|---|
| keywords-half | 176 | 208 MiB | 173 MiB | **NO** | 130 MiB | NO |
| keywords-3cpu | 208 | 240 MiB | 196 MiB | **NO** | 146 MiB | NO |
| keywords-high | 272 | 320 MiB | 389 MiB | yes | 273 MiB | yes |
| keywords-aws | 320 | 512 MiB | 230 MiB | **NO** | 167 MiB | NO |
| sessions-aws | none | 208 MiB | 254 MiB | yes | 232 MiB | yes |

Runs not ok: none

**NOT CONFIRMED**

## keywords-half

| Heap limit | p99 | p99 per round | Fast? | Cleanups per second | Held back per second | Data in use | Garbage | App's CPU |
|---|---|---|---|---|---|---|---|---|
| 1024 MiB | 5.83 ms | 5.86, 5.80 | yes | 0.70 | 0 ms | 94 MiB | 369 MiB/s | 0.64 of 2 |
| 256 MiB | 6.00 ms | 6.03, 5.98 | yes | 6.01 | 0 ms | 94 MiB | 385 MiB/s | 0.65 of 2 |
| 208 MiB | 6.37 ms | 6.38, 6.37 | yes | 19.36 | 0 ms | 95 MiB | 429 MiB/s | 0.69 of 2 |
| 176 MiB | 20.52 ms | 21.72, 19.32 | no | 117.68 | 115 ms | 95 MiB | 776 MiB/s | 0.82 of 2 |
| 160 MiB | 20.13 ms | 21.10, 19.16 | no | 118.14 | 122 ms | 95 MiB | 784 MiB/s | 0.82 of 2 |
| 144 MiB | 20.30 ms | 20.39, 20.22 | no | 120.39 | 135 ms | 95 MiB | 748 MiB/s | 0.81 of 2 |
| 128 MiB | 20.82 ms | 21.72, 19.92 | no | 127.86 | 172 ms | 95 MiB | 782 MiB/s | 0.82 of 2 |

## keywords-3cpu

| Heap limit | p99 | p99 per round | Fast? | Cleanups per second | Held back per second | Data in use | Garbage | App's CPU |
|---|---|---|---|---|---|---|---|---|
| 1024 MiB | 5.57 ms | 5.58, 5.57 | yes | 1.02 | 0 ms | 96 MiB | 734 MiB/s | 1.23 of 3 |
| 288 MiB | 5.83 ms | 5.84, 5.82 | yes | 8.12 | 0 ms | 96 MiB | 753 MiB/s | 1.27 of 3 |
| 240 MiB | 6.07 ms | 6.12, 6.02 | yes | 15.74 | 0 ms | 96 MiB | 766 MiB/s | 1.30 of 3 |
| 208 MiB | 8.35 ms | 8.38, 8.31 | no | 102.12 | 0 ms | 96 MiB | 1102 MiB/s | 1.50 of 3 |
| 192 MiB | 8.49 ms | 8.40, 8.58 | no | 101.61 | 0 ms | 96 MiB | 1115 MiB/s | 1.50 of 3 |
| 176 MiB | 8.54 ms | 8.59, 8.49 | no | 100.33 | 0 ms | 96 MiB | 1089 MiB/s | 1.50 of 3 |
| 160 MiB | 8.83 ms | 9.05, 8.61 | no | 98.83 | 0 ms | 96 MiB | 1108 MiB/s | 1.49 of 3 |

## keywords-high

| Heap limit | p99 | p99 per round | Fast? | Cleanups per second | Held back per second | Data in use | Garbage | App's CPU |
|---|---|---|---|---|---|---|---|---|
| 1024 MiB | 5.65 ms | 5.66, 5.64 | yes | 1.21 | 0 ms | 94 MiB | 882 MiB/s | 1.49 of 2 |
| 512 MiB | 5.72 ms | 5.71, 5.74 | yes | 3.63 | 0 ms | 98 MiB | 889 MiB/s | 1.50 of 2 |
| 432 MiB | 5.74 ms | 5.73, 5.74 | yes | 4.49 | 0 ms | 98 MiB | 892 MiB/s | 1.50 of 2 |
| 368 MiB | 5.80 ms | 5.79, 5.80 | yes | 6.01 | 0 ms | 98 MiB | 895 MiB/s | 1.51 of 2 |
| 320 MiB | 5.87 ms | 5.87, 5.87 | yes | 8.29 | 0 ms | 98 MiB | 903 MiB/s | 1.52 of 2 |
| 272 MiB | 62.76 ms | 62.92, 62.61 | no | 22.40 | 54 ms | 98 MiB | 869 MiB/s | 1.60 of 2 |
| 240 MiB | 63.93 ms | 64.39, 63.48 | no | 22.74 | 42 ms | 98 MiB | 993 MiB/s | 1.60 of 2 |

## keywords-aws

| Heap limit | p99 | p99 per round | Fast? | Cleanups per second | Held back per second | Data in use | Garbage | App's CPU |
|---|---|---|---|---|---|---|---|---|
| 512 MiB | 9.60 ms | 10.79, 8.40 | yes | 0.41 | 5 ms | 95 MiB | 121 MiB/s | 0.22 of 0.4 |
| 320 MiB | 48.76 ms | 91.49, 6.02 | no | 1.04 | 20 ms | 95 MiB | 122 MiB/s | 0.23 of 0.4 |
| 256 MiB | 162.15 ms | 179.44, 144.87 | no | 2.36 | 153 ms | 94 MiB | 125 MiB/s | 0.24 of 0.4 |
| 224 MiB | 113.59 ms | 68.18, 158.99 | no | 4.90 | 61 ms | 94 MiB | 130 MiB/s | 0.23 of 0.4 |
| 208 MiB | 121.62 ms | 141.79, 101.46 | no | 9.57 | 906 ms | 95 MiB | 147 MiB/s | 0.25 of 0.4 |
| 192 MiB | 118.51 ms | 124.60, 112.41 | no | 10.32 | 941 ms | 94 MiB | 139 MiB/s | 0.24 of 0.4 |
| 160 MiB | 114.35 ms | 116.59, 112.11 | no | 10.52 | 985 ms | 94 MiB | 137 MiB/s | 0.24 of 0.4 |

## sessions-aws

| Heap limit | p99 | p99 per round | Fast? | Cleanups per second | Held back per second | Data in use | Garbage | App's CPU |
|---|---|---|---|---|---|---|---|---|
| 512 MiB | 2.01 ms | 2.25, 1.77 | yes | 0.09 | 4 ms | 205 MiB | 6 MiB/s | 0.04 of 0.4 |
| 320 MiB | 2.05 ms | 2.32, 1.77 | yes | 0.14 | 6 ms | 205 MiB | 6 MiB/s | 0.04 of 0.4 |
| 272 MiB | 2.05 ms | 2.31, 1.80 | yes | 1.30 | 4 ms | 206 MiB | 8 MiB/s | 0.04 of 0.4 |
| 256 MiB | 2.12 ms | 2.38, 1.85 | yes | 1.52 | 7 ms | 206 MiB | 8 MiB/s | 0.04 of 0.4 |
| 240 MiB | 2.09 ms | 2.35, 1.83 | yes | 1.50 | 4 ms | 205 MiB | 8 MiB/s | 0.04 of 0.4 |
| 224 MiB | 2.47 ms | 2.40, 2.54 | yes | 1.86 | 7 ms | 205 MiB | 9 MiB/s | 0.04 of 0.4 |
| 208 MiB | 2.16 ms | 2.48, 1.85 | yes | 1.84 | 4 ms | 205 MiB | 9 MiB/s | 0.04 of 0.4 |

