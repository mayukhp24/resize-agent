- Commit: b944589a1635
- Who / where: laptop
- Status: ok
- Runtime + app: go, apps/go/go.mod, apps/go/main.go, apps/go/splitmix.go, apps/go/keywords.go, apps/go/sessions.go, apps/go/search.go, apps/go/rows.go; pod template scripts/run/apps/go-app.yaml; vars APP_ARGS=app=keywords docs=1000 words=10000 vocab=50000
- Pod at start: 2 CPUs / 2Gi, held on cores 0,2,4,6
- Start settings: gomemlimit 1536Mi, gogc 100
- Resize: at 160 s: cpu 3, memory 3Gi, knob_share 0.75; at 320 s: cpu 2, memory 2Gi, knob 1536Mi (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 178 requests/s, 10 connections, path /keywords; 90 s warmup, then 480 s measured; changing load: 13 steps on top of the base rate, each its own wrk2 (at s +requests/s for s): -90 +178 90, -90 +178 175, 45 +107 40, 45 +178 40, 125 +178 90, 125 +178 130, 175 +107 40, 290 +178 50, 290 +178 50, 380 +107 40, 380 +178 40, 380 +178 100, 450 +178 30
- Knob setting / policy: GOMEMLIMIT; at 160 s: knob_share 0.75; at 320 s: knob 1536Mi
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/golang:1.27.5-trixie@sha256:0927a69e8e51ee2a7c8a9eebd81faf0dc9b363f3192a7e84f8c9b41635565f3c; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3,4,5,6,7 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2026-12-21 03:19:21 IST, t = 0 at 2026-12-21 03:20:52 IST (Unix 1797803452), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Dataset, changing load (CHECKLIST phase 8): go keywords, pattern steps, R = 535 requests/s; 2 -> 3 -> 2 CPUs and GiB.

## Checks

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 480 of 480 |
| no second missing: kernel cgroup files | PASS | 480 of 480 |
| no second missing: wrk2 | PASS | 480 of 480 |
| no second missing: laptop clock | PASS | 480 of 480 |
| no second missing: the app's own rows | PASS | 480 of 480 |
| cgroup samples at most 500 ms late | PASS | latest 0.6 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 207761 answered of 207761 due, 207761 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -93.9 s app saw GOMAXPROCS: - -> 2; t = -93.9 s app saw GOMEMLIMIT: - -> 1536; t = -92.9 s knob at start; t = -90.0 s load step on: +178 requests/s; t = -90.0 s load step on: +178 requests/s; t = 0.0 s load step off: -178 requests/s; t = 45.0 s load step on: +107 requests/s; t = 45.0 s load step on: +178 requests/s; t = 85.0 s load step off: -178 requests/s; t = 85.0 s load step off: -107 requests/s; t = 85.0 s load step off: -178 requests/s; t = 125.0 s load step on: +178 requests/s; t = 125.0 s load step on: +178 requests/s; t = 160.1 s resize asked: 3 CPUs / 3Gi; t = 160.2 s cpu limit applied: 3 CPUs; t = 160.2 s memory limit applied: 3072 MiB; t = 160.3 s knob asked: 2304 MiB; t = 160.3 s knob set; t = 160.3 s app saw GOMEMLIMIT: 1536 -> 2304; t = 160.5 s app saw GOMAXPROCS: 2 -> 3; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 175.0 s load step on: +107 requests/s; t = 215.0 s load step off: -178 requests/s; t = 215.0 s load step off: -107 requests/s; t = 255.0 s load step off: -178 requests/s; t = 290.0 s load step on: +178 requests/s; t = 290.0 s load step on: +178 requests/s; t = 320.0 s knob asked: 1536 MiB; t = 320.0 s knob set; t = 320.0 s app saw GOMEMLIMIT: 2304 -> 1536; t = 320.1 s resize asked: 2 CPUs / 2Gi; t = 320.2 s cpu limit applied: 2 CPUs; t = 320.2 s memory limit applied: 2048 MiB; t = 320.6 s app saw GOMAXPROCS: 3 -> 2; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeCompleted; t = 340.0 s load step off: -178 requests/s; t = 340.0 s load step off: -178 requests/s; t = 380.0 s load step on: +107 requests/s; t = 380.0 s load step on: +178 requests/s; t = 380.0 s load step on: +178 requests/s; t = 420.0 s load step off: -107 requests/s; t = 420.0 s load step off: -178 requests/s; t = 450.0 s load step on: +178 requests/s; t = 480.0 s load step off: -178 requests/s; t = 480.0 s load step off: -178 requests/s |
