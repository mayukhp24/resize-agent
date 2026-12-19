# Run driver

One command does one whole run from one config file (docs/CHECKLIST.md phase 3). It works the same for Java, Python and Go;
only the config changes. Run it without sudo.

```
python3 scripts/run/run.py scripts/run/configs/driver-test-java.toml          # measured run -> experiments/results/<date>_<name>/
python3 scripts/run/run.py scripts/run/configs/driver-test-java.toml --try    # quick try   -> ~/resize-agent-logs/tries/
python3 scripts/run/merge.py <run folder>                                     # make run.csv and checks.md again from raw/
```

**Before a measured run:** once after each boot, `sudo bash scripts/cluster/08-measured-runs.sh` (speed limit 65, everything except the test pods
held on CPUs 8 to 23, updates paused; D-018, D-023). Then close the browser and other apps and leave the laptop alone. The driver refuses to start a
measured run unless all of this holds (the run hygiene list, D-023): speed limit 65, power profile `performance`, on the charger, the app's cores and their
twin threads free of everything else, no browser, no software update running or due, no automatic suspend on the charger, no other pod in the `default`
namespace. `--try` allows them and writes "try run, not a measured run" into meta.md. meta.md records what was checked. Keep Grafana and the browser closed during
measured runs: drawing a live graph takes CPU on the same laptop.

**Many runs in a row:** `scripts/run/campaign.py <list>` runs a list of configs unattended, 60 s apart, and goes on where it stopped if started again
(list format and how to keep it running after the terminal closes: the script's docstring; the pilot's list: `scripts/run/campaigns/pilot.txt`).

**What one run does**
1. Deploys the app from its pod template, waits until it answers, and reads the knob's starting value.
2. Starts the samplers: the kernel's cgroup files, the laptop's clock speed and temperature, and per runtime the Java GC
   threads' CPU or the Gunicorn workers.
3. Starts wrk2 at a constant rate for `warmup_s + duration_s`. `t = 0` is the end of the warmup.
4. At each `[[event]]`'s time, resizes the pod in place and/or sets the knob, in the **safe order**: if the memory limit
   goes down, the runtime shrinks first and then the pod. Otherwise the pod changes first, and the knob is set only once
   the kernel's `cpu.max` and `memory.max` show the new limits (it waits up to 90 s). If the limits don't arrive, the knob
   is skipped and the run is marked failed.
5. Collects the app's log (and Java's GC log), the pod's final state and its events, then **always removes the app**,
   also after a failure, Ctrl-C or a closed terminal.
6. Merges everything into `run.csv`, checks the run and writes `meta.md`.

A run that fails is kept and marked `failed` in meta.md with the reason (CHECKLIST: failed runs are marked, not deleted).

## Config file (TOML)

| Field | Meaning |
|---|---|
| `name` | Folder name after the date: lowercase letters, digits, `-` |
| `runtime` | `java`, `python` or `go`; decides the knob (below) |
| `warmup_s`, `duration_s` | Load before `t = 0`, then the measured part (D-012: 360 to 600 s for the dataset) |
| `notes` | Copied into meta.md |
| `[app] pod` | Pod template, in `scripts/run/apps/` |
| `[app] files` | Source files the pod gets through a ConfigMap |
| `[app] port`, `path` | Where wrk2 sends its requests |
| `[app] vars` | Values for the template's own placeholders (for example the Java app's arguments) |
| `[app] setup` | Optional: addresses called once after the app answers (for example to switch on its load) |
| `[pod] cpu`, `memory` | Size at the start, written the Kubernetes way (`"2"`, `"1500m"`, `"2Gi"`, `"512Mi"`); requests = limits |
| `[pod] cores` | Optional: cores the app is held on with `taskset` (open question, CHECKLIST phase 3). Must be at least as many as the largest CPU limit of the run, or the runtime can't use the resize |
| `[start]` | Java: `xmx` (the resize ceiling, D-002) and `softmax`. Python: `workers`. Go: `gomemlimit` (or `"off"`) and `gogc` |
| `[load] rate`, `connections` | wrk2's constant rate (requests/s) and connections (at most the rate, D-017): the base load, for the whole run |
| `[[load.step]] at_s`, `for_s`, `rate`, `connections` | Optional, for changing loads: one more wrk2 at this steady rate on top of the base, from `at_s` (seconds after `t = 0`, may be negative down to `-warmup_s`) for `for_s` seconds. Steps may overlap; each is its own wrk2, so wrk2 itself is unchanged (D-017) |
| `[[event]] at_s` | Seconds after `t = 0` |
| `[[event]] cpu`, `memory` | New size, resized in place |
| `[[event]] knob` | New knob value: Java and Go a memory amount (`"1536Mi"`; Go also `"off"`), Python a worker count |
| `[[event]] knob_share` | Instead of `knob` (Java and Go): this share of the new memory limit, for example 0.75 for the "fixed 75%" baseline |

Every mistake in a config is reported at once, before anything starts. Unknown fields are refused, so a typo can't be ignored.

**The knob of each runtime**
- Java: `SoftMaxHeapSize`, set with `jcmd 1 VM.set_flag` in plain bytes and read back (D-002, D-013).
- Python: the Gunicorn worker count, with `TTIN` / `TTOU` sent to process 1 one at a time, counting the workers after each (D-014).
- Go: `GOMEMLIMIT`, through the app's own hook `/set?memlimit=<bytes>`, which calls `debug.SetMemoryLimit` (D-015). Every Go app needs this hook.

