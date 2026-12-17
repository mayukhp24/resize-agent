- Commit: af08f5a21356
- Who / where: laptop
- Status: ok
- Runtime + app: python, scripts/checks/python-gunicorn/worker_probe.py; pod template scripts/run/apps/python-worker-probe.yaml; vars MODULE=worker_probe, HOLD_MIB=150
- Pod at start: 1 CPUs / 1Gi, held on cores 0,2
- Start settings: workers 1
- Resize: at 50 s: cpu 2, memory 1536Mi, knob 2; at 100 s: cpu 1, memory 1Gi, knob 1 (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.2, 30 requests/s, 6 connections, path /; 30 s warmup, then 150 s measured
- Knob setting / policy: Gunicorn workers; at 50 s: knob 2; at 100 s: knob 1
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/python:3.14.11-slim-trixie@sha256:03d49e06b761277805c529646a538515c22d7b1e2240fc62b704b0e027a2ae2e; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Times: load started 2026-12-17 22:47:15 IST, t = 0 at 2026-12-17 22:47:46 IST (Unix 1797527866), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Test of the run driver: one resize up with more workers, one back down. Not a study run. First run of wrk2 against Gunicorn (D-017).

## Checks

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 150 of 150 |
| no second missing: kernel cgroup files | PASS | 150 of 150 |
| no second missing: wrk2 | PASS | 150 of 150 |
| no second missing: laptop clock | PASS | 150 of 150 |
| no second missing: Gunicorn workers | PASS | 150 of 150 |
| cgroup samples at most 500 ms late | PASS | latest 0.3 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| requests answered | NOTE | 4505 answered of 4500 due, 4500 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -32.5 s knob at start; t = 50.1 s resize asked: 2 CPUs / 1536Mi; t = 50.2 s cpu limit applied: 2 CPUs; t = 50.2 s memory limit applied: 1536 MiB; t = 50.3 s knob asked: 2; t = 50.3 s knob set; t = 51.0 s kubelet ResizeStarted; t = 51.0 s kubelet ResizeCompleted; t = 100.0 s knob asked: 1; t = 100.2 s knob set; t = 100.2 s resize asked: 1 CPUs / 1Gi; t = 100.3 s cpu limit applied: 1 CPUs; t = 100.3 s memory limit applied: 1024 MiB; t = 101.0 s kubelet ResizeStarted; t = 101.0 s kubelet ResizeCompleted |
