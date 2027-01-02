- Commit: ad27486dce54
- Who / where: laptop
- Status: ok
- Runtime + app: java, apps/java/pom.xml, apps/java/src/main/resources/application.properties, apps/java/src/main/java/app/TestApp.java, apps/java/src/main/java/app/Settings.java, apps/java/src/main/java/app/SplitMix64.java, apps/java/src/main/java/app/Keywords.java, apps/java/src/main/java/app/Sessions.java, apps/java/src/main/java/app/Search.java, apps/java/src/main/java/app/Rows.java; pod template scripts/run/apps/java-app.yaml; vars APP_ARGS=app=keywords docs=4000 words=10000 vocab=50000, UNCOMMIT_DELAY=10
- Pod at start: 2 CPUs / 2Gi, held on cores 0,2,4,6
- Start settings: xmx 3Gi, softmax 1Gi
- Resize: at 160 s: cpu 3, memory 3Gi, knob_share 0.75; at 320 s: cpu 2, memory 2Gi, knob 1Gi (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 100 requests/s, 7 connections, path /keywords; 90 s warmup, then 480 s measured; changing load: 17 steps on top of the base rate, each its own wrk2 (at s +requests/s for s): -90 +100 142, -90 +100 142, 0 +60 52, 111 +60 15, 111 +100 15, 111 +100 15, 141 +100 29, 193 +100 46, 193 +100 137, 221 +60 18, 252 +60 14, 252 +100 14, 345 +100 29, 345 +100 29, 448 +60 32, 448 +100 32, 448 +100 32
- Knob setting / policy: SoftMaxHeapSize; at 160 s: knob_share 0.75; at 320 s: knob 1Gi
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/eclipse-temurin:25.0.5.1_2-jdk-noble@sha256:0538ad255ad3893e3598b0b46f0314ae258481d483428c28f0ec3743602ac210, docker.io/library/maven:3.9.16-eclipse-temurin-25-noble@sha256:93b8a14ea2f412782e4e842651273b4d903e35cc496284f178fbbe2d67d00976; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3,4,5,6,7 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2027-01-02 07:30:11 IST, t = 0 at 2027-01-02 07:31:42 IST (Unix 1798855302), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Varied Java run for the ML (D-030): keywords, many (4 times the documents (2 times at AWS size): much data in use, and garbage), R = 300 requests/s, traffic 2; 2 -> 3 -> 2 CPUs and GiB.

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
| requests answered | NOTE | 104071 answered of 104071 due, 104073 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.5 s knob at start; t = -90.0 s load step on: +100 requests/s; t = -90.0 s load step on: +100 requests/s; t = 0.0 s load step on: +60 requests/s; t = 52.0 s load step off: -100 requests/s; t = 52.0 s load step off: -100 requests/s; t = 52.0 s load step off: -60 requests/s; t = 111.0 s load step on: +60 requests/s; t = 111.0 s load step on: +100 requests/s; t = 111.0 s load step on: +100 requests/s; t = 126.0 s load step off: -60 requests/s; t = 126.0 s load step off: -100 requests/s; t = 126.0 s load step off: -100 requests/s; t = 141.0 s load step on: +100 requests/s; t = 160.1 s resize asked: 3 CPUs / 3Gi; t = 160.2 s cpu limit applied: 3 CPUs; t = 160.2 s memory limit applied: 3072 MiB; t = 160.3 s knob asked: 2304 MiB; t = 160.6 s knob set; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 170.0 s load step off: -100 requests/s; t = 193.0 s load step on: +100 requests/s; t = 193.0 s load step on: +100 requests/s; t = 221.0 s load step on: +60 requests/s; t = 239.0 s load step off: -100 requests/s; t = 239.0 s load step off: -60 requests/s; t = 252.0 s load step on: +60 requests/s; t = 252.0 s load step on: +100 requests/s; t = 266.0 s load step off: -60 requests/s; t = 266.0 s load step off: -100 requests/s; t = 320.0 s knob asked: 1024 MiB; t = 320.3 s knob set; t = 320.4 s resize asked: 2 CPUs / 2Gi; t = 320.5 s cpu limit applied: 2 CPUs; t = 320.5 s memory limit applied: 2048 MiB; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeCompleted; t = 330.0 s load step off: -100 requests/s; t = 345.0 s load step on: +100 requests/s; t = 345.0 s load step on: +100 requests/s; t = 374.0 s load step off: -100 requests/s; t = 374.0 s load step off: -100 requests/s; t = 448.0 s load step on: +60 requests/s; t = 448.0 s load step on: +100 requests/s; t = 448.0 s load step on: +100 requests/s; t = 480.0 s load step off: -60 requests/s; t = 480.0 s load step off: -100 requests/s; t = 480.0 s load step off: -100 requests/s |
