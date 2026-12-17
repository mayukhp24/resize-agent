# After the run: looked at afterwards, on the same data, so not a test

## 1. Formula 2's answer depends on the heap limit that was set

Formula 2 with x = 1.8%, worked out separately at each limit (average of both rounds). It should give the same answer at every limit.

| Version | limit 1 | limit 2 | limit 3 | limit 4 | limit 5 | limit 6 | limit 7 |
|---|---|---|---|---|---|---|---|
| base | 512: **594** | 576: **609** | 640: **635** | 704: **667** | 768: **697** | 896: **802** | 1536: **1294** |
| more-data | 768: **1134** | 832: **1105** | 896: **1065** | 960: **1066** | 1088: **1110** | 1216: **1190** | 1536: **1383** |
| more-garbage | 512: **749** | 640: **781** | 704: **803** | 768: **821** | 896: **902** | 1088: **1038** | 1536: **1233** |
| fewer-cpus | 512: **647** | 640: **700** | 704: **731** | 768: **802** | 896: **893** | 1024: **1018** | 1536: **1479** |

The cause: the measured CPU per cleanup grows with the limit, from about 10 to about 50 ms. Java's cleanup threads use a little CPU even between
cleanups, and with few cleanups that part is divided over only a few of them.

## 2. What one cleanup costs

A straight line through all measured minutes: cleanup CPU = a + k × data in use × cleanups per second.

- All versions together: a = 0.0147 CPUs (the part that is always there), k = **29.6 µs of CPU per MiB of data in use, per cleanup**, R² = 0.982
- base alone: k = 30.1 µs per MiB
- more-data alone: k = 31.0 µs per MiB
- more-garbage alone: k = 28.4 µs per MiB
- fewer-cpus alone: k = 27.4 µs per MiB

## 3. Formula 3: the cost of a cleanup grows with the data in use

heap need = data in use × (1 + garbage rate × k ÷ (x × CPUs)). It uses only numbers that don't depend on the heap limit, and k is the same for every app
on this laptop and JDK. Said differently: the time between cleanups should be k × data in use ÷ (x × CPUs).

- x that works for base and more-data: 0.96 to 1.82%. The method agreed before the run would have taken the middle, 1.39%:
  base right; more-data right; more-garbage right; fewer-cpus WRONG.
- x that works for all four: 0.96 to 1.34%. The middle, **1.15%**, gives:

| Version | Real sweet spot | Formula 3's limit, median | Lowest and highest over the minutes | Time between cleanups | Right? |
|---|---|---|---|---|---|
| base | 576 MiB (slow at 512) | 658 MiB | 644 to 673 MiB | 0.42 s | yes |
| more-data | 1216 MiB (slow at 1088) | 1305 MiB | 1302 to 1319 MiB | 0.83 s | yes |
| more-garbage | 896 MiB (slow at 768) | 952 MiB | 942 to 974 MiB | 0.42 s | yes |
| fewer-cpus | 768 MiB (slow at 704) | 761 MiB | 752 to 789 MiB | 0.56 s | yes |

**To be confirmed** on versions this data doesn't contain, with k = 29.6 µs per MiB and x = 1.15% fixed before that run.
