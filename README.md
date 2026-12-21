# Resize-Aware Runtimes

Final-year major project (research track), SRM, 2026–27.
Team: Mayukh Patra and Netra Gupta.

## What this project asks

Kubernetes can resize a running pod's CPU and memory in place (stable since Kubernetes 1.35).
The container's cgroup limits change, but the language runtime inside often doesn't notice.
This project measures whether Java, Python and Go actually use resources after an in-place resize,
builds a **resize-aware agent** that makes them use it safely, and publishes the measurements as an **open dataset**
covering all three runtimes:

| Runtime | What the agent changes (the "knob") | ML? |
|---|---|---|
| Java (ZGC) | `SoftMaxHeapSize`, set live with `jcmd`; an ML model predicts heap need and non-heap overhead, and ACI adds a safety margin | Yes |
| Python (Gunicorn) | Worker count, via `TTIN` / `TTOU` signals | No, built-in mechanism only; ML is future work (D-012) |
| Go | `GOMAXPROCS` (Go updates it itself), `GOMEMLIMIT` via `debug.SetMemoryLimit` | No, built-in mechanisms only (D-012) |

## Repository layout

| Path | Holds |
|---|---|
| `docs/STATUS.md` | Where the project is right now, this week's goal, who is on what. **Read this first.** |
| `docs/CHECKLIST.md` | Every remaining step to the final review and viva, by phase; ticked as each one is done |
| `docs/LOG.md` | Dated entries: each experiment, failure, workaround and result |
| `docs/TRACKER.md` | One-line dated record of what's been done, for us and for faculty |
| `docs/RESULTS.md` | The main results so far, in simple tables |
| `docs/DECISIONS.md` | Design choices and why (useful for review panels) |
| `docs/FLOWCHART.md` | The project as one simple flowchart in plain words, for explaining it to anyone |
| `docs/REFERENCE_FLOWCHART.md` | The detailed flowcharts: every phase, go/no-go gates, college and viva tracks |
| `docs/SETUP.md` | Exact testbed setup on the laptop |
| `docs/VIVA.md` | What we did and why in plain words, with likely viva questions |
| `CLAUDE.md` | Short brief so any Claude session starts with full context |
| `apps/` | Test services (Java Spring Boot, Python Gunicorn, Go) |
| `agents/` | The resize-aware agent, one folder per runtime |
| `manifests/` | Kubernetes YAML (kubeadm cluster config under `cluster/`, pods, load jobs) |
| `scripts/` | Cluster install scripts (`cluster/`), proof-of-concept checks (`checks/`), load generator (`loadgen/`), live view of Claude's laptop work (`live/`), sampler, run drivers, helpers |
| `ml/` | Feature extraction, training, ACI |
| `experiments/` | Run configs, plus raw results under `experiments/results/` |
| `dataset/` | The dataset: one row per second of every ok run, one file per runtime for steady and mixed loads, a run index and a README (`scripts/dataset/build.py`) |

## How we stay in sync

The laptop is the only testbed, so everything that runs, runs there. GitHub is the single source of truth.

1. **Never commit to `main` directly.** One branch per task, merged through a pull request, so both of us see every change.
2. **Update `docs/STATUS.md` at the end of every work session.** That replaces sharing Claude chats.
3. **Add a `docs/LOG.md` entry** for every experiment or failure, even a failed one. When something is finished,
   tick its step in `docs/CHECKLIST.md` and add a one-line row in `docs/TRACKER.md`.
4. **Use GitHub Issues as the to-do list**, each assigned to one person.
5. **Commit raw results** under `experiments/results/<YYYY-MM-DD>_<short-name>/`, with a `meta.md` naming the commit that produced them.

Typical loop: Mayukh runs on the laptop and pushes → Netra pulls, edits, opens PRs → Mayukh pulls and runs them on the laptop.

## Running it

See [`docs/SETUP.md`](docs/SETUP.md). Commands will be added here as the scripts land.
