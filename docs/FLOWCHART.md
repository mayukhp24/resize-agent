# Flowchart

The project in one picture, in plain words, for explaining it to someone who doesn't know it. Every step, setting
and decision is in the detailed [REFERENCE_FLOWCHART.md](REFERENCE_FLOWCHART.md) and [CHECKLIST.md](CHECKLIST.md).
No dates on purpose: the timeline may change.

## The idea in one minute

- **Apps share big computers.** Websites and services run as many small apps on shared servers. Kubernetes is the
  software that runs them and decides how much processing power (CPU) and memory each app gets.
- **Now that share can change live.** Kubernetes can give a running app more or less CPU and memory without
  restarting it (an "in-place resize").
- **But the app may not notice.** Many apps, Java and Python ones for example, set themselves up for the size they had
  when they started. Like moving someone into a bigger office while they keep working at the old small desk.
- **What we do.** Measure whether that really happens, use machine learning to predict how much memory a Java app will
  need, build a small helper that tells each app to use its new size safely, and share all our measurements publicly.

## The steps

```mermaid
flowchart TD
    S1["1. Set up a test lab on the laptop<br/>Linux next to Windows, Kubernetes,<br/>resizing a running app checked"]:::done
    S2["2. Check the knobs<br/>Java: memory target<br/>Python: number of workers<br/>Go: memory limit"]:::next
    G1{"Does changing Java's knob<br/>make a measurable difference?"}:::gate
    X1["Stop and rethink<br/>the Java part"]:::todo
    subgraph D["3. Create the dataset"]
        direction TB
        D1["Measuring tools<br/>CPU, memory and response time, every second"]:::todo
        D2["Test apps for each language<br/>CPU-heavy, memory-heavy,<br/>and a mixed one kept aside for the final test"]:::todo
        D3["Trial runs"]:::todo
        G2{"Do repeated runs give<br/>the same results?"}:::gate
        D4["Measure Java, Python and Go<br/>about 50, 20-25 and 20-25 runs"]:::todo
        D1 --> D2 --> D3 --> G2
        G2 -- "not yet: fix what disturbs the laptop" --> D3
        G2 -- "yes" --> D4
    end
    S4["4. Study the results<br/>does each language use its new size?"]:::todo
    S5["5. Teach a model Java's memory needs<br/>machine learning on the Java runs predicts the memory<br/>needed in the next 30 seconds, plus a safety margin"]:::todo
    S6["6. Build the helper agent<br/>Java: uses the model (a fixed-rule copy kept to compare)<br/>Python and Go: their own built-in settings"]:::todo
    S7["7. Final test<br/>unseen runs and the mixed apps,<br/>once more on a cloud computer"]:::todo
    S8(["8. Share it<br/>open dataset, paper, report, viva"]):::todo

    S1 --> S2 --> G1
    G1 -- "no" --> X1
    G1 -- "yes" --> D
    D --> S4 --> S5 --> S6 --> S7 --> S8

    classDef done fill:#111418,color:#ffffff,stroke:#111418
    classDef next fill:#e6261f,color:#ffffff,stroke:#e6261f
    classDef todo fill:#ffffff,color:#111418,stroke:#111418
    classDef gate fill:#ffffff,color:#111418,stroke:#111418,stroke-width:3px
```

Dark = done, red = next, white = to do. The diamonds are yes/no checks.

Machine learning is only for Java: Go mostly adjusts itself, and machine learning for Python is left as future work.
If asked for the technical names: gradient-boosted trees make the prediction, and adaptive conformal inference (ACI)
sets the safety margin, aiming for the prediction to fall short only 1% of the time.

## Alongside, the whole way

- Reading related research and keeping a literature survey
- Writing the paper and the report as results come in
- Viva notes after each step, so both of us can explain every part
- A live demo: resize an app on screen, first without the helper, then with it
