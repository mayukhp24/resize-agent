# Viva notes

What we built, why, and how to explain it in our own words. One section per phase of [CHECKLIST.md](CHECKLIST.md),
filled in as the work is done. Every number here comes from a run under `experiments/results/`.

## Phase 2: do the knobs work?

### Java: changing the heap limit while the program runs (2026-12-16)

**What we did.** We ran a small Java program in a pod with 1 CPU and 1 GiB of memory. It creates garbage all the time,
so its heap grows until something makes the garbage collector clean up. While it ran, we changed `SoftMaxHeapSize` with
`jcmd`, resized the pod to 2 CPUs and 2 GiB, changed the knob again, and then went back down. Java was never restarted.

**Why.** The whole project depends on this. Kubernetes can give a running pod more memory, but the agent can only help
if Java's heap limit can also be changed while it runs. If this had failed, we would have needed another knob.

**What we saw** ([results](../experiments/results/2026-12-16_java-softmax-knob/summary.md)):

| Step | Pod limit | Knob | Highest heap use |
|---|---|---|---|
| Start | 1 GiB | 512 MiB | 458 MiB |
| Lower the knob | 1 GiB | 256 MiB | 210 MiB |
| Put the knob back, then resize the pod up | 2 GiB | 512 MiB (not touched) | 454 MiB |
| Raise the knob | 2 GiB | 1536 MiB | 1426 MiB |
| Lower the knob, pod resized back down | 1 GiB | 512 MiB | 454 MiB |

1. **The knob works live.** The heap followed a lower knob in about 1 second.
2. **Java noticed the resize but didn't use it.** It saw 2 CPUs and 2 GiB within a second, yet the heap stayed where it
   was until we raised the knob. That gap is what our agent fills.
3. **Shrinking needs the knob first.** Kubernetes refused to cut the limit to 1 GiB while the pod was using about
   1.4 GiB, and kept the resize waiting (the CPU part waited too). After we lowered the knob, Java gave memory back and
   the waiting resize went through about 25 seconds later. There was no restart and no out-of-memory kill.

**What this does not show.** It was one run of a small test program with one ZGC feature (proactive collection) switched
off. It proves the mechanism works. It says nothing yet about speed or latency; that is the next knob check.

### Likely questions (Java)

**Q1. Why not just change `-Xmx`?**
`-Xmx` is the hard maximum heap. Java fixes it at start and it can't be changed without a restart. `SoftMaxHeapSize` is a
target below it that the JVM marks as "manageable", meaning it can be changed while running. So we start Java with `-Xmx`
at the largest size the pod may ever get (2 GiB here) and move the soft limit underneath it.

**Q2. Java is already container-aware. Why does it need your agent?**
Container-aware means Java reads the pod's limits. In our run it did see the new CPU count and memory within a second.
But it uses the memory limit to choose its maximum heap only once, at start. After a resize nothing inside Java moves the
heap limit, so the extra memory sits unused until someone changes the knob.

**Q3. It is called a "soft" limit. What if Java goes over it?**
It can. ZGC tries to stay under the soft limit but may go past it, up to `-Xmx`, if the program needs the memory. If heap
plus everything else Java uses goes over the pod's limit, the kernel kills the process. So the knob can't simply be set
equal to the pod limit. Choosing a safe value is the job of the agent: first a fixed rule, then the ML prediction with
the ACI safety margin.

**Q4. Why ZGC and JDK 25?**
We need a collector that obeys `SoftMaxHeapSize` at run time and gives memory back to the system, with very short pauses.
ZGC does this in a standard JDK, so nobody has to install a modified Java (earlier work, Bruno et al. 2018, needed
one). JDK 25 is the current long-term-support version (D-013).

