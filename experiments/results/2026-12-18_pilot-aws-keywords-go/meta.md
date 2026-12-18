- Commit: 6c63a784edee
- Who / where: laptop
- Status: ok
- Runtime + app: go, apps/go/go.mod, apps/go/main.go, apps/go/splitmix.go, apps/go/keywords.go, apps/go/sessions.go, apps/go/search.go, apps/go/rows.go; pod template scripts/run/apps/go-app.yaml; vars APP_ARGS=app=keywords docs=1000 words=10000 vocab=50000
- Pod at start: 400m CPUs / 1Gi, held on cores 0,2
- Start settings: gomemlimit 768Mi, gogc 100
- Resize: at 50 s: cpu 800m, memory 2Gi, knob_share 0.75; at 100 s: cpu 400m, memory 1Gi, knob 768Mi (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 100 requests/s, 12 connections, path /keywords; 30 s warmup, then 150 s measured
- Knob setting / policy: GOMEMLIMIT; at 50 s: knob_share 0.75; at 100 s: knob 768Mi
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/golang:1.27.5-trixie@sha256:0927a69e8e51ee2a7c8a9eebd81faf0dc9b363f3192a7e84f8c9b41635565f3c; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2026-12-18 18:09:43 IST, t = 0 at 2026-12-18 18:10:14 IST (Unix 1797597614), pod at the end: Running, 0 restarts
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
| cgroup samples at most 500 ms late | PASS | latest 0.3 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 15000 answered of 15000 due, 15000 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -33.7 s app saw GOMAXPROCS: - -> 2; t = -33.7 s app saw GOMEMLIMIT: - -> 768; t = -32.7 s knob at start; t = 50.1 s resize asked: 800m CPUs / 2Gi; t = 50.2 s cpu limit applied: 0.8 CPUs; t = 50.2 s memory limit applied: 2048 MiB; t = 50.3 s knob asked: 1536 MiB; t = 50.3 s knob set; t = 50.3 s app saw GOMEMLIMIT: 768 -> 1536; t = 51.0 s kubelet ResizeStarted; t = 51.0 s kubelet ResizeCompleted; t = 100.0 s knob asked: 768 MiB; t = 100.0 s knob set; t = 100.0 s app saw GOMEMLIMIT: 1536 -> 768; t = 100.1 s resize asked: 400m CPUs / 1Gi; t = 100.2 s cpu limit applied: 0.4 CPUs; t = 100.2 s memory limit applied: 1024 MiB; t = 101.0 s kubelet ResizeStarted; t = 101.0 s kubelet ResizeCompleted |
