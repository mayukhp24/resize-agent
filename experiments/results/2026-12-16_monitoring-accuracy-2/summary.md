606 s of a busy pod, 606 scrapes. Kernel = cgroup files read once a second; Prometheus = what cAdvisor reported and Prometheus stored. Averages over the 10 s windows inside each step, from 5 s after the change.

| Step | CPUs used, kernel | CPUs used, Prometheus | Memory, kernel (MiB) | Memory, Prometheus (MiB) |
|---|---|---|---|---|
| idle | 0.021 | 0.021 | 8.6 | 8.6 |
| cpu_full | 1.000 | 1.000 | 7.8 | 7.8 |
| memory_300 | 0.050 | 0.050 | 623.5 | 623.6 |
| resize_up | 0.054 | 0.054 | 623.8 | 623.8 |
| memory_700_cpu | 1.997 | 1.997 | 1420.8 | 1421.9 |
| shrink_app | 0.051 | 0.050 | 264.3 | 264.1 |
| resize_down | 0.055 | 0.055 | 263.8 | 263.8 |
| cpu_full_again | 1.000 | 1.000 | 260.7 | 260.8 |
| resize_up_again | 1.996 | 1.997 | 258.2 | 258.2 |
| resize_down_again | 1.000 | 1.000 | 256.8 | 256.8 |
| idle_again | 0.017 | 0.017 | 256.9 | 256.9 |

- Reading age when scraped: median 0.24 s, highest 0.50 s
- Scrapes: longest gap 1.00 s, 0 failed; cgroup sampler: longest gap 1.00 s
- Largest difference in any window: CPU 0.24% (windows with real load), memory 0.40% (windows above 50 MiB; 1.80% in all), anonymous memory 0.40%
- Throttled periods in total: kernel 2226, Prometheus 2226
- New memory limit seen by Prometheus after: 0.3 s, -0.7 s, -0.7 s, -0.7 s (compared with the once-a-second cgroup reading)
- For comparison, the kubelet's built-in cAdvisor, asked 60 times, once a second: 5 different readings, 10.1 to 15.8 s apart, up to 15.5 s old

**Cost of the monitoring itself**, read from its own cgroup files during the same run

| Pod | CPUs, average | Memory, highest (MiB) | of which the program's own (anon, MiB) |
|---|---|---|---|
| cadvisor | 0.038 | 45 | 35 |
| grafana | 0.010 | 261 | 244 |
| node-exporter | 0.015 | 13 | 10 |
| prometheus | 0.008 | 91 | 65 |
| **all** | 0.071 | 409 | 354 |

- PASS: No second is missing in Prometheus: no failed scrape, and never more than 1.5 s between two
- PASS: No second is missing in the cgroup sampler
- PASS: Every scrape found a new reading, not an old one again (606 of 606)
- PASS: No reading is more than 1 s old when it is stored
- PASS: CPU use agrees within 2% (or 0.01 CPUs) in every window (50 of 50)
- PASS: Memory use agrees within 2% (or 1 MiB) in every window (50 of 50)
- PASS: Anonymous memory agrees within 2% (or 1 MiB) in every window (50 of 50)
- PASS: Throttled periods agree within 2% over the run
- PASS: Prometheus saw all four resizes