**Q5. A new Java version can size the ZGC heap by itself. Is your project still needed?**
JEP 546 (adaptive heap sizing for ZGC) is planned for JDK 28 and is off by default. According to a
[news article](https://infoq.com/news/2026/12/jep-546-jdk-28), it adjusts the heap to keep the collector's CPU use at a
target. The article doesn't mention in-place pod resize, a prediction of memory need, or a safety margin against
out-of-memory kills, which are our focus. _To do: read the JEP itself before relying on this answer; we have only read
the article so far._

### Python: changing the number of workers while the app runs (2026-12-16)

**What we did.** We ran a small web app on Gunicorn in a pod with 1 CPU and 1 GiB. Gunicorn has one main process that starts
**workers**, and each worker is a separate process that answers requests. While requests kept coming, we sent the main
process the signal `TTIN` (add one worker) or `TTOU` (remove one worker), and resized the pod between 1 CPU / 1 GiB and
2 CPUs / 2 GiB.

**Why.** For Python the number of workers decides how much CPU and memory the app can use, so it is the knob our agent will turn.
This had to work without a restart, or the Python part of the agent would not be possible.

**What we saw** ([results](../experiments/results/2026-12-16_python-gunicorn-workers/summary.md)):

| Step | Pod limit | Workers | CPUs used | Memory used |
|---|---|---|---|---|
| Start | 1 CPU, 1 GiB | 1 | 0.98 | 282 MiB |
| Resize the pod up | 2 CPUs, 2 GiB | 1 (not touched) | 0.98 | 281 MiB |
| Add one worker | 2 CPUs, 2 GiB | 2 | 1.96 | 538 MiB |
| Add three more | 2 CPUs, 2 GiB | 5 | 2.00 | 1310 MiB |

1. **The knob works live.** Workers came and went with no restart, and all 38,082 requests were answered.
2. **The extra CPU sat unused until we added a worker.** After the resize Gunicorn still used 1 CPU. The second worker took
   it to 2 CPUs and about doubled the requests per second (135 to 267).
3. **More is not always better.** 5 workers on 2 CPUs did no more work than 2, and used more than twice the memory.
4. **Order matters, in both directions.** Shrinking: remove workers first, then shrink the pod. Growing: grow the pod
   first, then add workers.

**What this does not show.** It was one run of a small test app that only does CPU work. Apps that mostly wait (for a database,
for example) can use more workers than CPUs. We haven't measured latency yet.

### Likely questions (Python)

**Q1. Why add workers? Why can't one Python process use both CPUs?**
Standard Python has a lock called the GIL: only one thread in a process runs Python code at a time. So one worker doing CPU work
uses at most one CPU, which is what we measured (0.98). More CPUs need more processes. Python also has a "free-threaded"
build without this lock, officially supported since 3.14, but it is a separate build and we study the standard one (D-014).

**Q2. Gunicorn's documentation says to use (2 × CPU cores) + 1 workers. Why not just do that?**
Two reasons. Python asks the machine, not the pod: `os.cpu_count()` said 24 in a pod with 1 CPU, so the formula gives 49
workers. At about 257 MiB for each worker in our test, that is over 12 GiB in a 1 GiB pod. And the number is only set at start, so
it would not follow a resize anyway. Our agent reads the real limits from the cgroup files instead.

**Q3. What happens if the agent does the steps in the wrong order?**
Shrinking the pod first is safe but does nothing: Kubernetes refuses to set a memory limit below what is in use, so
the resize waits until workers are removed. Adding workers before the pod has grown is dangerous. With a 1 GiB limit and 3
workers, a 4th one went over the limit and the kernel killed the whole pod.

**Q4. Why did one worker too many kill the whole pod, and not just that worker?**
Kubernetes switches on a kernel setting, `memory.oom.group`, for each container. With it, when the container runs out of memory, the
kernel kills all its processes together, so an app is never left half dead. For us it means the agent must never add a worker that
doesn't fit. (Kubernetes has an option to turn this off, `singleProcessOOMKill`; we keep the default.)

**Q5. Do users lose requests when a worker is removed?**
Not in our run: 0 failed. `TTOU` makes Gunicorn ask its oldest worker to stop, and that worker finishes its current request
before it exits. Our requests were short (about 7 ms of CPU each); we haven't tested very long ones.

### Go: what it picks up by itself after a resize, and what it doesn't (2026-12-16)

**What we did.** We ran a small Go program in a pod with 1 CPU and 1 GiB. First it did pure CPU work while we resized the pod between
0.4 and 4 CPUs, and we watched `GOMAXPROCS`, the number of threads that may run Go code at the same time. Then it created garbage, as in the
Java check, while we changed Go's memory limit from inside the program and resized the pod between 1 GiB and 2 GiB.

**Why.** Newer Go versions (1.25 and later) claim to follow the pod's CPU limit. If that is true, our agent has nothing to do for CPU in
Go. For memory Go makes no such claim, so we had to check that its limit can be changed while the program runs.

**What we saw** ([results](../experiments/results/2026-12-16_go-gomaxprocs-gomemlimit/summary.md)):

| Step | Pod limit | Go's setting | What the program used |
|---|---|---|---|
| Start | 1 CPU | `GOMAXPROCS` 2 | 1.01 CPUs |
| Resize the pod up | 2 CPUs | still 2 | 2.00 CPUs |
| Resize the pod up | 4 CPUs | 4, by itself | 4.00 CPUs |
| Same, but `GOMAXPROCS` was set to 2 by hand | 4 CPUs | stays 2 | 2.00 CPUs |
| Memory: start | 1 GiB | no limit | 624 MiB |
| Set the memory limit | 1 GiB | 450 MiB | 438 MiB |
| Resize the pod up | 2 GiB | still 450 MiB | 439 MiB |
| Raise the memory limit | 2 GiB | 1800 MiB | 625 MiB |
| Same, with `GOGC` off | 2 GiB | 1800 MiB | 1748 MiB |

1. **CPU works by itself.** Go noticed every change in less than a second, up and down. Our agent leaves it alone.
2. **Memory doesn't.** Go never looks at the pod's memory limit. Someone has to change Go's own limit, and that works live.
3. **Raising the limit isn't always enough.** With its default settings Go cleans up when the heap has doubled, so it used 625 MiB and left
   the rest of the 2 GiB unused. With that rule (`GOGC`) off, it used the memory up to the limit.
4. **Order matters for memory**, as for Java and Python. Shrinking: lower Go's limit first, then the pod. Growing: pod first, then Go's limit.

**What this does not show.** It was one run of a small test program. We haven't measured latency.

### Likely questions (Go)

**Q1. If Go adapts by itself, why is it in your project?**
It adapts to CPU only. Go never reads the pod's memory limit: after we doubled the pod's memory, Go stayed within its old 450 MiB. A
proposal to make Go read it is [still open](https://github.com/golang/go/issues/75164). Go is also a useful comparison: it shows what a
runtime looks like when resize support is built in, which Java's heap and Python's workers don't have.

**Q2. Your pod had 1 CPU. Why did Go choose 2?**
Go rounds the limit up and never goes below 2. The Go team's reason: with 1, nothing runs in parallel, so the garbage collector would keep
pausing the program. The pod still can't use more than its limit, because the kernel counts CPU *time*: two threads use up the time for 1 CPU
in half of each 100 ms period, and then both wait. That waiting is called throttling. It also means a resize from 1 to 2 CPUs doesn't
change `GOMAXPROCS`, so we tested with 2.5 and 4 CPUs too.

**Q3. How does the agent change Go's memory limit? Is there a `jcmd` for Go?**
No. Java can be told from outside, with `jcmd`. Go reads the `GOMEMLIMIT` variable once, at start, and after that only the program itself can
change the limit, by calling `debug.SetMemoryLimit`. So our Go apps need a few extra lines (a hook) that the agent can call. It is a
real limitation: the agent can't help a Go program that doesn't have the hook.

**Q4. What happens if the agent sets the wrong memory limit?**
Too low (200 MiB when the program needed 300): Go goes over the limit anyway and cleans up about 100 times a second. CPU use went from about
0.05 to 0.47 CPUs for the same work. Too high (1800 MiB in a 1 GiB pod, with `GOGC` off): Go kept growing and the kernel killed the pod.
The Go documentation advises leaving 5 to 10% of the pod's memory free for things Go doesn't count.

**Q5. Can an app accidentally switch off Go's CPU update?**
Yes, in two ways. Setting `GOMAXPROCS` yourself, in the pod file or in code, stops it: in our run half of the 4 CPUs then stayed unused, until
we called `SetDefaultGOMAXPROCS`. And if the app's `go.mod` file says a version older than 1.25, Go's documentation says it is off, even when
the app is built with a new Go. We tested the first, not the second.

### The three runtimes side by side

What each one does by itself after a resize, from the three checks above:

| | More CPU | More memory | What our agent changes |
|---|---|---|---|
| **Java** (ZGC) | sees the new CPU count within 1 s | sees the new limit, but the heap limit stays | `SoftMaxHeapSize`, from outside with `jcmd` |
| **Python** (Gunicorn) | nothing: it sees the laptop's 24 CPUs | nothing | number of workers, from outside with signals |
| **Go** | `GOMAXPROCS` follows within 1 s | nothing: it never reads the limit | memory limit, from inside through a hook |

For all three, shrink the runtime before the pod, and grow the pod before the runtime.

### Monitoring: how we measure, and how we know it is right (2026-12-16)

**What we did.** We installed the tools that record what a pod uses. **cAdvisor** reads every pod's CPU and memory, **node-exporter** reads the
laptop's (clock speed, temperature), **Prometheus** asks both every second and stores the answers, and **Grafana** draws them live. Then we
checked them: for 10 minutes we loaded a pod, resized it 4 times, and compared Prometheus with the numbers the Linux kernel keeps itself.

**Why.** Every later result rests on these numbers, and our model learns from one row per second. If a row were really 15 seconds old, the model
would learn from wrong data and nobody would notice.

**What we saw** ([results](../experiments/results/2026-12-16_monitoring-accuracy-2/summary.md),
[dashboard](../experiments/results/2026-12-16_monitoring-accuracy-2/dashboard.png)):

| | Kubernetes' built-in readings | Our setup |
|---|---|---|
| New reading | every 10 to 18 s | every second, 606 of 606 |
| Oldest reading | 17 s | 0.5 s |
| Largest CPU difference from the kernel | not checked | 0.24% |
| Largest memory difference from the kernel | not checked | 0.40% |

1. **Asking every second isn't enough.** Kubernetes has cAdvisor built in, but it only looks every 10 to 18 seconds. Ask it every second and it
   repeats the old answer. So we run our own copy that looks every half second.
2. **The numbers are right.** CPU and memory match the kernel's within half a percent.
3. **It is cheap.** All four tools together used 0.07 CPUs and about 410 MiB.

**What this does not show.** We haven't tested yet whether the monitoring slows down the app we measure. The cost was measured with nobody looking at the
dashboard.

### Likely questions (monitoring)

**Q1. Prometheus is usually set to 15 or 30 seconds. Why 1 second?**
What we study happens within seconds: Java's heap followed a new limit in about 1 s, and Go noticed a resize in under 1 s. With one sample every 15 s
we would see before and after, but not what happened in between. The model also predicts the next 30 seconds, and 2 samples in 30 seconds would be too few.

**Q2. How do you know the numbers are correct?**
We compared them with the source. The kernel keeps its own count for every pod in the cgroup files, and cAdvisor only reads those. A small script of
ours read the same files every second, next to Prometheus, and we compared 50 windows of 10 seconds. The first run missed our own 2% limit once:
the pod was idle at 8 MiB, where 0.17 MiB is already 2%. We added a 1 MiB minimum to the rule, ran everything again, and kept both results.

**Q3. If your script reads the kernel directly, why use Prometheus at all?**
Prometheus, cAdvisor and node-exporter are the usual tools for Kubernetes, so others can repeat our setup and trust it. They also cover every pod and the
laptop, and feed the dashboard. Our script checks them, and it fills one gap: cAdvisor doesn't report shared memory, which is where the kernel counts the
heap of Java's ZGC.

**Q4. Doesn't measuring disturb what you measure?**
It always does a little, so we keep it small and measure it. The tools used 0.07 of the laptop's 24 CPUs. We switched off the readings we don't need, and
Grafana can be turned off during measured runs. Whether the measured app gets slower is tested separately.

**Q5. Why does cAdvisor look twice a second if you store once a second?**
The two clocks aren't synchronised. If both ticked once a second, Prometheus would sometimes come just before a new reading, get the old one again, and
miss one. With two looks per second there is always a new one, at most half a second old. We also had to switch off a default that makes cAdvisor wait
up to twice as long as you tell it, at random.

### Load generator: sending requests at a steady rate, and timing them honestly (2026-12-16)

**What we did.** To see how fast an app answers, something has to send it requests. We use **wrk2**, which sends a fixed number per second. We
built it from its source code, corrected two known problems, and added a log of every request. Then we tested it against a tiny web server
of ours, before using it on any real app.

**Why.** Our main result will be latency: how long requests take before and after a resize. If the load tool sends unevenly, or reports wrong times,
every later result is wrong and we wouldn't notice.

**What we saw** ([results](../experiments/results/2026-12-16_loadgen-wrk2-2/summary.md)):

| Question | Answer |
|---|---|
| Does it send what we ask for? | Yes: asked for 100 to 5,000 requests per second, the server counted the same, in every second |
| Is the latency right? | Yes: after we froze the server for 1 second, wrk2's p99 was 705 to 707 ms; worked out by hand it is 700 ms |
| What would it say without its correction? | Under 1 ms, as if nothing had happened |
| Does it take CPU from the app? | No: a busy pod did the same work with and without it (0.09% apart), with the processor speed capped |
| What does it cost? | 0.06 CPUs at 1,000 requests per second |

1. **The p99 can be checked by hand.** 30,000 requests were measured and 1,000 of them fell into the freeze, waiting between 1,000 ms and 0 ms. The slowest
   1% are 300 requests, so p99 is the wait of the 300th slowest: about 700 ms.
2. **The laptop's speed changes by itself.** At normal settings the busy pod did 5.4% less work while the load ran, although it got the same CPU time
   ([results](../experiments/results/2026-12-16_loadgen-wrk2-full-speed/summary.md)). Its clock had dropped from about 4.7 to 4.3 GHz, because the processor runs fastest when few cores are awake
   (turbo). With the speed capped at 70% the difference was 0.09%. So we cap the speed in measured runs (next section).

**What this does not show.** The test server answers at once. Real apps are slower, and we haven't tried wrk2 with them yet.

### Likely questions (load generator)

**Q1. What is coordinated omission?**
A mistake many load tools make. They send a request, wait for the answer, then send the next. If the app freezes for a second, the tool waits too and simply
doesn't send the requests that were due, so one slow request is recorded instead of hundreds. wrk2 knows when each request was due and counts the
latency from then. In our test 951 requests were slow by hand, wrk2 counted 963, and the uncorrected numbers showed only 50.

**Q2. Why did you change wrk2? Can we still trust it?**
The official version is from 2019 and has known problems: it can pause for up to a second, and it sends in clumps. It also gives only one summary at the end, while we
need latency for every second because the resize happens in the middle. Each change is a small patch file in our repo. And we don't
trust it blindly: the server counted the requests itself, and the latency was compared with simple arithmetic.

**Q3. Why not k6 or another newer tool?**
They can open more connections when the app gets slow. More connections use more memory in the app, and memory is what we study. wrk2 keeps the
number fixed, so a change in memory comes from the runtime and not from the load tool.

**Q4. The load runs on the same laptop as the app. Doesn't that disturb the result?**
That is why we measured it. We keep wrk2 on four of the slower "efficiency" cores, and it uses very little CPU. The busy pod got the same CPU time with and without it.
What did change was the processor's clock speed, because of turbo: 5.4% less work at normal settings, 0.09% with the speed capped.

**Q5. What is the smallest latency you can measure?**
About 1 ms. wrk2's timer works in whole milliseconds, so even an instant answer shows up as about 1 ms, and up to 2 ms at p99. We don't draw
conclusions from differences smaller than that.

### Processor speed: making the laptop behave the same in every run (2026-12-16)

**What we did.** A laptop processor changes its speed all the time. We looked for the highest speed limit at which a busy pod works equally fast whether the laptop is
quiet or busy. We tried six limits, each with the pod alone, next to wrk2, and next to wrk2 and 8 more busy CPUs.

**Why.** If the pod gets slower because something else woke up, it looks as if our resize did it.

**What we saw** ([results](../experiments/results/2026-12-16_cpu-speed-limit/summary.md), [all values](RESULTS.md)): with 12 busy CPUs the processor settles at about 3.4 GHz, whatever we allow above that. At a limit of 70% the pod lost
1.8% of its work in the worst case; at 65% (3.3 GHz) only 0.3%. So we use **65%** in all measured runs (D-018). It costs about 28% of the full speed.

**What this does not show.** Why the clock falls. It isn't heat (59 °C at most), so it's probably a limit on electrical power, but we didn't measure that.

### Likely questions (processor speed)

**Q1. Why make your machine slower on purpose?**
We don't need it fast, we need it the same every time. We compare runs with each other, and a steady 3.3 GHz makes that fair.

**Q2. You tuned all this for one laptop. How can the results hold on AWS or anywhere else?**
We tuned how we measure, not what we build. The limit only removes a quirk of this laptop. The agent reads the pod's limits and the runtime's own numbers, which exist on any
Linux machine with Kubernetes. We don't expect the same milliseconds elsewhere, so we compare the change in percent against each machine's own baseline, with the same pod sizes (D-011).
The part most at risk is the ML model, because a slower processor may fill memory at another pace. So we test the laptop-trained model on AWS without retraining, and it doesn't get clock
speed or temperature as inputs.

**Q3. How do you change the speed with `echo` and `tee`?**
`max_perf_pct` looks like a file but is a control of the Linux kernel. `echo 65` produces the text, `sudo tee` writes it there as root, and the kernel's Intel driver then never asks the processor for more
than 65% of its top speed. A pod's `memory.max` works the same way.

### Java heap limit under load: is there anything to gain? (2026-12-16)

**What we did.** We ran a small Java web app in a pod with 2 CPUs and 2 GiB and sent it 300 and then 600 requests per second. While it ran, we changed its heap limit to 512, 768, 1024 and
1536 MiB, and measured latency and memory at each. We did this four times, with a new pod and another order each time.

**Why.** Our agent will set this limit. If the limit changed nothing, the agent would be pointless, so we tested that first. We wrote down the rule for "yes" or "no" before seeing any number.

**What we saw** ([results](../experiments/results/2026-12-16_java-knob-under-load/summary.md), [all values](RESULTS.md)):

| Heap limit | Memory of the pod | p99 at 600 requests per second |
|---|---|---|
| 512 MiB | about 650 MiB | 8.05 ms |
| 768 MiB | about 880 MiB | 3.99 ms |
| 1536 MiB | about 1,620 MiB | 3.95 ms |

1. **Too small is slow.** Java has to clean up 12 times a second instead of less than once. That takes CPU, the pod hits its limit of 2 CPUs, and the kernel pauses it for a moment. Requests that arrive then have to wait.
2. **Too large is a waste.** Above 768 MiB the app didn't get faster, it only used more memory.
3. **So there is a right size in between**, and it depends on the app and its load. Finding it is the agent's job.

**What this does not show.** That every Java app behaves like this. It was one small test app. At 300 requests per second the limit made no difference to the latency.

### Likely questions (Java heap limit under load)

**Q1. How do you know the difference isn't chance?**
It went the same way in all four rounds, and it was 6 times as large as the variation between rounds. The order of the limits was different in every round, so warm-up can't explain it. The rule was
saved in Git before the run.

**Q2. ZGC is known for very short pauses. Why does a small heap make requests slower at all?**
ZGC does its work while the app runs, so it hardly pauses the app. But the work needs CPU, and the pod has only 2. When app and collector together use them up, the kernel pauses the whole pod. The delay comes
from the CPU limit, not from ZGC's own pauses.

**Q3. Why is there no difference at 300 requests per second?**
The pod then uses about 0.7 of its 2 CPUs. There is enough left for the extra cleanups.

**Q4. If 768 MiB is best, why do you need an agent or ML?**
It's the best of the four for this app at this load. With more live data or more requests the right size moves, and after a resize the pod's memory changes too. A fixed number or a fixed percentage can't follow that.

**Q5. Why does the heap grow to its limit even if the app doesn't need it?**
Cleaning up costs CPU, so ZGC waits until the heap is nearly full. That is why the memory used doesn't tell us how much the app really needs, and we have to define "need" carefully for the ML.

### Java heap need: a formula for the sweet spot (2026-12-17)

**What we did.** We made four versions of our test app: normal, with twice the data in use, with twice the garbage per request, and with fewer CPUs. For each we tried seven heap
limits and found the real sweet spot, the smallest limit that is as fast as a large one. Then we checked which formula finds the same limit from the app's own numbers, without looking at latency.

**Why.** The ML needs a correct answer for every second of the dataset. The highest heap use can't be that answer, because Java fills whatever we allow (D-019).

**What we saw** ([results](../experiments/results/2026-12-17_java-heap-need/summary.md), [after the run](../experiments/results/2026-12-17_java-heap-need/after_the_run.md)):

| Version | Real sweet spot |
|---|---|
| Normal (300 MiB of data, 1 MiB of garbage per request, 2 CPUs) | 576 MiB |
| Twice the data | 1216 MiB |
| Twice the garbage | 896 MiB |
| 1.5 CPUs | 768 MiB |

1. **Every one of the three things moves the sweet spot.** So no fixed number or percentage can be right for all apps.
2. **A fixed time between cleanups doesn't work.** A cleanup costs CPU in proportion to the data in use: about 0.03 ms per MiB. With twice the data each cleanup costs twice as much, so
   they must be rarer.
3. **The formula that fits:** heap need = data in use × (1 + garbage rate × 0.0296 ms ÷ (1.15% × CPUs)). It only uses numbers that stay the same whatever limit is set.

**Confirmation run.** With its two numbers fixed beforehand, formula 3 was right for 2 of 4 new versions. For the other 2 it gave 0.6 and 0.7% more than the 25% we allow above the sweet spot,
so by our own rule it is **not confirmed**. Both misses were on the safe side (more memory, never too little). The normal version's sweet spot came out exactly the same as in the first run.

**Deciding run** ([results](../experiments/results/2026-12-17_java-heap-need-decide/summary.md)). We then tested formula 2, formula 3 and a variant of 3 against each other on four more new versions, each with its numbers fixed beforehand. Only the
variant was right for all four and steady across heap limits. It uses the **CPU the app leaves free** instead of all the pod's CPUs (D-020):

heap need = data in use × (1 + garbage rate × 29.6 µs ÷ (3.5% × CPU left free))

This makes sense: garbage collection can only use the CPU the app isn't using. An app that keeps its CPUs busy needs rarer collections, so more heap.

**What this does not show.** That the formula works for every app. The sweet spots are only known to the nearest limit we tried.

### Likely questions (Java heap need)

**Q1. If you have a formula, why do you still need ML?**
The formula needs the data in use and the garbage rate *now*. The ML predicts them for the next 30 seconds, so the limit is raised before the load grows. It also predicts the memory outside the heap,
for which we have no formula. The formula gives the correct answers the ML learns from.

**Q2. Why did you reject formula 2, when it passed your own rule?**
Because the rule only looked at the median over all limits. At each limit separately, its answer followed the limit we had set, from 594 to 1,294 MiB for the same app. That is the exact problem we
wanted to remove. The rule had a gap, and we say so.

**Q3. Isn't formula 3 just fitted to your data?**
Yes, so we don't claim it yet. It was found after the run, and we test it on app versions it has never seen, with its two numbers fixed before that run.

**Q4. What is k, and does it hold on another machine?**
k is how much CPU one cleanup costs per MiB of data in use: 29.6 µs on this laptop at speed 65 and JDK 25. A slower processor gives a larger k, so we measure it again on AWS before using it there.

**Q5. Where does the 0.9 come from?**
ZGC starts a cleanup when the heap is about 90% full: we measured 89 to 93% at all limits but one (99% at the tightest limit of the version with twice the data). So the limit has to be about 10% above the need.

**Q6. Your first formula failed its confirmation. Why should we trust the final one?**
Formula 3 missed its confirmation by less than 1%, and we reported that. We didn't simply adjust it: we ran a third test with all three candidates and their numbers fixed beforehand, on
four versions none of them had seen. Only the variant with the CPU left free passed. It has passed once, so the held-out mixed app at the end is still its real test.

**Q7. What happens if the app uses all of its CPU?**
Then the CPU left free goes towards 0 and the formula asks for endless heap. In that case more heap doesn't help, the pod needs more CPU. We still have to write a rule for that case before the dataset.

### Words to know
- **Sweet spot:** the smallest heap limit at which the app is as fast as with a very large one. Below it latency suffers, above it memory is wasted.
- **Garbage rate:** how many MiB of temporary objects the app creates per second.
- **Live data:** the objects a program still uses. Cleaning up can't free them, so the heap can't be smaller than that.
- **Heap:** the memory where Java keeps its objects. **Non-heap:** everything else Java uses (compiled code, threads,
  the collector's own data).
- **Garbage collector (GC):** the part of Java that frees objects nobody uses any more. **ZGC** is the one we use.
- **cgroup:** the Linux feature that enforces a pod's limits. `memory.max` is the memory limit, `cpu.max` the CPU limit.
- **In-place resize:** changing a running pod's CPU and memory without restarting it.
- **`jcmd`:** the JDK's tool for sending commands to a running Java program.
- **Worker:** one of Gunicorn's processes that answer requests. The main process starts, stops and replaces them.
- **Signal:** a tiny message Linux can send to a running process. `TTIN` and `TTOU` are two of them; Gunicorn uses them to
  mean "one worker more" and "one worker less".
- **Goroutine:** Go's very light version of a thread. A program can have thousands; Go spreads them over a few real threads.
- **`GOMAXPROCS`:** how many threads may run Go code at the same time.
- **`GOMEMLIMIT`:** Go's soft memory limit. Go collects garbage more often to stay under it, but can go over if the program needs more.
- **`GOGC`:** how much the heap may grow before Go cleans up. The default, 100, means "when it has doubled".
- **Throttling:** when a pod has used its CPU time for the current 100 ms period, the kernel makes it wait for the next one.
- **OOM kill:** "out of memory" kill. The kernel ends processes that go over the memory limit.
- **cAdvisor, node-exporter:** small programs that read numbers and offer them to others: cAdvisor for containers, node-exporter for the machine.
- **Prometheus:** the database that collects those numbers. Each time it asks is called a **scrape**; we scrape once a second.
- **Grafana:** draws what Prometheus has stored. It measures nothing itself.
- **Pressure (PSI):** the share of time in which something in the pod had to wait for CPU or memory.
- **Latency:** the time from when a request was due until its answer has arrived.
- **p99:** 99% of the requests were at least this fast; 1% were slower. It shows the bad moments that an average hides.
- **Load generator:** a program that plays the role of many users. Ours is **wrk2**.
- **Turbo:** the processor runs faster than its normal speed while it has power and cooling to spare. The more cores are awake, the less extra speed each one gets.

## Phase 3: measurement pipeline

### The run driver: one command for a whole run (2026-12-17)

**What we built.** A script, `scripts/run/run.py`, that does one whole run from one config file. It deploys the app, sends it a steady load, records
everything once a second, resizes the pod and changes the runtime's knob at set times, collects the results into one folder and removes the app.
Java, Python and Go use the same script; only the config file changes ([how it works](../scripts/run/README.md)).

**Why.** The dataset needs about 90 to 100 runs (D-012). If each run were started by hand, small differences between runs would creep in, and they
would look like effects of a resize. With one script and one config file per run, every run is made the same way, and the config file says exactly
what was done. It is also what the ML learns from: `run.csv` has one row per second, the row format of the dataset.

**How it works, step by step.**
1. It checks the laptop first: speed limit 65, power profile `performance`, no other test pods. If anything is wrong it doesn't start.
2. It deploys the app and waits until it answers.
3. It starts the recorders: the kernel's own numbers for the pod (CPU, memory, limits), the laptop's clock speed and temperature, and the runtime's own
   numbers (Java: its garbage collector's CPU and log; Python: the number of workers and their memory; Go: what the app reports about itself).
4. wrk2 sends requests at a fixed rate. The first part is a warmup; measuring starts after it (`t = 0`).
5. At the set times it resizes the pod and sets the knob, in the safe order: if memory goes down, the runtime is told first and then the pod shrinks;
   otherwise the pod grows first, and the runtime is told only once the kernel really shows the new limit.
6. At the end it collects the logs and removes the app, also if something failed or someone pressed Ctrl-C.
7. It merges everything into `run.csv`, checks the run (no missing second, samples on time, speed limit held), and writes `meta.md` with the commit.

**What we saw** in three test runs at speed 65 ([Java](../experiments/results/2026-12-17_driver-test-java/meta.md), [Python](../experiments/results/2026-12-17_driver-test-python/meta.md),
[Go](../experiments/results/2026-12-17_driver-test-go/meta.md)), each 150 s measured with one resize up and one down:

| Check | Java | Python | Go |
|---|---|---|---|
| Measured seconds with every recorder and wrk2 | 150 of 150 | 150 of 150 | 150 of 150 |
| Latest kernel sample | 0.3 ms | 0.3 ms | 0.4 ms |
| Speed limit 65 in every second | yes | yes | yes |
| Failed requests, OOM kills | 0, 0 | 0, 0 | 0, 0 |

Two things the runs showed on the way, which is what a good measurement tool should do:
1. **A memory decrease can take long.** Java's pod was shrunk from 3 to 2 GiB right after its heap limit was lowered. Kubernetes refused the decrease twice, because the pod still used
   more than 2 GiB: Java gives memory back only some seconds after it stops needing it. The decrease arrived 37.9 s after it was asked, and the CPU decrease in the same request waited with it.
2. **Gunicorn's first worker was slow.** It answered in about 131 ms, the workers added later in about 11 ms, with the same CPU per request. Solved later the same day: it was our load
   generator, not Gunicorn (phase 4 below).

### Likely questions (run driver)

**Q1. Why one config file per run?**
So every run is described completely and can be repeated: the same file gives the same run. It also keeps us honest, because the config is copied
into the run's folder next to the results, together with the commit of the code.

**Q2. What does one row of run.csv mean?**
One second of the run. The row for second E covers the second before it, from E-1 to E. Everything in it was already known at E. That matters for the ML:
a model that decides at time E may only use rows up to E, so no row can contain information from the future.

**Q3. Why does the order of resize and knob matter?**
If the pod's memory shrinks before the runtime has given memory back, the pod can be killed for using too much. If the runtime is told to use more memory
before the pod has really grown, the same can happen. So on a decrease the runtime goes first, on an increase the pod goes first, and we wait until the
kernel itself shows the new limit, not just until Kubernetes has accepted the request.

**Q4. What happens if a run goes wrong?**
The app is removed anyway, and the run's folder is kept with `failed` and the reason in `meta.md`. Failed runs are marked, not deleted, so nobody can quietly
pick only the good ones.

**Q5. How do you know no second is missing?**
Each recorder writes on the full second, and the driver checks after every run that the measured part has a row from every recorder for every second.
If one is missing, the run is marked failed.

**Q6. Why are clock speed and temperature recorded if they aren't used by the ML?**
To check the run: they show that the laptop really ran at the fixed speed. They aren't features, because they describe this laptop, and the model has to work
on AWS too.

**Q7. Your Java memory decrease took 38 seconds. Is that a problem of your tool?**
No, the tool only records it: Kubernetes refused the decrease while the pod still used more than the new limit, and tried again later (its refusals are in the run's events). That is
a finding for the study and for the agent: shrink the runtime first, give it time to return memory, and send the CPU decrease separately so it isn't held back.

## Phase 4: test apps

### Two test apps, written the same way in Java, Python and Go (2026-12-17)

**What we built.** Two small web services ([how they work](../apps/README.md), D-021):
- A **keyword finder** (CPU-heavy). For each request it takes a document, splits it into words, counts them, scores each word and answers with the 10 best.
  Most of the work is CPU, and it creates short-lived garbage at a steady rate. So a CPU resize should matter.
- A **session store** (memory-heavy). Each request saves a new session (for example 16 KiB) and reads a few saved ones. Sessions expire after a set time (for example 60 s).
  So the data it holds is about request rate × lifetime × size: it rises and falls with the load of the last minute. So a memory resize should matter.

Each is written three times, in the usual way for each language: Spring Boot in Java, Flask on Gunicorn in Python, Go's standard library.

**Why written the same way.** We compare runtimes, so the apps must do the same work. All three versions make their data from the same random numbers with the same seeds,
so the same request gets exactly the same answer in every language. We checked it: [1000 of 1000 requests matched for each app](../experiments/results/2026-12-17_test-apps-same-answers/meta.md).
If a runtime then behaves differently after a resize, it is the runtime, not the app.

**Why these two and not a loop that burns CPU.** Real services do this kind of work: a search or ranking endpoint, an in-process cache of sessions. They make garbage, hold data and
answer over HTTP, like the services the agent is meant for. The session store also gives the Java ML something real to predict: when the load changes, its data in use changes over the
next 30 s, and that is the ML's target (D-003).

**Why a third, mixed app is kept back.** The final test of the agent and the ML uses an app that needs both CPU and memory, and that nothing was tuned on (D-005). If we looked at its data
while building the model, it would no longer be a fair test. It is a **product search with a result cache** (D-022): each request searches a catalogue, and the answer is kept for 60 s.
A repeated search is answered from the cache almost for free; a new one costs a scan of the whole catalogue. So more load means more memory (a fuller cache) but less CPU per request
(more hits). Neither training app works like that, so it shows whether the model learned something general. We only checked that it gives the same answers in all three languages
([1000 of 1000](../experiments/results/2026-12-18_search-same-answers/meta.md)) and that it runs; we don't look at its numbers until the final evaluation.

**How they get onto the cluster.** We don't build our own container images. The pod gets the source code, and a first container in the pod (an init container) builds it from an official,
pinned image before the app starts: Maven for Java, `pip` with checked file hashes for Python, `go build` for Go. Downloads are cached on the laptop, so only the first build downloads.
The build prints a fingerprint (SHA-256) of the program, and building the same code always gives the same fingerprint, so every run can show exactly what ran.

**Gunicorn's slow first worker, solved** ([check](../experiments/results/2026-12-17_gunicorn-wait/meta.md)). Gunicorn's workers close the connection after every answer. Our load generator
then opened a new connection at once, but sent its request only when it was due, up to 200 ms later. A Gunicorn worker handles one connection at a time, so it took that empty connection
and waited for it, while requests that were already due queued behind it. We fixed the load generator (patch 0004): it now opens the connection only when the request is due, as a proxy in
front of Gunicorn would. One worker then answered in about 9 ms instead of 132 ms (median).

### Likely questions (test apps)

**Q1. Why do the three versions not use the same CPU per request?**
Each is written the ordinary way for its language, and the languages are not equally fast at it. That is fine: we never compare the speed of Java and Python. We compare how each one
reacts to a resize. So each runtime gets its own request rate, set so that about two thirds of the pod's CPUs are busy.

**Q2. How do you know the three versions do the same work?**
They use the same random number generator (SplitMix64) with the same seeds, so they make the same documents and sessions. A script sends the same 1000 requests to all three and compares
every answer. All 1000 matched for both apps.

**Q3. Why build the app inside the pod instead of making an image?**
Making images needs Docker or another build tool and a place to store the images. Building in the pod needs neither, and what runs is exactly the code of the commit the run names.
The build happens before the run starts, so it doesn't affect what we measure.

**Q4. Why Spring Boot and Flask, and not something lighter?**
They are what most real Java and Python services use, and the study is about real services. Spring Boot also has a realistic amount of non-heap memory (classes, compiled code, threads)
that moves with the load, and that is the ML's second target.

**Q5. The slow Gunicorn worker: was that a bug in Gunicorn?**
No. It was the way our load generator opened connections. Gunicorn's sync worker expects a request as soon as a connection opens, which is what happens when a proxy such as nginx sits in
front of it, the usual setup. We changed the load generator to behave like that. Java and Go keep their connections open, so they were never affected.

**Q6. How did you choose the held-out app's settings without looking at it?**
From arithmetic, not from runs. How often a search repeats follows from how the searches are drawn, so we could work out the expected share of cache hits for each number of
different searches. With 10,000 searches it goes from about 17% at a low load to 72% at a high one, so the cache matters at every load we use. No run of the app was needed for that.

## Phase 5: pilot

### The pilot: do repeated runs give the same numbers? (2026-12-18)

**What "repeatable" means here.** If we run the same setup again, the numbers must come out about the same. Otherwise a difference we see after a resize could just be chance.
We ran each setup (2 apps × 3 languages) 3 times, taking turns, so a slow drift of the laptop would hit every setup alike. For each run we took four numbers (CPU used, memory in use,
median and p99 latency) in three stretches (before the resize, after the increase, after the decrease): 12 checks per setup, 72 in all. A check passes if the highest and lowest
of the 3 repeats are within 10% of their average, or within 1 ms for latency (wrk2 times in whole milliseconds). **We wrote the rule into the summary script before the first pilot
run**, so we couldn't pick a rule that suited the results.

**How we kept the laptop quiet (D-023).** The app runs on four performance cores that nothing else may use, not even their twin threads. Everything else, including Kubernetes'
own pods and our measuring tools, is moved to the other cores. Before each run the driver checks a list and refuses to start otherwise: speed limit 65, on the charger, no browser,
no software updates, no sleep mode, no other test pod. The laptop's power went off twice during the pilot; since then the charger is also recorded every second, and a run with any
second on battery fails.

**What came out** ([summary](../experiments/results/2026-12-18_pilot/summary.md)). 69 of 72 checks passed. The keyword finder, which keeps two thirds of its CPUs busy and so would show
the laptop's noise first, repeated within 2% in every language. The 3 misses are all in the session store: Python's memory after a worker is added (12.6%) and its p99 after one is
removed (12.6%), and Go's CPU before the resize (13.2%, but only 0.011 CPUs). In Python each worker keeps its own sessions, so after a worker is added the memory keeps climbing for
about a minute, and how far it gets depends on how the requests happened to spread. By our own rule the verdict was "not yet".

**The re-run** ([summary](../experiments/results/2026-12-18_pilot/rerun.md)). We didn't drop the three checks: we changed the setup for a reason we could explain, wrote the new
rules into a script before the re-run, and ran the two session store setups again. Each pod size was held 160 s instead of 100, and after a resize we measured only from 80 s on
(a session lives 60 s), so the sessions had turned over. CPU also counted as repeating within 0.02 CPUs, the way latency already counts within 1 ms, because 10% of 0.08 CPUs
is less than 1% of one core. Go then repeated in all 12 checks. Python's first two misses repeated too, but two other Python checks missed: p99 before the resize (11.7%) and
CPU after adding a worker (17%). In all, 70 of 72. When the misses move to other checks after a fix, it points to the app's own run-to-run variation, not to one cause.

**The second thing the pilot checked: D-020's k.** It is the Java cleanup CPU per MiB of data in use, which the heap need formula uses. It came out far from 29.6 µs on the keyword finder.
The reason: with too small a heap, Java's collector ran nonstop, the app used its whole 2 CPUs and p99 went from 5.4 to about 49 ms. The formula would have given that app 197 MiB,
where it was slow. So the formula gets another look before we make the Java labels. The data we collect doesn't depend on it, because the formula's inputs are recorded every second.

### Likely questions (pilot)

**Q1. Your pilot failed its own rule. Why go on?**
The rule protects us against reading laptop noise as a resize effect. The app most exposed to noise passed easily, and all 24 Java checks passed (Java is what the ML trains on).
We fixed what we could explain and re-ran it with the rules written down first; Go then passed everywhere. Python's session store still varies by up to about 17% between runs,
in different checks each time. Running it again until it happened to pass would have been cherry-picking, so we report that spread as a limit of the data, and the
dataset runs each Python session store setup 5 times instead of 3, which makes its averages more trustworthy.

**Q1b. You changed the rule for CPU between the pilot and the re-run. Isn't that moving the goalposts?**
We added a floor of 0.02 CPUs, like the 1 ms floor latency already had, and wrote it into the script before the re-run, which then had to pass with fresh runs. The reason
doesn't depend on the numbers we saw: a percentage of a tiny number is too strict (10% of 0.08 CPUs is under 1% of one core). The pilot's results are still reported under
the old rule too.

**Q2. Why only 3 repeats?**
Three is the smallest number that shows a spread, and the pilot had to fit in one afternoon. The dataset has more runs per setup, and the study's tables give confidence intervals.

**Q3. Why did you take turns between setups instead of running each setup 3 times in a row?**
If the laptop slowly changes (it warms up, a background job starts), runs in a row would all be hit together and look repeatable, or one setup would be hit and another not.
Taking turns spreads any drift over all the setups.

**Q4. Why not compare every second instead of averages over a stretch?**
The load is random from second to second, so single seconds never match. The question is whether the same setup behaves the same overall, and an average (and p99) over 80 seconds or
more answers that.

**Q5. What did the power cut do to your data?**
Power went off three times that day. A run with any measured second on battery fails its checks (the laptop's sampler records the charger every second), and the driver won't
start a run on battery. Each such run was redone, decided from the power alone, before looking at its numbers. Runs are never deleted: the set-aside runs are still in
`experiments/results/` with the reason. After one cut the laptop was shut down; after the reboot we re-applied the speed limit and core settings and checked the cluster first.

## Phases 8 and 9: the ML for Java (trained again with the varied runs, 2027-01-02)

**What it does.** Once a second it answers: how much heap will this Java app need in the next 30 seconds? The agent sets Java's heap limit from that. Too little heap makes the app slow, too much wastes memory.

**What it learns from.** 84 runs, 62 of them for training, one row a second. For each second we work out afterwards what the app really needed (the "label") with a formula: the data in use, plus room for garbage, so that cleanups stay rare enough for the
CPU the app leaves free (D-026, corrected by D-028).

**Gradient-boosted trees (LightGBM), in plain words.** A decision tree is a list of yes/no questions ("is traffic above its average of the last minute?") that ends in a number. One small tree is a weak guess. Boosting adds trees one after
the other, each trained on what the ones before still got wrong. We use 300 small trees.

**ACI, in plain words.** The model's guess is sometimes too low, so we add a margin. ACI watches its own record: after a second in which guess plus margin was too low it widens the margin, and while all goes well it narrows it a little.
The aim is to be too low in 1% of the seconds.

**What came out** ([summary](../experiments/results/2027-01-02_ml-varied/summary.md), [new settings](../experiments/results/2027-01-02_ml-varied/varied.md)). On a regular traffic pattern it had never seen, the model was off by 23 MiB on average, "same as now" by 48. With the margin it was too low in 2.0% of those seconds, and in 1.2% of all test seconds.
It set 340 and 499 MiB for the two apps, where the usual 75% rule sets about 1,600. With random traffic and app settings it had never seen, it was no better than "same as now" (46 against 44 MiB).

**Q1. Why not a neural network?**
We have 84 runs but only 36 really different setups. Seconds within a run are almost copies of each other. That is far too little for deep learning; trees do well on small tables, need no GPU and answer in under a millisecond.

**Q2. How do you know the model doesn't cheat by using the future?**
A test replaces every row after a second with nonsense and works the inputs out again. They must not change. It checks 672 cases, and it also catches a cheating input we planted on purpose.

**Q3. Why do you split by setup and not by row?**
Neighbouring seconds are nearly the same, so with a split by row the model would be tested on what it has just seen. Repeats of a setup are nearly the same too, so we keep all repeats on one side. The scores are lower but honest.

**Q4. Why did the formula change?**
The old one gave the keyword finder 197 MiB, but we had measured that it is already slow at 224. It left out that every cleanup has a fixed cost, however little data there is. The new formula fits all 14 tests; the old one can't.
Then we tested the new one on five situations it had never seen, with the rules written down first, and it failed: right in 2 of 5 ([result](../experiments/results/2027-01-01_heapneed/summary.md)). See Q10.

**Q5. What is the model's weak point?**
Two things. Random traffic: nobody can see a sudden jump coming, so there the model is hardly better than "same as now", and the margin has to cover it. And apps it has never seen: trained on one app and tested on the other, it doesn't beat "same as now" in both directions.
We ran 36 more runs with other settings to fix this. They helped with new settings, not with a new app ([result](../experiments/results/2027-01-02_ml-varied/varied.md)).

**Q6. Why no second model for the memory outside the heap?**
We tried. That memory hardly changes, and "the highest of the last 30 seconds plus 10 MiB" is as good as the model.

**Q7. The pod costs the same whether its memory is used or not. Why not skip the ML and let Java use it all?**
If the pod had to keep its size forever, a fixed 75% rule would be as fast and the ML would add little. We say that openly. But this project is about pods that can be resized, and there the ML does what a fixed rule can't:
- **It shows how small the pod can be.** Java fills whatever heap it is allowed: with the same app and load about 460 MiB under a 512 MiB limit and about 1,440 MiB under 1536 MiB (D-019). So usage doesn't show the need. Google says its automatic pod
  sizer is [not ready for Java](https://docs.cloud.google.com/kubernetes-engine/docs/concepts/verticalpodautoscaler?hl=en) for this reason.
- **It lets the pod shrink.** Kubernetes refused to shrink our Java keyword finder's pod for 24 to 55 s, until Java had given memory back ([runs](../experiments/results/2026-12-21_changing/summary.md)).
- **Then the cost does fall.** 1,000 pods cut from 2 to 1 GiB save about $3,200 a month at [AWS Fargate's US East prices](https://aws.amazon.com/fargate/pricing/) (worked out, not measured), or free about 1 TB for other pods.
- **It guards against too little memory.** The keyword finder's p99 was 5.7 ms at a heap limit of 320 MiB and 48 ms at 224 MiB ([run](../experiments/results/2026-12-18_pilot-k-keywords-java/meta.md)).
  Java's default 25% was too small in 21% of the session store's test seconds ([ML summary](../experiments/results/2027-01-01_ml-heap-need/summary.md)).
- **Using it all is risky.** Java needs memory outside the heap too, about 160 to 190 MiB in our runs, so a heap as big as the pod can get the pod killed. For the same reason the 325 MiB above is the heap alone; that pod needs roughly 500 MiB.

In one line: the ML doesn't save money by leaving memory unused. It tells us how much is really needed, so the pod can be shrunk safely and the memory given to something else.

**Q8. Does your agent shrink the pod, then?**
No. It sets the heap limit; something else resizes the pod. And freed memory helps only on servers that run out of memory before CPU.

**Q9. Is there an environmental benefit?**
Only if smaller pods mean fewer servers running. Unused memory in a running server saves almost nothing: a memory stick draws about 2.3 W even when nearly idle
([study, 2014](https://compas.cs.stonybrook.edu/~mferdman/downloads.php/SOCC14_DIMMer_A_case_for_turning_off_DIMMs_in_clouds.pdf)).

**Q10. Your formula failed its own test. What did you learn?**
Fitting old data isn't proof, which is why we test on new runs with the rules fixed first. The failure showed something we had missed: a little below the right heap limit, cleanups don't get a bit more frequent, they jump from about 16 to
about 100 a second and run without a break. The corrected formula (D-028) always leaves room for 0.15 s of garbage.

**Q11. And the corrected one failed as well?**
Yes, right in 2 of 6, this time always too high ([result](../experiments/results/2027-01-01_heapneed2/summary.md)). We had added a stricter rule for small pods because of one slow run. When we measured the same pod again, it was fast. So we had built a rule on something that didn't repeat, and we
took it out. Without it the formula is right in 22 of all 25 situations ([table](../experiments/results/2027-01-01_heap-need-corrected/summary.md)). Because we chose it on those runs, we gave it a third test on
five new situations, again with the rules written down first. It passed: right in 5 of 5, never too low ([result](../experiments/results/2027-01-01_heapneed3/summary.md)).

**Q12. If the model is no better than "same as now" with random traffic, why use ML at all?**
With a regular pattern it halves the error; with random jumps it does about as well as the simple guess, with a larger margin. How regular real traffic is over half a minute we can't say from our runs, so we report both cases. Whether the
ML beats a fixed rule in the running agent is measured in the final evaluation, not assumed.

**Q13. Did you change the rules when the result was mixed?**
No. Three rules were written down before the runs (D-030). Two hold, so we use the new model. The third doesn't, so we don't claim that it copes with new apps. We also report what the rules had left out: the comparison with "same as now" and the larger margin.

**Q14. Does it pay off to tell the program about a resize?**
It depends on the runtime. At double traffic Python answered 16% more requests, because it needs one more worker to use the third CPU. Java's session store showed no difference: with the old heap limit its cleanups used three times the CPU, but there was CPU to spare ([summary](../experiments/results/2027-01-02_pairs/summary.md)).

**Q15. Why was your Java pod killed in one test?**
Traffic doubled, both CPUs were busy, and the cleanups couldn't keep up. In 2 to 3 seconds the heap went through its soft limit to the pod's 2 GiB ([last seconds](../experiments/results/2027-01-02_pairs/killed.md)). The soft limit is only a wish to Java. The hard limit can't be changed
while Java runs, so we set it to the size the pod may grow to later. The price is this risk, and the agent's design has to deal with it.
