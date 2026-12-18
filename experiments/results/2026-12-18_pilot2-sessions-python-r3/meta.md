- Commit: f367d9ad57d0
- Who / where: laptop
- Status: failed: check failed: on the charger in every measured second (D-023) (on battery in 36 of 480 seconds)
- Runtime + app: python, apps/python/requirements.txt, apps/python/testapp.py, apps/python/common.py, apps/python/keywords.py, apps/python/sessions.py, apps/python/search.py; pod template scripts/run/apps/python-app.yaml; vars APP_ARGS=app=sessions size_kib=16 ttl_s=60 reads=4
- Pod at start: 2 CPUs / 2Gi, held on cores 0,2,4,6
- Start settings: workers 2
- Resize: at 160 s: cpu 3, memory 3Gi, knob 3; at 320 s: cpu 2, memory 2Gi, knob 2 (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 600 requests/s, 50 connections, path /sessions; 90 s warmup, then 480 s measured
- Knob setting / policy: Gunicorn workers; at 160 s: knob 3; at 320 s: knob 2
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/python:3.14.11-slim-trixie@sha256:03d49e06b761277805c529646a538515c22d7b1e2240fc62b704b0e027a2ae2e; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3,4,5,6,7 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2026-12-18 20:05:31 IST, t = 0 at 2026-12-18 20:07:02 IST (Unix 1797604622), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Pilot re-run (CHECKLIST phase 5, D-024): repeatability of the sessions test app in python, 3 repeats in rotation, 160 s per size. 2 -> 3 -> 2 CPUs and GiB.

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
| on the charger in every measured second (D-023) | FAIL | on battery in 36 of 480 seconds |
| requests answered | NOTE | 288000 answered of 288000 due, 288000 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.7 s knob at start; t = 160.1 s resize asked: 3 CPUs / 3Gi; t = 160.2 s cpu limit applied: 3 CPUs; t = 160.2 s memory limit applied: 3072 MiB; t = 160.3 s knob asked: 3; t = 160.4 s knob set; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 320.0 s knob asked: 2; t = 320.2 s knob set; t = 320.3 s resize asked: 2 CPUs / 2Gi; t = 320.4 s cpu limit applied: 2 CPUs; t = 320.4 s memory limit applied: 2048 MiB; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeCompleted |
