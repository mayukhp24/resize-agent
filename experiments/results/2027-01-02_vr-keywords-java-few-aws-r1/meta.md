- Commit: ad27486dce54
- Who / where: laptop
- Status: ok
- Runtime + app: java, apps/java/pom.xml, apps/java/src/main/resources/application.properties, apps/java/src/main/java/app/TestApp.java, apps/java/src/main/java/app/Settings.java, apps/java/src/main/java/app/SplitMix64.java, apps/java/src/main/java/app/Keywords.java, apps/java/src/main/java/app/Sessions.java, apps/java/src/main/java/app/Search.java, apps/java/src/main/java/app/Rows.java; pod template scripts/run/apps/java-app.yaml; vars APP_ARGS=app=keywords docs=300 words=10000 vocab=50000, UNCOMMIT_DELAY=10
- Pod at start: 400m CPUs / 1Gi, held on cores 0,2
- Start settings: xmx 2Gi, softmax 512Mi
- Resize: at 160 s: cpu 800m, memory 2Gi, knob_share 0.75; at 320 s: cpu 400m, memory 1Gi, knob 512Mi (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 18 requests/s, 2 connections, path /keywords; 90 s warmup, then 480 s measured; changing load: 17 steps on top of the base rate, each its own wrk2 (at s +requests/s for s): -90 +18 90, -90 +18 133, 18 +18 12, 60 +11 64, 60 +18 64, 60 +18 110, 219 +11 11, 219 +18 36, 219 +18 36, 242 +11 13, 273 +18 207, 290 +11 40, 290 +18 40, 381 +11 63, 381 +18 63, 455 +11 25, 455 +18 25
- Knob setting / policy: SoftMaxHeapSize; at 160 s: knob_share 0.75; at 320 s: knob 512Mi
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/eclipse-temurin:25.0.5.1_2-jdk-noble@sha256:0538ad255ad3893e3598b0b46f0314ae258481d483428c28f0ec3743602ac210, docker.io/library/maven:3.9.16-eclipse-temurin-25-noble@sha256:93b8a14ea2f412782e4e842651273b4d903e35cc496284f178fbbe2d67d00976; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2027-01-02 05:50:03 IST, t = 0 at 2027-01-02 05:51:34 IST (Unix 1798849294), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Varied Java run for the ML (D-030): keywords, few (a third of the documents: little data in use), R = 55 requests/s, traffic 1; AWS size (D-011: 400m -> 800m -> 400m CPUs, 1 -> 2 -> 1 GiB).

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
| requests answered | NOTE | 22478 answered of 22478 due, 22479 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.4 s knob at start; t = -90.0 s load step on: +18 requests/s; t = -90.0 s load step on: +18 requests/s; t = 0.0 s load step off: -18 requests/s; t = 18.0 s load step on: +18 requests/s; t = 30.0 s load step off: -18 requests/s; t = 43.0 s load step off: -18 requests/s; t = 60.0 s load step on: +11 requests/s; t = 60.0 s load step on: +18 requests/s; t = 60.0 s load step on: +18 requests/s; t = 124.0 s load step off: -11 requests/s; t = 124.0 s load step off: -18 requests/s; t = 160.1 s resize asked: 800m CPUs / 2Gi; t = 160.2 s cpu limit applied: 0.8 CPUs; t = 160.2 s memory limit applied: 2048 MiB; t = 160.3 s knob asked: 1536 MiB; t = 160.8 s knob set; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 170.0 s load step off: -18 requests/s; t = 219.0 s load step on: +11 requests/s; t = 219.0 s load step on: +18 requests/s; t = 219.0 s load step on: +18 requests/s; t = 230.0 s load step off: -11 requests/s; t = 242.0 s load step on: +11 requests/s; t = 255.0 s load step off: -18 requests/s; t = 255.0 s load step off: -18 requests/s; t = 255.0 s load step off: -11 requests/s; t = 273.0 s load step on: +18 requests/s; t = 290.0 s load step on: +11 requests/s; t = 290.0 s load step on: +18 requests/s; t = 320.0 s knob asked: 512 MiB; t = 320.7 s knob set; t = 320.8 s resize asked: 400m CPUs / 1Gi; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeError: cannot decrease memory limits; t = 330.0 s load step off: -11 requests/s; t = 330.0 s load step off: -18 requests/s; t = 335.0 s kubelet ResizeError: cannot decrease memory limits; t = 346.3 s cpu limit applied: 0.4 CPUs; t = 346.3 s memory limit applied: 1024 MiB; t = 347.0 s kubelet ResizeCompleted; t = 381.0 s load step on: +11 requests/s; t = 381.0 s load step on: +18 requests/s; t = 444.0 s load step off: -11 requests/s; t = 444.0 s load step off: -18 requests/s; t = 455.0 s load step on: +11 requests/s; t = 455.0 s load step on: +18 requests/s; t = 480.0 s load step off: -18 requests/s; t = 480.0 s load step off: -11 requests/s; t = 480.0 s load step off: -18 requests/s |
