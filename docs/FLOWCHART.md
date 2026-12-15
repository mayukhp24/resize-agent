# Project flowchart

The whole project as flowcharts, from the bare laptop to the viva. Phase numbers match [CHECKLIST.md](CHECKLIST.md), which
lists every step; the reasons behind each choice are in [DECISIONS.md](DECISIONS.md). When the plan changes, update
this file in the same PR.

**Where we are (2026-12-16):** phase 0 done (design, dual-boot Ubuntu, Kubernetes testbed). Phase 1 loose ends are
open. Next: phase 2, the knob checks, which end at the first go/no-go gate.

Colours: dark = done, red = next, white = to do, blue = college reviews.

## 1. The whole project

```mermaid
flowchart TD
    Z["Zeroth review and fixed design<br/>D-001 to D-007, scope in D-012"]:::done
    U["Dual-boot Ubuntu 26.04.1 LTS<br/>native Linux, not WSL2 (D-008)"]:::done
    T["Testbed prep<br/>kubeadm, Kubernetes 1.37.4, containerd 2.3.8, Flannel<br/>one node omen, reservations (D-009 to D-011)"]:::done
    P1["Phase 1: testbed loose ends"]:::todo
    P2["Phase 2: knob checks<br/>Java SoftMaxHeapSize, Python TTIN / TTOU, Go GOMAXPROCS and GOMEMLIMIT<br/>Prometheus, cAdvisor, node-exporter at 1 s, cgroup sampler, wrk2"]:::next
    G1{"Gate 1<br/>does SoftMaxHeapSize change p99<br/>or memory beyond noise?"}:::gate
    X1["Stop: rethink the Java design<br/>DECISIONS entry first"]:::todo
    P3["Phase 3: measurement pipeline<br/>one config per run, merged 1 s CSV, noise control"]:::todo
    P4["Phase 4: test apps<br/>CPU-heavy and memory-heavy per runtime<br/>a mixed app per runtime, held out"]:::todo
    P5["Phase 5: pilot<br/>short repeated runs at one setting"]:::todo
    G2{"Gate 2<br/>do results repeat<br/>within about 10%?"}:::gate
    P6["Phase 6: empirical study<br/>Deliverable 1"]:::todo
    P7["Phase 7: rule-based agent, all three runtimes<br/>Deliverable 2"]:::todo
    P8["Phase 8: dataset collection<br/>Java ~50, Python ~20-25, Go ~20-25 runs<br/>Deliverable 4"]:::todo
    P9["Phase 9: ML + ACI, Java only<br/>Deliverable 3"]:::todo
    P10["Phase 10: final evaluation<br/>baselines, held-out mixed apps, AWS check"]:::todo
    P11["Phase 11: open dataset and code release<br/>Zenodo DOI"]:::todo
    E(["Paper, report, final review and viva"]):::todo

    Z --> U --> T --> P1 --> P2 --> G1
    G1 -- "no-go" --> X1
    G1 -- "go" --> P3 --> P4 --> P5 --> G2
    G2 -- "not yet: fix the noise source" --> P5
    G2 -- "go" --> P6 --> P7 --> P8 --> P9 --> P10 --> P11 --> E

    R1(["Review I<br/>testbed, pilot, first study results"]):::college
    R2(["Review II<br/>full sweep, trained model, rule-based agent"]):::college
    R3(["Review III<br/>ML agent, mixed-app evaluation, paper draft"]):::college
    P6 -.-> R1
    P9 -.-> R2
    P10 -.-> R3

    classDef done fill:#111418,color:#ffffff,stroke:#111418
    classDef next fill:#e6261f,color:#ffffff,stroke:#e6261f
    classDef todo fill:#ffffff,color:#111418,stroke:#111418
    classDef gate fill:#ffffff,color:#111418,stroke:#111418,stroke-width:3px
    classDef college fill:#0a5cff,color:#ffffff,stroke:#0a5cff
```

## 2. The two tracks alongside

Track A is what the college needs; track B makes sure both of us can explain and demo every part. Each research phase
ends by writing its section of `docs/VIVA.md`, so the viva notes grow with the work.

