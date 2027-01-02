- Commit: ad27486dce54
- Who / where: laptop
- Status: ok
- Runtime + app: java, apps/java/pom.xml, apps/java/src/main/resources/application.properties, apps/java/src/main/java/app/TestApp.java, apps/java/src/main/java/app/Settings.java, apps/java/src/main/java/app/SplitMix64.java, apps/java/src/main/java/app/Keywords.java, apps/java/src/main/java/app/Sessions.java, apps/java/src/main/java/app/Search.java, apps/java/src/main/java/app/Rows.java; pod template scripts/run/apps/java-app.yaml; vars APP_ARGS=app=keywords docs=300 words=10000 vocab=50000, UNCOMMIT_DELAY=10
- Pod at start: 2 CPUs / 2Gi, held on cores 0,2,4,6
- Start settings: xmx 3Gi, softmax 1Gi
- Resize: at 160 s: cpu 3, memory 3Gi, knob_share 0.75; at 320 s: cpu 2, memory 2Gi, knob 1Gi (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 112 requests/s, 8 connections, path /keywords; 90 s warmup, then 480 s measured; changing load: 16 steps on top of the base rate, each its own wrk2 (at s +requests/s for s): -90 +112 110, -90 +112 110, 0 +67 20, 39 +112 11, 74 +67 21, 74 +112 21, 74 +112 21, 132 +67 10, 132 +112 95, 132 +112 225, 192 +67 10, 241 +112 18, 330 +112 27, 402 +112 39, 402 +112 57, 424 +67 17
- Knob setting / policy: SoftMaxHeapSize; at 160 s: knob_share 0.75; at 320 s: knob 1Gi
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/eclipse-temurin:25.0.5.1_2-jdk-noble@sha256:0538ad255ad3893e3598b0b46f0314ae258481d483428c28f0ec3743602ac210, docker.io/library/maven:3.9.16-eclipse-temurin-25-noble@sha256:93b8a14ea2f412782e4e842651273b4d903e35cc496284f178fbbe2d67d00976; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3,4,5,6,7 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2027-01-02 05:38:57 IST, t = 0 at 2027-01-02 05:40:28 IST (Unix 1798848628), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Varied Java run for the ML (D-030): keywords, few (a third of the documents: little data in use), R = 335 requests/s, traffic 1; 2 -> 3 -> 2 CPUs and GiB.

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
| requests answered | NOTE | 121064 answered of 121062 due, 121062 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.6 s knob at start; t = -90.0 s load step on: +112 requests/s; t = -90.0 s load step on: +112 requests/s; t = 0.0 s load step on: +67 requests/s; t = 20.0 s load step off: -112 requests/s; t = 20.0 s load step off: -112 requests/s; t = 20.0 s load step off: -67 requests/s; t = 39.0 s load step on: +112 requests/s; t = 50.0 s load step off: -112 requests/s; t = 74.0 s load step on: +67 requests/s; t = 74.0 s load step on: +112 requests/s; t = 74.0 s load step on: +112 requests/s; t = 95.0 s load step off: -67 requests/s; t = 95.0 s load step off: -112 requests/s; t = 95.0 s load step off: -112 requests/s; t = 132.0 s load step on: +67 requests/s; t = 132.0 s load step on: +112 requests/s; t = 132.0 s load step on: +112 requests/s; t = 142.0 s load step off: -67 requests/s; t = 160.1 s resize asked: 3 CPUs / 3Gi; t = 160.2 s cpu limit applied: 3 CPUs; t = 160.2 s memory limit applied: 3072 MiB; t = 160.3 s knob asked: 2304 MiB; t = 160.6 s knob set; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 192.0 s load step on: +67 requests/s; t = 202.0 s load step off: -67 requests/s; t = 227.0 s load step off: -112 requests/s; t = 241.0 s load step on: +112 requests/s; t = 259.0 s load step off: -112 requests/s; t = 320.0 s knob asked: 1024 MiB; t = 320.3 s knob set; t = 320.4 s resize asked: 2 CPUs / 2Gi; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeError: cannot decrease memory limits; t = 330.0 s load step on: +112 requests/s; t = 335.0 s kubelet ResizeError: cannot decrease memory limits; t = 345.3 s cpu limit applied: 2 CPUs; t = 345.3 s memory limit applied: 2048 MiB; t = 346.0 s kubelet ResizeCompleted; t = 357.0 s load step off: -112 requests/s; t = 357.0 s load step off: -112 requests/s; t = 402.0 s load step on: +112 requests/s; t = 402.0 s load step on: +112 requests/s; t = 424.0 s load step on: +67 requests/s; t = 441.0 s load step off: -112 requests/s; t = 441.0 s load step off: -67 requests/s; t = 459.0 s load step off: -112 requests/s |
