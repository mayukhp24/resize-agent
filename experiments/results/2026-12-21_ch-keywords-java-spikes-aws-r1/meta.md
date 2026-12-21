- Commit: b944589a1635
- Who / where: laptop
- Status: ok
- Runtime + app: java, apps/java/pom.xml, apps/java/src/main/resources/application.properties, apps/java/src/main/java/app/TestApp.java, apps/java/src/main/java/app/Settings.java, apps/java/src/main/java/app/SplitMix64.java, apps/java/src/main/java/app/Keywords.java, apps/java/src/main/java/app/Sessions.java, apps/java/src/main/java/app/Search.java, apps/java/src/main/java/app/Rows.java; pod template scripts/run/apps/java-app.yaml; vars APP_ARGS=app=keywords docs=1000 words=10000 vocab=50000, UNCOMMIT_DELAY=10
- Pod at start: 400m CPUs / 1Gi, held on cores 0,2
- Start settings: xmx 2Gi, softmax 512Mi
- Resize: at 160 s: cpu 800m, memory 2Gi, knob_share 0.75; at 320 s: cpu 400m, memory 1Gi, knob 512Mi (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 18 requests/s, 3 connections, path /keywords; 90 s warmup, then 480 s measured; changing load: 23 steps on top of the base rate, each its own wrk2 (at s +requests/s for s): -90 +18 90, -90 +18 150, 30 +11 10, 30 +18 10, 80 +18 140, 95 +11 10, 95 +18 10, 140 +11 10, 140 +18 10, 200 +11 10, 200 +18 10, 240 +18 145, 245 +11 10, 245 +18 10, 290 +11 10, 290 +18 10, 360 +11 10, 360 +18 10, 405 +18 75, 410 +11 10, 410 +18 10, 450 +11 10, 450 +18 10
- Knob setting / policy: SoftMaxHeapSize; at 160 s: knob_share 0.75; at 320 s: knob 512Mi
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/eclipse-temurin:25.0.5.1_2-jdk-noble@sha256:0538ad255ad3893e3598b0b46f0314ae258481d483428c28f0ec3743602ac210, docker.io/library/maven:3.9.16-eclipse-temurin-25-noble@sha256:93b8a14ea2f412782e4e842651273b4d903e35cc496284f178fbbe2d67d00976; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2026-12-21 06:11:59 IST, t = 0 at 2026-12-21 06:13:30 IST (Unix 1797813810), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Dataset, changing load (CHECKLIST phase 8): java keywords, pattern spikes, R = 55 requests/s; AWS size (D-011: 400m -> 800m -> 400m CPUs, 1 -> 2 -> 1 GiB).

## Checks

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 480 of 480 |
| no second missing: kernel cgroup files | PASS | 480 of 480 |
| no second missing: wrk2 | PASS | 480 of 480 |
| no second missing: laptop clock | PASS | 480 of 480 |
| no second missing: Java GC CPU | PASS | 480 of 480 |
| no second missing: the app's own rows | PASS | 480 of 480 |
| cgroup samples at most 500 ms late | PASS | latest 0.5 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 18831 answered of 18835 due, 18835 sent; 0 failed, 4 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.4 s knob at start; t = -90.0 s load step on: +18 requests/s; t = -90.0 s load step on: +18 requests/s; t = 0.0 s load step off: -18 requests/s; t = 30.0 s load step on: +11 requests/s; t = 30.0 s load step on: +18 requests/s; t = 40.0 s load step off: -11 requests/s; t = 40.0 s load step off: -18 requests/s; t = 60.0 s load step off: -18 requests/s; t = 80.0 s load step on: +18 requests/s; t = 95.0 s load step on: +11 requests/s; t = 95.0 s load step on: +18 requests/s; t = 105.0 s load step off: -11 requests/s; t = 105.0 s load step off: -18 requests/s; t = 140.0 s load step on: +11 requests/s; t = 140.0 s load step on: +18 requests/s; t = 150.0 s load step off: -11 requests/s; t = 150.0 s load step off: -18 requests/s; t = 160.1 s resize asked: 800m CPUs / 2Gi; t = 160.2 s cpu limit applied: 0.8 CPUs; t = 160.2 s memory limit applied: 2048 MiB; t = 160.3 s knob asked: 1536 MiB; t = 160.8 s knob set; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 200.0 s load step on: +11 requests/s; t = 200.0 s load step on: +18 requests/s; t = 210.0 s load step off: -11 requests/s; t = 210.0 s load step off: -18 requests/s; t = 220.0 s load step off: -18 requests/s; t = 240.0 s load step on: +18 requests/s; t = 245.0 s load step on: +11 requests/s; t = 245.0 s load step on: +18 requests/s; t = 255.0 s load step off: -11 requests/s; t = 255.0 s load step off: -18 requests/s; t = 290.0 s load step on: +11 requests/s; t = 290.0 s load step on: +18 requests/s; t = 300.0 s load step off: -11 requests/s; t = 300.0 s load step off: -18 requests/s; t = 320.0 s knob asked: 512 MiB; t = 320.5 s knob set; t = 320.6 s resize asked: 400m CPUs / 1Gi; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeError: cannot decrease memory limits; t = 335.0 s kubelet ResizeError: cannot decrease memory limits; t = 348.0 s kubelet ResizeError: cannot decrease memory limits; t = 360.0 s load step on: +11 requests/s; t = 360.0 s load step on: +18 requests/s; t = 362.3 s cpu limit applied: 0.4 CPUs; t = 362.3 s memory limit applied: 1024 MiB; t = 363.0 s kubelet ResizeCompleted; t = 370.0 s load step off: -11 requests/s; t = 370.0 s load step off: -18 requests/s; t = 385.0 s load step off: -18 requests/s; t = 405.0 s load step on: +18 requests/s; t = 410.0 s load step on: +11 requests/s; t = 410.0 s load step on: +18 requests/s; t = 420.0 s load step off: -11 requests/s; t = 420.0 s load step off: -18 requests/s; t = 450.0 s load step on: +11 requests/s; t = 450.0 s load step on: +18 requests/s; t = 460.0 s load step off: -11 requests/s; t = 460.0 s load step off: -18 requests/s; t = 480.0 s load step off: -18 requests/s |
