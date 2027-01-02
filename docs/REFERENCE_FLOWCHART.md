# Reference flowchart

The detailed version: the whole project as flowcharts, from the bare laptop to the viva. To explain the project to
someone new, use the simple one in [FLOWCHART.md](FLOWCHART.md). Phase numbers match [CHECKLIST.md](CHECKLIST.md), which
lists every step; the reasons behind each choice are in [DECISIONS.md](DECISIONS.md). When the plan changes, update
this file in the same PR.

**Where we are (2026-12-22):**
- **Done:** setup (phase 0), knob checks and gate 1 (phase 2), the run pipeline (phase 3, a few extras open), test apps
  (phase 4), pilot and gate 2 (phase 5), and all dataset runs (first half of phase 8): 206 runs, every one passed its checks.
- **In progress or next:** the empirical study (phase 6: the steady runs are in, the study plan is next) and the training data
  for the ML (second half of phase 8: columns, Java labels, train/test split).
- **To do:** the rule-based agent (7), ML + ACI (9), final evaluation with AWS (10), dataset and code release (11).

Colours: dark = done, dark with a green edge = gate passed, red = in progress or next, white = to do, dashed grey = not needed.
No dates or review milestones on purpose: the timeline may change.

## 1. The whole project

```mermaid
flowchart TD
    Z["Zeroth review and fixed design<br/>D-001 to D-007, scope in D-012"]:::done
    U["Dual-boot Ubuntu 26.04.1 LTS<br/>native Linux, not WSL2 (D-008)"]:::done
    T["Testbed<br/>kubeadm, Kubernetes 1.37.4, containerd 2.3.8, Flannel<br/>one node omen, reservations (D-009 to D-011)"]:::done
    P1["Phase 1: testbed loose ends<br/>small jobs, none holds up the rest"]:::todo
    P2["Phase 2: knob checks, all three work live<br/>Java SoftMaxHeapSize, Python TTIN / TTOU, Go GOMAXPROCS and GOMEMLIMIT<br/>1 s monitoring, wrk2, speed limit 65% (D-013 to D-018)"]:::done
    G1{"Gate 1 (D-019): GO<br/>SoftMaxHeapSize changes both<br/>p99 and memory beyond noise"}:::passed
    X1["Rethink the Java design"]:::unused
    P3["Phase 3: measurement pipeline<br/>one config per run, merged 1 s CSV, noise control (D-023)<br/>a few extras still open"]:::done
    P4["Phase 4: test apps (D-021, D-022)<br/>keyword finder (CPU) and session store (memory) per runtime<br/>product search (mixed) per runtime, held out"]:::done
    P5["Phase 5: pilot<br/>6 setups, 3 repeats each, then a re-run"]:::done
    G2{"Gate 2 (D-024): GO<br/>70 of 72 checks repeat<br/>within about 10%"}:::passed
    P8A["Phase 8, runs: 170 done (D-025)<br/>Java 48, Python 74, Go 48<br/>80 steady load + 90 changing load<br/>Deliverable 4"]:::done
    P6["Phase 6: empirical study, in progress<br/>steady runs in; next: a study plan with a load<br/>at which the pod is short of CPU<br/>Deliverable 1"]:::now
    P8B["Phase 8, training data: next<br/>columns, Java labels (D-020 checked again),<br/>split by run, learning curve"]:::now
    P7["Phase 7: rule-based agent, all three runtimes<br/>Deliverable 2"]:::todo
    P9["Phase 9: ML + ACI, Java only<br/>Deliverable 3"]:::todo
    P10["Phase 10: final evaluation<br/>baselines, held-out mixed apps, AWS check"]:::todo
    P11["Phase 11: open dataset and code release<br/>Zenodo DOI"]:::todo
    E(["Paper, report, final review and viva"]):::todo

    Z --> U --> T --> P2 --> G1
    T -.-> P1
    G1 -. "no-go" .-> X1
    G1 -- "go" --> P3 --> P4 --> P5 --> G2
    G2 -- "not yet: fix the noise source" --> P5
    G2 -- "go" --> P8A
    P8A -- "steady runs" --> P6 --> P7 --> P9
    P8A -- "all Java runs" --> P8B --> P9
    P9 --> P10 --> P11 --> E

    classDef done fill:#111418,color:#ffffff,stroke:#111418
    classDef passed fill:#111418,color:#ffffff,stroke:#00a05a,stroke-width:4px
    classDef now fill:#e6261f,color:#ffffff,stroke:#e6261f
    classDef todo fill:#ffffff,color:#111418,stroke:#111418
    classDef unused fill:#ffffff,color:#6b7280,stroke:#9aa1ab,stroke-dasharray:5 4
```

