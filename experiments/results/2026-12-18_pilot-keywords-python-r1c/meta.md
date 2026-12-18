- Commit: 6c63a784edee
- Who / where: laptop
- Status: ok
- Runtime + app: python, apps/python/requirements.txt, apps/python/testapp.py, apps/python/common.py, apps/python/keywords.py, apps/python/sessions.py, apps/python/search.py; pod template scripts/run/apps/python-app.yaml; vars APP_ARGS=app=keywords docs=1000 words=10000 vocab=50000
- Pod at start: 2 CPUs / 2Gi, held on cores 0,2,4,6
- Start settings: workers 2
- Resize: at 100 s: cpu 3, memory 3Gi, knob 3; at 200 s: cpu 2, memory 2Gi, knob 2 (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 165 requests/s, 10 connections, path /keywords; 90 s warmup, then 300 s measured
- Knob setting / policy: Gunicorn workers; at 100 s: knob 3; at 200 s: knob 2
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/python:3.14.11-slim-trixie@sha256:03d49e06b761277805c529646a538515c22d7b1e2240fc62b704b0e027a2ae2e; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3,4,5,6,7 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2026-12-18 18:56:39 IST, t = 0 at 2026-12-18 18:58:10 IST (Unix 1797600490), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Pilot (CHECKLIST phase 5, D-023): repeatability of the keywords test app in python, 3 repeats in rotation. 2 -> 3 -> 2 CPUs and GiB.

## Checks

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 300 of 300 |
| no second missing: kernel cgroup files | PASS | 300 of 300 |
| no second missing: wrk2 | PASS | 300 of 300 |
| no second missing: laptop clock | PASS | 300 of 300 |
| no second missing: Gunicorn workers | PASS | 300 of 300 |
| cgroup samples at most 500 ms late | PASS | latest 0.2 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 49500 answered of 49500 due, 49500 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.7 s knob at start; t = 100.1 s resize asked: 3 CPUs / 3Gi; t = 100.2 s cpu limit applied: 3 CPUs; t = 100.2 s memory limit applied: 3072 MiB; t = 100.3 s knob asked: 3; t = 100.4 s knob set; t = 101.0 s kubelet ResizeStarted; t = 101.0 s kubelet ResizeCompleted; t = 200.0 s knob asked: 2; t = 200.2 s knob set; t = 200.2 s resize asked: 2 CPUs / 2Gi; t = 200.3 s cpu limit applied: 2 CPUs; t = 200.3 s memory limit applied: 2048 MiB; t = 201.0 s kubelet ResizeStarted; t = 201.0 s kubelet ResizeCompleted |
