# Results summary

The main results so far, in one place. Every number comes from the runs linked in the last row of each table.

## Knob checks: can each runtime be adjusted live after an in-place resize? (2026-12-16)

| | Java | Python | Go |
|---|---|---|---|
| Result | Passed, 9 of 9 checks | Passed, 12 of 12 checks | Passed, 20 of 20 checks |
| Version | JDK 25.0.5.1 (Temurin) | Python 3.14.11, Gunicorn 27.0.1 | Go 1.27.5 |
| What the agent adjusts | Heap limit (`SoftMaxHeapSize`) | Number of Gunicorn workers | Memory limit (`GOMEMLIMIT`) |
| How the agent adjusts it | From outside: `jcmd` sets the flag while Java runs | From outside: signals, `TTIN` adds a worker, `TTOU` removes one | From inside: a small hook in the app that calls `debug.SetMemoryLimit` |
| After a CPU resize, by itself | The JVM sees the new CPU count within 1 s | Nothing changes: Python reports the laptop's 24 CPUs | `GOMAXPROCS` follows within 1 s (never below 2) |
| After a memory resize, by itself | The JVM sees the new memory, but the heap stays under its limit | Nothing changes: workers have to be added to use it | Nothing changes: Go never reads the pod's memory limit |
| When shrinking | Lower the heap limit first, then the pod | Remove workers first, then the pod | Lower the memory limit first, then the pod |
| When growing | Grow the pod first, then the heap limit | Grow the pod first, then add workers | Grow the pod first, then the memory limit |
| Key finding | Pod grown to 2 GiB, the heap stayed under 512 MiB until we raised its limit (then 1426 MiB) | A second worker on the second CPU doubled requests per second (135 to 267) | With the default `GOGC`, Go used only 625 MiB of 2 GiB after the limit was raised; with `GOGC` off, 1748 MiB |
| Watch out | `384m` is read as 384 bytes, with no error: give plain bytes | One worker too many for the memory kills the whole pod | Setting `GOMAXPROCS` by hand stops it following; with `GOGC` off, a limit above the pod's memory gets the pod killed |
| Full results | [summary](../experiments/results/2026-12-16_java-softmax-knob/summary.md) | [summary](../experiments/results/2026-12-16_python-gunicorn-workers/summary.md) | [summary](../experiments/results/2026-12-16_go-gomaxprocs-gomemlimit/summary.md) |

- **Same rule for all three:** change the runtime before shrinking the pod, and the pod before growing the runtime. If the pod
  is shrunk first, Kubernetes holds the resize until the app's memory is under the new limit; it doesn't kill the pod.
- **The Go hook:** Go reads `GOMEMLIMIT` only once, at start, and has no outside tool like Java's `jcmd`. So each Go app gets a few
  extra lines the agent can call while it runs (in the check app: `/set?memlimit=<bytes>` on port 8080,
  [main.go](../scripts/checks/go-runtime/main.go)). The agent can't adjust a Go app that doesn't have the hook (D-015).
- **What this doesn't show:** each check was one run of a small test app, not one of the study's apps. It proves the controls
  work; speed and latency aren't measured yet.
