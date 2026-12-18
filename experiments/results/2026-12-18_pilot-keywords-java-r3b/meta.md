- Commit: 6c63a784edee
- Who / where: laptop
- Status: ok
- Runtime + app: java, apps/java/pom.xml, apps/java/src/main/resources/application.properties, apps/java/src/main/java/app/TestApp.java, apps/java/src/main/java/app/Settings.java, apps/java/src/main/java/app/SplitMix64.java, apps/java/src/main/java/app/Keywords.java, apps/java/src/main/java/app/Sessions.java, apps/java/src/main/java/app/Search.java, apps/java/src/main/java/app/Rows.java; pod template scripts/run/apps/java-app.yaml; vars APP_ARGS=app=keywords docs=1000 words=10000 vocab=50000, UNCOMMIT_DELAY=10
- Pod at start: 2 CPUs / 2Gi, held on cores 0,2,4,6
- Start settings: xmx 3Gi, softmax 1Gi
- Resize: at 100 s: cpu 3, memory 3Gi, knob_share 0.75; at 200 s: cpu 2, memory 2Gi, knob 1Gi (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 335 requests/s, 20 connections, path /keywords; 90 s warmup, then 300 s measured
- Knob setting / policy: SoftMaxHeapSize; at 100 s: knob_share 0.75; at 200 s: knob 1Gi
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/eclipse-temurin:25.0.5.1_2-jdk-noble@sha256:0538ad255ad3893e3598b0b46f0314ae258481d483428c28f0ec3743602ac210, docker.io/library/maven:3.9.16-eclipse-temurin-25-noble@sha256:93b8a14ea2f412782e4e842651273b4d903e35cc496284f178fbbe2d67d00976; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3,4,5,6,7 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2026-12-18 18:48:55 IST, t = 0 at 2026-12-18 18:50:26 IST (Unix 1797600026), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Pilot (CHECKLIST phase 5, D-023): repeatability of the keywords test app in java, 3 repeats in rotation. 2 -> 3 -> 2 CPUs and GiB.

## Checks

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 300 of 300 |
| no second missing: kernel cgroup files | PASS | 300 of 300 |
| no second missing: wrk2 | PASS | 300 of 300 |
| no second missing: laptop clock | PASS | 300 of 300 |
| no second missing: Java GC CPU | PASS | 300 of 300 |
| no second missing: the app's own rows | PASS | 300 of 300 |
| cgroup samples at most 500 ms late | PASS | latest 0.2 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 100500 answered of 100500 due, 100500 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.2 s knob at start; t = 100.1 s resize asked: 3 CPUs / 3Gi; t = 100.2 s cpu limit applied: 3 CPUs; t = 100.2 s memory limit applied: 3072 MiB; t = 100.3 s knob asked: 2304 MiB; t = 100.6 s knob set; t = 101.0 s kubelet ResizeStarted; t = 101.0 s kubelet ResizeCompleted; t = 200.0 s knob asked: 1024 MiB; t = 200.4 s knob set; t = 200.4 s resize asked: 2 CPUs / 2Gi; t = 201.0 s kubelet ResizeStarted; t = 201.0 s kubelet ResizeError: cannot decrease memory limits; t = 211.0 s kubelet ResizeError: cannot decrease memory limits; t = 222.0 s kubelet ResizeError: cannot decrease memory limits; t = 234.0 s cpu limit applied: 2 CPUs; t = 234.0 s memory limit applied: 2048 MiB; t = 235.0 s kubelet ResizeCompleted |
