# Pilot: looked at after the summary, so not a test

`summary.md` holds the verdicts by the rules fixed before the runs. This page looks into the three repeats that missed and the k runs. Nothing here changes those verdicts.

## The three cells that missed the 10% rule

All three are in the session store. Every keyword finder cell repeats within 2% in all three languages, and the keyword finder is the app that would show the laptop's noise first,
because it keeps about two thirds of its CPUs busy.

**Python, memory after the increase (749 to 850 MiB, 12.6%).** The memory doesn't settle in that stretch. Pod memory (`mem_current_mib`) at some seconds, per repeat:

| Repeat | t = 99 (2 workers) | 105 (3 workers) | 120 | 140 | 160 | 180 | 199 | 205 (2 workers) | 230 | 260 | 299 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| r1b | 644 | 687 | 704 | 782 | 843 | 870 | 869 | 513 | 553 | 644 | 654 |
| r2 | 663 | 697 | 732 | 722 | 788 | 740 | 785 | 562 | 604 | 641 | 657 |
| r3 | 705 | 728 | 791 | 848 | 909 | 845 | 848 | 496 | 560 | 648 | 661 |

The same number of sessions is alive with 2 or 3 workers (600 requests/s × 60 s), but each worker keeps its own store. After `TTIN` the new worker fills its store over the next 60 s,
while the older workers' sessions expire without their memory going back to the system (Python keeps freed memory for reuse). So the pod's memory climbs through the whole stretch, and
its mean depends on how the requests happen to spread over the workers. After `TTOU` the removed worker's memory goes back at once, and the two left grow again over about 60 s.
The explanation fits these numbers, but it wasn't tested separately.

**Python, p99 after the decrease (11.68 to 13.25 ms, 12.6%, 1.57 ms).** This is the same stretch in which the two remaining workers take over the removed worker's sessions and grow
(about 500 to 660 MiB above). The median latency of that stretch repeats within 9% (0.21 ms).

**Go, CPU before the resize (0.074 to 0.085 CPUs, 13.2%).** r1 is lower than r2 and r3 for the whole stretch (median of the seconds 0.0735 against 0.0880 and 0.0860), not in a few
seconds. All three ran the same number of Go cleanups in it (one; the count went from 11 to 12). The difference is 0.011 CPUs, about 1% of one core. Its cause wasn't found.

## k of D-020: what the k runs show

The rule fitted one straight line through all 22 steps. But at heap limits of 224 MiB and below the keyword finder used its whole 2 CPUs, and its p99 went from about 5.4 to about 49 ms:

| Keyword finder, heap limit (MiB) | 1024 | 512 | 320 | 224 | 176 | 144 | 176 | 224 | 320 | 512 | 1024 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Pod CPU (CPUs, of 2) | 1.25 | 1.27 | 1.31 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 1.30 | 1.26 | 1.26 |
| p99, median of the step (ms) | 5.38 | 5.45 | 5.71 | 48.58 | 50.34 | 50.34 | 49.59 | 46.74 | 5.64 | 5.50 | 5.36 |

So at those limits ZGC ran nonstop and got only the CPU left over (about 0.6 CPUs): its CPU there shows how much it could get, not what a cleanup costs. Those six steps decide
the fit's 138.4 µs.

Without them (the steps at 320 MiB and above), a straight line of cleanup CPU against cleanups per second gives the CPU per cleanup directly:

| App | Data in use L | CPU per cleanup | Per MiB of L |
|---|---|---|---|
| Keyword finder | about 95 MiB | 5.0 ms | 53 µs |
| Session store | about 584 MiB | 12.8 ms | 22 µs |

D-020 assumes the cost per cleanup grows in proportion to L. These two don't fit that: the keyword finder costs more per MiB. A fixed part of each cleanup that doesn't grow with L
(the keyword finder runs 36 threads, the session store 25) would explain it, but two apps can't tell that apart from other differences between them.

What it means for the label: for the keyword finder (L 96 MiB, garbage 734 MiB/s, CPU left free 0.73), D-020 with k = 29.6 µs gives a heap need of 178 MiB, a limit of 197 MiB.
The k run was slow at 224 MiB, so that is too small. With 53 µs it would be 242 MiB, a limit of 269 MiB, between the slow 224 and the fast 320. That is one app and was found
afterwards. D-020 needs another look before the Java labels are made (phase 8).

## Also seen

- The keyword finder's memory decrease in Java took 28.1, 28.1 and 34.0 s to be applied. Kubernetes only lowers a memory limit once the pod uses less, and Java gives the heap back
  slowly. Every other resize was applied within 0.2 to 0.6 s.
- In the session store at AWS size, Go used 10% of its CPUs, Java 22% and Python 23% at the same 200 requests/s.
