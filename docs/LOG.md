# Log

Newest entry at the top. One entry per experiment, failure or fix. Copy the template.

```
## YYYY-MM-DD: <short title>  (<who>)
- **Goal:**
- **What we ran:** (commit, script, config)
- **Result:** (link to experiments/results/... if any)
- **Problem / failure:**
- **Workaround / fix:**
- **Next:**
```

---

## 2027-01-02: 24 high-traffic pair runs: Python gains, Java's keyword finder is killed for memory  (Claude, for Mayukh)
- **Goal:** does telling the program about a resize pay off when the pod is really short of CPU or memory (D-029)?
- **What we ran:** `scripts/run/campaigns/pairs.txt` on the laptop, 10:34 to about 13:50 IST, unattended. Judged by `scripts/checks/pairs/compare.py 2027-01-02`, as fixed before.
- **Result:** Python's keyword finder answers 16% more at double traffic when told; at 1.4 times its p99 is 1.9 ms lower, just under the 2 ms the rule asks; Java's session store shows no difference ([summary](../experiments/results/2027-01-02_pairs/summary.md)).
- **Problem / failure:** all 6 runs of Java's keyword finder at double traffic ended with the pod killed for memory, 2 to 3 s after the rise and 7 s before the resize, so this case has no verdict ([last seconds](../experiments/results/2027-01-02_pairs/killed.md), `scripts/checks/pairs/killed.py`).
  The heap ran through its 1 GiB soft limit to the pod's 2 GiB, because `-Xmx` is set to 3 GiB for the later size.
- **Workaround / fix:** none yet. It belongs to the Java agent's design (CHECKLIST, phase 7).
- **Next:** the plan for the Java agent.

## 2027-01-02: 36 varied Java runs, and the model trained with them  (Claude, for Mayukh)
- **Goal:** does a model that has seen more app settings and random traffic cope better with new ones (D-030)?
- **What we ran:** `scripts/run/campaigns/varied.txt` on the laptop, 03:05 to about 10:34 IST, all 36 ok, no failed requests. In the cloud: `scripts/dataset/build.py`, `ml/labels.py`, `ml/test_leakage.py` (672 cases, ok), `ml/compare_varied.py`, then `ml/train.py cv` and `test`.
  The old rows of the dataset and the labels didn't change.
- **Result:** rules 1 and 2 hold, rule 3 doesn't ([result](../experiments/results/2027-01-02_ml-varied/varied.md)). The new model is now in `ml/models/`.
- **Problem / failure:**
  - The model is no better than "same as now" on the new settings, and its margin there is large (269 MiB). Most of that comes from the random traffic ([table](../experiments/results/2027-01-02_ml-varied/cv.md)).
  - The charger had no power from about 08:35 to 09:26 IST. The campaign waited between two runs; no run was cut.
  - During `vr-sessions-java-lasting-r2` small commands ran on the laptop every 10 s by mistake. Its p99 is the same as the other run's of this setting (2.14 ms), so the run stays.
- **Workaround / fix:** none needed for the runs. Quick tries in cross-validation, dropped, no results kept: predicting a high value instead of the average one, and a margin as a share of the prediction. Neither gave a clear gain.
- **Next:** the plan for the Java agent.

## 2027-01-01: 36 varied Java runs prepared, not run  (Claude, for Mayukh)
- **Goal:** more kinds of behaviour for the heap need model, because it has no gain on an app it wasn't trained on (D-027).
- **What we ran:** nothing on the laptop. In the cloud: short tries of every new setting to size the rates; all 36 configs load with the run driver's own check; `scripts/dataset/build.py`, `ml/labels.py`, `ml/test_leakage.py` and
  `ml/compare_varied.py` tried in a scratch copy, with six old runs standing in for the new ones. The dataset files come out unchanged.
- **Result:** `scripts/run/make_varied.py`, list `varied.txt`, judge `ml/compare_varied.py` (D-030).
- **Next:** Mayukh picks a night. The first runs are checked by hand, above all the CPU use.

## 2027-01-01: Final numbers of the first Java ML model  (Claude, for Mayukh)
- **Goal:** train the model with the labels of the formula that passed (D-028) and test it once on the 14 test runs.
- **What we ran:** in the cloud, `ml/train.py test experiments/results/2027-01-01_ml-heap-need`, 23 s. Inputs, model and ACI step as committed before. The scores were worked out again from `test_predictions.csv` and agree; the saved model gives the same predictions.
- **Result:** under unseen changing traffic LightGBM is off by 24 MiB (simple guesses 48 to 56, linear 28). With ACI too low in 1.2% of those seconds and in 0.7% of all ([summary](../experiments/results/2027-01-01_ml-heap-need/summary.md)).
- **Problem / failure:** the model still has no gain on an app it wasn't trained on. Most of its gain is in the session store.
- **Workaround / fix:** more varied Java runs, see the entry above.
- **Next:** those runs, then the model inside the Java agent.

## 2027-01-01: Third test of the heap need formula: passed  (Claude, for Mayukh)
- **Goal:** test D-028's formula without the small-pod rule on new situations, and find out why the 0.4-CPU pod was slow in the afternoon.
- **What we ran:** `scripts/run/campaigns/heapneed3.txt` on the laptop, 19:23 to 21:52 IST, all 14 runs ok. Judged by `confirm_apps3.py`; judged again in the cloud with the same result.
- **Result:** **passed, right in 5 of 5, never too low** ([summary](../experiments/results/2027-01-01_heapneed3/summary.md)), also by the rules of the first two tests.
- **Problem / failure:** the small pod's slowdown didn't come back. With the afternoon's 90 s warmup 1 to 4% of the requests were slow at 256 MiB, with 420 s 0.2 to 0.9%. By the rule fixed beforehand that doesn't show the warmup is the reason.
- **Workaround / fix:** none; noted as a limit in D-028.
- **Next:** the ML's final numbers on the test runs, once, with these labels.

## 2027-01-01: The corrected heap need formula failed too; the small-pod rule is dropped  (Claude, for Mayukh)
- **Goal:** confirm the first version of D-028 on new situations, by rules fixed beforehand.
- **What we ran:** `scripts/run/campaigns/heapneed2.txt` on the laptop, 16:38 to 19:07 IST: 6 situations of the keyword finder, 2 rounds, all 12 runs ok. Judged by `confirm_apps2.py`. Then in the cloud `correct.py` (now all 25 situations),
  `ml/labels.py`, `ml/test_leakage.py` and `ml/train.py cv`.
- **Result:** **not confirmed, 2 of 6 right, all four misses too high** ([summary](../experiments/results/2027-01-01_heapneed2/summary.md)). Without its small-pod rule the formula is right in 22 of all 25 situations ([table](../experiments/results/2027-01-01_heap-need-corrected/summary.md)), but chosen on them.
  Labels made again; in cross-validation LightGBM is 26 MiB off under changing load, the simple guesses 44 to 47 ([table](../experiments/results/2027-01-01_ml-heap-need/cv.md)).
- **Problem / failure:** the small-pod rule came from one situation in the afternoon that didn't repeat in the evening: at 256 MiB 11 to 13% of the requests were slow, then 0.1 to 1%. The evening's run had a longer warmup (240 s, not 90) and a
  2 GiB pod; which of them matters, or whether it was chance, isn't known.
- **Workaround / fix:** rule dropped. The third test repeats the afternoon's run with a short and a long warmup.
- **Next:** the third test (`scripts/run/campaigns/heapneed3.txt`, about 2 h 30 min). The test runs of the ML wait until the formula is settled, so that they are used once more only.

## 2027-01-01: The heap need formula failed its test; cause found, formula corrected  (Claude, for Mayukh)
- **Goal:** confirm D-026's formula on new runs of the study's Java apps, by rules fixed beforehand.
- **What we ran:** `scripts/run/campaigns/heapneed.txt` on the laptop, 14:18 to 15:57 IST: 5 situations, 2 rounds, all 10 runs ok. Judged by `confirm_apps.py`. Then in the cloud `scripts/checks/java-heap-need/correct.py`,
  `ml/labels.py`, `ml/check_labels.py`, `ml/test_leakage.py` and `ml/train.py cv`.
- **Result:** **not confirmed, 2 of 5 right** ([summary](../experiments/results/2027-01-01_heapneed/summary.md)). The three misses all gave too little: 173, 196 and 230 MiB where the smallest fast limits were 208, 240 and 512.
- **Problem / failure:** (1) below a certain heap limit ZGC cleans up without a break, up to 118 times a second, and D-026's formula didn't know that. (2) In the 0.4-CPU pod one major cleanup can freeze the app for seconds.
  There p99 says little in a 45 s step: 91 and 6 ms in the two rounds of the same situation.
- **Workaround / fix:** D-028: room for at least 0.15 s of garbage, and 1% instead of 2.93% of the free CPU below 1 CPU. The second part turned out wrong, see the entry above.
- **Next:** the corrected formula's own test.

## 2026-12-31: Heap need formula fixed, first ML model for Java  (Claude, for Mayukh)
- **Goal:** right answers for the Java ML to learn (D-020 was wrong for the keyword finder), then the first model with its safety margin.
- **What we ran:** in the cloud, on data already in the repo: `scripts/checks/java-heap-need/refit.py`, `ml/labels.py`, `ml/test_leakage.py`, `ml/train.py cv`, and once, after committing every choice, `ml/train.py test`.
- **Result:** the new formula fits all 14 heap limit tests ([refit](../experiments/results/2026-12-31_heap-need-refit/summary.md), D-026). On test runs with traffic it never saw, LightGBM is off by 24 MiB, the simple
  guesses by 48 to 57; with ACI it was too low in 1.1% of the seconds ([summary](../experiments/results/2026-12-31_ml-heap-need/summary.md), D-027). No input uses the future (384 checks).