The dataset runs came before the study plan and the agent, so phase 8 is drawn in two parts: the runs (done) feed both the study
and the training data.

## 2. The two tracks alongside

Track A is what the college needs; track B makes sure both of us can explain and demo every part. Each research phase
ends by writing its section of `docs/VIVA.md`, so the viva notes grow with the work. So far it covers phases 2 to 5, and a first
Grafana dashboard runs.

```mermaid
flowchart TB
    subgraph A["Track A: college"]
        direction TB
        A1["Confirm with the guide what each review needs<br/>and that the title is final"]:::todo --> A2["Literature survey, 15-20 journal papers, college format<br/>and how our agent differs from JEP 546"]:::todo
        A2 --> REV["College reviews<br/>slides, review report, demo at each"]:::todo
        REV --> PUB["Paper: draft, guide's review, submitted,<br/>reviewers answered, acceptance proof"]:::todo
        PUB --> REP["Report: chapters, plagiarism check,<br/>guide's sign-off, submission"]:::todo
        REP --> TALK(["Expo or conference talk"]):::todo
    end
    subgraph B["Track B: viva and demo"]
        direction TB
        B1["docs/VIVA.md, one section per phase<br/>phases 2 to 5 written"]:::now --> B2["Likely questions: every DECISIONS choice,<br/>the limits, what we'd do next"]:::todo
        B2 --> B3["Numbers sheet: every quoted figure<br/>linked to its run"]:::todo
        B3 --> B4["Grafana demo dashboard (first version runs)<br/>and docs/DEMO.md: resize a pod live,<br/>without then with the agent"]:::todo
        B4 --> B5["Rehearsed and timed,<br/>screen recording as a fallback"]:::todo
        B5 --> B6["Each of us runs one experiment<br/>from SETUP.md alone"]:::todo
        B6 --> B7(["Mock viva, then the viva"]):::todo
    end
    classDef done fill:#111418,color:#ffffff,stroke:#111418
    classDef passed fill:#111418,color:#ffffff,stroke:#00a05a,stroke-width:4px
    classDef now fill:#e6261f,color:#ffffff,stroke:#e6261f
    classDef todo fill:#ffffff,color:#111418,stroke:#111418
    classDef unused fill:#ffffff,color:#6b7280,stroke:#9aa1ab,stroke-dasharray:5 4
```

## 3. Testbed (done)

| Item | Value |
|---|---|
| Laptop | HyperX OMEN 15, Intel i7-14650HX |
| CPU | 16 cores (8 performance + 8 efficiency), 24 threads |
| Memory | 24 GB DDR5, 22 GiB seen by Linux, swap off |
| OS | Ubuntu 26.04.1 LTS on a 100 GiB ext4 partition, kernel 7.0, cgroup v2 |
| Cluster | kubeadm, Kubernetes 1.37.4, one node `omen` on a fixed 10.250.0.1 |
| Runtime | containerd 2.3.8, runc 1.5.3, systemd cgroup driver |
| Network | Flannel v0.28.11, pods on 10.244.0.0/16 |
| Reserved | system 1 CPU / 4 GiB, Kubernetes 0.5 CPU / 512 MiB, eviction below 500 MiB free |
| Left for pods | 22.5 CPU, 17.7 GiB allocatable; all pods capped at 18.2 GiB |
| "AWS-size" pods | 400m to 800m CPU and 1 to 2 GiB, to fit `m7i-flex.large` |
| Runtimes | JDK 25 (Temurin) with ZGC; Python 3.14 with Gunicorn 27.0.1; Go 1.27 (D-013 to D-015) |
| Processor speed | Held at 65% for measured runs, the highest that stays steady (D-018) |
| Cores in measured runs | The app alone on CPUs 0, 2, 4, 6 (AWS size: 0 and 2), their twin threads kept empty; everything else on 8 to 23, wrk2 on 16 to 19 (D-017, D-023) |
| Monitoring | Prometheus, our own cAdvisor and node-exporter at 1 s, Grafana (D-016) |

