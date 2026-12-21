- Commit: b944589a1635
- Who / where: laptop
- Status: ok
- Runtime + app: go, apps/go/go.mod, apps/go/main.go, apps/go/splitmix.go, apps/go/keywords.go, apps/go/sessions.go, apps/go/search.go, apps/go/rows.go; pod template scripts/run/apps/go-app.yaml; vars APP_ARGS=app=keywords docs=1000 words=10000 vocab=50000
- Pod at start: 400m CPUs / 1Gi, held on cores 0,2
- Start settings: gomemlimit 768Mi, gogc 100
- Resize: at 160 s: cpu 800m, memory 2Gi, knob_share 0.75; at 320 s: cpu 400m, memory 1Gi, knob 768Mi (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 33 requests/s, 4 connections, path /keywords; 90 s warmup, then 480 s measured; changing load: 14 steps on top of the base rate, each its own wrk2 (at s +requests/s for s): -90 +33 90, -90 +33 100, 30 +33 100, 50 +33 60, 70 +20 20, 150 +33 100, 170 +33 60, 190 +20 20, 270 +33 100, 290 +33 60, 310 +20 20, 390 +33 90, 410 +33 60, 430 +20 20
- Knob setting / policy: GOMEMLIMIT; at 160 s: knob_share 0.75; at 320 s: knob 768Mi
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/golang:1.27.5-trixie@sha256:0927a69e8e51ee2a7c8a9eebd81faf0dc9b363f3192a7e84f8c9b41635565f3c; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2026-12-21 08:42:58 IST, t = 0 at 2026-12-21 08:44:29 IST (Unix 1797822869), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Dataset, changing load (CHECKLIST phase 8): go keywords, pattern waves, R = 100 requests/s; AWS size (D-011: 400m -> 800m -> 400m CPUs, 1 -> 2 -> 1 GiB).

## Checks

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 480 of 480 |
| no second missing: kernel cgroup files | PASS | 480 of 480 |
| no second missing: wrk2 | PASS | 480 of 480 |
| no second missing: laptop clock | PASS | 480 of 480 |
| no second missing: the app's own rows | PASS | 480 of 480 |
| cgroup samples at most 500 ms late | PASS | latest 0.2 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 38575 answered of 38574 due, 38574 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -93.2 s app saw GOMAXPROCS: - -> 2; t = -93.2 s app saw GOMEMLIMIT: - -> 768; t = -92.2 s knob at start; t = -90.0 s load step on: +33 requests/s; t = -90.0 s load step on: +33 requests/s; t = 0.0 s load step off: -33 requests/s; t = 10.0 s load step off: -33 requests/s; t = 30.0 s load step on: +33 requests/s; t = 50.0 s load step on: +33 requests/s; t = 70.0 s load step on: +20 requests/s; t = 90.0 s load step off: -20 requests/s; t = 110.0 s load step off: -33 requests/s; t = 130.0 s load step off: -33 requests/s; t = 150.0 s load step on: +33 requests/s; t = 160.1 s resize asked: 800m CPUs / 2Gi; t = 160.2 s cpu limit applied: 0.8 CPUs; t = 160.2 s memory limit applied: 2048 MiB; t = 160.3 s knob asked: 1536 MiB; t = 160.3 s knob set; t = 160.3 s app saw GOMEMLIMIT: 768 -> 1536; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 170.0 s load step on: +33 requests/s; t = 190.0 s load step on: +20 requests/s; t = 210.0 s load step off: -20 requests/s; t = 230.0 s load step off: -33 requests/s; t = 250.0 s load step off: -33 requests/s; t = 270.0 s load step on: +33 requests/s; t = 290.0 s load step on: +33 requests/s; t = 310.0 s load step on: +20 requests/s; t = 320.0 s knob asked: 768 MiB; t = 320.0 s knob set; t = 320.0 s app saw GOMEMLIMIT: 1536 -> 768; t = 320.1 s resize asked: 400m CPUs / 1Gi; t = 320.2 s cpu limit applied: 0.4 CPUs; t = 320.2 s memory limit applied: 1024 MiB; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeCompleted; t = 330.0 s load step off: -20 requests/s; t = 350.0 s load step off: -33 requests/s; t = 370.0 s load step off: -33 requests/s; t = 390.0 s load step on: +33 requests/s; t = 410.0 s load step on: +33 requests/s; t = 430.0 s load step on: +20 requests/s; t = 450.0 s load step off: -20 requests/s; t = 470.0 s load step off: -33 requests/s; t = 480.0 s load step off: -33 requests/s |
