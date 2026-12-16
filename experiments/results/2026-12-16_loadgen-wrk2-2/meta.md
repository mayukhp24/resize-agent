- Commit: 4993262a88b5
- Who / where: laptop
- Runtime + app: none of the study's apps; a tiny Go web server (scripts/checks/loadgen/main.go) and a busy Go pod (scripts/checks/go-runtime/main.go)
- Load: wrk 4.0.0-44a94c1+resize-agent.2
wrk <options>, sha256 0c7931fab62e35fd, 1 thread on CPUs 16-19; parts run: rate freeze cpu
- Resize: none
- Clock: governor powersave, max_perf_pct 70, no_turbo 0, power profile performance
- Knob setting / policy: none
- Notes: checks the load generator, not a runtime. Times are Unix seconds, or microseconds where the column says so.