Exact versions and how they were installed: [SETUP.md](SETUP.md).

## 4. One measured run (phase 3, done)

Every number in the study and the dataset comes from runs like this one. One command does it all, and a list of runs goes on
unattended, 60 s apart ([how it works](../scripts/run/README.md)).

```mermaid
flowchart LR
    C["Run config file"] --> HY{"Hygiene list<br/>(D-023)"}
    HY -- "not met" --> NO["Driver refuses to start"]
    HY -- "met" --> D["Deploy the app pod<br/>built inside the pod (D-021)<br/>explicit limits, resizePolicy"]
    D --> L["wrk2 load, 90 s warmup then 480 s measured<br/>steady, or changing: steps, spikes, waves"]
    L --> CG["Kernel cgroup files, 1 s<br/>CPU, throttling, memory, pressure"] & RT["Inside the runtime, 1 s<br/>Java heap, non-heap, GC; Python workers;<br/>Go heap, GC, GOMAXPROCS"] & HO["Laptop, 1 s<br/>clock speed, temperature, charger"]
    L --> RS["In-place resize up at 160 s,<br/>back down at 320 s"] --> PO["Policy acts: knob follows the resize,<br/>or is left alone<br/>(the agent plugs in here, phase 7)"]
    CG & RT & HO & PO --> OUT[("experiments/results/date_name/<br/>meta.md, checks.md and one merged 1 s CSV")]
    OUT --> CK{"Checks: no second missing,<br/>samples on time, speed limit<br/>and charger held, pod survived"}
    CK -- "fails" --> FL["Marked failed, noted in LOG.md,<br/>run again"]
    CK -- "passes" --> OK["Used in the study and the dataset"]
```

The hygiene list, checked before every measured run: speed limit 65, power profile `performance`, on the charger, the app's cores
free, no browser, no software update, no automatic suspend, no other test pod.

**Extras still open:** compare the cgroup sampler with Prometheus on every run (checked once so far, within 0.5%), the monitoring's own
effect on a pod, the rest of the Grafana dashboard, and where long runs' raw request logs are kept.

## 5. The dataset (phase 8)

| Runs, all passed | Java | Python | Go | Total | What for |
|---|---|---|---|---|---|
| Steady load + resize | 24 | 32 | 24 | 80 | The study: does the runtime use the new resources? |
| Changing load + resize | 24 | 42 | 24 | 90 | The ML: a load whose next 30 s have to be predicted |
| **Total** | **48** | **74** | **48** | **170** | All of it goes into the public dataset |

Two apps each (keyword finder, session store), normal pods (2 → 3 → 2 CPUs and GiB) and AWS-size pods (0.4 → 0.8 → 0.4 CPUs, 1 → 2 → 1 GiB).
Python has the most because its session store varies more from run to run, so it runs 5 times per setup (D-024).
Results: [steady](../experiments/results/2026-12-20_steady/summary.md), [changing](../experiments/results/2026-12-21_changing/summary.md).

```mermaid
flowchart LR
    R["206 runs<br/>one row per second"]:::done --> SC["Columns and units<br/>written down in ml/"]:::now
    SC --> K["Look at the heap need formula again (D-020)<br/>its k didn't hold for the keyword finder (D-024);<br/>a rule for when almost no CPU is left free"]:::now
    K --> LB["Java labels for each second<br/>peak heap need and peak non-heap<br/>over the next 30 s"]:::now
    LB --> SP["Train/test split by run,<br/>never by row, list committed"]:::now
    SP --> LC["Learning curve<br/>past 40 Java runs<br/>hardly any gain"]:::done
    classDef done fill:#111418,color:#ffffff,stroke:#111418
    classDef passed fill:#111418,color:#ffffff,stroke:#00a05a,stroke-width:4px
    classDef now fill:#e6261f,color:#ffffff,stroke:#e6261f
    classDef todo fill:#ffffff,color:#111418,stroke:#111418
    classDef unused fill:#ffffff,color:#6b7280,stroke:#9aa1ab,stroke-dasharray:5 4
```

## 6. What the agent does after a resize (phases 7 and 9)

