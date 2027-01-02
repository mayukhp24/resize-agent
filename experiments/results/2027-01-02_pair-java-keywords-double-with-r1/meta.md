- Commit: ad27486dce54
- Who / where: laptop
- Status: failed: [Errno 2] No such file or directory: '/sys/fs/cgroup/kubepods.slice/kubepods-podc336d01c_2bdd_452b_83ef_e9a3a209aaaf.slice/cri-containerd-2df618378309fb59dce98298fd79677888eeaf00b13121bf25137a24295c8e51.scope/cpu.max'; Java's GC log could not be read (the pod has ended?); the app did not survive the run: Failed, 0 restarts, ended: OOMKilled; merge failed: no load data in raw/load_1s.csv
- Runtime + app: java, apps/java/pom.xml, apps/java/src/main/resources/application.properties, apps/java/src/main/java/app/TestApp.java, apps/java/src/main/java/app/Settings.java, apps/java/src/main/java/app/SplitMix64.java, apps/java/src/main/java/app/Keywords.java, apps/java/src/main/java/app/Sessions.java, apps/java/src/main/java/app/Search.java, apps/java/src/main/java/app/Rows.java; pod template scripts/run/apps/java-app.yaml; vars APP_ARGS=app=keywords docs=1000 words=10000 vocab=50000, UNCOMMIT_DELAY=10
- Pod at start: 2 CPUs / 2Gi, held on cores 0,2,4,6
- Start settings: xmx 3Gi, softmax 1Gi
- Resize: at 160 s: cpu 3, memory 3Gi, knob_share 0.75 (in place)
- Load: wrk 4.0.0-44a94c1+resize-agent.3, 335 requests/s, 20 connections, path /keywords; 90 s warmup, then 360 s measured; changing load: 1 steps on top of the base rate, each its own wrk2 (at s +requests/s for s): 150 +335 210
- Knob setting / policy: SoftMaxHeapSize; at 160 s: knob_share 0.75
- Clock: governor powersave, power profile performance, max_perf_pct 65 at the start and 65 at the end
- Versions: docker.io/library/eclipse-temurin:25.0.5.1_2-jdk-noble@sha256:0538ad255ad3893e3598b0b46f0314ae258481d483428c28f0ec3743602ac210, docker.io/library/maven:3.9.16-eclipse-temurin-25-noble@sha256:93b8a14ea2f412782e4e842651273b4d903e35cc496284f178fbbe2d67d00976; Kubernetes v1.37.4; kernel 7.0.0-48-generic
- Monitoring pods running: cadvisor grafana node-exporter prometheus
- Run hygiene at the start (D-023): charger plugged in; CPUs 0,1,2,3,4,5,6,7 set aside for the app; browser closed; updates paused; automatic suspend off
- Times: load started 2027-01-02 11:32:26 IST, t = 0 at 2027-01-02 11:33:57 IST (Unix 1798869837), pod at the end: Failed, 0 restarts, ended: OOMKilled
- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/
- Notes: High-traffic pair: java keywords, 335 -> 670 requests/s, then 2 -> 3 CPUs and GiB, the program told about the resize (heap limit 75% of the new memory).

## Checks

run.csv could not be made: no load data in raw/load_1s.csv
