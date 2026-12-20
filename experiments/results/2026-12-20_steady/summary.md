# Steady-load runs, 2026-12-20: summary

- **What:** 80 steady-load runs (D-025): Java, Python and Go; keyword finder (CPU-heavy) and session store (memory-heavy); 4 setups each:
  `normal` = 2 -> 3 -> 2 CPUs and GiB at the pilot's load, knob following each resize; `noknob` = the same, knob left alone (the "no change" baseline);
  `half` = `normal` at half the pilot's load; `aws` = AWS size (D-011: 0.4 -> 0.8 -> 0.4 CPUs, 1 -> 2 -> 1 GiB), knob following. 3 repeats, Python's session store 5 (D-024).
  Resizes at 160 and 320 s, 480 s measured. Lists `scripts/run/campaigns/steady-night1.txt` (60 runs, 02:31 to 13:16 IST) and `steady-half.txt`
  (20 runs, 13:19 to 16:52 IST). Run folders `2026-12-20_st-<app>-<runtime>-<setup>-r<n>`, commit 5994207.
- **Status:** 80 of 80 ok (every check passed: no second missing, speed limit 65 and charger in every measured second, pod survived). No power cut, one start.
- **Stretches:** 80 s each, from 80 s after the start or a resize (D-024): before (t 80-160, starting size), up (240-320, after the resize up),
  down (400-480, back). Each cell: the mean over the repeats of each run's mean, and in brackets the spread between repeats ((max - min) / mean).
  Made with `python3 scripts/checks/steady/summarize.py experiments/results/2026-12-20_st-*`.

## What the numbers say (looked at after the runs; nothing here was fixed beforehand)

1. **At the pilot's load, the resize up hardly changed latency.** The keyword finder used about 1.2 to 1.3 of its 2 CPUs and was never throttled
   (`cpu_throttled_ms` 0 in every second before the resize, all three runtimes), so it wasn't short of CPU. p99 after the resize up: Go 4.40 -> 4.11 ms (-7%),
   Java 5.43 -> 5.43 ms, Python 9.97 -> 10.44 ms. With a steady load the CPU used stays the same by design (same work); the resize can only shorten waiting.
2. **Knob left alone, what each runtime did by itself:** Go raised `GOMAXPROCS` 2 -> 3 within the stretch (both setups) and got the same 7% p99 gain.
   Python kept 2 workers on 3 CPUs. Java's memory stayed where it was (keyword finder 1131 -> 1133 MiB); with the knob raised it grew into the new room
   (1153 -> 2376 MiB) with no change in p99. So Java uses the extra memory only when told, and at this load gains nothing from it.
3. **The small AWS-size pod is where the resize helped:** Java's keyword finder was throttled at 0.4 CPUs (3.8 to 35.6 ms a second) and its p99 was 13.97 ms
   (spread 84%); after the resize up, 5.96 ms, no throttling. Java's session store 4.60 -> 1.97 ms. Python and Go didn't change at AWS size (Go's
   `GOMAXPROCS` stays at 2 below 2 CPUs, LOG 2026-12-16).
4. **Repeatability:** most cells repeat within a few percent. Wider: Python's session store (p99 up to 42% with the knob alone, memory up to 23%;
   D-024 already found this app varies), and latency at AWS size (Go session store p99 22%, Java up to 84% while throttled).
5. **For the study plan (CHECKLIST phase 6):** to see where a resize matters, the study needs a load at which the pod is short of CPU before the resize
   (throttled, or close to its limit), not only two thirds busy. Point 3 is the only place this happened today.

## Per setup and stretch