- **Problem / failure:** (1) data in use, as read once a second, lags behind by up to half a minute when cleanups are rare: up to 201 MiB too high in the session store. (2) The first set of inputs, with MiB and CPUs as such, let the model
  recognise the app: 37 MiB error in cross-validation. (3) Trained on one app and tested on the other, the model doesn't beat "same as now".
- **Workaround / fix:** (1) labels use a straight line between two readings (average error 18 to 4 MiB, [check](../experiments/results/2026-12-31_ml-heap-need/label_check.md)). (2) Only ratios, shares and times as inputs: 28 MiB ([cross-validation](../experiments/results/2026-12-31_ml-heap-need/cv.md)). (3) Open: more kinds of Java apps or settings in training.
- **Next:** the confirming run on the laptop (`scripts/run/campaigns/heapneed.txt`, about 1 h 45 min), then the model inside the Java agent.

## 2026-12-21: Changing-load runs: 90 of 90 ok, normal and AWS size  (Claude, for Mayukh)
- **Goal:** the changing-load half of the dataset (D-025), for the Java ML; Python and Go for the public dataset.
- **What we ran:** `scripts/run/make_changing.py` now also writes the AWS-size configs (`changing-<app>-<runtime>-<pattern>-aws.toml`, 18 more,
  R = the AWS-size rate of the steady runs); the normal-size configs are unchanged. `scripts/run/campaigns/changing-night1.txt`: 90 runs, 2 whole rounds
  first, then Python's session store rounds 3 to 5. Unattended (`unattended.sh`, user unit) from 02:57 to 19:09 IST; the first run was checked by hand
  (load steps within 2 ms of plan, resizes applied, 0 failed requests). Summary: `scripts/checks/changing/summarize.py`.
- **Result:** 90 of 90 ok, [summary](../experiments/results/2026-12-21_changing/summary.md). 10.9 million requests, 0 errors, 48 unanswered; 514 of 43,200
  seconds off the load plan, all at a step's first or last second. The bigger pod lowers p99 at high traffic where the pod is short of CPU; Java's memory follows the traffic.