```mermaid
flowchart TB
    subgraph A["Track A: college"]
        direction TB
        A1["Confirm review dates with the guide<br/>and that the title is final"] --> A2["Literature survey<br/>15-20 journal papers, college format"]
        A2 --> RI(["Review I"]) --> RII(["Review II"]) --> RIII(["Review III, with the paper draft"])
        RIII --> PUB["Paper: guide's review, submitted,<br/>reviewers answered, acceptance proof"]
        PUB --> REP["Report: chapters, plagiarism check,<br/>guide's sign-off, submission"]
        REP --> TALK(["Expo or conference talk"])
    end
    subgraph B["Track B: viva and demo"]
        direction TB
        B1["docs/VIVA.md<br/>one section per phase"] --> B2["Likely questions: every DECISIONS choice,<br/>the limits, what we'd do next"]
        B2 --> B3["Numbers sheet: every quoted figure<br/>linked to its run"]
        B3 --> B4["Grafana demo dashboard and docs/DEMO.md:<br/>resize a pod live, without then with the agent"]
        B4 --> B5["Rehearsed and timed,<br/>screen recording as a fallback"]
        B5 --> B6["Each of us runs one experiment<br/>from SETUP.md alone"]
        B6 --> B7(["Mock viva, then the viva"])
    end
    classDef college fill:#0a5cff,color:#ffffff,stroke:#0a5cff
    class RI,RII,RIII college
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
| "AWS-size" pods | about 400m to 800m CPU and 1 to 2 GiB, to fit `m7i-flex.large` |

Exact versions and how they were installed: [SETUP.md](SETUP.md).

## 4. One measured run (phase 3)

Every number in the study and the dataset comes from runs like this one.

```mermaid
flowchart LR
    C["Run config file"] --> D["Deploy the app pod<br/>explicit limits, resizePolicy"]
    D --> L["wrk2 load<br/>at a constant rate"]
    L --> PR["Prometheus: cAdvisor<br/>and node-exporter, 1 s"] & CG["Raw cgroup sampler, 1 s<br/>memory.current, memory.stat,<br/>memory.events, cpu.stat"] & RT["In-runtime metrics, 1 s<br/>Java heap, GC, NMT; Python workers;<br/>Go runtime/metrics"]
    L --> RS["In-place resize<br/>at a set time"] --> PO["Policy acts:<br/>none, baseline, agent"]
    PR & CG & RT & PO --> OUT[("experiments/results/date_name/<br/>meta.md and one merged 1 s CSV")]
    OUT --> CK{"Checks: missing seconds,<br/>sample age,<br/>sampler vs Prometheus"}
    CK -- "fails" --> FL["Marked failed in the run list,<br/>not deleted"]
    CK -- "passes" --> OK["Used in the study and the dataset"]
```

Before every measured run: browser and other apps closed, on the charger, same power profile, no other test pods,
Remote Control idle.

## 5. What the agent does after a resize (phases 7 and 9)

```mermaid
flowchart TD
    RZ["Pod resized in place<br/>new cpu.max and memory.max"] --> DET["Agent notices the resize<br/>pod status or cgroup files"]
    DET --> J["Java, ZGC"] & PY["Python, Gunicorn"] & GO["Go"]
    J --> JR["Rule-based: SoftMaxHeapSize from the new<br/>memory limit, never above -Xmx"]
    J --> JM["ML-based: predicted peak heap and non-heap<br/>over the next 30 s, plus ACI margin"]
    JR & JM --> JS["jcmd pid VM.set_flag SoftMaxHeapSize"]
    PY --> PW["Worker count from the new<br/>CPU and memory limits"] --> PS["kill -TTIN / -TTOU"]
    GO --> GC["CPU: GOMAXPROCS<br/>updates itself, Go 1.25+"]
    GO --> GM["Memory: GOMEMLIMIT set through<br/>a hook calling debug.SetMemoryLimit"]
    JS & PS & GM --> SAFE["Safety: bounds, rate limit,<br/>shrink first on a decrease, every action logged"]
```

Python and Go use their built-in mechanisms only. ML for Python is future work (D-012).

## 6. ML + ACI for Java (phase 9)

```mermaid
flowchart LR
    DS[("Java runs<br/>split by run, never by row")] --> F["Features from data before t only<br/>automated leakage test"]
    F --> M["LightGBM or XGBoost<br/>peak heap need and peak non-heap<br/>overhead over the next 30 s"]
    M --> B{"Beats last value,<br/>rolling max and<br/>fixed ratio?"}
    B -- "yes" --> A["ACI safety margin<br/>target miss rate 1%"]
    A --> S["SoftMaxHeapSize that fits<br/>inside the container limit"] --> AG["ML agent decides<br/>once a second"]
    A -.-> AB["Ablation: ACI vs a fixed margin<br/>miss rate and margin size measured"]
```

## 7. Final evaluation, with the AWS check (phase 10)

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
        EC --> AR["AWS-size setups, about 5-8 runs<br/>laptop-trained model, no retraining"]
        AR --> CMP["Each machine compared with its own baseline"]
        CMP --> CL["Results committed, instance terminated,<br/>volumes deleted, bill checked"]
    end
    AWS --> TV["Threats to validity and future work<br/>starting with ML for Python"]
```

## 8. Open dataset and code release (phase 11)

```mermaid
flowchart LR
    R["Every run of all three runtimes<br/>1 s CSVs and meta.md, failed runs marked"] --> CLN["Cleaned: no hostnames,<br/>user names, home addresses"]
    CLN --> DOC["Datasheet: what, how, versions,<br/>schema, units, split, limits"]
    DOC --> LIC["Licence, for example CC BY 4.0"] --> LD["Example loader that<br/>redraws one paper figure"]
    LD --> Z[("Zenodo, with a DOI<br/>cited in paper, report, README")]
    Z --> CODE["Code release tagged to match"] --> REP["One run reproduced on a fresh<br/>cluster from SETUP.md alone"]
```
