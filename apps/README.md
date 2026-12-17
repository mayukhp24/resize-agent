# Test apps

The apps the study measures (CHECKLIST phase 4, D-005). Two apps, each written the same way in Java, Python and Go:

| App | Stresses | What one request does | Steady data in use | Per request |
|---|---|---|---|---|
| **keywords** (CPU-heavy) | CPU | Takes the next document, splits it into words, counts them, scores each word as count × weight and answers with the 10 best | The documents and the word weights, made at start (`docs` × `words`) | CPU and garbage grow with `words` |
| **sessions** (memory-heavy) | Memory | Saves a new session of `size_kib` KiB and reads `reads` saved ones picked at random; sessions expire after `ttl_s` seconds | Request rate × `ttl_s` × `size_kib`: it follows the load of the last `ttl_s` seconds | Little CPU |

| **search** (mixed, **held out**) | CPU and memory together | Searches for one of `queries` searches (popular ones far more often). A cached answer costs almost nothing; otherwise it scans the whole catalogue, keeps the 10 best products and caches the answer with a `result_kib` KiB page for `ttl_s` seconds | The cached answers: the different searches of the last `ttl_s` seconds × `result_kib` | High on a miss, almost none on a hit |

The search app is held out for the final evaluation only (D-005, D-022): no data, tuning or feature choices may be taken from it. It is only checked to run correctly.
In it, CPU and memory move together: more load fills the cache (more memory) and makes hits more likely (less CPU per request), which neither training app does.

**Why these two.** Each app has one clear cause: the keyword finder needs CPU and creates garbage at a steady rate, so a CPU resize
matters; the session store holds data that rises and falls with the load, so a memory resize matters. For the Java ML, the session store's
data in use changes over the next 30 s whenever the load changes, which gives the model something real to predict (D-003, D-020).
They are written the way real services do this work in each language (a ranking endpoint, an in-process session cache), not as loops that only burn CPU.

