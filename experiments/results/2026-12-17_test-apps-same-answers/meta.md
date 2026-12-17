# Do the Java, Python and Go test apps do the same work?

- Commit: 330baac6a2da (apps as in `84c96d1`; `apps/compare.py`)
- Who / where: Claude, for Mayukh, 2026-12-17 23:45 IST, on the **cloud machine of the Claude thread** (4 CPUs, Ubuntu 24.04.5), with Docker, not on the laptop.
  The question is whether the three versions give the same answers, which doesn't depend on the machine.
- How: each app ran from its pod template (`scripts/run/apps/{java,python,go}-app.yaml`, filled in from the `smoke-keywords-*` and `smoke-sessions-*` configs) with Docker instead of
  Kubernetes: the init container's command on its pinned image (Maven, pip, go build), then the app container's command on its pinned image, with the pod's CPU and memory limits.
  Not pinned to cores, and Python with 1 worker (each worker keeps its own sessions). The only addition: this machine's network proxy re-signs HTTPS, so the build containers were told to trust its certificate.
- Settings: keywords `app=keywords docs=1000 words=10000 vocab=50000`; sessions `app=sessions size_kib=16 ttl_s=60 reads=4`.
- Command, for each app: `python3 apps/compare.py <app> 1000 http://<java> http://<python> http://<go>`, against freshly started apps.
- Files: `*_compare.txt` (the result), `*_build.log` (init container output: versions, the jar's and the binary's SHA-256), `*_app.log` (the apps' own logs and rows).

## Result
- **keywords:** 1000 of 1000 documents gave the same answer in all three: word count, number of different words, and the same 10 words with the same scores.
- **sessions:** 1000 of 1000 requests gave the same session number, live count, check value and read value.
- The Java jar built in the Maven image has the same SHA-256 (`8bacc530…`) as one built with Maven outside it: the build is repeatable.
