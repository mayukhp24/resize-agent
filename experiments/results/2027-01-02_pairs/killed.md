# Pair runs whose pod was killed for memory

Looked at after the run (`scripts/checks/pairs/killed.py`). Traffic doubles at 150 s, the resize would come at 160 s. The last seconds before the kill, one row per second:

## 2027-01-02_pair-java-keywords-double-with-r1

| Second | CPUs used of 2 | Throttled | Highest heap use in the second | Pod memory | Pod limit |
|---|---|---|---|---|---|
| 149 | 1.25 | 0 ms | 950 MiB | 1128 MiB | 2048 MiB |
| 150 | 1.23 | 0 ms | 936 MiB | 1128 MiB | 2048 MiB |
| 151 | 2.00 | 1172 ms | 1190 MiB | 1368 MiB | 2048 MiB |
| 152 | 2.01 | 1379 ms | 1308 MiB | 1504 MiB | 2048 MiB |
| 153 | 2.00 | 1405 ms | 1812 MiB | 2008 MiB | 2048 MiB |

## 2027-01-02_pair-java-keywords-double-with-r2

| Second | CPUs used of 2 | Throttled | Highest heap use in the second | Pod memory | Pod limit |
|---|---|---|---|---|---|
| 148 | 1.23 | 0 ms | 948 MiB | 1132 MiB | 2048 MiB |
| 149 | 1.25 | 0 ms | 950 MiB | 1132 MiB | 2048 MiB |
| 150 | 1.24 | 0 ms | 948 MiB | 1133 MiB | 2048 MiB |
| 151 | 2.02 | 663 ms | 1348 MiB | 1535 MiB | 2048 MiB |
| 152 | 2.00 | 814 ms | 1830 MiB | 2044 MiB | 2048 MiB |

## 2027-01-02_pair-java-keywords-double-with-r3

| Second | CPUs used of 2 | Throttled | Highest heap use in the second | Pod memory | Pod limit |
|---|---|---|---|---|---|
| 148 | 1.24 | 0 ms | 950 MiB | 1126 MiB | 2048 MiB |
| 149 | 1.24 | 0 ms | 944 MiB | 1126 MiB | 2048 MiB |
| 150 | 1.24 | 0 ms | 940 MiB | 1126 MiB | 2048 MiB |
| 151 | 2.04 | 1176 ms | 1304 MiB | 1479 MiB | 2048 MiB |
| 152 | 2.00 | 1310 ms | 1820 MiB | 2027 MiB | 2048 MiB |

## 2027-01-02_pair-java-keywords-double-without-r1

| Second | CPUs used of 2 | Throttled | Highest heap use in the second | Pod memory | Pod limit |
|---|---|---|---|---|---|
| 149 | 1.26 | 0 ms | 952 MiB | 1122 MiB | 2048 MiB |
| 150 | 1.28 | 0 ms | 942 MiB | 1122 MiB | 2048 MiB |
| 151 | 2.04 | 1056 ms | 1226 MiB | 1400 MiB | 2048 MiB |
| 152 | 2.00 | 1319 ms | 1308 MiB | 1508 MiB | 2048 MiB |
| 153 | 2.00 | 1253 ms | 1788 MiB | 1982 MiB | 2048 MiB |

## 2027-01-02_pair-java-keywords-double-without-r2

| Second | CPUs used of 2 | Throttled | Highest heap use in the second | Pod memory | Pod limit |
|---|---|---|---|---|---|
| 148 | 1.24 | 0 ms | 936 MiB | 1139 MiB | 2048 MiB |
| 149 | 1.23 | 0 ms | 952 MiB | 1139 MiB | 2048 MiB |
| 150 | 1.24 | 0 ms | 938 MiB | 1139 MiB | 2048 MiB |
| 151 | 2.02 | 133 ms | 1214 MiB | 1425 MiB | 2048 MiB |
| 152 | 1.94 | 128 ms | not printed any more | 2032 MiB | 2048 MiB |

## 2027-01-02_pair-java-keywords-double-without-r3

| Second | CPUs used of 2 | Throttled | Highest heap use in the second | Pod memory | Pod limit |
|---|---|---|---|---|---|
| 149 | 1.25 | 0 ms | 952 MiB | 1126 MiB | 2048 MiB |
| 150 | 1.25 | 0 ms | 942 MiB | 1126 MiB | 2048 MiB |
| 151 | 2.02 | 1269 ms | 1254 MiB | 1424 MiB | 2048 MiB |
| 152 | 2.00 | 1380 ms | 1674 MiB | 1869 MiB | 2048 MiB |
| 153 | 2.00 | 1478 ms | 1696 MiB | 1925 MiB | 2048 MiB |
