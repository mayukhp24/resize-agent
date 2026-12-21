- Commit: 62d02da831ca
- Who / where: laptop
- Status: ok
- Runtime + app: python, apps/python/requirements.txt, apps/python/testapp.py, apps/python/common.py, apps/python/keywords.py, apps/python/sessions.py, apps/python/search.py; pod template scripts/run/apps/python-app.yaml; vars APP_ARGS=app=keywords docs=1000 words=10000 vocab=50000
- Pod at start: 400m CPUs / 1Gi, held on cores 0,2
- Start settings: workers 1
- Resize: at 160 s: cpu 800m, memory 2Gi, knob 2; at 320 s: cpu 400m, memory 1Gi, knob 1 (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 12 requests/s, 1 connections, path /keywords; 90 s warmup, then 480 s measured; changing load: 14 steps on top of the base rate, each its own wrk2 (at s +requests/s for s): -90 +12 90, -90 +12 100, 30 +12 100, 50 +12 60, 70 +7 20, 150 +12 100, 170 +12 60, 190 +7 20, 270 +12 100, 290 +12 60, 310 +7 20, 390 +12 90, 410 +12 60, 430 +7 20
- Knob setting / policy: Gunicorn workers; at 160 s: knob 2; at 320 s: knob 1
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/python:3.14.11-slim-trixie@sha256:03d49e06b761277805c529646a538515c22d7b1e2240fc62b704b0e027a2ae2e; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2026-12-21 15:03:29 IST, t = 0 at 2026-12-21 15:05:00 IST (Unix 1797845700), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Dataset, changing load (CHECKLIST phase 8): python keywords, pattern waves, R = 35 requests/s; AWS size (D-011: 400m -> 800m -> 400m CPUs, 1 -> 2 -> 1 GiB).

## Checks

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 480 of 480 |
| no second missing: kernel cgroup files | PASS | 480 of 480 |
| no second missing: wrk2 | PASS | 480 of 480 |
| no second missing: laptop clock | PASS | 480 of 480 |
| no second missing: Gunicorn workers | PASS | 480 of 480 |
| cgroup samples at most 500 ms late | PASS | latest 0.5 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 14013 answered of 14013 due, 14013 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.3 s knob at start; t = -90.0 s load step on: +12 requests/s; t = -90.0 s load step on: +12 requests/s; t = 0.0 s load step off: -12 requests/s; t = 10.0 s load step off: -12 requests/s; t = 30.0 s load step on: +12 requests/s; t = 50.0 s load step on: +12 requests/s; t = 70.0 s load step on: +7 requests/s; t = 90.0 s load step off: -7 requests/s; t = 110.0 s load step off: -12 requests/s; t = 130.0 s load step off: -12 requests/s; t = 150.0 s load step on: +12 requests/s; t = 160.1 s resize asked: 800m CPUs / 2Gi; t = 160.2 s cpu limit applied: 0.8 CPUs; t = 160.2 s memory limit applied: 2048 MiB; t = 160.3 s knob asked: 2; t = 160.4 s knob set; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 170.0 s load step on: +12 requests/s; t = 190.0 s load step on: +7 requests/s; t = 210.0 s load step off: -7 requests/s; t = 230.0 s load step off: -12 requests/s; t = 250.0 s load step off: -12 requests/s; t = 270.0 s load step on: +12 requests/s; t = 290.0 s load step on: +12 requests/s; t = 310.0 s load step on: +7 requests/s; t = 320.0 s knob asked: 1; t = 320.2 s knob set; t = 320.2 s resize asked: 400m CPUs / 1Gi; t = 320.3 s cpu limit applied: 0.4 CPUs; t = 320.3 s memory limit applied: 1024 MiB; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeCompleted; t = 330.0 s load step off: -7 requests/s; t = 350.0 s load step off: -12 requests/s; t = 370.0 s load step off: -12 requests/s; t = 390.0 s load step on: +12 requests/s; t = 410.0 s load step on: +12 requests/s; t = 430.0 s load step on: +7 requests/s; t = 450.0 s load step off: -7 requests/s; t = 470.0 s load step off: -12 requests/s; t = 480.0 s load step off: -12 requests/s |
