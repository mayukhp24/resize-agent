- Commit: 62d02da831ca
- Who / where: laptop
- Status: ok
- Runtime + app: go, apps/go/go.mod, apps/go/main.go, apps/go/splitmix.go, apps/go/keywords.go, apps/go/sessions.go, apps/go/search.go, apps/go/rows.go; pod template scripts/run/apps/go-app.yaml; vars APP_ARGS=app=keywords docs=1000 words=10000 vocab=50000
- Pod at start: 2 CPUs / 2Gi, held on cores 0,2,4,6
- Start settings: gomemlimit 1536Mi, gogc 100
- Resize: at 160 s: cpu 3, memory 3Gi, knob_share 0.75; at 320 s: cpu 2, memory 2Gi, knob 1536Mi (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 178 requests/s, 10 connections, path /keywords; 90 s warmup, then 480 s measured; changing load: 14 steps on top of the base rate, each its own wrk2 (at s +requests/s for s): -90 +178 90, -90 +178 100, 30 +178 100, 50 +178 60, 70 +107 20, 150 +178 100, 170 +178 60, 190 +107 20, 270 +178 100, 290 +178 60, 310 +107 20, 390 +178 90, 410 +178 60, 430 +107 20
- Knob setting / policy: GOMEMLIMIT; at 160 s: knob_share 0.75; at 320 s: knob 1536Mi
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/golang:1.27.5-trixie@sha256:0927a69e8e51ee2a7c8a9eebd81faf0dc9b363f3192a7e84f8c9b41635565f3c; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3,4,5,6,7 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2026-12-21 14:09:24 IST, t = 0 at 2026-12-21 14:10:55 IST (Unix 1797842455), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Dataset, changing load (CHECKLIST phase 8): go keywords, pattern waves, R = 535 requests/s; 2 -> 3 -> 2 CPUs and GiB.

## Checks

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 480 of 480 |
| no second missing: kernel cgroup files | PASS | 480 of 480 |
| no second missing: wrk2 | PASS | 480 of 480 |
| no second missing: laptop clock | PASS | 480 of 480 |
| no second missing: the app's own rows | PASS | 480 of 480 |
| cgroup samples at most 500 ms late | PASS | latest 0.5 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 207943 answered of 207943 due, 207943 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -93.0 s app saw GOMAXPROCS: - -> 2; t = -93.0 s app saw GOMEMLIMIT: - -> 1536; t = -92.0 s knob at start; t = -90.0 s load step on: +178 requests/s; t = -90.0 s load step on: +178 requests/s; t = 0.0 s load step off: -178 requests/s; t = 10.0 s load step off: -178 requests/s; t = 30.0 s load step on: +178 requests/s; t = 50.0 s load step on: +178 requests/s; t = 70.0 s load step on: +107 requests/s; t = 90.0 s load step off: -107 requests/s; t = 110.0 s load step off: -178 requests/s; t = 130.0 s load step off: -178 requests/s; t = 150.0 s load step on: +178 requests/s; t = 160.1 s resize asked: 3 CPUs / 3Gi; t = 160.2 s cpu limit applied: 3 CPUs; t = 160.2 s memory limit applied: 3072 MiB; t = 160.3 s knob asked: 2304 MiB; t = 160.3 s knob set; t = 160.3 s app saw GOMEMLIMIT: 1536 -> 2304; t = 160.5 s app saw GOMAXPROCS: 2 -> 3; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 170.0 s load step on: +178 requests/s; t = 190.0 s load step on: +107 requests/s; t = 210.0 s load step off: -107 requests/s; t = 230.0 s load step off: -178 requests/s; t = 250.0 s load step off: -178 requests/s; t = 270.0 s load step on: +178 requests/s; t = 290.0 s load step on: +178 requests/s; t = 310.0 s load step on: +107 requests/s; t = 320.0 s knob asked: 1536 MiB; t = 320.0 s knob set; t = 320.0 s app saw GOMEMLIMIT: 2304 -> 1536; t = 320.1 s resize asked: 2 CPUs / 2Gi; t = 320.2 s cpu limit applied: 2 CPUs; t = 320.2 s memory limit applied: 2048 MiB; t = 321.0 s app saw GOMAXPROCS: 3 -> 2; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeCompleted; t = 330.0 s load step off: -107 requests/s; t = 350.0 s load step off: -178 requests/s; t = 370.0 s load step off: -178 requests/s; t = 390.0 s load step on: +178 requests/s; t = 410.0 s load step on: +178 requests/s; t = 430.0 s load step on: +107 requests/s; t = 450.0 s load step off: -107 requests/s; t = 470.0 s load step off: -178 requests/s; t = 480.0 s load step off: -178 requests/s |
