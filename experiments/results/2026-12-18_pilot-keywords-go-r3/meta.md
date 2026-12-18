- Commit: 2044aae6e39c
- Who / where: laptop
- Status: ok
- Runtime + app: go, apps/go/go.mod, apps/go/main.go, apps/go/splitmix.go, apps/go/keywords.go, apps/go/sessions.go, apps/go/search.go, apps/go/rows.go; pod template scripts/run/apps/go-app.yaml; vars APP_ARGS=app=keywords docs=1000 words=10000 vocab=50000
- Pod at start: 2 CPUs / 2Gi, held on cores 0,2,4,6
- Start settings: gomemlimit 1536Mi, gogc 100
- Resize: at 100 s: cpu 3, memory 3Gi, knob_share 0.75; at 200 s: cpu 2, memory 2Gi, knob 1536Mi (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 535 requests/s, 30 connections, path /keywords; 90 s warmup, then 300 s measured
- Knob setting / policy: GOMEMLIMIT; at 100 s: knob_share 0.75; at 200 s: knob 1536Mi
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/golang:1.27.5-trixie@sha256:0927a69e8e51ee2a7c8a9eebd81faf0dc9b363f3192a7e84f8c9b41635565f3c; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3,4,5,6,7 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2026-12-18 17:29:55 IST, t = 0 at 2026-12-18 17:31:26 IST (Unix 1797595286), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Pilot (CHECKLIST phase 5, D-023): repeatability of the keywords test app in go, 3 repeats in rotation. 2 -> 3 -> 2 CPUs and GiB.

## Checks

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 300 of 300 |
| no second missing: kernel cgroup files | PASS | 300 of 300 |
| no second missing: wrk2 | PASS | 300 of 300 |
| no second missing: laptop clock | PASS | 300 of 300 |
| no second missing: the app's own rows | PASS | 300 of 300 |
| cgroup samples at most 500 ms late | PASS | latest 0.2 ms, median 0.1 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 160500 answered of 160500 due, 160499 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -93.9 s app saw GOMAXPROCS: - -> 2; t = -93.9 s app saw GOMEMLIMIT: - -> 1536; t = -92.9 s knob at start; t = 100.1 s resize asked: 3 CPUs / 3Gi; t = 100.2 s cpu limit applied: 3 CPUs; t = 100.2 s memory limit applied: 3072 MiB; t = 100.3 s knob asked: 2304 MiB; t = 100.3 s knob set; t = 100.3 s app saw GOMEMLIMIT: 1536 -> 2304; t = 101.0 s app saw GOMAXPROCS: 2 -> 3; t = 101.0 s kubelet ResizeStarted; t = 101.0 s kubelet ResizeCompleted; t = 200.0 s knob asked: 1536 MiB; t = 200.0 s knob set; t = 200.0 s app saw GOMEMLIMIT: 2304 -> 1536; t = 200.1 s resize asked: 2 CPUs / 2Gi; t = 200.2 s cpu limit applied: 2 CPUs; t = 200.2 s memory limit applied: 2048 MiB; t = 200.6 s app saw GOMAXPROCS: 3 -> 2; t = 201.0 s kubelet ResizeStarted; t = 201.0 s kubelet ResizeCompleted |
