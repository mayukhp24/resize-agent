- Commit: af08f5a21356
- Who / where: laptop
- Status: ok
- Runtime + app: go, scripts/checks/go-runtime/main.go, scripts/checks/go-runtime/go.mod; pod template scripts/run/apps/go-runtime-probe.yaml
- Pod at start: 2 CPUs / 1Gi, held on cores 0,2,4,6
- Start settings: gomemlimit 768Mi, gogc 100
- Resize: at 50 s: cpu 4, memory 2Gi, knob_share 0.75; at 100 s: cpu 2, memory 1Gi, knob 768Mi (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.2, 200 requests/s, 20 connections, path /set; 30 s warmup, then 150 s measured
- Knob setting / policy: GOMEMLIMIT; at 50 s: knob_share 0.75; at 100 s: knob 768Mi
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/golang:1.27.5-trixie@sha256:0927a69e8e51ee2a7c8a9eebd81faf0dc9b363f3192a7e84f8c9b41635565f3c; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Times: load started 2026-12-17 22:51:01 IST, t = 0 at 2026-12-17 22:51:32 IST (Unix 1797528092), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Test of the run driver: one resize past 2 CPUs with the memory limit at 75% of the new memory, one back down. Not a study run.

## Checks

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 150 of 150 |
| no second missing: kernel cgroup files | PASS | 150 of 150 |
| no second missing: wrk2 | PASS | 150 of 150 |
| no second missing: laptop clock | PASS | 150 of 150 |
| no second missing: the app's own rows | PASS | 150 of 150 |
| cgroup samples at most 500 ms late | PASS | latest 0.4 ms, median 0.1 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| requests answered | NOTE | 30000 answered of 30000 due, 29999 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -32.4 s app saw GOMAXPROCS: - -> 2; t = -32.4 s app saw GOMEMLIMIT: - -> 768; t = -32.2 s knob at start; t = 50.1 s resize asked: 4 CPUs / 2Gi; t = 50.2 s cpu limit applied: 4 CPUs; t = 50.2 s memory limit applied: 2048 MiB; t = 50.3 s knob asked: 1536 MiB; t = 50.3 s knob set; t = 50.3 s app saw GOMEMLIMIT: 768 -> 1536; t = 51.0 s kubelet ResizeStarted; t = 51.0 s kubelet ResizeCompleted; t = 51.0 s app saw GOMAXPROCS: 2 -> 4; t = 100.0 s knob asked: 768 MiB; t = 100.0 s knob set; t = 100.0 s app saw GOMEMLIMIT: 1536 -> 768; t = 100.1 s resize asked: 2 CPUs / 1Gi; t = 100.2 s cpu limit applied: 2 CPUs; t = 100.2 s memory limit applied: 1024 MiB; t = 100.4 s app saw GOMAXPROCS: 4 -> 2; t = 101.0 s kubelet ResizeStarted; t = 101.0 s kubelet ResizeCompleted |