- **Problem / failure:** one run was interrupted by a power cut at 11:20 and was repeated the same evening; the repeat (r2b) is the one in the dataset.
  When the charger came back, Ubuntu's udev rule `61-apt.rules` started `apt-daily.service` although its timer was stopped; packagekitd then held up the
  next run's start for 3 min (the wrapper waited and went on). The home Wi-Fi was down from 15:59; the last 18 runs ran without it and match the earlier
  rounds (runs don't use the network).
- **Workaround / fix:** `08-measured-runs.sh` now also masks the two apt services until reboot (62d02da).
- **Next:** the Java run plan is at 48 runs (24 steady + 24 changing, D-012 asks about 50); schema and labels (phase 8), then the ML (phase 9).

## 2026-12-20: Steady-load runs: 80 of 80 ok  (Claude, for Mayukh)
- **Goal:** the study's steady-load runs, also part of the public dataset (D-025), unattended on the laptop.
- **What we ran:** `scripts/run/campaigns/steady-night1.txt` (setups normal, noknob, aws: 60 runs, 02:31 to 13:16 IST) through `scripts/run/unattended.sh`, then
  `steady-half.txt` (20 runs, 13:19 to 16:52 IST), queued at Mayukh's request (12:10 IST) as a second user unit that waited for the first. Commit `c1f015a`/`cc02269` driver and lists.
- **Result:** 80 of 80 ok, no power cut, one start each ([summary](../experiments/results/2026-12-20_steady/summary.md)). At the pilot's load the resize up hardly changed p99
  (Go -7%, Java and Python none): the pods were never throttled. Left alone, Go used the third CPU by itself, Python kept 2 workers, Java kept its memory.
  In the AWS-size pod, Java was throttled before the resize and its p99 fell from 13.97 to 5.96 ms after.
- **Problem / failure:** none in the runs. The laptop's Remote Control session wouldn't push the results without Mayukh's own yes; asked on a card (pushed 17:30 IST).
- **Workaround / fix:** -
- **Next:** the study plan (a load at which the pod is short of CPU, CPU-only and memory-only resizes, no-resize and restart-based runs); the changing-load night
  (add AWS-size patterns first); the Java run plan up to ~50 runs.

## 2026-12-20: Changing loads built; steady-load night 1 set up for all three runtimes  (Claude, for Mayukh)
- **Goal:** start the dataset (CHECKLIST phase 8) with an unattended night on the laptop (Mayukh, 01:50 IST: untouched until 11 AM or later).
- **What we ran:** sizing from the pilot re-run (runs started 10 min 41 s apart): one 480 s run is about 11 min, so ~96 runs (steady and changing) need ~18 h, two nights.
  Built changing loads (`[[load.step]]`, D-025) and tested them locally (cloud container, wrk2 resize-agent.3, test server): 44 of 50 seconds as planned, a step's first
  second 1 to 4% short and its last 4 to 9% over ([local test](../experiments/results/2026-12-20_load-steps-local/meta.md)). `scripts/run/unattended.sh` waits for the browser to close and 2 min of mains power, restarts the campaign after a
  refusal (a power cut in the gap between runs), at most 20 times; `~/resize-agent-logs/campaigns/stop-after-run` stops a campaign between two runs.
- **Result:** Mayukh chose steady loads for all three tonight (60 runs, ~11 h, `steady-night1.txt`); changing loads (45 runs) another night (D-025).
- **Problem / failure:** -
- **Workaround / fix:** -
- **Next:** results of night 1; the study plan (phase 6), which may add CPU-only and memory-only resizes; the Java run plan up to ~50 runs; the changing-load night.

## 2026-12-18: Pilot re-run of the session store: Go fixed, Python still misses 2 checks  (Claude, for Mayukh)
- **Goal:** fix the pilot's 3 misses (Mayukh, 19:19 IST: fix them rather than skip them), D-024. Two changes fixed before the re-run in `scripts/checks/pilot/rerun.py` (`f367d9a`):
  each size held 160 s and measured from 80 s after a resize; CPU also repeats within 0.02 CPUs.
- **What we ran:** `scripts/run/campaigns/pilot-rerun.txt` from 19:22 IST, unattended. **Power cut at 20:14 IST** during pilot2-sessions-python-r3 (36 of 480 measured seconds on
  battery: the new charger check failed it, and the next run refused to start). Mayukh shut the laptop down at about 20:48 and booted it at 21:20, ran `08-measured-runs.sh` and
  restarted Remote Control. Checked after the boot: node Ready, all system pods running, pods resolve pypi.org. `pilot-rerun-redo.txt` ran go-r3 and python-r3b, 21:23 to 21:44.
  `rerun.py` replaces a run made on battery by its redo, added at 20:20 before any redo ran (`1b94be0`). Results pushed in `1f952f7`.
- **Result** ([re-run summary](../experiments/results/2026-12-18_pilot/rerun.md)): all 6 runs ok. Go 12 of 12. Python 10 of 12: its first two misses now repeat (memory after the
  increase 6.6%, p99 after the decrease 5.1%), but p99 before the resize (11.7%, 1.46 ms) and CPU after the increase (17.1%: 0.250, 0.298, 0.281 CPUs) didn't. In r1 the CPU was
  about 15% lower through the whole of that stretch, and its memory fell by about 170 MiB in the middle of it, as if Python handed memory back at that moment.
- **Next:** Mayukh chose (21:58 IST) to go to the dataset, with the spread written down and 5 repeats of each Python session store setup (D-024).

## 2026-12-18: Pilot results: the keyword finder repeats within 2%, three session store cells miss  (Claude, for Mayukh)
- **Goal:** CHECKLIST phase 5: do repeated runs agree within 10%, do the "AWS-size" rates hold, and does D-020's k hold for the study's Java apps. Rules fixed before any pilot run
  (`scripts/checks/pilot/summarize.py`, at `39e526f`).
- **What we ran:** the pilot campaign on the laptop, 15:08 to 19:03 IST (`scripts/run/campaigns/pilot.txt`, then `pilot-redo.txt`), unattended; runs pushed in `e88dbfd`.
  Summary made in the cloud machine: `python3 scripts/checks/pilot/summarize.py 2026-12-18`.
- **Result** ([summary](../experiments/results/2026-12-18_pilot/summary.md), [looked at afterwards](../experiments/results/2026-12-18_pilot/after_the_run.md)):
  - Repeatability: **"not yet" by the rule**, 69 of 72 checks within 10%. Every keyword finder cell within 2% in all three languages; Java's session store within 7.8%. Misses, all in
    the session store: Python memory after the increase (12.6%), Python p99 after the decrease (12.6%, 1.57 ms), Go CPU before the resize (13.2%, 0.011 CPUs). In Python the
    memory climbs through the whole stretch after a worker is added, while the new worker fills its own store. No run that was needed failed.
  - "AWS-size" rates: **confirmed**, keyword finder 63% (Java), 64% (Python), 64% (Go) of its CPUs busy.
  - k: **outside the 15% allowed** (fit 138.4 µs against 29.6). The fit is decided by the keyword finder's steps at 224 MiB and below, where ZGC ran nonstop, the pod used its whole
    2 CPUs and p99 went from 5.4 to about 49 ms. At the other steps, 53 µs per MiB (keyword finder) and 22 µs (session store). D-020 would give the keyword finder a 197 MiB limit,
    where it is slow.
  - Seen too: Java's memory decrease in the keyword finder took 28 to 34 s to be applied; every other resize 0.2 to 0.6 s.
- **Next:** go / no-go in D-024 (proposed: go to the dataset, the three spreads written down as limits); D-020 looked at again before the labels are made (CHECKLIST phase 8).

## 2026-12-18: Cores set aside for test pods; run hygiene checked by the driver; pilot armed  (Claude, for Mayukh)
- **Goal:** the two decisions before the pilot (CHECKLIST phases 3 and 5): which cores the test pods use, and a run hygiene list. Plan agreed with Mayukh on a card (15:00 IST).
- **What we ran:** read-only checks through Remote Control before and after Mayukh ran the root commands of `scripts/cluster/08-measured-runs.sh` by hand (15:00 IST).
- **Result:** CPUs n and n+1 are twin threads for n = 0, 2, ..., 14 (8 and 10 allow 5.2 GHz, the rest 5.0); 16 to 23 are single efficiency cores (3.7 GHz). After the commands: speed limit 65;
  `system.slice`, `user.slice`, `init.scope` and the burstable and best-effort pod groups on CPUs 8-23 (Firefox too); apt timers inactive; snaps held for 24 h. CPUs 0 to 7 were 99.4 to 100% idle
  over 5 s. All 12 cluster pods running; their restarts were from the laptop's boot at 14:52 IST. Charger on, power profile `performance`, no automatic suspend on the charger.
- **Built:** the run driver's hygiene checks (D-023), `scripts/run/campaign.py` with `scripts/run/campaigns/pilot.txt`, the pilot and k configs, and `scripts/checks/pilot/summarize.py`
  with the pilot's three rules fixed before any pilot run (at `39e526f`).
- **Seen while testing the summary script on the smoke runs** (not pilot data, 3 points per app): the Java cleanup threads' CPU rose more steeply with data in use × cleanups per second than
  D-020's k suggests, possibly because part of a cleanup's cost doesn't grow with the data in use. The k runs, with 11 steps per app, are there to measure it properly.
- **Next:** the pilot campaign (about 3.5 h), started by itself once Firefox is closed.

## 2026-12-18: Pilot day: DNS after a network switch, power cuts, and a driver bug  (Claude, for Mayukh)
- **Goal:** keep the pilot campaign (started 15:08 IST, `scripts/run/campaigns/pilot.txt`) running unattended and its data clean.
- **Problem 1, DNS:** the home Wi-Fi went down and the laptop moved to a phone hotspot after it booted. CoreDNS kept the old router (192.168.29.1) as its upstream, so the Python pods'
  `pip install` couldn't resolve pypi.org: keywords-python-r1, sessions-python-r1 and keywords-python-r2 failed before their load started (each waited out the 10-minute Ready timeout).
  Java and Go download nothing, so they ran normally. **Fix:** `kubectl -n kube-system rollout restart deployment coredns` in the 60 s rest between two runs (Mayukh approved on a card,
  16:27 IST); then the Python pod template keeps its wheels in `/var/cache/resize-agent/python-wheels` (`dd226b5`): only the first run downloads, later runs install with no internet, the
  hashes are checked either way (tested in the real image: download, cache, and no network at all). The three runs are redone (`pilot-redo.txt`, `r1b`, `r2b`).
- **Problem 2, power cuts:** the mains power went off at about 16:54 IST and again at 16:59, each time for a minute or two. The driver refused to start a run on battery, as D-023 asks, so the
  campaign stopped by itself. But keywords-java-r3 was measuring at the first cut: its last minutes ran on battery (status ok, clock and temperature unchanged). It is kept and set aside in
  `scripts/checks/pilot/summarize.py`, decided from the power alone, and redone as `r3b`. **Fix:** the laptop sampler now records `on_charger` every second, and a run with any measured
  second on battery fails its checks (`c8b416d`). The rest of the list waits for 2 minutes of unbroken mains power before it starts again.
- **Problem 3, a driver bug:** keywords-python-r1b crashed at t = 213 s with "sleep length must be non-negative". The wait before an event computed `min(0.05, event time - now)`, which goes
  negative if the event's time passes between the loop check and that line. **Fix:** `max(0, ...)` (`6c63a78`). The run is kept, set aside, and redone as `r1c`.
- **Next:** the pilot summary once every run is in.


## 2026-12-18: Held-out mixed app written: a product search with a result cache  (Claude, for Mayukh)
- **Goal:** the mixed CPU + memory app of D-005 (CHECKLIST phase 4): written and checked to run, nothing more.
- **What we ran:** the app in Java, Python and Go (`apps/`, D-022) at `c54f362`, through the pod templates with Docker on the pinned images, in the cloud machine; `apps/compare.py search 1000`.
- **Result:** [1000 of 1000 same answers](../experiments/results/2026-12-18_search-same-answers/meta.md), hits included; cached answers expire after `ttl_s`. No per-second numbers looked at (held out).
- **Design note:** with 100,000 different searches the first try had almost no repeats (a cache that never hits). `queries` was set to 10,000 from the arithmetic of the popularity draw alone
  (expected hits about 17% to 72% from 50 to 500 requests/s), not from a run.
- **Also:** `Search.java` and `search.go` are now in every Java and Go config's file list, because the apps are built from all their files (Python imports only the app it runs, but lists it too).
- **Laptop tries** (Claude via Remote Control, 01:44 to 01:56 IST, at `678464c`, `--try`, speed limit 100; folders in `~/resize-agent-logs/tries/`, not in git): `smoke-search-{java,python,go}`
  all status ok, no check failed, 0 failed or unanswered requests, no OOM kill, every knob change read back as asked, wrk2 `resize-agent.3`. Only these pass/fail results were looked at (held out).
- **Next:** nothing more on this app until the final evaluation (phase 10). Next for the project: the pilot (phase 5).

## 2026-12-18: Measured smoke runs confirm the keyword finder's rates  (Mayukh)
- **Goal:** check, in measured runs, that the rates set from the laptop tries keep about two thirds of the starting pod's CPUs busy (CHECKLIST phase 4).
- **What we ran:** Mayukh, in his own terminal at commit `5279d22`, speed limit 65, Firefox closed, 01:07 to 01:28 IST: `scripts/run/run.py` with the six normal-size
  `scripts/run/configs/smoke-*.toml` (2 → 3 → 2 CPUs, 2 → 3 → 2 GiB; 30 s warmup, 150 s measured). wrk2 rebuilt just before: `resize-agent.3`.
- **Result:** all six status ok, every check passed, 0 failed requests. Keyword finder, CPU used in the first 50 s at 2 CPUs: Java 63% ([run](../experiments/results/2026-12-18_smoke-keywords-java/meta.md), 335 requests/s),
  Python 60% ([run](../experiments/results/2026-12-18_smoke-keywords-python/meta.md), 165), Go 64% ([run](../experiments/results/2026-12-18_smoke-keywords-go/meta.md), 535). So the rates hold. The session store needs little CPU, as designed
  (3 to 11%); its memory follows the data in use ([Java](../experiments/results/2026-12-18_smoke-sessions-java/meta.md), [Python](../experiments/results/2026-12-18_smoke-sessions-python/meta.md), [Go](../experiments/results/2026-12-18_smoke-sessions-go/meta.md)).
- **Seen:** the Java keyword finder's shrink to 2 CPUs / 2 GiB waited 39.0 s (asked at t = 100.4 s, applied at 139.4 s), with three "cannot decrease memory limits" refusals: the same as in the
  driver test (37.9 s). No other run waited. Go's GOMAXPROCS followed 2 → 3 → 2 by itself.
- **Note:** the monitoring pods, Grafana included, were running (the browser was closed). The "AWS-size" rates are still from the tries only.
- **Next:** the held-out mixed app; then the pilot (phase 5), which needs the core placement decision and the run hygiene list first.

## 2026-12-17: Test apps written; Gunicorn's slow first worker was our load generator  (Claude, for Mayukh)
- **Goal:** the study's test apps (CHECKLIST phase 4): a CPU-heavy and a memory-heavy app in Java, Python and Go, run by the run driver. Plan agreed with Mayukh before building;
  Mayukh chose the usual web stacks (Spring Boot, Flask on Gunicorn, Go's standard library). Also find why Gunicorn's first worker was slow (entry below).
- **What we ran:** all in the cloud machine of the Claude thread, not the laptop. (1) `scripts/checks/gunicorn-wait/run.sh` at `3d9bc7f`: one Gunicorn worker under wrk2 with and without the
  new patch 0004, plus `strace` of the worker. (2) The three pod templates through Docker on the pinned images, then `apps/compare.py` with 1000 requests per app at `330baac`.
- **Result:**
  - **Apps** in `apps/` ([README](../apps/README.md), D-021): a keyword finder (`/keywords`) and a session store (`/sessions`), each the same in all three languages.
    [Same answers](../experiments/results/2026-12-17_test-apps-same-answers/meta.md): 1000 of 1000 for each app. The jar built in the Maven image is byte for byte the one built outside it.
  - **Gunicorn** ([check](../experiments/results/2026-12-17_gunicorn-wait/meta.md)): with the old wrk2, one worker answered in 132 ms (median, from sending), and the worker added by `TTIN` in 128 ms when it got a
    fresh load; with patch 0004, 9.2, 8.2 and 8.6 ms in the three phases. The `strace` shows the worker waiting up to 146 ms to read a request.
- **Problem / failure:** Gunicorn's `sync` worker closes the connection after every answer. wrk2 opened the next connection at once but sent on it only when the request was due (6 connections at
  30 requests/s: up to 200 ms later). The worker takes that connection and waits for its request, while requests already due queue behind it. A second worker breaks the queue up, which is why
  the `TTIN` workers looked fast in the driver test. Gunicorn wasn't at fault, and the first worker wasn't special.
- **Workaround / fix:** wrk2 patch 0004: after the server closes a connection, open the next one only when its request is due, as a proxy in front of Gunicorn would (D-017). Java and Go keep
  connections open, so their runs are unchanged. Rejected: an nginx in each Python pod (a second program in the pod we measure), Gunicorn's `gthread` workers (they also wait on a new
  connection, and a kept-open connection stays on one worker, which defeats `TTIN`).
