605 s of a busy pod, 605 scrapes. Kernel = cgroup files read once a second; Prometheus = what cAdvisor reported and Prometheus stored. Averages over the 10 s windows inside each step, from 5 s after the change.

| Step | CPUs used, kernel | CPUs used, Prometheus | Memory, kernel (MiB) | Memory, Prometheus (MiB) |
|---|---|---|---|---|
| idle | 0.018 | 0.018 | 8.0 | 8.1 |
| cpu_full | 1.000 | 1.000 | 7.6 | 7.6 |
| memory_300 | 0.054 | 0.054 | 624.6 | 624.5 |
| resize_up | 0.053 | 0.053 | 624.2 | 624.2 |
| memory_700_cpu | 1.997 | 1.997 | 1417.8 | 1417.7 |
| shrink_app | 0.052 | 0.052 | 260.6 | 260.6 |
| resize_down | 0.057 | 0.057 | 260.7 | 260.9 |
| cpu_full_again | 1.000 | 1.000 | 260.6 | 260.6 |
| resize_up_again | 1.996 | 1.996 | 259.4 | 259.4 |
| resize_down_again | 1.000 | 1.000 | 254.7 | 254.7 |
| idle_again | 0.022 | 0.022 | 256.1 | 256.1 |

- Reading age when scraped: median 0.24 s, highest 0.50 s
- Scrapes: longest gap 1.00 s, 0 failed; cgroup sampler: longest gap 1.00 s
- Largest difference in any window: CPU 0.21% (windows with real load), memory 2.27%, anonymous memory 0.24%
- Throttled periods in total: kernel 2176, Prometheus 2176
- New memory limit seen by Prometheus after: 0.3 s, 0.3 s, 0.3 s, 0.3 s (the cgroup file shows it at once)
- For comparison, the kubelet's built-in cAdvisor, asked 60 times, once a second: 5 different readings, 10.8 to 17.7 s apart, up to 17.4 s old

**Cost of the monitoring itself**, read from its own cgroup files during the same run

| Pod | CPUs, average | Memory, highest (MiB) | of which the program's own (anon, MiB) |
|---|---|---|---|
| cadvisor | 0.038 | 43 | 33 |
| grafana | 0.010 | 303 | 285 |
| node-exporter | 0.015 | 13 | 10 |
| prometheus | 0.008 | 72 | 60 |
| **all** | 0.070 | 430 | 389 |

- PASS: No second is missing in Prometheus: no failed scrape, and never more than 1.5 s between two
- PASS: No second is missing in the cgroup sampler
- PASS: Every scrape found a new reading, not an old one again (605 of 605)
- PASS: No reading is more than 1 s old when it is stored
- PASS: CPU use agrees within 2% (or 0.01 CPUs) in every window (50 of 50)
- FAIL: Memory use agrees within 2% in every window (49 of 50)
- PASS: Anonymous memory agrees within 2% in every window (50 of 50)
- PASS: Throttled periods agree within 2% over the run
- PASS: Prometheus saw all four resizes
