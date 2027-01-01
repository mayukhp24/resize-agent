- Commit: 85981d78eba3
- Who / where: laptop
- Status: ok
- Runtime + app: java, apps/java/pom.xml, apps/java/src/main/resources/application.properties, apps/java/src/main/java/app/TestApp.java, apps/java/src/main/java/app/Settings.java, apps/java/src/main/java/app/SplitMix64.java, apps/java/src/main/java/app/Keywords.java, apps/java/src/main/java/app/Sessions.java, apps/java/src/main/java/app/Search.java, apps/java/src/main/java/app/Rows.java; pod template scripts/run/apps/java-app.yaml; vars APP_ARGS=app=keywords docs=1000 words=10000 vocab=50000, UNCOMMIT_DELAY=10
- Pod at start: 400m CPUs / 2Gi, held on cores 0,2
- Start settings: xmx 3Gi, softmax 1024Mi
- Resize: none (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 55 requests/s, 8 connections, path /keywords; 240 s warmup, then 900 s measured
- Knob setting / policy: SoftMaxHeapSize; at 180 s: knob 640Mi; at 360 s: knob 448Mi; at 540 s: knob 352Mi; at 720 s: knob 256Mi
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/eclipse-temurin:25.0.5.1_2-jdk-noble@sha256:0538ad255ad3893e3598b0b46f0314ae258481d483428c28f0ec3743602ac210, docker.io/library/maven:3.9.16-eclipse-temurin-25-noble@sha256:93b8a14ea2f412782e4e842651273b4d903e35cc496284f178fbbe2d67d00976; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2027-01-01 18:48:19 IST, t = 0 at 2027-01-01 18:52:20 IST (Unix 1798809740), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Test of the corrected heap need formula (D-028): keywords, 400m CPUs, 55 requests/s, 1000 documents, heap limit stepping down from 1024 to 256 MiB.

## Checks

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 900 of 900 |
| no second missing: kernel cgroup files | PASS | 900 of 900 |
| no second missing: wrk2 | PASS | 900 of 900 |
| no second missing: laptop clock | PASS | 900 of 900 |
| no second missing: Java GC CPU | PASS | 900 of 900 |
| no second missing: the app's own rows | PASS | 900 of 900 |
| cgroup samples at most 500 ms late | PASS | latest 1.5 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 49500 answered of 49500 due, 49500 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -242.6 s knob at start; t = 180.0 s knob asked: 640 MiB; t = 181.8 s knob set; t = 360.0 s knob asked: 448 MiB; t = 361.9 s knob set; t = 540.0 s knob asked: 352 MiB; t = 541.7 s knob set; t = 720.0 s knob asked: 256 MiB; t = 721.9 s knob set |
