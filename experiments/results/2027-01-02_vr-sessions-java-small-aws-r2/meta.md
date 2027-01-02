- Commit: ad27486dce54
- Who / where: laptop
- Status: ok
- Runtime + app: java, apps/java/pom.xml, apps/java/src/main/resources/application.properties, apps/java/src/main/java/app/TestApp.java, apps/java/src/main/java/app/Settings.java, apps/java/src/main/java/app/SplitMix64.java, apps/java/src/main/java/app/Keywords.java, apps/java/src/main/java/app/Sessions.java, apps/java/src/main/java/app/Search.java, apps/java/src/main/java/app/Rows.java; pod template scripts/run/apps/java-app.yaml; vars APP_ARGS=app=sessions size_kib=2 ttl_s=60 reads=4, UNCOMMIT_DELAY=10
- Pod at start: 400m CPUs / 1Gi, held on cores 0,2
- Start settings: xmx 2Gi, softmax 512Mi
- Resize: at 160 s: cpu 800m, memory 2Gi, knob_share 0.75; at 320 s: cpu 400m, memory 1Gi, knob 512Mi (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 400 requests/s, 25 connections, path /sessions; 90 s warmup, then 480 s measured; changing load: 14 steps on top of the base rate, each its own wrk2 (at s +requests/s for s): -90 +400 206, -90 +400 260, 40 +240 76, 143 +240 27, 143 +400 27, 186 +240 11, 186 +400 50, 186 +400 183, 250 +400 52, 272 +240 30, 344 +400 25, 384 +400 73, 384 +400 73, 414 +240 28
- Knob setting / policy: SoftMaxHeapSize; at 160 s: knob_share 0.75; at 320 s: knob 512Mi
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/eclipse-temurin:25.0.5.1_2-jdk-noble@sha256:0538ad255ad3893e3598b0b46f0314ae258481d483428c28f0ec3743602ac210, docker.io/library/maven:3.9.16-eclipse-temurin-25-noble@sha256:93b8a14ea2f412782e4e842651273b4d903e35cc496284f178fbbe2d67d00976; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2027-01-02 07:19:18 IST, t = 0 at 2027-01-02 07:20:49 IST (Unix 1798854649), pod at the end: Running, 0 restarts
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: Varied Java run for the ML (D-030): sessions, small (sessions of 2 KiB: many requests, more CPU and garbage for the same data), R = 1200 requests/s, traffic 2; AWS size (D-011: 400m -> 800m -> 400m CPUs, 1 -> 2 -> 1 GiB).

## Checks

| Check | Result | Details |
|---|---|---|
| measured seconds | PASS | 480 of 480 |
| no second missing: kernel cgroup files | PASS | 480 of 480 |
| no second missing: wrk2 | PASS | 480 of 480 |
| no second missing: laptop clock | PASS | 480 of 480 |
| no second missing: Java GC CPU | PASS | 480 of 480 |
| no second missing: the app's own rows | PASS | 480 of 480 |
| cgroup samples at most 500 ms late | PASS | latest 0.7 ms, median 0.2 ms |
| speed limit 65 in every measured second (D-018) | PASS | seen: 65 |
| on the charger in every measured second (D-023) | PASS | yes |
| requests answered | NOTE | 540940 answered of 540940 due, 540940 sent; 0 failed, 0 unanswered |
| OOM kills | NOTE | 0 |
| events | NOTE | t = -92.5 s knob at start; t = -90.0 s load step on: +400 requests/s; t = -90.0 s load step on: +400 requests/s; t = 40.0 s load step on: +240 requests/s; t = 116.0 s load step off: -400 requests/s; t = 116.0 s load step off: -240 requests/s; t = 143.0 s load step on: +240 requests/s; t = 143.0 s load step on: +400 requests/s; t = 160.1 s resize asked: 800m CPUs / 2Gi; t = 160.2 s cpu limit applied: 0.8 CPUs; t = 160.2 s memory limit applied: 2048 MiB; t = 160.3 s knob asked: 1536 MiB; t = 160.8 s knob set; t = 161.0 s kubelet ResizeStarted; t = 161.0 s kubelet ResizeCompleted; t = 170.0 s load step off: -400 requests/s; t = 170.0 s load step off: -240 requests/s; t = 170.0 s load step off: -400 requests/s; t = 186.0 s load step on: +240 requests/s; t = 186.0 s load step on: +400 requests/s; t = 186.0 s load step on: +400 requests/s; t = 197.0 s load step off: -240 requests/s; t = 236.0 s load step off: -400 requests/s; t = 250.0 s load step on: +400 requests/s; t = 272.0 s load step on: +240 requests/s; t = 302.0 s load step off: -400 requests/s; t = 302.0 s load step off: -240 requests/s; t = 320.0 s knob asked: 512 MiB; t = 320.5 s knob set; t = 320.6 s resize asked: 400m CPUs / 1Gi; t = 320.7 s cpu limit applied: 0.4 CPUs; t = 320.7 s memory limit applied: 1024 MiB; t = 321.0 s kubelet ResizeStarted; t = 321.0 s kubelet ResizeCompleted; t = 344.0 s load step on: +400 requests/s; t = 369.0 s load step off: -400 requests/s; t = 369.0 s load step off: -400 requests/s; t = 384.0 s load step on: +400 requests/s; t = 384.0 s load step on: +400 requests/s; t = 414.0 s load step on: +240 requests/s; t = 442.0 s load step off: -240 requests/s; t = 457.0 s load step off: -400 requests/s; t = 457.0 s load step off: -400 requests/s |
