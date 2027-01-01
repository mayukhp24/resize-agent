- Commit: 85981d78eba3
- Who / where: laptop
- Status: ok
- Runtime + app: java, apps/java/pom.xml, apps/java/src/main/resources/application.properties, apps/java/src/main/java/app/TestApp.java, apps/java/src/main/java/app/Settings.java, apps/java/src/main/java/app/SplitMix64.java, apps/java/src/main/java/app/Keywords.java, apps/java/src/main/java/app/Sessions.java, apps/java/src/main/java/app/Search.java, apps/java/src/main/java/app/Rows.java; pod template scripts/run/apps/java-app.yaml; vars APP_ARGS=app=keywords docs=1000 words=10000 vocab=50000, UNCOMMIT_DELAY=10
- Pod at start: 2 CPUs / 2Gi, held on cores 0,2,4,6
- Start settings: xmx 3Gi, softmax 1024Mi
- Resize: none (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 250 requests/s, 15 connections, path /keywords; 90 s warmup, then 420 s measured
- Knob setting / policy: SoftMaxHeapSize; at 60 s: knob 320Mi; at 120 s: knob 272Mi; at 180 s: knob 240Mi; at 240 s: knob 216Mi; at 300 s: knob 192Mi; at 360 s: knob 168Mi
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/eclipse-temurin:25.0.5.1_2-jdk-noble@sha256:0538ad255ad3893e3598b0b46f0314ae258481d483428c28f0ec3743602ac210, docker.io/library/maven:3.9.16-eclipse-temurin-25-noble@sha256:93b8a14ea2f412782e4e842651273b4d903e35cc496284f178fbbe2d67d00976; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3,4,5,6,7 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2027-01-01 17:53:42 IST, t = 0 at 2027-01-01 17:55:13 IST (Unix 1798806313), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Test of the corrected heap need formula (D-028): keywords, 2 CPUs, 250 requests/s, 1000 documents, heap limit stepping down from 1024 to 168 MiB.

## Checks

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 420 of 420 |
| no second missing: kernel cgroup files | PASS | 420 of 420 |
| no second missing: wrk2 | PASS | 420 of 420 |
| no second missing: laptop clock | PASS | 420 of 420 |
| no second missing: Java GC CPU | PASS | 420 of 420 |
| no second missing: the app's own rows | PASS | 420 of 420 |
| cgroup samples at most 500 ms late | PASS | latest 2.0 ms, median 0.1 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 105000 answered of 105000 due, 105000 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.6 s knob at start; t = 60.0 s knob asked: 320 MiB; t = 60.4 s knob set; t = 120.0 s knob asked: 272 MiB; t = 120.4 s knob set; t = 180.0 s knob asked: 240 MiB; t = 180.4 s knob set; t = 240.0 s knob asked: 216 MiB; t = 240.4 s knob set; t = 300.0 s knob asked: 192 MiB; t = 300.5 s knob set; t = 360.0 s knob asked: 168 MiB; t = 360.6 s knob set |
