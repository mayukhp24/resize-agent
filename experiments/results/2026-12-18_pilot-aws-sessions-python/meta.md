- Commit: 6c63a784edee
- Who / where: laptop
- Status: ok
- Runtime + app: python, apps/python/requirements.txt, apps/python/testapp.py, apps/python/common.py, apps/python/keywords.py, apps/python/sessions.py, apps/python/search.py; pod template scripts/run/apps/python-app.yaml; vars APP_ARGS=app=sessions size_kib=16 ttl_s=60 reads=4
- Pod at start: 400m CPUs / 1Gi, held on cores 0,2
- Start settings: workers 1
- Resize: at 50 s: cpu 800m, memory 2Gi, knob 2; at 100 s: cpu 400m, memory 1Gi, knob 1 (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 200 requests/s, 20 connections, path /sessions; 30 s warmup, then 150 s measured
- Knob setting / policy: Gunicorn workers; at 50 s: knob 2; at 100 s: knob 1
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/python:3.14.11-slim-trixie@sha256:03d49e06b761277805c529646a538515c22d7b1e2240fc62b704b0e027a2ae2e; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2026-12-18 18:18:27 IST, t = 0 at 2026-12-18 18:18:58 IST (Unix 1797598138), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Smoke test of the sessions test app: one resize up with a knob change, one back down. Not a study run.

## Checks

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 150 of 150 |
| no second missing: kernel cgroup files | PASS | 150 of 150 |
| no second missing: wrk2 | PASS | 150 of 150 |
| no second missing: laptop clock | PASS | 150 of 150 |
| no second missing: Gunicorn workers | PASS | 150 of 150 |
| cgroup samples at most 500 ms late | PASS | latest 0.3 ms, median 0.1 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 30000 answered of 30000 due, 30000 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -32.3 s knob at start; t = 50.1 s resize asked: 800m CPUs / 2Gi; t = 50.2 s cpu limit applied: 0.8 CPUs; t = 50.2 s memory limit applied: 2048 MiB; t = 50.3 s knob asked: 2; t = 50.4 s knob set; t = 51.0 s kubelet ResizeStarted; t = 51.0 s kubelet ResizeCompleted; t = 100.0 s knob asked: 1; t = 100.2 s knob set; t = 100.2 s resize asked: 400m CPUs / 1Gi; t = 100.3 s cpu limit applied: 0.4 CPUs; t = 100.3 s memory limit applied: 1024 MiB; t = 101.0 s kubelet ResizeStarted; t = 101.0 s kubelet ResizeCompleted |
