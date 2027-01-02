# Dataset: resize-aware runtimes, laptop runs of December 2026 and January 2027

By Mayukh Patra and Netra Gupta (SRM, final-year project 2026–27). One row per second from Kubernetes pods running a Java, Python or Go web app while the pod is resized in place (CPU and memory up, then back
down) under a known request load. 206 runs, 98,880 measured seconds. Collected for the study "Resize-Aware Runtimes" (D-012); the Java rows
are the training data for the heap-need model (phase 9). Built from the run folders by `scripts/dataset/build.py`; each run folder in
`experiments/results/` keeps everything behind its rows (raw sampler files, the config, the checks, the per-request log).

## Files

| File | Runs | Rows (measured) | Columns |
|---|---|---|---|
| `steady/java.csv` | 24 | 13,752 (11,520) | 57 |
| `steady/python.csv` | 32 | 18,336 (15,360) | 42 |
| `steady/go.csv` | 24 | 13,752 (11,520) | 50 |
| `mixed/java.csv` | 24 | 13,752 (11,520) | 57 |
| `mixed/python.csv` | 42 | 24,067 (20,160) | 42 |
| `mixed/go.csv` | 24 | 13,752 (11,520) | 50 |
| `varied/java.csv` | 36 | 20,868 (17,280) | 57 |
| `runs.csv` | 206 | one row per run | 22 |

- **Steady** (D-025): the same request rate for the whole run. Four setups per app: `normal` (the program is told about each resize: Java's heap
  limit `SoftMaxHeapSize`, Python's Gunicorn worker count, Go's `GOMEMLIMIT`), `noknob` (the same, but the program is left alone), `half` (half the
  request rate), `aws` (the small "AWS-size" pod, D-011). 3 repeats, Python's session store 5.
- **Mixed** (changing load, D-025): the rate moves between R/3, 2/3 R, R and 1.2 R in three patterns (`steps`, `spikes`, `waves`), the program told
  about each resize, in the normal and the AWS-size pod. 2 repeats, Python's session store 5.
- **Varied** (D-030, Java only): the same two apps with other settings (`setup`: keyword finder `few`, `many`, `short`, `long`; session store `small`, `big`, `reads`, `brief`, `lasting`) and random traffic between
  R/3 and 1.2 R, the program told about each resize, in the normal and the AWS-size pod. `repeat` 1 and 2 are **two different random traffics**, not repeats, so don't use them to see how well runs repeat. Each run's settings are in its `config.toml`.
- **Apps:** `keywords` (CPU-heavy keyword finder) and `sessions` (memory-heavy session store), the same work in all three languages (`apps/README.md`).
- **Pod sizes:** normal 2 CPUs / 2 GiB, resized to 3 / 3 GiB at 160 s and back at 320 s; AWS size 0.4 CPUs / 1 GiB, to 0.8 / 2 GiB and back.
- **Each run:** 90 s warmup at the starting rate, then 480 s measured (`phase` = `measured`), a few `after` rows at the end.

## Using it

- Use the rows with `phase` = `measured`; the `warmup` and `after` rows are kept so the files are the runs as recorded.
- Split train and test **by `run_id`**, never by row: seconds of one run aren't independent (CLAUDE.md). Better, keep all repeats of a setup together, as
  `ml/split.csv` does for the Java runs: they have the same traffic.
- `clock_ghz`, `temp_c`, `speed_limit_pct`, `on_charger` and `cgroup_late_ms` describe the laptop: for checking runs only, not as model features.
- A run's setup is in `runs.csv`: `setup` is the steady setup or the mixed pattern; `rate_rps` is the steady rate, or R for a mixed run (the rate
  of its warmup); `program_told` = no for the `noknob` runs; `repeat` counts the setup's repeats (a run name ending in `b` is a re-run of that repeat).
- Each file holds one language; the columns are the same in its steady and mixed files, so they can be put together.

## Columns of the per-second files

**When a row is.** `time` is a Unix second E, and the row covers the second before it, from E-1 to E. Every value in a row
was already known at E, so features made from rows up to E never use the future (leakage rule, CLAUDE.md). wrk2 counts
a request in the second it was *due* (D-017), so its second S becomes row S+1.

| Column | Unit | Source | Meaning |
|---|---|---|---|
| `run_id` | | | The run folder's name; split train and test by this, never by row |
| `time`, `t` | s | | Unix second E, and seconds since the end of the warmup |
| `phase` | | | `warmup` (t ≤ 0), `measured` (0 < t ≤ duration_s), `after` (wrk2's last seconds) |
| `event` | | driver, kubelet, app | What happened in this second: `resize asked`, `cpu limit applied`, `memory limit applied` (the kernel shows it), `knob asked`, `knob set`; `kubelet ResizeStarted / ResizeError / ResizeCompleted` (Kubernetes keeps these to the whole second); Go: `app saw GOMAXPROCS / GOMEMLIMIT` changes |
| `knob_softmax_mib`, `knob_workers`, `knob_gomemlimit_mib` | MiB, workers | driver | The knob value in force, as read back (one of the three, by runtime) |
| `cpu_limit_cores`, `mem_limit_mib` | CPUs, MiB | cgroup | The limits the kernel enforces (`cpu.max`, `memory.max`) |
| `req_due`, `req_sent`, `req_answered`, `req_failed`, `req_unanswered` | requests | wrk2 | As in `scripts/loadgen/per_second.py`; `sent` below `due` means the app couldn't keep up |
| `lat_mean_ms`, `lat_p50_ms`, `lat_p90_ms`, `lat_p99_ms`, `lat_max_ms` | ms | wrk2 | Latency from the moment each request was due |
| `cpu_used_cores`, `cpu_user_cores`, `cpu_system_cores` | CPUs | cgroup | CPU time used in the second, per second of real time |
| `cpu_throttled_ms`, `cpu_throttled_periods` | ms, periods | cgroup | Time and 100 ms periods in which the pod had used up its CPU limit |
| `cpu_pressure_ms`, `mem_pressure_some_ms`, `mem_pressure_full_ms` | ms | cgroup | Time tasks waited for CPU or memory (pressure stall information) |
| `mem_current_mib`, `mem_anon_mib`, `mem_file_mib`, `mem_shmem_mib`, `mem_kernel_mib` | MiB | cgroup | Memory in use, and its parts. ZGC's heap is counted in `shmem` |
| `mem_max_hits`, `mem_oom_kills` | count | cgroup | Times the pod hit its memory limit, and processes killed for it, in this second |
| `cgroup_late_ms` | ms | cgroup | How late after E the cgroup files were read |
| `clock_ghz`, `temp_c`, `speed_limit_pct`, `on_charger` | GHz, °C, %, 1/0 | laptop | Mean clock of the pod's cores (all performance cores if not held on cores), processor temperature, `max_perf_pct`. For checking runs only, never ML features: they describe this laptop |
| `gc_cpu_cores`, `jvm_cpu_cores` | CPUs | Java, /proc | CPU of ZGC's threads, and of the whole JVM |
| `gc_cycles` | count | Java GC log | Cleanups that finished in this second |
| `gc_live_mib`, `gc_garbage_mib_s` | MiB, MiB/s | Java GC log | Data in use (L) and garbage rate (g) of D-020, from the cleanups finished by E; g is from the latest gap between two cleanups, not smoothed |
| `workers`, `workers_rss_mib`, `worker_rss_max_mib`, `main_rss_mib` | count, MiB | Python, /proc | Gunicorn workers, their memory together, the largest one, the main process (resident memory, so shared pages count in each) |
| `app_*` | as printed | the app | The rows the app prints itself once a second; see below |

Java's own columns: `app_cpus`, `app_heap_used_peak_mib` (looked at every 10 ms), `app_heap_committed_mib`, `app_nonheap_used_mib`, `app_nonheap_committed_mib`,
`app_metaspace_mib`, `app_code_cache_mib`, `app_direct_mib`, `app_threads`, ZGC's `app_gc_minor_cycles`, `app_gc_major_cycles`, `app_gc_pauses`, `app_gc_pause_ms`
(counted since the start), `app_requests`. Go's: `app_num_cpu`, `app_gomaxprocs`, `app_gomemlimit_mib`, `app_gogc`, `app_heap_peak_mib`, `app_go_memory_peak_mib`
(what `GOMEMLIMIT` counts), `app_heap_live_mib` (data in use after the last cleanup), `app_heap_goal_mib`, `app_gc_cycles`, `app_gc_cpu_s`, `app_goroutines`,
`app_requests`. Python prints none; its worker columns come from `/proc`.

## Where and how it was measured

One laptop (Intel i7-14650HX, 24 GB), Ubuntu 26.04, single-node kubeadm cluster, Kubernetes 1.37.4, containerd 2.3.8, cgroup v2 (D-008, D-009).
Processor speed capped at 65% (D-018); the app held on its own performance cores, everything else elsewhere; charger, no browser and updates paused in
every measured second (D-023). Load from wrk2 (patched, `resize-agent.3`, D-017) at a constant rate per wrk2; changing loads are extra wrk2 runs on
top of a base (D-025). Pinned container images and the run code's commit are in each run's `meta.md`.

## Rebuild

    python3 scripts/dataset/build.py

Reads the run folders and writes this folder again; only runs whose `meta.md` says `Status: ok` are taken.
