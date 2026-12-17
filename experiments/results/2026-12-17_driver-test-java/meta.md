- Commit: af08f5a21356
- Who / where: laptop
- Status: ok
- Runtime + app: java, scripts/checks/java-knob-load/App.java; pod template scripts/run/apps/java-knob-load.yaml; vars MAIN=App, ARGS=300 1024 8, UNCOMMIT_DELAY=10
- Pod at start: 2 CPUs / 2Gi, held on cores 0,2,4,6
- Start settings: xmx 3Gi, softmax 1Gi
- Resize: at 50 s: cpu 3, memory 3Gi, knob_share 0.75; at 100 s: cpu 2, memory 2Gi, knob 1Gi (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.2, 600 requests/s, 50 connections, path /; 30 s warmup, then 150 s measured
- Knob setting / policy: SoftMaxHeapSize; at 50 s: knob_share 0.75; at 100 s: knob 1Gi
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/eclipse-temurin:25.0.5.1_2-jdk-noble@sha256:0538ad255ad3893e3598b0b46f0314ae258481d483428c28f0ec3743602ac210; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Times: load started 2026-12-17 22:42:02 IST, t = 0 at 2026-12-17 22:42:33 IST (Unix 1797527553), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Test of the run driver: one resize up with the heap limit at 75% of the new memory, one back down. Not a study run.

## Checks

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 150 of 150 |
| no second missing: kernel cgroup files | PASS | 150 of 150 |
| no second missing: wrk2 | PASS | 150 of 150 |
| no second missing: laptop clock | PASS | 150 of 150 |
| no second missing: Java GC CPU | PASS | 150 of 150 |
| no second missing: the app's own rows | PASS | 150 of 150 |
| cgroup samples at most 500 ms late | PASS | latest 0.3 ms, median 0.1 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| requests answered | NOTE | 90000 answered of 90000 due, 89999 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -32.1 s knob at start; t = 50.1 s resize asked: 3 CPUs / 3Gi; t = 50.2 s cpu limit applied: 3 CPUs; t = 50.2 s memory limit applied: 3072 MiB; t = 50.3 s knob asked: 2304 MiB; t = 50.6 s knob set; t = 51.0 s kubelet ResizeStarted; t = 51.0 s kubelet ResizeCompleted; t = 100.0 s knob asked: 1024 MiB; t = 100.4 s knob set; t = 100.5 s resize asked: 2 CPUs / 2Gi; t = 101.0 s kubelet ResizeStarted; t = 101.0 s kubelet ResizeError: cannot decrease memory limits; t = 125.0 s kubelet ResizeError: cannot decrease memory limits; t = 138.4 s cpu limit applied: 2 CPUs; t = 138.4 s memory limit applied: 2048 MiB; t = 139.0 s kubelet ResizeCompleted |
