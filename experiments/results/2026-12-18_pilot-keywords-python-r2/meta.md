- Commit: 150b10cbe9a0
- Who / where: laptop
- Status: failed: kubectl wait --for=condition=Ready pod/run-python: error: timed out waiting for the condition on pods/run-python; the app did not survive the run: Failed, 0 restarts; merge failed: 't0'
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
- Times: load started -, t = 0 at - (Unix None), pod at the end: Failed, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Pilot (CHECKLIST phase 5, D-023): repeatability of the keywords test app in python, 3 repeats in rotation. 2 -> 3 -> 2 CPUs and GiB.

## Checks

run.csv could not be made: 't0'
