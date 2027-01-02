- Commit: ad27486dce54
- Who / where: laptop
- Status: ok
- Runtime + app: python, apps/python/requirements.txt, apps/python/testapp.py, apps/python/common.py, apps/python/keywords.py, apps/python/sessions.py, apps/python/search.py; pod template scripts/run/apps/python-app.yaml; vars APP_ARGS=app=keywords docs=1000 words=10000 vocab=50000
- Pod at start: 2 CPUs / 2Gi, held on cores 0,2,4,6
- Start settings: workers 2
- Resize: at 160 s: cpu 3, memory 3Gi, knob 3 (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 165 requests/s, 10 connections, path /keywords; 90 s warmup, then 360 s measured; changing load: 1 steps on top of the base rate, each its own wrk2 (at s +requests/s for s): 150 +165 210
- Knob setting / policy: Gunicorn workers; at 160 s: knob 3
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/python:3.14.11-slim-trixie@sha256:03d49e06b761277805c529646a538515c22d7b1e2240fc62b704b0e027a2ae2e; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3,4,5,6,7 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2027-01-02 10:43:17 IST, t = 0 at 2027-01-02 10:44:48 IST (Unix 1798866888), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: High-traffic pair: python keywords, 165 -> 330 requests/s, then 2 -> 3 CPUs and GiB, the program told about the resize (3 workers).

## Checks

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 360 of 360 |
| no second missing: kernel cgroup files | PASS | 360 of 360 |
| no second missing: wrk2 | PASS | 360 of 360 |
| no second missing: laptop clock | PASS | 360 of 360 |
| no second missing: Gunicorn workers | PASS | 360 of 360 |
| cgroup samples at most 500 ms late | PASS | latest 0.7 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 94039 answered of 94041 due, 94041 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.8 s knob at start; t = 150.0 s load step on: +165 requests/s; t = 160.1 s resize asked: 3 CPUs / 3Gi; t = 160.2 s cpu limit applied: 3 CPUs; t = 160.2 s memory limit applied: 3072 MiB; t = 160.3 s knob asked: 3; t = 160.3 s knob set; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 360.0 s load step off: -165 requests/s |
