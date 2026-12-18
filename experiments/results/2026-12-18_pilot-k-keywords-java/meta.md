- Commit: 6c63a784edee
- Who / where: laptop
- Status: ok
- Runtime + app: java, apps/java/pom.xml, apps/java/src/main/resources/application.properties, apps/java/src/main/java/app/TestApp.java, apps/java/src/main/java/app/Settings.java, apps/java/src/main/java/app/SplitMix64.java, apps/java/src/main/java/app/Keywords.java, apps/java/src/main/java/app/Sessions.java, apps/java/src/main/java/app/Search.java, apps/java/src/main/java/app/Rows.java; pod template scripts/run/apps/java-app.yaml; vars APP_ARGS=app=keywords docs=1000 words=10000 vocab=50000, UNCOMMIT_DELAY=10
- Pod at start: 2 CPUs / 2Gi, held on cores 0,2,4,6
- Start settings: xmx 3Gi, softmax 1Gi
- Resize: none (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 335 requests/s, 20 connections, path /keywords; 90 s warmup, then 495 s measured
- Knob setting / policy: SoftMaxHeapSize; at 45 s: knob 512Mi; at 90 s: knob 320Mi; at 135 s: knob 224Mi; at 180 s: knob 176Mi; at 225 s: knob 144Mi; at 270 s: knob 176Mi; at 315 s: knob 224Mi; at 360 s: knob 320Mi; at 405 s: knob 512Mi; at 450 s: knob 1024Mi
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/eclipse-temurin:25.0.5.1_2-jdk-noble@sha256:0538ad255ad3893e3598b0b46f0314ae258481d483428c28f0ec3743602ac210, docker.io/library/maven:3.9.16-eclipse-temurin-25-noble@sha256:93b8a14ea2f412782e4e842651273b4d903e35cc496284f178fbbe2d67d00976; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3,4,5,6,7 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2026-12-18 18:26:51 IST, t = 0 at 2026-12-18 18:28:22 IST (Unix 1797598702), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Pilot (CHECKLIST phase 5): k of D-020 on the keywords app. No resize; the heap limit steps down and back up, 45 s each: 1024, 512, 320, 224, 176, 144, 176, 224, 320, 512, 1024 MiB.

## Checks

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 495 of 495 |
| no second missing: kernel cgroup files | PASS | 495 of 495 |
| no second missing: wrk2 | PASS | 495 of 495 |
| no second missing: laptop clock | PASS | 495 of 495 |
| no second missing: Java GC CPU | PASS | 495 of 495 |
| no second missing: the app's own rows | PASS | 495 of 495 |
| cgroup samples at most 500 ms late | PASS | latest 3.2 ms, median 0.1 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 165825 answered of 165825 due, 165825 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.1 s knob at start; t = 45.0 s knob asked: 512 MiB; t = 45.5 s knob set; t = 90.0 s knob asked: 320 MiB; t = 90.6 s knob set; t = 135.0 s knob asked: 224 MiB; t = 135.6 s knob set; t = 180.0 s knob asked: 176 MiB; t = 180.8 s knob set; t = 225.0 s knob asked: 144 MiB; t = 225.7 s knob set; t = 270.0 s knob asked: 176 MiB; t = 270.7 s knob set; t = 315.0 s knob asked: 224 MiB; t = 315.7 s knob set; t = 360.0 s knob asked: 320 MiB; t = 360.7 s knob set; t = 405.0 s knob asked: 512 MiB; t = 405.5 s knob set; t = 450.0 s knob asked: 1024 MiB; t = 450.5 s knob set |
