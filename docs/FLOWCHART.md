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

**Where we are:** the test lab, the knobs and the whole dataset are done, and the project
passed both yes/no checks. Now we are studying the results and getting the Java runs ready for the machine learning.

```mermaid
flowchart TD
    S1["1. Set up a test lab on the laptop<br/>Linux next to Windows, Kubernetes,<br/>resizing a running app checked"]:::done
    S2["2. Check the knobs: all three work live<br/>Java: memory target<br/>Python: number of workers<br/>Go: memory limit"]:::done
    G1{"Does changing Java's knob<br/>make a measurable difference?<br/>YES: GO"}:::passed
    X1["Stop and rethink<br/>the Java part"]:::unused
    subgraph D["3. Create the dataset: done"]
        direction TB
        D1["Measuring tools<br/>CPU, memory and response time, every second"]:::done
        D2["Test apps for each language<br/>CPU-heavy, memory-heavy,<br/>and a mixed one kept aside for the final test"]:::done
        D3["Trial runs"]:::done
        G2{"Do repeated runs give<br/>the same results?<br/>70 of 72 checks did: GO"}:::passed
        D4["170 test runs measured<br/>Java 48, Python 74, Go 48<br/>with steady and with changing traffic"]:::done
        D1 --> D2 --> D3 --> G2
        G2 -- "not yet: fix what disturbs the laptop" --> D3
        G2 -- "yes" --> D4
    end
    S4["4. Study the results: started<br/>does each language use its new size?"]:::now
    S5["5. Teach a model Java's memory needs<br/>next: turn the Java runs into a training table<br/>then machine learning predicts the memory needed in<br/>the next 30 seconds, plus a safety margin"]:::now
    S6["6. Build the helper agent<br/>Java: uses the model (a fixed-rule copy kept to compare)<br/>Python and Go: their own built-in settings"]:::todo
    S7["7. Final test<br/>unseen runs and the mixed apps,<br/>once more on a cloud computer"]:::todo
    S8(["8. Share it<br/>open dataset, paper, report, viva"]):::todo

    S1 --> S2 --> G1
    G1 -. "no" .-> X1
    G1 -- "yes" --> D
    D --> S4 --> S5 --> S6 --> S7 --> S8

    classDef done fill:#111418,color:#ffffff,stroke:#111418
    classDef passed fill:#111418,color:#ffffff,stroke:#00a05a,stroke-width:4px
    classDef now fill:#e6261f,color:#ffffff,stroke:#e6261f
    classDef todo fill:#ffffff,color:#111418,stroke:#111418
    classDef unused fill:#ffffff,color:#6b7280,stroke:#9aa1ab,stroke-dasharray:5 4
```

Dark = done, red = in progress or next, white = to do. The diamonds are yes/no checks, both passed, so the
dashed box wasn't needed. In the second one, the two checks that missed were both in Python's memory-heavy app, which varies
more from run to run, so that app was measured 5 times per setup instead of 2 or 3.

## What we know so far

- **All three knobs can be changed while the app keeps running.** For Java, too small a memory target made the slowest
  answers take twice as long (8 instead of 4 thousandths of a second), and too large a one only wasted memory.
- **Left alone after a resize, the languages behave differently.** Java kept its memory as it was and Python kept its
  2 workers. Go started using the extra CPU by itself, but it never notices a new memory limit.
- **More power mostly helps an app that was short of it.** At normal traffic most of our apps weren't, and hardly got faster. When
  the traffic peaked, Python and Go did. And with only a small share of the computer to start with, Java's slowest answers
  went from about 14 to 6 thousandths of a second.
- **Still open:** the same steady test at a load where every app is short of power, and a comparison with restarting the app.

The numbers behind this, with links to the runs, are in [RESULTS.md](RESULTS.md).

## About the machine learning

Machine learning is only for Java: Go mostly adjusts itself, and machine learning for Python is left as future work.
If asked for the technical names: gradient-boosted trees make the prediction, and adaptive conformal inference (ACI)
sets the safety margin, aiming for the prediction to fall short only 1% of the time.

## Alongside, the whole way

- Reading related research and keeping a literature survey
- Writing the paper and the report as results come in
- Viva notes after each step, so both of us can explain every part (written up to the trial runs)
- A live demo: resize an app on screen, first without the helper, then with it