## Run folder

| File | What it holds |
|---|---|
| `meta.md` | Commit, status, app, sizes, resizes, load, knob policy, clock, versions, times; the checks at the end |
| `run.csv` | One row per second, every source merged (columns below) |
| `events.csv` | Every driver event to the millisecond (Unix time), with the knob value read back |
| `checks.md` | The checks of this run |
| `config.toml`, `run.log` | The config as used, and everything the driver printed |
| `raw/` | Each source as it was recorded: `cgroup.csv`, `host.csv`, `load_1s.csv`, `load_requests.csv.gz` (one line per request), `load.txt`, `app.log`, Java `gc.log.gz` and `gc_cpu.csv`, Python `workers.csv`, `pod.yaml` (the filled-in template), `pod_start.yaml`, `pod_end.json`, `pod_events.*`, `run.json`; the log of each init container (`build.log` for Java and Go, `install.log` for Python: versions and the SHA-256 of what was built, D-021) |

## run.csv columns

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
| `app_*` | as printed | the app | The rows the app prints itself once a second (Java: heap peak and committed, non-heap memory, threads, ZGC cycles and pauses, requests; Go: GOMAXPROCS, GOMEMLIMIT, GOGC, heap and memory peaks, data in use, GC cycles and CPU, requests). The columns are listed in `apps/README.md` |

D-020's third input, the CPU left free, is `cpu_limit_cores − (cpu_used_cores − gc_cpu_cores)`. The label itself (the highest
heap need over the next 30 s) is made by the ML pipeline from these columns, not here.

## Checks on every run

FAIL marks the run failed, NOTE is information.
- **No second missing** in the measured part, for each sampler and for wrk2 (FAIL). The app's own rows are a NOTE, because an app's clock
  may not tick on the full second (the Go check app's doesn't).
- **cgroup samples at most 500 ms late** (FAIL).
- **Speed limit 65 in every measured second** (FAIL; a NOTE in tries).
- **On the charger in every measured second** (FAIL; a NOTE in tries and in runs from before 2026-12-18 17:00 IST, whose sampler didn't record it).
- Requests answered, failed and unanswered; OOM kills; the list of events (NOTE).
- The pod must still be the same container at the end, with no restart (FAIL), and every resize must reach the kernel within 90 s (FAIL).

Not here yet: the comparison of the cgroup sampler with Prometheus (CHECKLIST phase 3).

## Adding an app

- A pod template in `scripts/run/apps/`: the container is called `app`, its process is number 1 (start it with `exec`), and it uses
  `@POD@`, `@CPU@`, `@MEMORY@`, `@PORT@` and `@PIN@` plus the runtime's (`@XMX@ @SOFTMAX@`, `@WORKERS@`, `@GOMEMLIMIT@ @GOGC@`) and its own
  `[app] vars`. The driver refuses to start if a placeholder is left. Explicit `resizePolicy` (`NotRequired`) for CPU and memory, `restartPolicy: Never`.
- If the app prints its own per-second rows: a header line starting with `time,` (or `row,time,`), then one line a second, printed just after
  the full second it describes (as `scripts/checks/java-knob-load/App.java` does).
- Java: ZGC with `-Xlog:gc*:file=/tmp/gc.log:timemillis:filecount=0`. Go: the `/set?memlimit=` hook, and nothing may set `GOMAXPROCS` (D-015).
- If the app is built in the pod (D-021, as `apps/` are): an init container that uses `@CPU@` and `@MEMORY@` for its requests and limits too (otherwise the pod
  isn't Guaranteed), caches under the `hostPath` `/var/cache/resize-agent`, and prints the SHA-256 of what it built. The driver saves its log as `raw/<name>.log`
  and waits up to 10 minutes for the pod, so a first build with nothing cached fits.

## Changing loads
wrk2 sends one steady rate, so a changing load is a base wrk2 for the whole run plus one more wrk2 for each `[[load.step]]`, started at its time by a
thread of the driver's own (a slow resize can't hold a step up). Their request logs are kept apart (`raw/load_requests.csv.gz`, `raw/load_stepNN_requests.csv.gz`)
and `raw/load_1s.csv` is made from all of them together; the base load's own rows are kept as `raw/load_base_1s.csv`. events.csv marks each
`load step on` and `load step off` at its planned time; the rate really sent is `req_due`. A wrk2 takes about 50 ms to start, so in the second a step starts
`req_due` is 1 to 4% short, and in the second it stops 4 to 9% over ([local test](../../experiments/results/2026-12-20_load-steps-local/meta.md)). `scripts/run/make_changing.py` writes the
dataset's changing-load configs.

## Not in this version
Restart-based resize (a baseline, phase 6), the agent (phase 7), and the Prometheus comparison.
**Configs.** `driver-test-*.toml` use the apps of the earlier checks (`scripts/checks/`). `smoke-<app>-<runtime>.toml` use the study's test apps (`apps/`):
150 s, one resize up at 50 s and one back down at 100 s, with a knob change each time; `-aws-size` for the "AWS-size" pod (D-011). The keyword
finder's rates keep about two thirds of the starting pod's CPUs busy (from the laptop tries at speed 65, to confirm in measured runs, CHECKLIST phase 4).
