- Commit: b944589a1635
- Who / where: laptop
- Status: ok
- Runtime + app: go, apps/go/go.mod, apps/go/main.go, apps/go/splitmix.go, apps/go/keywords.go, apps/go/sessions.go, apps/go/search.go, apps/go/rows.go; pod template scripts/run/apps/go-app.yaml; vars APP_ARGS=app=keywords docs=1000 words=10000 vocab=50000
- Pod at start: 400m CPUs / 1Gi, held on cores 0,2
- Start settings: gomemlimit 768Mi, gogc 100
- Resize: at 160 s: cpu 800m, memory 2Gi, knob_share 0.75; at 320 s: cpu 400m, memory 1Gi, knob 768Mi (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 33 requests/s, 4 connections, path /keywords; 90 s warmup, then 480 s measured; changing load: 23 steps on top of the base rate, each its own wrk2 (at s +requests/s for s): -90 +33 90, -90 +33 150, 30 +20 10, 30 +33 10, 80 +33 140, 95 +20 10, 95 +33 10, 140 +20 10, 140 +33 10, 200 +20 10, 200 +33 10, 240 +33 145, 245 +20 10, 245 +33 10, 290 +20 10, 290 +33 10, 360 +20 10, 360 +33 10, 405 +33 75, 410 +20 10, 410 +33 10, 450 +20 10, 450 +33 10
- Knob setting / policy: GOMEMLIMIT; at 160 s: knob_share 0.75; at 320 s: knob 768Mi
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/golang:1.27.5-trixie@sha256:0927a69e8e51ee2a7c8a9eebd81faf0dc9b363f3192a7e84f8c9b41635565f3c; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2026-12-21 06:33:33 IST, t = 0 at 2026-12-21 06:35:04 IST (Unix 1797815104), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Dataset, changing load (CHECKLIST phase 8): go keywords, pattern spikes, R = 100 requests/s; AWS size (D-011: 400m -> 800m -> 400m CPUs, 1 -> 2 -> 1 GiB).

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
| requests answered | NOTE | 34494 answered of 34493 due, 34493 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -93.7 s app saw GOMAXPROCS: - -> 2; t = -93.7 s app saw GOMEMLIMIT: - -> 768; t = -92.7 s knob at start; t = -90.0 s load step on: +33 requests/s; t = -90.0 s load step on: +33 requests/s; t = 0.0 s load step off: -33 requests/s; t = 30.0 s load step on: +20 requests/s; t = 30.0 s load step on: +33 requests/s; t = 40.0 s load step off: -20 requests/s; t = 40.0 s load step off: -33 requests/s; t = 60.0 s load step off: -33 requests/s; t = 80.0 s load step on: +33 requests/s; t = 95.0 s load step on: +20 requests/s; t = 95.0 s load step on: +33 requests/s; t = 105.0 s load step off: -20 requests/s; t = 105.0 s load step off: -33 requests/s; t = 140.0 s load step on: +20 requests/s; t = 140.0 s load step on: +33 requests/s; t = 150.0 s load step off: -20 requests/s; t = 150.0 s load step off: -33 requests/s; t = 160.1 s resize asked: 800m CPUs / 2Gi; t = 160.2 s cpu limit applied: 0.8 CPUs; t = 160.2 s memory limit applied: 2048 MiB; t = 160.3 s knob asked: 1536 MiB; t = 160.3 s knob set; t = 160.3 s app saw GOMEMLIMIT: 768 -> 1536; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 200.0 s load step on: +20 requests/s; t = 200.0 s load step on: +33 requests/s; t = 210.0 s load step off: -20 requests/s; t = 210.0 s load step off: -33 requests/s; t = 220.0 s load step off: -33 requests/s; t = 240.0 s load step on: +33 requests/s; t = 245.0 s load step on: +20 requests/s; t = 245.0 s load step on: +33 requests/s; t = 255.0 s load step off: -20 requests/s; t = 255.0 s load step off: -33 requests/s; t = 290.0 s load step on: +20 requests/s; t = 290.0 s load step on: +33 requests/s; t = 300.0 s load step off: -20 requests/s; t = 300.0 s load step off: -33 requests/s; t = 320.0 s knob asked: 768 MiB; t = 320.0 s knob set; t = 320.0 s app saw GOMEMLIMIT: 1536 -> 768; t = 320.1 s resize asked: 400m CPUs / 1Gi; t = 320.2 s cpu limit applied: 0.4 CPUs; t = 320.2 s memory limit applied: 1024 MiB; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeCompleted; t = 360.0 s load step on: +20 requests/s; t = 360.0 s load step on: +33 requests/s; t = 370.0 s load step off: -20 requests/s; t = 370.0 s load step off: -33 requests/s; t = 385.0 s load step off: -33 requests/s; t = 405.0 s load step on: +33 requests/s; t = 410.0 s load step on: +20 requests/s; t = 410.0 s load step on: +33 requests/s; t = 420.0 s load step off: -20 requests/s; t = 420.0 s load step off: -33 requests/s; t = 450.0 s load step on: +20 requests/s; t = 450.0 s load step on: +33 requests/s; t = 460.0 s load step off: -20 requests/s; t = 460.0 s load step off: -33 requests/s; t = 480.0 s load step off: -33 requests/s |