| Runtime | App | Setup | Runs | Stretch | CPU used | p99 ms | memory MiB |
|---|---|---|---|---|---|---|---|
| go | keywords | normal | 3 | before | 1.280 (0%) | 4.40 (1%) | 215 (0%) |
| go | keywords | normal | 3 | up | 1.302 (0%) | 4.11 (1%) | 215 (0%) |
| go | keywords | normal | 3 | down | 1.280 (0%) | 4.41 (1%) | 215 (0%) |
| go | keywords | noknob | 3 | before | 1.280 (0%) | 4.43 (1%) | 215 (0%) |
| go | keywords | noknob | 3 | up | 1.302 (0%) | 4.11 (0%) | 215 (0%) |
| go | keywords | noknob | 3 | down | 1.280 (0%) | 4.43 (1%) | 215 (0%) |
| go | keywords | half | 3 | before | 0.676 (0%) | 4.26 (1%) | 214 (0%) |
| go | keywords | half | 3 | up | 0.682 (0%) | 4.22 (0%) | 214 (0%) |
| go | keywords | half | 3 | down | 0.676 (0%) | 4.28 (1%) | 214 (0%) |
| go | keywords | aws | 3 | before | 0.253 (0%) | 4.01 (7%) | 212 (0%) |
| go | keywords | aws | 3 | up | 0.253 (1%) | 4.03 (6%) | 212 (0%) |
| go | keywords | aws | 3 | down | 0.252 (1%) | 4.00 (7%) | 212 (0%) |
| go | sessions | normal | 3 | before | 0.082 (10%) | 1.86 (6%) | 1188 (0%) |
| go | sessions | normal | 3 | up | 0.068 (1%) | 1.79 (4%) | 1189 (0%) |
| go | sessions | normal | 3 | down | 0.084 (5%) | 1.87 (5%) | 1190 (0%) |
| go | sessions | noknob | 3 | before | 0.081 (8%) | 1.84 (5%) | 1187 (0%) |
| go | sessions | noknob | 3 | up | 0.067 (1%) | 1.79 (5%) | 1188 (0%) |
| go | sessions | noknob | 3 | down | 0.080 (4%) | 1.84 (5%) | 1189 (0%) |
| go | sessions | half | 3 | before | 0.055 (2%) | 1.93 (1%) | 593 (0%) |
| go | sessions | half | 3 | up | 0.054 (3%) | 1.91 (2%) | 594 (0%) |
| go | sessions | half | 3 | down | 0.056 (3%) | 1.93 (1%) | 594 (0%) |
| go | sessions | aws | 3 | before | 0.034 (6%) | 1.81 (22%) | 393 (0%) |
| go | sessions | aws | 3 | up | 0.034 (7%) | 1.81 (22%) | 393 (0%) |
| go | sessions | aws | 3 | down | 0.034 (6%) | 1.81 (21%) | 393 (0%) |
| java | keywords | normal | 3 | before | 1.250 (3%) | 5.43 (2%) | 1153 (7%) |
| java | keywords | normal | 3 | up | 1.254 (3%) | 5.43 (3%) | 2376 (3%) |
| java | keywords | normal | 3 | down | 1.266 (2%) | 5.43 (2%) | 1161 (7%) |
| java | keywords | noknob | 3 | before | 1.239 (1%) | 5.39 (1%) | 1131 (1%) |
| java | keywords | noknob | 3 | up | 1.242 (2%) | 5.38 (0%) | 1133 (2%) |
| java | keywords | noknob | 3 | down | 1.252 (1%) | 5.41 (0%) | 1135 (2%) |
| java | keywords | half | 3 | before | 0.658 (1%) | 5.79 (1%) | 1121 (0%) |
| java | keywords | half | 3 | up | 0.656 (1%) | 5.79 (1%) | 1385 (3%) |
| java | keywords | half | 3 | down | 0.657 (1%) | 5.80 (1%) | 1123 (0%) |
| java | keywords | aws | 3 | before | 0.229 (1%) | 13.97 (84%) | 631 (5%) |
| java | keywords | aws | 3 | up | 0.218 (2%) | 5.96 (6%) | 1595 (0%) |
| java | keywords | aws | 3 | down | 0.221 (4%) | 8.79 (27%) | 626 (2%) |
| java | sessions | normal | 3 | before | 0.107 (5%) | 1.94 (4%) | 931 (3%) |
| java | sessions | normal | 3 | up | 0.104 (7%) | 1.95 (4%) | 1062 (3%) |
| java | sessions | normal | 3 | down | 0.109 (5%) | 1.95 (3%) | 934 (3%) |
| java | sessions | noknob | 3 | before | 0.108 (7%) | 1.94 (2%) | 921 (1%) |
| java | sessions | noknob | 3 | up | 0.104 (3%) | 1.93 (3%) | 922 (2%) |
| java | sessions | noknob | 3 | down | 0.106 (4%) | 1.93 (3%) | 921 (1%) |
| java | sessions | half | 3 | before | 0.070 (1%) | 2.08 (1%) | 634 (1%) |
| java | sessions | half | 3 | up | 0.066 (5%) | 2.07 (1%) | 761 (1%) |
| java | sessions | half | 3 | down | 0.070 (0%) | 2.07 (1%) | 637 (1%) |
| java | sessions | aws | 3 | before | 0.048 (3%) | 4.60 (18%) | 439 (2%) |
| java | sessions | aws | 3 | up | 0.043 (4%) | 1.97 (21%) | 540 (2%) |
| java | sessions | aws | 3 | down | 0.048 (1%) | 4.67 (35%) | 442 (2%) |
| python | keywords | normal | 3 | before | 1.186 (3%) | 9.97 (5%) | 230 (0%) |
| python | keywords | normal | 3 | up | 1.249 (3%) | 10.44 (3%) | 334 (0%) |
| python | keywords | normal | 3 | down | 1.191 (3%) | 9.86 (5%) | 230 (0%) |
| python | keywords | noknob | 3 | before | 1.201 (2%) | 10.37 (10%) | 230 (0%) |
| python | keywords | noknob | 3 | up | 1.200 (2%) | 9.99 (2%) | 230 (0%) |
| python | keywords | noknob | 3 | down | 1.199 (2%) | 10.08 (6%) | 230 (0%) |
| python | keywords | half | 3 | before | 0.606 (1%) | 11.39 (1%) | 229 (0%) |
| python | keywords | half | 3 | up | 0.628 (2%) | 11.67 (1%) | 334 (0%) |
| python | keywords | half | 3 | down | 0.607 (2%) | 11.29 (1%) | 229 (0%) |
| python | keywords | aws | 3 | before | 0.255 (2%) | 10.08 (1%) | 125 (0%) |
| python | keywords | aws | 3 | up | 0.271 (2%) | 10.83 (2%) | 229 (0%) |
| python | keywords | aws | 3 | down | 0.255 (2%) | 10.05 (1%) | 125 (0%) |
| python | sessions | normal | 5 | before | 0.260 (2%) | 10.47 (14%) | 678 (7%) |
| python | sessions | normal | 5 | up | 0.287 (5%) | 8.67 (12%) | 840 (17%) |
| python | sessions | normal | 5 | down | 0.255 (4%) | 11.74 (11%) | 701 (12%) |
| python | sessions | noknob | 5 | before | 0.259 (5%) | 11.08 (33%) | 704 (15%) |
| python | sessions | noknob | 5 | up | 0.259 (6%) | 9.63 (42%) | 716 (19%) |
| python | sessions | noknob | 5 | down | 0.255 (8%) | 12.17 (42%) | 719 (16%) |
| python | sessions | half | 5 | before | 0.156 (5%) | 2.18 (5%) | 388 (9%) |
| python | sessions | half | 5 | up | 0.177 (3%) | 2.17 (5%) | 444 (23%) |
| python | sessions | half | 5 | down | 0.157 (2%) | 2.19 (4%) | 395 (15%) |
| python | sessions | aws | 5 | before | 0.093 (1%) | 2.06 (25%) | 235 (0%) |
| python | sessions | aws | 5 | up | 0.106 (1%) | 2.07 (24%) | 282 (6%) |
| python | sessions | aws | 5 | down | 0.093 (1%) | 2.05 (25%) | 235 (0%) |