```mermaid
flowchart TD
    RZ["Pod resized in place<br/>new cpu.max and memory.max"] --> DET["Agent notices the resize<br/>pod status or cgroup files"]
    DET --> J["Java, ZGC"] & PY["Python, Gunicorn"] & GO["Go"]
    J --> JR["Rule-based: SoftMaxHeapSize from the new<br/>memory limit, never above -Xmx"]
    J --> JM["ML-based: predicted peak heap and non-heap<br/>over the next 30 s, plus ACI margin"]
    JR & JM --> JS["jcmd pid VM.set_flag SoftMaxHeapSize"]
    PY --> PW["Worker count from the new CPU and memory limits,<br/>never more than the memory fits"] --> PS["kill -TTIN / -TTOU<br/>one at a time, then count"]
    GO --> GC["CPU: GOMAXPROCS updates itself,<br/>Go 1.25+, never below 2"]
    GO --> GM["Memory: GOMEMLIMIT set through<br/>a hook calling debug.SetMemoryLimit"]
    JS & PS & GM --> SAFE["Safety: bounds, rate limit, every action logged<br/>decrease: runtime first, then the pod<br/>increase: pod first, wait for the new limit, then the runtime"]
```

Python and Go use their built-in mechanisms only. ML for Python is future work (D-012). Still to decide: how the agent notices a
resize, where it runs (sidecar or one per node), and `GOGC` for Go (D-015).

## 7. ML + ACI for Java (phase 9)

```mermaid
flowchart LR
    DS[("84 Java runs, labelled<br/>split by run, never by row")] --> F["Features from data before t only<br/>automated leakage test<br/>no clock speed or temperature"]
    F --> M["LightGBM or XGBoost<br/>peak heap need and peak non-heap<br/>overhead over the next 30 s"]
    M --> B{"Beats last value,<br/>rolling max and<br/>fixed ratio?"}
    B -- "yes" --> A["ACI safety margin<br/>target miss rate 1%"]
    A --> S["SoftMaxHeapSize that fits<br/>inside the container limit"] --> AG["ML agent decides<br/>once a second"]
    A -.-> AB["Ablation: ACI vs a fixed margin<br/>miss rate and margin size measured"]
```

## 8. Final evaluation, with the AWS check (phase 10)

```mermaid
flowchart TD
    TR["Test runs the model never saw"] --> JV["Java: ML agent vs rule-based agent vs baselines<br/>no change, restart-based resize, JVM default 25%,<br/>fixed 75% rule, static bound"]
    TR --> PG["Python and Go: agent vs no change<br/>vs restart-based resize"]
    MX["Held-out mixed apps, all three runtimes<br/>first data collected now"] --> JV & PG
    JV & PG --> MET["p99 latency, throughput, memory used vs limit,<br/>OOM kills, GC CPU time, ACI miss rate"]
    MET --> AWS
    subgraph AWS["AWS validation, D-007 and D-011"]
        direction TB
        AC["Check the account date: m7i-flex.large is free tier<br/>only for accounts created on or after 15 Jul 2025"] --> BA["Billing alert"]
        BA --> EC["One Ubuntu instance, same Kubernetes and containerd<br/>built with scripts/cluster/"]
        EC --> AR["k of the heap need formula measured again there<br/>AWS-size setups, about 5-8 runs<br/>laptop-trained model, no retraining"]
        AR --> CMP["Each machine compared with its own baseline"]
        CMP --> CL["Results committed, instance terminated,<br/>volumes deleted, bill checked"]
    end
    AWS --> TV["Threats to validity and future work<br/>starting with ML for Python"]
```

## 9. Open dataset and code release (phase 11)

```mermaid
flowchart LR
    R["All runs of all three runtimes<br/>1 s CSVs and meta.md"] --> CLN["Cleaned: no hostnames,<br/>user names, home addresses"]
    CLN --> DOC["Datasheet: what, how, versions,<br/>schema, units, split, limits"]
    DOC --> LIC["Licence, for example CC BY 4.0"] --> LD["Example loader that<br/>redraws one paper figure"]
    LD --> Z[("Zenodo, with a DOI<br/>cited in paper, report, README")]
    Z --> CODE["Code release tagged to match"] --> REP["One run reproduced on a fresh<br/>cluster from SETUP.md alone"]
```
