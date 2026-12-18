- Commit: 6c63a784edee
- Who / where: laptop
- Status: ok
- Runtime + app: java, apps/java/pom.xml, apps/java/src/main/resources/application.properties, apps/java/src/main/java/app/TestApp.java, apps/java/src/main/java/app/Settings.java, apps/java/src/main/java/app/SplitMix64.java, apps/java/src/main/java/app/Keywords.java, apps/java/src/main/java/app/Sessions.java, apps/java/src/main/java/app/Search.java, apps/java/src/main/java/app/Rows.java; pod template scripts/run/apps/java-app.yaml; vars APP_ARGS=app=keywords docs=1000 words=10000 vocab=50000, UNCOMMIT_DELAY=10
- Pod at start: 400m CPUs / 1Gi, held on cores 0,2
- Start settings: xmx 2Gi, softmax 512Mi
- Resize: at 50 s: cpu 800m, memory 2Gi, knob_share 0.75; at 100 s: cpu 400m, memory 1Gi, knob 512Mi (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 55 requests/s, 8 connections, path /keywords; 30 s warmup, then 150 s measured
- Knob setting / policy: SoftMaxHeapSize; at 50 s: knob_share 0.75; at 100 s: knob 512Mi
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/eclipse-temurin:25.0.5.1_2-jdk-noble@sha256:0538ad255ad3893e3598b0b46f0314ae258481d483428c28f0ec3743602ac210, docker.io/library/maven:3.9.16-eclipse-temurin-25-noble@sha256:93b8a14ea2f412782e4e842651273b4d903e35cc496284f178fbbe2d67d00976; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2026-12-18 18:01:09 IST, t = 0 at 2026-12-18 18:01:40 IST (Unix 1797597100), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Smoke test of the keywords test app: one resize up with a knob change, one back down. Not a study run.

## Checks

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 150 of 150 |
| no second missing: kernel cgroup files | PASS | 150 of 150 |
| no second missing: wrk2 | PASS | 150 of 150 |
| no second missing: laptop clock | PASS | 150 of 150 |
| no second missing: Java GC CPU | PASS | 150 of 150 |
| no second missing: the app's own rows | PASS | 150 of 150 |
| cgroup samples at most 500 ms late | PASS | latest 0.3 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 8250 answered of 8250 due, 8250 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -32.9 s knob at start; t = 50.1 s resize asked: 800m CPUs / 2Gi; t = 50.2 s cpu limit applied: 0.8 CPUs; t = 50.2 s memory limit applied: 2048 MiB; t = 50.3 s knob asked: 1536 MiB; t = 50.9 s knob set; t = 51.0 s kubelet ResizeStarted; t = 51.0 s kubelet ResizeCompleted; t = 100.0 s knob asked: 512 MiB; t = 100.7 s knob set; t = 100.7 s resize asked: 400m CPUs / 1Gi; t = 101.0 s kubelet ResizeStarted; t = 101.0 s kubelet ResizeError: cannot decrease memory limits; t = 115.0 s kubelet ResizeError: cannot decrease memory limits; t = 128.0 s kubelet ResizeError: cannot decrease memory limits; t = 142.0 s cpu limit applied: 0.4 CPUs; t = 142.0 s memory limit applied: 1024 MiB; t = 143.0 s kubelet ResizeCompleted |