## The same work in all three languages
- **Web stack:** the usual one for each language. Java: Spring Boot 4.2.1 (Spring MVC on Tomcat, up to 200 request threads, connections kept open).
  Python: Flask 3.1.3 on Gunicorn 27.0.1 with `sync` workers, so one worker works on one request at a time and can keep at most one CPU busy (the knob, D-014).
  Go: the standard library's `net/http`. Each version is written in that language's ordinary style (Java's `String.split` and `HashMap`, Python's
  `str.split` and `Counter`, Go's `strings.Split` and maps), so they don't cost the same CPU per request: the rate is set per runtime.
- **Same answers:** all three use the same random numbers (SplitMix64) with the same seeds, so they make the same documents, weights and
  sessions. The same request gets the same answer in every language. `compare.py` checks it:
  1000 of 1000 requests of each app matched ([check](../experiments/results/2026-12-17_test-apps-same-answers/meta.md); search: [check](../experiments/results/2026-12-18_search-same-answers/meta.md)).
- **Settings** come from the environment variable `APP_ARGS` (the configs' `[app] vars`), the same in all three. Every setting must be given
  and no other, so nothing is left to a default (D-011) and a typo stops the app:

  | App | `APP_ARGS` | Meaning |
  |---|---|---|
  | keywords | `app=keywords docs=1000 words=10000 vocab=50000` | documents, words per document (at most 200,000), different words in the vocabulary |
  | sessions | `app=sessions size_kib=16 ttl_s=60 reads=4` | size of a session, its lifetime in seconds, saved sessions read per request |
  | search | `app=search items=20000 words=12 vocab=50000 queries=10000 result_kib=64 ttl_s=60` | products, words per title, different words, different searches, size of a cached page, how long an answer stays cached |

- **Addresses:** `GET /keywords` (the next document in turn; `?doc=N` for document N), `GET /sessions`, `GET /search` (the next search in turn; `?q=N` for search N), `GET /` ("ok"). Port 8080.
  An app answers only its own address; the other gives 404. Go also has `GET /set` (below).

## Details per language
- **Java** (`apps/java/`, a Maven project): process 1 is the JVM, so the driver's `jcmd 1` reaches it. ZGC with `-Xmx` at the resize ceiling, as in the earlier
  checks (D-002); the pod template sets the flags. Settings that change behaviour under load are written out in `application.properties`
  (threads, keep-alive, no virtual threads).
- **Python** (`apps/python/`): `testapp.py` is the Flask app, Gunicorn's main process is process 1, so the driver's `TTIN` / `TTOU` reach it. No `--preload`:
  every worker builds its own documents or keeps its own sessions, as an in-process cache does. So each keywords worker holds a full copy of the
  documents, and a worker added by `TTIN` needs a few seconds to build it before it answers (4.8 s in a 2-CPU pod in the [cloud check](../experiments/results/2026-12-17_test-apps-same-answers/keywords_python_app.log)). Sessions are split
  over the workers: with more workers, each holds a smaller share.
- **Go** (`apps/go/`): `go.mod` says `go 1.27`, nothing sets `GOMAXPROCS` (D-015). `/set?memlimit=<bytes>|off` calls `debug.SetMemoryLimit` and
  `/set?gogc=<percent>|off` calls `debug.SetGCPercent`; `/set` alone reports `GOMAXPROCS=… GOMEMLIMIT=… GOGC=…`. The driver and the agent change the
  memory limit through it, because Go reads `GOMEMLIMIT` only at start.

## One row a second from inside the runtime
The run driver merges these into `run.csv` as `app_*` columns. Each row is printed just after the full second it describes (CHECKLIST phase 4).
- **Java** (`Rows.java`): `cpus`, `heap_used_peak_mib` (looked at every 10 ms), `heap_committed_mib`, `nonheap_used_mib` and `nonheap_committed_mib`
  (class data and compiled code), `metaspace_mib`, `code_cache_mib`, `direct_mib`, `threads`, ZGC's `gc_minor_cycles`, `gc_major_cycles`, `gc_pauses`,
  `gc_pause_ms` (counted since the start), `requests`. Thread stacks and the GC's own memory are in none of these pools: they are the pod's memory minus
  `heap_committed_mib`. Whether to switch on Native Memory Tracking for them is decided with the dataset's columns (phase 8).
- **Go** (`rows.go`): `num_cpu`, `gomaxprocs`, `gomemlimit_mib`, `gogc`, `heap_peak_mib`, `go_memory_peak_mib` (what `GOMEMLIMIT` counts), `heap_live_mib`
  (data in use after the last cleanup), `heap_goal_mib`, `gc_cycles`, `gc_cpu_s`, `goroutines`, `requests`. Also a `change` line when the pod's limits,
  `GOMAXPROCS` or `GOMEMLIMIT` change, looked at every 20 ms.
- **Python** prints none: the driver reads the worker count and each worker's memory from `/proc` (`workers.csv`).

## How they are built (D-021)
No images of our own. The pod templates `scripts/run/apps/{java,python,go}-app.yaml` give the source to the pod through a ConfigMap and an init
container builds it from a pinned official image before the app starts: Maven for Java, `pip install --require-hashes` for Python
(`requirements.txt`, every file pinned by hash), `go build -trimpath` for Go. Maven's downloads and Go's build cache are kept on the laptop in
`/var/cache/resize-agent`, so only the first build downloads. The build log (`raw/build.log` or `raw/install.log`) and the app's first line give the jar's or
binary's SHA-256: the same source always gives the same file (the jar was byte for byte the same built in and outside the Maven image).
After changing an app, make one `--try` first: it fills the caches, so the measured runs don't start with a long build.

## Trying them
```
python3 scripts/run/run.py scripts/run/configs/smoke-keywords-java.toml --try    # also -python, -go, and smoke-sessions-*
python3 scripts/run/run.py scripts/run/configs/smoke-keywords-java-aws-size.toml --try   # the "AWS-size" pod, 400m -> 800m CPU, 1 -> 2 GiB (D-011)
python3 apps/compare.py keywords 1000 http://<java>:8080 http://<python>:8080 http://<go>:8080   # freshly started apps; Python with 1 worker for sessions
```
The smoke configs resize once up and once down, with a knob change each time. The keyword finder's rates keep about two thirds of the starting pod's CPUs
busy, worked out from the laptop tries at speed 65; the session store's rates set its data in use. Both are to be confirmed in measured runs (CHECKLIST phase 4).
