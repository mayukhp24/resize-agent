- Commit: 0d7a97035cd6
- Who / where: laptop
- Status: ok
- Runtime + app: java, apps/java/pom.xml, apps/java/src/main/resources/application.properties, apps/java/src/main/java/app/TestApp.java, apps/java/src/main/java/app/Settings.java, apps/java/src/main/java/app/SplitMix64.java, apps/java/src/main/java/app/Keywords.java, apps/java/src/main/java/app/Sessions.java, apps/java/src/main/java/app/Search.java, apps/java/src/main/java/app/Rows.java; pod template scripts/run/apps/java-app.yaml; vars APP_ARGS=app=keywords docs=1000 words=10000 vocab=50000, UNCOMMIT_DELAY=10
- Pod at start: 600m CPUs / 2Gi, held on cores 0,2
- Start settings: xmx 3Gi, softmax 1024Mi
- Resize: none (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 80 requests/s, 10 connections, path /keywords; 180 s warmup, then 540 s measured
- Knob setting / policy: SoftMaxHeapSize; at 90 s: knob 320Mi; at 180 s: knob 264Mi; at 270 s: knob 224Mi; at 360 s: knob 196Mi; at 450 s: knob 172Mi
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/eclipse-temurin:25.0.5.1_2-jdk-noble@sha256:0538ad255ad3893e3598b0b46f0314ae258481d483428c28f0ec3743602ac210, docker.io/library/maven:3.9.16-eclipse-temurin-25-noble@sha256:93b8a14ea2f412782e4e842651273b4d903e35cc496284f178fbbe2d67d00976; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2027-01-01 20:03:14 IST, t = 0 at 2027-01-01 20:06:15 IST (Unix 1798814175), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Test of the corrected heap need formula (D-028): keywords, 600m CPUs, 80 requests/s, 1000 documents, heap limit stepping down from 1024 to 172 MiB.

## Checks

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 540 of 540 |
| no second missing: kernel cgroup files | PASS | 540 of 540 |
| no second missing: wrk2 | PASS | 540 of 540 |
| no second missing: laptop clock | PASS | 540 of 540 |
| no second missing: Java GC CPU | PASS | 540 of 540 |
| no second missing: the app's own rows | PASS | 540 of 540 |
| cgroup samples at most 500 ms late | PASS | latest 0.3 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 43197 answered of 43200 due, 43200 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -182.7 s knob at start; t = 90.0 s knob asked: 320 MiB; t = 91.2 s knob set; t = 180.0 s knob asked: 264 MiB; t = 181.2 s knob set; t = 270.0 s knob asked: 224 MiB; t = 271.1 s knob set; t = 360.0 s knob asked: 196 MiB; t = 361.3 s knob set; t = 450.0 s knob asked: 172 MiB; t = 451.7 s knob set |
