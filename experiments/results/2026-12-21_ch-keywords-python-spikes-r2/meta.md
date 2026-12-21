- Commit: 62d02da831ca
- Who / where: laptop
- Status: ok
- Runtime + app: python, apps/python/requirements.txt, apps/python/testapp.py, apps/python/common.py, apps/python/keywords.py, apps/python/sessions.py, apps/python/search.py; pod template scripts/run/apps/python-app.yaml; vars APP_ARGS=app=keywords docs=1000 words=10000 vocab=50000
- Pod at start: 2 CPUs / 2Gi, held on cores 0,2,4,6
- Start settings: workers 2
- Resize: at 160 s: cpu 3, memory 3Gi, knob 3; at 320 s: cpu 2, memory 2Gi, knob 2 (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 55 requests/s, 3 connections, path /keywords; 90 s warmup, then 480 s measured; changing load: 23 steps on top of the base rate, each its own wrk2 (at s +requests/s for s): -90 +55 90, -90 +55 150, 30 +33 10, 30 +55 10, 80 +55 140, 95 +33 10, 95 +55 10, 140 +33 10, 140 +55 10, 200 +33 10, 200 +55 10, 240 +55 145, 245 +33 10, 245 +55 10, 290 +33 10, 290 +55 10, 360 +33 10, 360 +55 10, 405 +55 75, 410 +33 10, 410 +55 10, 450 +33 10, 450 +55 10
- Knob setting / policy: Gunicorn workers; at 160 s: knob 3; at 320 s: knob 2
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/python:3.14.11-slim-trixie@sha256:03d49e06b761277805c529646a538515c22d7b1e2240fc62b704b0e027a2ae2e; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3,4,5,6,7 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2026-12-21 11:49:16 IST, t = 0 at 2026-12-21 11:50:47 IST (Unix 1797834047), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Dataset, changing load (CHECKLIST phase 8): python keywords, pattern spikes, R = 165 requests/s; 2 -> 3 -> 2 CPUs and GiB.

## Checks

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 480 of 480 |
| no second missing: kernel cgroup files | PASS | 480 of 480 |
| no second missing: wrk2 | PASS | 480 of 480 |
| no second missing: laptop clock | PASS | 480 of 480 |
| no second missing: Gunicorn workers | PASS | 480 of 480 |
| cgroup samples at most 500 ms late | PASS | latest 0.3 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 57434 answered of 57445 due, 57445 sent; 0 failed, 12 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.1 s knob at start; t = -90.0 s load step on: +55 requests/s; t = -90.0 s load step on: +55 requests/s; t = 0.0 s load step off: -55 requests/s; t = 30.0 s load step on: +33 requests/s; t = 30.0 s load step on: +55 requests/s; t = 40.0 s load step off: -33 requests/s; t = 40.0 s load step off: -55 requests/s; t = 60.0 s load step off: -55 requests/s; t = 80.0 s load step on: +55 requests/s; t = 95.0 s load step on: +33 requests/s; t = 95.0 s load step on: +55 requests/s; t = 105.0 s load step off: -33 requests/s; t = 105.0 s load step off: -55 requests/s; t = 140.0 s load step on: +33 requests/s; t = 140.0 s load step on: +55 requests/s; t = 150.0 s load step off: -33 requests/s; t = 150.0 s load step off: -55 requests/s; t = 160.1 s resize asked: 3 CPUs / 3Gi; t = 160.2 s cpu limit applied: 3 CPUs; t = 160.2 s memory limit applied: 3072 MiB; t = 160.3 s knob asked: 3; t = 160.3 s knob set; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 200.0 s load step on: +33 requests/s; t = 200.0 s load step on: +55 requests/s; t = 210.0 s load step off: -33 requests/s; t = 210.0 s load step off: -55 requests/s; t = 220.0 s load step off: -55 requests/s; t = 240.0 s load step on: +55 requests/s; t = 245.0 s load step on: +33 requests/s; t = 245.0 s load step on: +55 requests/s; t = 255.0 s load step off: -33 requests/s; t = 255.0 s load step off: -55 requests/s; t = 290.0 s load step on: +33 requests/s; t = 290.0 s load step on: +55 requests/s; t = 300.0 s load step off: -33 requests/s; t = 300.0 s load step off: -55 requests/s; t = 320.0 s knob asked: 2; t = 320.2 s knob set; t = 320.2 s resize asked: 2 CPUs / 2Gi; t = 320.3 s cpu limit applied: 2 CPUs; t = 320.3 s memory limit applied: 2048 MiB; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeCompleted; t = 360.0 s load step on: +33 requests/s; t = 360.0 s load step on: +55 requests/s; t = 370.0 s load step off: -33 requests/s; t = 370.0 s load step off: -55 requests/s; t = 385.0 s load step off: -55 requests/s; t = 405.0 s load step on: +55 requests/s; t = 410.0 s load step on: +33 requests/s; t = 410.0 s load step on: +55 requests/s; t = 420.0 s load step off: -33 requests/s; t = 420.0 s load step off: -55 requests/s; t = 450.0 s load step on: +33 requests/s; t = 450.0 s load step on: +55 requests/s; t = 460.0 s load step off: -33 requests/s; t = 460.0 s load step off: -55 requests/s; t = 480.0 s load step off: -55 requests/s |