- **Also:** the cloud machine re-signs HTTPS, so its build containers needed its certificate; the laptop doesn't. A rough look on the cloud machine (not saved, not the laptop) put the keyword
  finder's CPU per request lowest in Go and highest in Python, so each runtime gets its own rate; the smoke configs' rates are guesses from it.
- **Laptop tries** (Claude via Remote Control, `--try` at speed 65; folders in `~/resize-agent-logs/tries/`, not in git): the six normal-size tries on 2026-12-17 at `84c96d1` (23:35 to 00:00 IST),
  the six "AWS-size" ones on 2026-12-18 at `a37351d` (00:32 to 00:53). Mayukh paused the work for the night in between; the AWS-size try that had just started was stopped by hand and ran again later.
  - All twelve ended with status ok: no FAIL, no OOM kill, no failed or unanswered request, wrk2 kept its rate, speed limit 65 in every second. Every knob change was read back as asked.
  - The jar and the Go binary had the same SHA-256 as in the cloud check, so the build is repeatable across machines. Only the first build downloads (Java under a minute); later builds take seconds.
  - **Java memory decrease waited again** (keywords, AWS size): Kubernetes refused the shrink to 1 GiB while the pod used more, retried every 15 s or so, and let it through only once ZGC had given
    memory back after its 10 s delay. The CPU decrease in the same request waited with it. As in the driver test above; it is a finding for the study (phase 6) and a rule for the agent (phase 7).
  - **Java at 0.4 CPUs is throttled** in short bursts though it uses about half its CPU on average, and its p99 is far higher than at the normal size. Python and Go hardly at all. Expect it on AWS.
  - **Go at AWS size** keeps `GOMAXPROCS` at 2 for both 0.4 and 0.8 CPUs (Go's lower bound, D-015), so only the memory limit changes there.
  - The session store's data in use was still rising in the first 50 s (it takes `ttl_s` = 60 s to fill), so its first window isn't steady.
  - wrk2 on the laptop shows the old label `resize-agent.2`: it was built just before the label commit, with patch 0004's code. Rebuild before measured runs (CHECKLIST).
- **Rates:** the keyword finder's rates in the smoke configs now keep about two thirds of the starting pod's CPUs busy, worked out from each try's CPU per request (normal size: Java 335, Python 165,
  Go 535 requests/s; AWS size: 55, 35, 100). The session store's rates stay (they set its data in use).
- **Next:** confirm the rates in measured runs; re-measure D-020's k on these apps during the pilot (they hold many small objects, the check app 1 KiB arrays). Then the held-out mixed app (second PR).

## 2026-12-17: Run driver built; three measured test runs pass every check  (Mayukh)
- **Goal:** one command that does a whole run from one config file, the same for all three runtimes (CHECKLIST phase 3), so the dataset runs are all made the same way.
  Plan agreed with Mayukh before building: config fields, the per-second CSV's columns, and which earlier scripts are reused.
- **What we ran:** first short tries by Claude (`--try`, speed limit 100, 21:59 to 22:14; folders in `~/resize-agent-logs/tries/`, not in git), then the measured test runs, started by
  Mayukh in their own terminal with Firefox closed: `scripts/run/run.py` with `scripts/run/configs/driver-test-{java,python,go}.toml` at commit `af08f5a`, speed limit 65, 22:41 to 22:54.
  Each: 30 s warmup, 150 s measured, at t = 50 s one resize up with a knob change, at t = 100 s one back down. The apps are those of the earlier checks, not the study's test apps.
- **Result:** [Java](../experiments/results/2026-12-17_driver-test-java/meta.md), [Python](../experiments/results/2026-12-17_driver-test-python/meta.md),
  [Go](../experiments/results/2026-12-17_driver-test-go/meta.md): status ok, every check passed in all three. 150 of 150 measured seconds from every sampler and from wrk2, cgroup samples
  at most 0.4 ms late, speed limit 65 in every second, no failed or unanswered request, no OOM kill. Every knob change was read back as asked. Resizes up reached the kernel at the driver's first
  look, within 0.1 s of asking (it looks every 0.1 s), in all three runs, and so did the shrinks of Python and Go.
