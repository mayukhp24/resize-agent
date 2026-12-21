- Commit: 62d02da831ca
- Who / where: laptop
- Status: ok
- Runtime + app: go, apps/go/go.mod, apps/go/main.go, apps/go/splitmix.go, apps/go/keywords.go, apps/go/sessions.go, apps/go/search.go, apps/go/rows.go; pod template scripts/run/apps/go-app.yaml; vars APP_ARGS=app=sessions size_kib=16 ttl_s=60 reads=4
- Pod at start: 400m CPUs / 1Gi, held on cores 0,2
- Start settings: gomemlimit 768Mi, gogc 100
- Resize: at 160 s: cpu 800m, memory 2Gi, knob_share 0.75; at 320 s: cpu 400m, memory 1Gi, knob 768Mi (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 67 requests/s, 7 connections, path /sessions; 90 s warmup, then 480 s measured; changing load: 13 steps on top of the base rate, each its own wrk2 (at s +requests/s for s): -90 +67 90, -90 +67 175, 45 +40 40, 45 +67 40, 125 +67 90, 125 +67 130, 175 +40 40, 290 +67 50, 290 +67 50, 380 +40 40, 380 +67 40, 380 +67 100, 450 +67 30
- Knob setting / policy: GOMEMLIMIT; at 160 s: knob_share 0.75; at 320 s: knob 768Mi
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/golang:1.27.5-trixie@sha256:0927a69e8e51ee2a7c8a9eebd81faf0dc9b363f3192a7e84f8c9b41635565f3c; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2026-12-21 11:27:48 IST, t = 0 at 2026-12-21 11:29:19 IST (Unix 1797832759), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Dataset, changing load (CHECKLIST phase 8): go sessions, pattern steps, R = 200 requests/s; AWS size (D-011: 400m -> 800m -> 400m CPUs, 1 -> 2 -> 1 GiB).

## Checks

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 480 of 480 |
| no second missing: kernel cgroup files | PASS | 480 of 480 |
| no second missing: wrk2 | PASS | 480 of 480 |
| no second missing: laptop clock | PASS | 480 of 480 |
| no second missing: the app's own rows | PASS | 480 of 480 |
| cgroup samples at most 500 ms late | PASS | latest 0.3 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 78174 answered of 78175 due, 78174 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -93.1 s app saw GOMAXPROCS: - -> 2; t = -93.1 s app saw GOMEMLIMIT: - -> 768; t = -92.9 s knob at start; t = -90.0 s load step on: +67 requests/s; t = -90.0 s load step on: +67 requests/s; t = 0.0 s load step off: -67 requests/s; t = 45.0 s load step on: +40 requests/s; t = 45.0 s load step on: +67 requests/s; t = 85.0 s load step off: -67 requests/s; t = 85.0 s load step off: -40 requests/s; t = 85.0 s load step off: -67 requests/s; t = 125.0 s load step on: +67 requests/s; t = 125.0 s load step on: +67 requests/s; t = 160.1 s resize asked: 800m CPUs / 2Gi; t = 160.2 s cpu limit applied: 0.8 CPUs; t = 160.2 s memory limit applied: 2048 MiB; t = 160.3 s knob asked: 1536 MiB; t = 160.3 s knob set; t = 160.3 s app saw GOMEMLIMIT: 768 -> 1536; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 175.0 s load step on: +40 requests/s; t = 215.0 s load step off: -67 requests/s; t = 215.0 s load step off: -40 requests/s; t = 255.0 s load step off: -67 requests/s; t = 290.0 s load step on: +67 requests/s; t = 290.0 s load step on: +67 requests/s; t = 320.0 s knob asked: 768 MiB; t = 320.0 s knob set; t = 320.0 s app saw GOMEMLIMIT: 1536 -> 768; t = 320.1 s resize asked: 400m CPUs / 1Gi; t = 320.2 s cpu limit applied: 0.4 CPUs; t = 320.2 s memory limit applied: 1024 MiB; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeCompleted; t = 340.0 s load step off: -67 requests/s; t = 340.0 s load step off: -67 requests/s; t = 380.0 s load step on: +40 requests/s; t = 380.0 s load step on: +67 requests/s; t = 380.0 s load step on: +67 requests/s; t = 420.0 s load step off: -40 requests/s; t = 420.0 s load step off: -67 requests/s; t = 450.0 s load step on: +67 requests/s; t = 480.0 s load step off: -67 requests/s; t = 480.0 s load step off: -67 requests/s |
