- Commit: 62d02da831ca
- Who / where: laptop
- Status: ok
- Runtime + app: python, apps/python/requirements.txt, apps/python/testapp.py, apps/python/common.py, apps/python/keywords.py, apps/python/sessions.py, apps/python/search.py; pod template scripts/run/apps/python-app.yaml; vars APP_ARGS=app=sessions size_kib=16 ttl_s=60 reads=4
- Pod at start: 2 CPUs / 2Gi, held on cores 0,2,4,6
- Start settings: workers 2
- Resize: at 160 s: cpu 3, memory 3Gi, knob 3; at 320 s: cpu 2, memory 2Gi, knob 2 (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 200 requests/s, 17 connections, path /sessions; 90 s warmup, then 480 s measured; changing load: 14 steps on top of the base rate, each its own wrk2 (at s +requests/s for s): -90 +200 90, -90 +200 100, 30 +200 100, 50 +200 60, 70 +120 20, 150 +200 100, 170 +200 60, 190 +120 20, 270 +200 100, 290 +200 60, 310 +120 20, 390 +200 90, 410 +200 60, 430 +120 20
- Knob setting / policy: Gunicorn workers; at 160 s: knob 3; at 320 s: knob 2
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/python:3.14.11-slim-trixie@sha256:03d49e06b761277805c529646a538515c22d7b1e2240fc62b704b0e027a2ae2e; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3,4,5,6,7 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2026-12-21 16:18:47 IST, t = 0 at 2026-12-21 16:20:18 IST (Unix 1797850218), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Dataset, changing load (CHECKLIST phase 8): python sessions, pattern waves, R = 600 requests/s; 2 -> 3 -> 2 CPUs and GiB.

## Checks

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 480 of 480 |
| no second missing: kernel cgroup files | PASS | 480 of 480 |
| no second missing: wrk2 | PASS | 480 of 480 |
| no second missing: laptop clock | PASS | 480 of 480 |
| no second missing: Gunicorn workers | PASS | 480 of 480 |
| cgroup samples at most 500 ms late | PASS | latest 0.2 ms, median 0.1 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 233625 answered of 233624 due, 233624 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.6 s knob at start; t = -90.0 s load step on: +200 requests/s; t = -90.0 s load step on: +200 requests/s; t = 0.0 s load step off: -200 requests/s; t = 10.0 s load step off: -200 requests/s; t = 30.0 s load step on: +200 requests/s; t = 50.0 s load step on: +200 requests/s; t = 70.0 s load step on: +120 requests/s; t = 90.0 s load step off: -120 requests/s; t = 110.0 s load step off: -200 requests/s; t = 130.0 s load step off: -200 requests/s; t = 150.0 s load step on: +200 requests/s; t = 160.1 s resize asked: 3 CPUs / 3Gi; t = 160.2 s cpu limit applied: 3 CPUs; t = 160.2 s memory limit applied: 3072 MiB; t = 160.3 s knob asked: 3; t = 160.3 s knob set; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 170.0 s load step on: +200 requests/s; t = 190.0 s load step on: +120 requests/s; t = 210.0 s load step off: -120 requests/s; t = 230.0 s load step off: -200 requests/s; t = 250.0 s load step off: -200 requests/s; t = 270.0 s load step on: +200 requests/s; t = 290.0 s load step on: +200 requests/s; t = 310.0 s load step on: +120 requests/s; t = 320.0 s knob asked: 2; t = 320.2 s knob set; t = 320.2 s resize asked: 2 CPUs / 2Gi; t = 320.3 s cpu limit applied: 2 CPUs; t = 320.3 s memory limit applied: 2048 MiB; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeCompleted; t = 330.0 s load step off: -120 requests/s; t = 350.0 s load step off: -200 requests/s; t = 370.0 s load step off: -200 requests/s; t = 390.0 s load step on: +200 requests/s; t = 410.0 s load step on: +200 requests/s; t = 430.0 s load step on: +120 requests/s; t = 450.0 s load step off: -120 requests/s; t = 470.0 s load step off: -200 requests/s; t = 480.0 s load step off: -200 requests/s |