- **Reused:** `scripts/loadgen/load.sh`, `cgroup_sampler.py`, the GC CPU reader (moved from `scripts/checks/java-heap-need/` to `scripts/monitoring/gc_cpu.py`) and the GC log reader (moved out of the
  heap need `summarize.py` into `scripts/monitoring/zgc_log.py`; `summarize.py` gives exactly the same summary as before on the first heap need run's data).
- **Problem / failure:** (1) A try stopped on purpose after 40 s left its pod behind: the stop also closed the terminal's output, and the driver's next message to the screen ended the clean-up.
  Fixed: messages to a closed screen are skipped (run.log still gets them), a closed terminal counts as a stop, and a second stop is ignored during the few seconds of clean-up. The repeat test removed the pod.
  (2) Kubernetes keeps its events' times only to the whole second; the kubelet's resize events are put at the end of their second.
- **Seen in the measured runs** (the same as in the tries):
  - **Java, memory decrease:** asked at t = 100.5 s (after the heap limit was lowered from 2304 to 1024 MiB at t = 100.4), it reached the kernel only at t = 138.4: **37.9 s later**.
    The kubelet refused it twice ("cannot decrease memory limits", reported use 2383 and then 2431 MiB, above the new 2048). The pod's memory stayed at about 2431 MiB until t = 120 and was
    below 2048 MiB from t = 124, about when the kubelet's second try still read 2431, so that reading was older. The CPU decrease asked in the same patch waited with it, 37.9 s at 3 CPUs.
    For the agent (phase 7): shrink CPU in its own patch, and expect a memory decrease to wait for the runtime to give memory back and for the kubelet's next try.
  - **Python, first worker:** with Gunicorn's first worker, a request's answer came 131 ms after it was sent (median); with the workers added later by `TTIN`, 10.6 ms, also after the first
    worker was removed and only one new worker was left. The pod's CPU use was the same in all three phases (0.31 CPUs), so the first worker wasn't working more, it was waiting. Not explained
    yet; it would distort every Python run (new CHECKLIST step). First run of wrk2 against Gunicorn (D-017): otherwise no problem, 0 failed requests.
  - **Go:** GOMAXPROCS followed the CPU limit by itself, 0.90 s after the new limit appeared in the pod on the way up (2 to 4) and 0.24 s on the way down, as in D-015. The memory limit changed through the app's hook in the same second.
  - The Go check app prints its per-second rows on its own ticker, not on the full second, so its `app_*` values can be up to a second later than the row's time. The study's Go apps must print on the full second.
- **Next:** the run driver is ready for the pilot (CHECKLIST phase 5) once the study's test apps exist (phase 4). Before Python runs: find the cause of the slow first worker.

## 2026-12-17: Heap need decided: the variant with the CPU left free passes  (Mayukh)
- **Goal:** settle the heap need formula fairly after the near miss below. Mayukh preferred formula 2, which had passed the first run; formula 3 was steadier. So all candidates were tested head to head.
- **What we ran:** `scripts/checks/java-heap-need/decide.sh` at commit `67bd5d8`, 19:56 to 21:26, speed limit 65, started by Mayukh in their own terminal. Three candidates with their numbers fixed in
  `decide.py` before the run: formula 2 (x = 1.8%), formula 3 (x = 1.25%), the variant with the CPU left free (x = 3.5%), all with k = 29.6 µs per MiB. Four new versions: 375 MiB of data;
  1.75 MiB of garbage per request; 1.75 CPUs; 400 MiB of data with 1.25 MiB of garbage and 1.75 CPUs. New second rule: the answer, worked out at each limit separately, may change by at most 25%.
- **Result:** [summary](../experiments/results/2026-12-17_java-heap-need-decide/summary.md). Sweet spots 704, 640, 640 and 1152 MiB. **Only the variant passed** (right and steady for all four): D-020. Formula 3 was too high for the 1.75 MiB
  version (840 MiB where 800 was allowed) and too low for the mixed one (998 MiB, slow up to 1024). Formula 2 was steady for none (for example 713 to 1,402 MiB) and right for two.
  No failed request.
- **Problem / failure:** in a short check before the run, a version with 2.5 MiB of garbage per request crashed its pod. The reason wasn't recorded; probably out of memory, since the heap may
  grow to `-Xmx2g` in a 2 GiB pod. It was replaced by 1.75 MiB, whose pod used at most 1,653 MiB in the run.
- **Limits:** the variant was found after the confirmation run and has passed one run. See D-020.
- **Next:** a rule for when the app leaves almost no CPU free; then the measurement pipeline and the dataset (labels by D-020).

## 2026-12-17: Formula 3 not confirmed, by less than 1%  (Mayukh)
- **Goal:** confirm formula 3 from the run below on app versions it wasn't found on, with k = 29.6 µs per MiB and x = 1.15% fixed in `confirm.py` before the run.
- **What we ran:** `scripts/checks/java-heap-need/confirm.sh` at commit `167f67e`, 16:10 to 17:41, speed limit 65, started by Mayukh in their own terminal with Firefox closed. Versions: 450 MiB of
  data; 1.5 MiB of garbage per request; 450 MiB of data with 1.5 CPUs; and the first version again. Seven limits each, two rounds.
- **Result:** **not confirmed** ([summary](../experiments/results/2026-12-17_java-heap-need-confirm/summary.md), [both runs together](../experiments/results/2026-12-17_java-heap-need-confirm/after_the_run.md)). Sweet spots 1024, 640, 896 and 576 MiB. Formula 3 was right for the 450 MiB version
  (982 MiB) and the first version (658), and too high for the other two: 805 MiB where 800 was allowed, 1127 where 1120 was. Both misses mean too much memory, not too little.
  The first version's sweet spot repeated exactly (576 MiB, slow at 512), so the open Firefox tab in the first run made no difference. No failed request.
- **Problem / failure:** (1) A version with 1 CPU was planned. In two short tries at speed 65 (8 and then 3 reads per request) it was slow even at 1536 MiB (p99 15.6 and 12.4 ms), so its sweet
  spot couldn't be measured; it was replaced by 450 MiB with 1.5 CPUs. The 450 MiB with 1.5 CPUs version also needed fewer reads (4 instead of 6: p99 16.5 ms at 1536 MiB with 6).
  (2) A look at the data with a scratch script ran `summarize.py` on the confirmation folder, which overwrote its `summary.md`. Restored by running `confirm.py` again; it matches what the run printed.
- **Workaround / fix:** looked at after the run, so not a test: the shape of formula 3 is right for all 8 versions of both runs with x = 1.17 to 1.34% (1.15 was just below that range). A variant that
  counts only the CPU the app leaves over fits all 8 with x = 3.08 to 3.98%, a slightly wider range.
- **Limits:** the sweet spots are only known to the nearest limit tried (64 to 128 MiB apart). One test app, one load, one laptop.
- **Next:** Mayukh decides how to go on (adopt formula 3 with x from all 8 versions, or another run), then D-020.

## 2026-12-17: Which formula gives Java's heap need? A fixed cleanup interval fails  (Mayukh)
- **Goal:** a definition of "peak heap need" for the ML that doesn't follow the heap limit in force (D-019). It should find the sweet spot: the smallest limit as fast as a large one.
- **What we ran:** `scripts/checks/java-heap-need/run.sh` at commit `996be16`, 14:23 to 15:54, speed limit 65, started by Mayukh in their own terminal. Four versions of the test app at 600 requests/s:
  as on 2026-12-16 (300 MiB of data, 1 MiB of garbage per request, 2 CPUs), 600 MiB of data, 2 MiB of garbage, 1.5 CPUs. Seven heap limits each, two rounds with new pods, the second in the
  opposite order. The rule for "right" and how the one number of each formula is chosen were committed before the run.
- **Result:** [summary](../experiments/results/2026-12-17_java-heap-need/summary.md), [after the run](../experiments/results/2026-12-17_java-heap-need/after_the_run.md); the main numbers are in [RESULTS.md](RESULTS.md). Real sweet spots: 576, 1216, 896 and 768 MiB.
  Formula 1 (data in use + T seconds of garbage): no T fits both versions it was chosen on. Formula 2 (time between cleanups from the measured CPU per cleanup): right for all four by the rule.
  No failed request, 600 requests/s in every minute.
- **Problem / failure:** (1) Formula 2 passed, but its answer grows with the limit in force (594 MiB measured at 512, 1,294 at 1536 for the first version), the same flaw as the highest heap use.
  The median over all limits only happened to land right. Cause: the cleanup threads also use a little CPU between cleanups, which made the measured CPU per cleanup grow from about 10 to 50 ms.
  (2) Before the run, a 3-minute check at speed 65 showed 1.5 CPUs overloaded at every heap size (p99 65 ms at 1536 MiB), and the double garbage using less CPU than the first version.
  (3) Firefox was open during the whole run with one Claude tab; the first version's numbers matched 2026-12-16 within 0.3% CPU and 0.07 ms p99 at 768 and 1536 MiB.
  (4) The first short try of the evaluation found two bugs: Java writes ordinary cleanups with a small `y:`, and its "Allocated" count includes objects it copies, which made the garbage rate up to 30% too high.
- **Workaround / fix:** (1) After the run: one cleanup costs about 29.6 µs of CPU per MiB of data in use, almost the same in all four versions (27 to 31). Formula 3, data in use ×
  (1 + garbage rate × k ÷ (x × CPUs)), uses only numbers that don't depend on the limit; with x = 1.15% it is right for all four and moves only a few % between limits. Found on the same data,
  so it needs a confirmation run. With the selection method fixed before the run (middle of what fits the first two versions, 1.39%) it would have just missed the 1.5-CPU version.
  (2) The 1.5-CPU version does 6 reads per request instead of 8, the 2 MiB version 4 instead of 3 (committed before the run, `996be16`). (3) Left open, so both halves had the same conditions.
  (4) Fixed before the run: garbage is now measured only between cleanups, about 635 MiB/s at every limit.
- **Limits:** one test app, one load, one laptop. k depends on the processor and JDK.
- **Next:** confirmation run of formula 3 on three versions it hasn't seen, with k and x fixed beforehand. Then the DECISIONS entry (D-020).

## 2026-12-16: The Java heap limit changes memory and p99 latency under load  (Mayukh)
- **Goal:** the first go / no-go (D-006): under load, does `SoftMaxHeapSize` change p99 latency or memory by more than the variation between rounds?
- **What we ran:** `scripts/checks/java-knob-load/run.sh` at commit `acf0141`, 62 minutes, processor speed limit 65. Four rounds, each with a new pod (2 CPU / 2 GiB, JDK 25, ZGC). In each round the limit was
  set live to 512, 768, 1024 and 1536 MiB, in a different order. At each value 80 s to settle, then 60 s measured at 300 and 60 s at 600 requests/s (wrk2, 50 connections).
- **Result:** **go** (D-019). [Summary](../experiments/results/2026-12-16_java-knob-under-load/summary.md); the main numbers are in [RESULTS.md](RESULTS.md). 512 against 1536 MiB: about 970 MiB less memory at both loads; p99 8.05 against 3.95 ms at
  600 requests/s, no difference at 300. No failed request, no throttling at 300 requests/s.
- **Problem / failure:** nothing failed in the run. Short tries before it (not recorded) changed the plan in two ways: at a light load p99 was the same at 512 and 1536 MiB, and after lowering the limit
  the pod's memory needed about 70 s to come down, longer than the settling time we had planned.
- **Workaround / fix:** two loads instead of one, chosen by how much CPU they use (about one third and two thirds of the pod) and not by their p99, and 80 s of settling. `percentile` in
  `scripts/loadgen/per_second.py` failed for 99.9; fixed. The table that explains the p99 was added to the summary after the run; the rule and its numbers didn't change.
- **Limits:** one small test app with 300 MiB of live data, one pod size, `ZUncommitDelay=10`.
- **Next:** decide what "peak heap need" means for the ML, because the highest heap use simply follows the limit (D-019). Then the rest of phase 2 and the measurement pipeline.

## 2026-12-16: Processor speed limit chosen: 65%  (Mayukh)
- **Goal:** find the highest processor speed limit at which a busy pod's speed doesn't depend on what else runs (found as a noise source in the wrk2 check below).
- **What we ran:** `scripts/checks/cpu-speed/run.sh` with `sudo bash scripts/cluster/07-speed-limit-test.sh` next to it: a short pass over 85, 80, 75, 70, 65 and 60 (commit `64bba67`), then
  10 minutes each on 70 and 65 (`9a5408c`). A pod with 4 busy CPUs, alone, next to wrk2 (1,000 requests/s), and next to wrk2 and 8 more busy CPUs. Every pod on its own cores.
- **Result:** **65%** (D-018). [Short pass](../experiments/results/2026-12-16_cpu-speed-limit-short/summary.md), [long test](../experiments/results/2026-12-16_cpu-speed-limit/summary.md); all values side by side in [RESULTS.md](RESULTS.md).
  In the long test's worst case the pod did 1.8% less work at 70 and 0.3% less at 65. Hottest: 59 °C.
- **Problem / failure:** (1) The plan was 85, 80, 75 and 70 only. A quick try showed the clock falling to 3.4 GHz with 12 busy CPUs, so none of them might have passed. (2) The first summary of the
  short pass called 65 a FAIL: the pod seemed 3% slower alone than next to wrk2. The pod prints its work a fraction of a second after the full second, so the last second of each phase
  already contained the switch to the next one.
- **Workaround / fix:** (1) 65 and 60 added before the run. (2) The summary now leaves out the last second of each phase, and the short pass was worked out again from the same
  data. Its `run.log` still shows the first version. The long test ran after the fix.
- **Limits:** up to 12 busy CPUs. That a power limit is behind it is a guess from the low temperature.
- **Next:** the knob check under load, at 65%: does `SoftMaxHeapSize` change p99 latency or memory?

## 2026-12-16: wrk2 holds its rate and times it right; turbo is a noise source  (Mayukh)
- **Goal:** get a load generator we can trust (D-017): does it send at the rate we ask for, does it report the right latency, and does it take CPU from the pod we measure?
- **What we ran:** `scripts/loadgen/build.sh`, then `scripts/checks/loadgen/run.sh` at commits `30e69ab` and `4993262`, both with the processor speed capped at 70%
  (`max_perf_pct`), and its busy-pod part once more at normal speed (`c7084ad`). Firefox closed, on the charger.
- **Result:** [first run](../experiments/results/2026-12-16_loadgen-wrk2/summary.md): 7 of 8 checks pass. [Second run](../experiments/results/2026-12-16_loadgen-wrk2-2/summary.md): 8 of 8.
  [Busy pod at normal speed](../experiments/results/2026-12-16_loadgen-wrk2-full-speed/summary.md): 1 of 2.

  | | First run | Second run |
  |---|---|---|
  | Rate at the server, 100 to 5,000 requests/s: largest difference | 0.03% | under 0.01% |
  | p99 after a 1 s freeze (by hand: 700 ms) | 705 to 706 ms | 705 to 707 ms |
  | The same without wrk2's correction | 0.5 to 0.9 ms | 0.7 to 0.9 ms |
  | Longest gap between two requests at 100 requests/s: official wrk2, ours | 56.7 ms, 11.8 ms | 56.7 ms, 11.6 ms |

  | Busy pod (4 CPUs) next to 1,000 requests/s | Work | CPU time | Clock |
  |---|---|---|---|
  | Normal speed | 5.4% less | the same | 4.66 to 4.33 GHz |
  | Speed capped at 70% (second run) | 0.09% less | the same | 3.59 to 3.57 GHz |

- **Problem / failure:** (1) wrk2 crashed at start with a Lua error, the official version too. (2) In the first run the request log had 4 requests fewer than the server
  counted, at 5,000 requests/s. (3) The busy pod did about 5% less work with the load running, over the 2% agreed beforehand, although it lost no CPU time. Moving wrk2 and the
  test server to the efficiency cores didn't help; even a small program that only woke up 1,000 times a second cost the pod 1 to 2% (tries by hand, not recorded).
  (4) The speed limit was changed in the middle of a run, so that run was thrown away.
- **Workaround / fix:** (1) an old helper in wrk2 stores a name one character too short, which current linkers no longer forgive; patch `0000`. (2) They were sent in the last
  millisecond, after the official end; the log now includes them, and the whole check was run again. (3) The loss disappears when the speed is capped, so it comes from turbo:
  the more cores are awake, the lower the clock. Measured runs need a cap. At 70% the pod does 22% less work than at full speed, the price for a steady clock.
  (4) The check now stops with an error if the limit changes while it runs.
- **Limits:** one tiny server that answers at once; no real app yet. The load in the busy-pod test is wrk2 plus the test server, not wrk2 alone. 70% was a first guess, only tried with
  4 busy CPUs.
- **Next:** choose the speed limit for measured runs, then the knob check under load: does `SoftMaxHeapSize` change p99 latency or memory?

## 2026-12-16: Monitoring gives one correct sample per second  (Mayukh)
- **Goal:** install the monitoring stack (D-016) and prove that it delivers real 1 s data: a fresh reading every second, and the same
  numbers as the kernel's own cgroup files.
- **What we ran:** `kubectl apply -k manifests/monitoring`, then `scripts/checks/monitoring/run.sh` twice, at commits `df456fa` and
  `9f0440f`. It loads a test pod (the Go program of the previous check) for 10 minutes, resizes it 4 times between 1 CPU / 1 GiB and
  2 CPUs / 2 GiB, and compares what Prometheus stored with `cgroup_sampler.py`.
- **Result:** [first run](../experiments/results/2026-12-16_monitoring-accuracy/summary.md): 8 of 9 checks pass. [Second run](../experiments/results/2026-12-16_monitoring-accuracy-2/summary.md): 9 of 9.

  | | First run | Second run |
  |---|---|---|
  | Scrapes with a new reading | 605 of 605 | 606 of 606 |
  | Age of a reading when stored: median, highest | 0.24 s, 0.50 s | 0.24 s, 0.50 s |
  | Largest CPU difference in any 10 s window with real load | 0.21% | 0.24% |
  | Largest memory difference in any 10 s window, pod above 50 MiB | 0.13% | 0.40% |
  | Largest memory difference in any 10 s window, all | 2.27% (FAIL) | 1.80% |
  | CPUs used by all four monitoring pods | 0.070 | 0.071 |
  | Memory used by all four, highest | 430 MiB | 409 MiB |

  A new limit showed up in Prometheus at the next scrape, within about 1 s.
- **Problem / failure:** (1) The kubelet's built-in cAdvisor gave only 5 different readings a minute, up to 17 s old. (2) In the first run one
  of 50 memory windows was off by 2.27%, over the 2% agreed beforehand. The pod was idle at about 8 MiB there, and the kernel's
  `memory.current` moves in steps of about 0.25 MiB, so two readings 0.1 s apart can differ by 3%. (3) Grafana didn't pick up a changed
  dashboard file by itself. (4) Checking cAdvisor showed that containerd's socket belongs to user `mayukh24`, not root (SETUP.md, known quirks).
- **Workaround / fix:** (1) our own cAdvisor with D-016's settings. (2) The rule now also accepts a difference of up to 1 MiB, as the CPU rule
  already did for idle windows (0.01 CPUs). The rule was changed after the first run, so the whole check was run again with it; the
  first run is kept as it was. (3) `kustomization.yaml` now restarts Grafana when a dashboard changes. (4) Fixed the same evening by Mayukh (19:58 IST, SETUP.md): the socket belongs to
  root again. Checked afterwards: no pod restarted, no second missing in Prometheus, and cAdvisor still recognises a new pod.
- **Limits:** two runs with one synthetic app, with Firefox open. The cost was measured with nobody looking at the dashboard. Whether the monitoring
  slows down a measured pod wasn't tested; that is a separate step in CHECKLIST phase 3.
- **Next:** load generator (wrk2), then the knob check under load: does `SoftMaxHeapSize` change p99 latency or memory?

## 2026-12-16: Go follows a CPU resize by itself, but not a memory resize  (Mayukh)
- **Goal:** check whether a running Go app picks up new CPU and memory after an in-place resize: does `GOMAXPROCS` (how many
  threads may run Go code at once) follow by itself, can the memory limit be changed from inside the app with
  `debug.SetMemoryLimit`, and does the order of the steps matter? Go / no-go check for the Go part of the agent: **go**.
- **What we ran:** first by hand, step by step, then `scripts/checks/go-runtime/run.sh` at commit `83e4509`. Go 1.27.5, pod
  1 CPU / 1 GiB. CPU part: 8 goroutines that only compute, pod resized through 2, 2.5, 4, 2, 4, 1, 0.4 and 0.8 CPUs. Memory
  part: 300 MiB of live data and 200 MiB/s of garbage, pod resized to 4 CPU / 2 GiB and back, twice.
- **Result:** 20 of 20 checks pass: [`summary.md`](../experiments/results/2026-12-16_go-gomaxprocs-gomemlimit/summary.md).

  | CPU step | Pod limit | `GOMAXPROCS` | CPUs used |
  |---|---|---|---|
  | Start | 1 CPU | 2 | 1.01 |
  | Resized up | 2 CPUs | 2 | 2.00 |
  | Resized up | 2.5 CPUs | 3 | 2.50 |
  | Resized up | 4 CPUs | 4 | 4.00 |
  | Resized down | 2 CPUs | 2 | 2.00 |
  | `GOMAXPROCS` set to 2 by hand, then resized up | 4 CPUs | 2 | 2.00 |
  | Choice given back to Go | 4 CPUs | 4 | 3.99 |

  | Memory step | Pod limit | Limit set in Go | `GOGC` | Go's memory, highest |
  |---|---|---|---|---|
  | Start | 1 GiB | none | 100 | 624 MiB |
  | Limit set | 1 GiB | 450 MiB | 100 | 438 MiB |
  | Pod resized up, limit untouched | 2 GiB | 450 MiB | 100 | 439 MiB |
  | Limit raised | 2 GiB | 1800 MiB | 100 | 625 MiB |
  | `GOGC` switched off | 2 GiB | 1800 MiB | off | 1748 MiB |
  | Limit lowered, pod back down | 1 GiB | 900 MiB | off | 872 MiB |

  Same container, 0 restarts and 0 OOM kills up to the last step, which breaks the pod on purpose.
  - **CPU:** Go changed `GOMAXPROCS` by itself 8 times, up and down, 0.6 to 0.9 s after the pod's limit changed. It rounds up and never
    goes below 2. `runtime.NumCPU()` stays at the laptop's 24.
  - **Memory:** Go doesn't read the pod's memory limit, at start or later. A limit we set was obeyed and survived every resize.
  - **Shrinking, pod first:** the resize waited (20 s, until we acted) while Go used about 1.7 GiB, and the CPU part waited with it. It went
    through 5 s after the memory limit was lowered.
  - **Shrinking, memory limit first:** Go was below 1 GiB in under 1 s, but the resize took 14 s: Kubernetes refused it once because of an
    old pod reading, as in the Python check.
  - **Limit too low** (200 MiB with 300 MiB live): Go went over it (365 MiB) and collected about 100 times a second; CPU use went from
    about 0.05 to 0.47 CPUs.
  - **Limit too high** (1800 MiB in a 1 GiB pod, `GOGC` off): the pod was killed (`OOMKilled`, exit code 137).
- **So, does order matter?** For CPU no, there is nothing to do. For memory yes, as for Java and Python. Shrinking: memory limit first, then
  the pod. Growing: pod first, then the memory limit.
- **What this means for the study:** (1) the 1 to 2 CPU resize of the Java and Python checks never changes `GOMAXPROCS`, and neither
  does the "AWS-size" 0.4 to 0.8 CPU one (D-011): it is 2 throughout. The Go runs need a resize past 2 CPUs to show the update.
  (2) In pods of 1 CPU or less, 2 threads share less than 2 CPUs, so under full load the kernel paused the app in every 100 ms period.
  What that does to latency isn't measured yet. (3) `GOGC` decides whether Go uses new memory at all (D-015, not decided).
- **Problem / failure:** the first start failed: Go ignores a `go.mod` in `/tmp`.
- **Workaround / fix:** build in another folder (`/build`). The app is built in an init container, so the compiler's memory doesn't count
  in the app's container.
- **Limits:** one scripted run of a synthetic app, checking the mechanism, not performance. Reaction times are for a busy app; Go's
  documentation says an idle one may update later.
- **Next:** monitoring at true 1 s samples, then the knob check under load: does `SoftMaxHeapSize` change p99 latency or memory?

## 2026-12-16: Gunicorn workers change live in a pod, before and after a resize  (Mayukh)
- **Goal:** check that Gunicorn workers can be added and removed while the pod runs, that this works together with an
  in-place resize, and whether the order of the two steps matters as it did for Java. Also record what Python sees after
  a resize. Go / no-go check for the Python part of the agent: **go**.
- **What we ran:** first by hand, step by step, then `scripts/checks/python-gunicorn/run.sh` at commit `0372c4e`. Python 3.14.11,
  Gunicorn 27.0.1 (default `sync` workers), pod 1 CPU / 1 GiB, resized to 2 CPU / 2 GiB and back, twice. Each worker holds
  250 MiB and every request is pure CPU work. 8 clients on the laptop keep the app busy the whole time.
- **Result:** 12 of 12 checks pass: [`summary.md`](../experiments/results/2026-12-16_python-gunicorn-workers/summary.md).

  | Step | Pod limit | Workers | CPUs used | Memory used | Requests/s |
  |---|---|---|---|---|---|
  | Start | 1 CPU, 1 GiB | 1 | 0.98 | 282 MiB | 137 |
  | Workers added | 1 CPU, 1 GiB | 3 | 1.00 | 795 MiB | 128 |
  | Workers removed | 1 CPU, 1 GiB | 1 | 0.98 | 281 MiB | 137 |
  | Pod resized up, workers untouched | 2 CPU, 2 GiB | 1 | 0.98 | 281 MiB | 135 |
  | One worker added | 2 CPU, 2 GiB | 2 | 1.96 | 538 MiB | 267 |
  | More workers than CPUs | 2 CPU, 2 GiB | 5 | 2.00 | 1310 MiB | 228 |

  Same container, 0 restarts and 0 failed requests out of 38,082, up to the last step, which breaks the pod on purpose.
  - **What Python sees:** `os.cpu_count()` and `os.process_cpu_count()` say 24 (the laptop) before and after the resize. Only
    the cgroup files inside the pod (`cpu.max`, `memory.max`) show the real limits. Gunicorn reads neither.
  - **Shrinking, pod first:** the resize waited for as long as the workers used more than 1 GiB (the CPU part waited too).
    It went through 23 s after the workers were removed. Nothing was killed.
  - **Shrinking, workers first:** the resize went through 22 s after it was asked for. Kubernetes refused it once, although the
    memory was already free.
  - **One worker too many:** at 1 GiB with 3 workers, a 4th worker killed the whole pod (`OOMKilled`, exit code 137), not only
    that worker.
- **So, does order matter as for Java?** Yes. Shrinking: workers first, then the pod; the other way round nothing happens until
  workers go. Growing: pod first, then workers; the other way round can kill the pod.
- **Problem / failure:** (1) `kubectl exec ... -- kill` fails: the slim image has no `kill` program. (2) 3 `TTIN` signals sent at
  once added only 1 worker: Linux merges identical signals that are still waiting. (3) `TTOU` does nothing when 1 worker is left.
  (4) A decrease can be refused after the memory is already free. In the Kubernetes 1.37.4 source, the pod's usage comes
  from cAdvisor, which refreshes every 10 to 15 s, while the container's usage is read live; both must be below the new limit.
  In one try by hand with an old, low pod reading, the live container reading still blocked an unsafe decrease (12:10:34 UTC in `pod_events.txt`).
- **Workaround / fix:** (1) use the shell's own `kill`: `sh -c 'kill -TTIN 1'`. (2) Send one signal, wait until the worker
  count has changed, then send the next. (3) Treat 1 worker as the minimum. (4) Wait for `memory.max` to change, not for the
  `kubectl patch` to return. The Java check's 24 s wait may partly have had the same cause; not tested.
- **Limits:** one scripted run of a synthetic app whose requests take about 7 ms of CPU each and nothing else. Requests/s shows how much
  work got done, not latency. Long requests during a worker removal weren't tested. `pod_events.txt` in the results also lists
  the pods of the runs by hand and the trial run (before 12:16:22 UTC); the script has since been fixed to list only its own pod.
- **Next:** Go: check that `GOMAXPROCS` follows a CPU resize and that `GOMEMLIMIT` stays as it was set.

## 2026-12-16: Java heap knob works live in a pod, before and after a resize  (Mayukh)
- **Goal:** check that `SoftMaxHeapSize` can be changed while Java runs in a pod, that ZGC obeys it, and that it works
  together with an in-place resize. Also record what the JVM sees after a resize. If this failed, the Java agent had no knob.
- **What we ran:** first by hand, step by step, then `scripts/checks/java-softmax/run.sh` at commit `df4f2d9`. JDK 25.0.5.1
  (Temurin), ZGC, `-Xmx2g`, pod 1 CPU / 1 GiB, resized to 2 CPU / 2 GiB and back. The load is a small Java program with
  64 MiB of live data and 200 MiB/s of garbage. Before that, the cluster was checked after its first reboot: `omen`
  Ready, all 8 system pods back by themselves, swap off, reservations in place.
- **Result:** 9 of 9 checks pass: [`summary.md`](../experiments/results/2026-12-16_java-softmax-knob/summary.md).

  | Phase | Pod limit | JVM sees | Knob | Heap peak | GC cycles/min |
  |---|---|---|---|---|---|
  | Start | 1 GiB | 1 CPU, 1 GiB | 512 MiB | 458 MiB | 34 |
  | Knob lowered | 1 GiB | 1 CPU, 1 GiB | 256 MiB | 210 MiB | 90 |
  | Resize up, knob untouched | 2 GiB | 2 CPUs, 2 GiB | 512 MiB | 454 MiB | 35 |
  | Knob raised | 2 GiB | 2 CPUs, 2 GiB | 1536 MiB | 1426 MiB | 10 |
  | Knob lowered, resize down applied | 1 GiB | 1 CPU, 1 GiB | 512 MiB | 454 MiB | 32 |

  The JVM saw the new CPU count and memory within 1 s of the resize; its max heap stayed 2 GiB (`-Xmx`) throughout. The
  heap followed a lowered knob in about 1 s. Same container from start to end, 0 restarts, 0 OOM kills.
  Asking for 1 GiB while the pod used about 1.4 GiB left the resize waiting ("cannot decrease memory limits ... below
  current usage"), and the CPU part waited with it. About 25 s after the knob was lowered, the resize went through by itself.
- **Limits:** one scripted run of a synthetic load, with `-XX:-ZProactive` and `ZUncommitDelay=10`. It shows the mechanism
  works, not that it improves latency.
- **Problem / failure:** (1) In the first try the heap stayed around 170 MiB whatever the knob allowed: all collections
  but the 6 warm-up ones were "Proactive", which ZGC does when collecting is nearly free. (2) `jcmd` accepts `384m`, reports success and sets
  384 bytes.
- **Workaround / fix:** (1) proactive collection switched off for this check only. The latency knob check needs a load heavy
  enough to reach the knob with ZGC's normal settings. (2) Always send plain bytes and read the flag back.
- **Also noted:** ZGC's heap shows up as `shmem` in `memory.stat`, not `anon`. JEP 546 (adaptive heap sizing for ZGC,
  opt-in, JDK 28) is related work to read; so far only a news article about it has been read.
- **Next:** Python: change the Gunicorn worker count with `TTIN` / `TTOU` in a pod.

## 2026-12-16: Live view of Claude's laptop work, tested and in use  (Mayukh)
- **Goal:** let Mayukh watch what Claude sessions run on the laptop as it happens (viva prep), without giving Claude
  more access. A shared tmux window was considered and dropped: sudo remembers the password per terminal for a few
  minutes, and Claude Code's permission checks would only see `tmux send-keys`, not the real command.
- **What we ran:** commit `abde8bc` (branch `claude/project-thread-qlrtvd`) in a temporary worktree under
  `~/resize-agent/.claude/worktrees/`, with two short headless Claude runs (Claude Code 2.1.347, Python 3.14.4)
  logging to a temp file, then `watch.sh` on that file. Worktree and temp files removed afterwards.
- **Result:** the hook fired in the worktree (`~/resize-agent` is trusted, so its project hooks load). Logged
  correctly: a command starting with its reason and exact text, success with output and duration (`✓ ok (1.0 s)`),
  failure with the error and exit code (`✗ failed (exit 2, 0.1 s)`). `watch.sh` showed the log. A command that
  Claude Code's permissions blocked shows `▶` with no result line, as expected.
- **Problem / failure:** the file-edit line (`✎`) wasn't tested end to end, because the test runs weren't allowed
  to write files; the same line came out right when the script was fed a sample Write event. Remote Control names
  worktrees `bridge-cse_<id>`, so the session tag was changed to `rc-` plus the last 5 characters.
- **After merge (PR #8, 02:16 IST):** `git pull`, Remote Control restarted, `watch.sh` running in its own terminal;
  the hook has logged since 02:19:33. At 02:24 a session created and edited a test file in its worktree, and the
  live view showed `✎ created live-view-test.txt` and `✎ edited live-view-test.txt`, so the file-edit line works too.
- **Problem / failure 2:** the first `watch.sh` printed nothing at all. Its terminal (pts/1) had been stuck since
  01:54: a pasted block included its ``` fence lines, which bash reads as a command substitution, so it showed a
  prompt but hid every command's output, and the rest of the pasted block (the D-010 kubelet-config commands) was
  still queued to run when that shell exited. Ended with `kill -9` on its three shells (02:24) so the queue never
  ran; checked afterwards that the kubelet config holds the reservations once, kubelet active, `omen` Ready.
- **Lesson:** paste only the command lines, never the ``` lines (added to SETUP.md known quirks).

## 2026-12-16: Idle measurement and kubelet reservations  (Mayukh)
- **Goal:** size `systemReserved` / `kubeReserved` so pods can't take memory the desktop needs (swap is off).
- **What we ran:** with Firefox closed, after a 2 min settle, sampled the cgroups of pods, system services and the
  desktop session every 5 s for 300 s (61 samples, 01:37:58–01:42:58 IST, cluster 13 min old). Raw samples on the
  laptop: `~/resize-agent-logs/reservations/idle-20261216-013758.csv`. Then Mayukh appended the D-010 values to
  `/var/lib/kubelet/config.yaml` and restarted the kubelet (01:54 IST); the `kubelet-config` ConfigMap got the same
  block; `06-check-resize.sh` re-run.
- **Result (idle, means):** pods 432 MiB (393 anon), 0.10 cores; system services 1543 MiB (231 anon, the rest mostly
  page cache), 0.04 cores; desktop session 3837 MiB (573 anon, 552 shmem, 3092 file cache), 0.02 cores.
  MemAvailable 20359 MiB of 23216 MiB. MemTotal − MemAvailable = 2857 MiB, of which about 816 MiB is kernel memory
  outside these cgroups, so sizing from the cgroup numbers alone would come out low. Outside pods: about 2.4 GiB.
  Memory and CPU pressure 0.00. One Claude reply at 01:41 raised the desktop's CPU peak to 0.185 cores.
  After the change: allocatable 22500m CPU / 18542136Ki (17.7 GiB, was 22.6 GiB); `kubepods.slice/memory.max`
  19511435264 (18.2 GiB, was 24343273472); `cpu.weight` 879 (was 938). Node Ready, all 8 system pods kept running with
  0 restarts, kubelet `configz` shows the agreed values. Resize check passed again, no restart.
- **Problem / failure:** none. The kubelet journal had only the usual startup lines (crio socket missing, no
  checkpoint yet, mirror pods already exist).
- **Next:** Java `SoftMaxHeapSize` check inside a pod; plan monitoring for true 1 s data.

## 2026-12-16: Kubernetes 1.37 cluster installed, in-place resize verified  (Mayukh)
- **Goal:** build the D-009 cluster and confirm that an in-place resize changes the container's cgroup limits.
- **What we ran:** `01-host-prep.sh` with sudo; steps 02 to 04 typed in by hand as the equivalent plain commands
  (containerd 2.3.8 and runc 1.5.3 from upstream with checksums checked, `SystemdCgroup = true`; kubelet, kubeadm,
  kubectl `1.37.4-1.1` from `pkgs.k8s.io`, held; `kubeadm init --config manifests/cluster/kubeadm.yaml`). Then
  `05-flannel.sh` and `06-check-resize.sh` without sudo. Logs for 05 and 06 are in `~/resize-agent-logs/cluster/`.
- **Result:** `kubeadm init` succeeded at 01:24 IST. Node `omen` Ready on v1.37.4 at 10.250.0.1, containerd 2.3.8,
  no taints, all 8 system pods Running with 0 restarts. Kubelet runs with `cgroupDriver=systemd`,
  `cpuManagerPolicy=none`, `memoryManagerPolicy=None`, `failSwapOn=true`; swap off.
  Resize check on a Guaranteed busybox pod (no restart at any stage, QoS stayed Guaranteed):

  | Stage | `cpu.max` | `memory.max` | Restarts |
  |---|---|---|---|
  | Start: 500m, 128Mi | 50000 100000 | 134217728 | 0 |
  | Up: 1 CPU, 256Mi | 100000 100000 | 268435456 | 0 |
  | Down: 500m, 128Mi | 50000 100000 | 134217728 | 0 |

  This shows Kubernetes changes the limits in place; it says nothing yet about whether the runtimes use them.
  Idle snapshot over 60 s (Firefox and Claude open, cluster ~3 min old, so not used for sizing): pods ~0.11 cores
  and ~390 MiB anon; system services ~0.05 cores; desktop session ~0.15 cores and ~3.3 GiB anon; ~17 GiB available.
  Node allocatable memory is 22.6 GiB because no reservations are set yet.
- **Problem / failure:** `kubeadm init` warned that hostname `omen` could not be resolved (harmless). `crictl` is
  missing: the 1.37 packages don't pull in `cri-tools`, so `03-kube-packages.sh` now installs it explicitly.
- **Workaround / fix:** see above. Reservations to be set from a measurement with the browser closed.
- **Next:** set `systemReserved` / `kubeReserved`; then the Java `SoftMaxHeapSize` check inside a pod.

## 2026-12-16: Pre-checks for the Kubernetes install  (Mayukh)
- **Goal:** confirm the laptop is ready for the D-009 cluster before writing the install scripts.
- **What we ran:** read-only checks through Remote Control, no sudo: swap, network, disk, ports, existing container
  tools, kernel modules, sysctls, cgroup files, sudo version, package repo reachability.
- **Result:** no blockers. Swap on (8 GB `/swap.img`, unused). IP forwarding off; `overlay` and `br_netfilter` not
  loaded but available, as are `dummy` and `vxlan`. No containerd, Docker or Kubernetes installed; ports 6443, 2379,
  2380, 10250, 10256, 10257, 10259 free. 78 GB disk free, 18 GiB RAM available. cgroup v2, AppArmor and NTP on.
  sudo is sudo-rs 0.2.13. `pkgs.k8s.io` v1.37 has kubeadm up to 1.37.4. Pod cgroup files under `/sys/fs/cgroup`
  are readable without sudo. CPUs 0–15 are performance-core threads, 16–23 efficiency cores. No experiments run.
- **Problem / failure:** none. The firewall (ufw) status needs root, so `01-host-prep.sh` prints it and stops if it is active.
- **Next:** Mayukh reviews and runs `scripts/cluster/01` to `04`; Claude runs `05` and `06`.

## 2026-12-16: Claude Code and Remote Control on the Ubuntu testbed  (Mayukh)
- **Goal:** let Claude threads in the project run commands on the laptop, and close the open Ubuntu checks.
- **What we ran:** Claude Code native installer, `claude auth login`, GitHub CLI from GitHub's apt repo, `gh auth login`,
  `gh repo clone`, then `claude remote-control --spawn worktree` in `~/resize-agent`. A project thread then ran
  read-only checks on the laptop through Remote Control.
- **Result:** connection works. Kernel 7.0.0-48-generic, `/sys/fs/cgroup` is `cgroup2fs` (cgroup v2), 24 CPU threads,
  22 GiB RAM visible. Versions in `SETUP.md`. No experiments run.
- **Problem / failure:** right after sign-in, `claude doctor` said it couldn't verify Remote Control eligibility
  (feature-flag service unreachable). `claude remote-control` connected anyway on the first try.
- **Workaround / fix:** none needed.
- **Next:** plan the Kubernetes 1.35+ setup (kubeadm agreed in principle) before installing anything.

## 2026-12-15: Dual-boot Ubuntu testbed installed  (Mayukh)
- **Goal:** native Linux on the laptop for the testbed (D-008), with Windows kept. At least 60 GB for Ubuntu, ideally 100 GB,
  so Kubernetes image garbage collection and disk-pressure eviction don't kick in during runs.
- **What we ran:** Ubuntu 26.04.1 LTS USB (Rufus, ISO mode); Windows Disk Management Shrink; Ubuntu installer,
  Manual installation. Final layout is in `SETUP.md`.
- **Result:** Ubuntu on a 100 GiB ext4 partition next to Windows; GRUB boots both; `apt full-upgrade` done.
  No experiments run.
- **Problem / failure:** Windows Shrink offered only 34 GB, then 0 after taking that. Turning off hibernation, the
  page file and System Protection, deleting the restore point, uninstalling a large game and `defrag C: /X` didn't
  help. `fsutil volume querycluster` on the blocking cluster returned "Error 2" (no file owns it). Turning off
  device encryption (BitLocker) didn't help either. GParted's NTFS shrink then failed: `ntfsresize -i -f` reported
  ~14,600 "extra cluster in $Bitmap" mismatches, i.e. the NTFS free-space map was inconsistent.
- **Workaround / fix:** `chkdsk C: /f` in Windows plus reboots. Shrink then offered 69 GB more; C: shrunk to leave exactly
  100.00 GB unallocated. Lesson: when Shrink stops early and no file owns the blocking cluster, check the volume with
  `chkdsk /f` (or `ntfsresize -i` from a live USB) before anything else.
- **Next:** install Claude Code with Remote Control on Ubuntu; record kernel version and confirm cgroup v2; plan the
  Kubernetes setup (kubeadm agreed in principle) before installing anything.

## 2026-12-13: Repo set up  (Claude, for Mayukh)
- **Goal:** one shared place for code, results and project state.
- **What we ran:** created the folder layout and docs.
- **Next:** week-1 proof of concept (see STATUS.md).
