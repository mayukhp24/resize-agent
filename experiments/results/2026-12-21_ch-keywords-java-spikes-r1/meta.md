- Commit: b944589a1635
- Who / where: laptop
- Status: ok
- Runtime + app: java, apps/java/pom.xml, apps/java/src/main/resources/application.properties, apps/java/src/main/java/app/TestApp.java, apps/java/src/main/java/app/Settings.java, apps/java/src/main/java/app/SplitMix64.java, apps/java/src/main/java/app/Keywords.java, apps/java/src/main/java/app/Sessions.java, apps/java/src/main/java/app/Search.java, apps/java/src/main/java/app/Rows.java; pod template scripts/run/apps/java-app.yaml; vars APP_ARGS=app=keywords docs=1000 words=10000 vocab=50000, UNCOMMIT_DELAY=10
- Pod at start: 2 CPUs / 2Gi, held on cores 0,2,4,6
- Start settings: xmx 3Gi, softmax 1Gi
- Resize: at 160 s: cpu 3, memory 3Gi, knob_share 0.75; at 320 s: cpu 2, memory 2Gi, knob 1Gi (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 112 requests/s, 7 connections, path /keywords; 90 s warmup, then 480 s measured; changing load: 23 steps on top of the base rate, each its own wrk2 (at s +requests/s for s): -90 +112 90, -90 +112 150, 30 +67 10, 30 +112 10, 80 +112 140, 95 +67 10, 95 +112 10, 140 +67 10, 140 +112 10, 200 +67 10, 200 +112 10, 240 +112 145, 245 +67 10, 245 +112 10, 290 +67 10, 290 +112 10, 360 +67 10, 360 +112 10, 405 +112 75, 410 +67 10, 410 +112 10, 450 +67 10, 450 +112 10
- Knob setting / policy: SoftMaxHeapSize; at 160 s: knob_share 0.75; at 320 s: knob 1Gi
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/eclipse-temurin:25.0.5.1_2-jdk-noble@sha256:0538ad255ad3893e3598b0b46f0314ae258481d483428c28f0ec3743602ac210, docker.io/library/maven:3.9.16-eclipse-temurin-25-noble@sha256:93b8a14ea2f412782e4e842651273b4d903e35cc496284f178fbbe2d67d00976; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3,4,5,6,7 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2026-12-21 05:07:19 IST, t = 0 at 2026-12-21 05:08:50 IST (Unix 1797809930), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Dataset, changing load (CHECKLIST phase 8): java keywords, pattern spikes, R = 335 requests/s; 2 -> 3 -> 2 CPUs and GiB.

## Checks

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 480 of 480 |
| no second missing: kernel cgroup files | PASS | 480 of 480 |
| no second missing: wrk2 | PASS | 480 of 480 |
| no second missing: laptop clock | PASS | 480 of 480 |
| no second missing: Java GC CPU | PASS | 480 of 480 |
| no second missing: the app's own rows | PASS | 480 of 480 |
| cgroup samples at most 500 ms late | PASS | latest 0.3 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 116939 answered of 116938 due, 116938 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.0 s knob at start; t = -90.0 s load step on: +112 requests/s; t = -90.0 s load step on: +112 requests/s; t = 0.0 s load step off: -112 requests/s; t = 30.0 s load step on: +67 requests/s; t = 30.0 s load step on: +112 requests/s; t = 40.0 s load step off: -67 requests/s; t = 40.0 s load step off: -112 requests/s; t = 60.0 s load step off: -112 requests/s; t = 80.0 s load step on: +112 requests/s; t = 95.0 s load step on: +67 requests/s; t = 95.0 s load step on: +112 requests/s; t = 105.0 s load step off: -67 requests/s; t = 105.0 s load step off: -112 requests/s; t = 140.0 s load step on: +67 requests/s; t = 140.0 s load step on: +112 requests/s; t = 150.0 s load step off: -67 requests/s; t = 150.0 s load step off: -112 requests/s; t = 160.1 s resize asked: 3 CPUs / 3Gi; t = 160.2 s cpu limit applied: 3 CPUs; t = 160.2 s memory limit applied: 3072 MiB; t = 160.3 s knob asked: 2304 MiB; t = 160.6 s knob set; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 200.0 s load step on: +67 requests/s; t = 200.0 s load step on: +112 requests/s; t = 210.0 s load step off: -67 requests/s; t = 210.0 s load step off: -112 requests/s; t = 220.0 s load step off: -112 requests/s; t = 240.0 s load step on: +112 requests/s; t = 245.0 s load step on: +67 requests/s; t = 245.0 s load step on: +112 requests/s; t = 255.0 s load step off: -67 requests/s; t = 255.0 s load step off: -112 requests/s; t = 290.0 s load step on: +67 requests/s; t = 290.0 s load step on: +112 requests/s; t = 300.0 s load step off: -67 requests/s; t = 300.0 s load step off: -112 requests/s; t = 320.0 s knob asked: 1024 MiB; t = 320.3 s knob set; t = 320.4 s resize asked: 2 CPUs / 2Gi; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeError: cannot decrease memory limits; t = 346.3 s memory limit applied: 2048 MiB; t = 346.4 s cpu limit applied: 2 CPUs; t = 347.0 s kubelet ResizeCompleted; t = 360.0 s load step on: +67 requests/s; t = 360.0 s load step on: +112 requests/s; t = 370.0 s load step off: -67 requests/s; t = 370.0 s load step off: -112 requests/s; t = 385.0 s load step off: -112 requests/s; t = 405.0 s load step on: +112 requests/s; t = 410.0 s load step on: +67 requests/s; t = 410.0 s load step on: +112 requests/s; t = 420.0 s load step off: -67 requests/s; t = 420.0 s load step off: -112 requests/s; t = 450.0 s load step on: +67 requests/s; t = 450.0 s load step on: +112 requests/s; t = 460.0 s load step off: -67 requests/s; t = 460.0 s load step off: -112 requests/s; t = 480.0 s load step off: -112 requests/s |
