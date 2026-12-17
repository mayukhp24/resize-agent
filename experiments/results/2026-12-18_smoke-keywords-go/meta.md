- Commit: 5279d2266946
- Who / where: laptop
- Status: ok
- Runtime + app: go, apps/go/go.mod, apps/go/main.go, apps/go/splitmix.go, apps/go/keywords.go, apps/go/sessions.go, apps/go/rows.go; pod template scripts/run/apps/go-app.yaml; vars APP_ARGS=app=keywords docs=1000 words=10000 vocab=50000
- Pod at start: 2 CPUs / 2Gi, held on cores 0,2,4,6
- Start settings: gomemlimit 1536Mi, gogc 100
- Resize: at 50 s: cpu 3, memory 3Gi, knob_share 0.75; at 100 s: cpu 2, memory 2Gi, knob 1536Mi (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 535 requests/s, 30 connections, path /keywords; 30 s warmup, then 150 s measured
- Knob setting / policy: GOMEMLIMIT; at 50 s: knob_share 0.75; at 100 s: knob 1536Mi
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/golang:1.27.5-trixie@sha256:0927a69e8e51ee2a7c8a9eebd81faf0dc9b363f3192a7e84f8c9b41635565f3c; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Times: load started 2026-12-18 01:14:11 IST, t = 0 at 2026-12-18 01:14:42 IST (Unix 1797536682), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Smoke test of the keywords test app: one resize up with a knob change, one back down. Not a study run.

## Checks

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 150 of 150 |
| no second missing: kernel cgroup files | PASS | 150 of 150 |
| no second missing: wrk2 | PASS | 150 of 150 |
| no second missing: laptop clock | PASS | 150 of 150 |
| no second missing: the app's own rows | PASS | 150 of 150 |
| cgroup samples at most 500 ms late | PASS | latest 0.4 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| requests answered | NOTE | 80249 answered of 80250 due, 80249 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -33.9 s app saw GOMAXPROCS: - -> 2; t = -33.9 s app saw GOMEMLIMIT: - -> 1536; t = -33.0 s knob at start; t = 50.1 s resize asked: 3 CPUs / 3Gi; t = 50.2 s cpu limit applied: 3 CPUs; t = 50.2 s memory limit applied: 3072 MiB; t = 50.2 s app saw GOMAXPROCS: 2 -> 3; t = 50.3 s knob asked: 2304 MiB; t = 50.3 s knob set; t = 50.3 s app saw GOMEMLIMIT: 1536 -> 2304; t = 51.0 s kubelet ResizeStarted; t = 51.0 s kubelet ResizeCompleted; t = 100.0 s knob asked: 1536 MiB; t = 100.0 s knob set; t = 100.0 s app saw GOMEMLIMIT: 2304 -> 1536; t = 100.1 s resize asked: 2 CPUs / 2Gi; t = 100.2 s cpu limit applied: 2 CPUs; t = 100.2 s memory limit applied: 2048 MiB; t = 100.5 s app saw GOMAXPROCS: 3 -> 2; t = 101.0 s kubelet ResizeStarted; t = 101.0 s kubelet ResizeCompleted |
