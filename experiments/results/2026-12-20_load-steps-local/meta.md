- Commit: 49c14ba (branch claude/project-thread-ymze9z), the run driver's load part (`Run.measure`) with load steps (D-025)
- Who / where: Claude, in the cloud container (not the laptop; not a measured run)
- Status: ok (a check of the load steps only: no pod, no samplers)
- What: `test_steps.py` runs `Run.measure()` with no events against `server.py` (Python's threaded HTTP server on 127.0.0.1), wrk2 4.0.0-44a94c1+resize-agent.3
  built here from `scripts/loadgen/patches`, `WRK2_CPUS=0-3`. Base 100 requests/s, 5 connections, for 10 s warmup + 40 s; steps: -5 s +100 for 10 s,
  10 s +200 for 15 s, 20 s +50 for 15 s (overlapping). `/usr/bin/time` was missing here and was replaced by a stand-in, so `load*.txt` have no wrk2 CPU line.
- Result ([seconds.md](seconds.md)): 44 of 50 seconds exactly as planned. Off: the base load's first second (-3%), each step's first second (-2.5%, -4%; 3 to 12
  requests short) and last second (+5%, +8.7%, +4%): a wrk2 takes about 50 ms to start, and each step runs its full length from then. events.csv: every step
  on and off within 1 ms of its planned time.
- Files: load_1s.csv (all wrk2 together, as run.csv uses it), load_base_1s.csv (the base alone), events.csv, seconds.md, test_steps.py, server.py
