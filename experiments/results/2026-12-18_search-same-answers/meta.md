# Does the held-out search app do the same work in Java, Python and Go?

- Commit: c54f362 (`apps/`, `apps/compare.py`, `scripts/run/configs/smoke-search-*.toml`)
- Who / where: Claude, for Mayukh, 2026-12-18 01:50 IST, on the **cloud machine of the Claude thread** (4 CPUs, Ubuntu 24.04.5), with Docker, not on the laptop.
  The question is whether the three versions give the same answers, which doesn't depend on the machine.
- Held out (D-005, D-022): this checks only that the app is correct. The apps' per-second rows were left out of the saved logs, and no number from them was looked at.
- How: as in [the training apps' check](../2026-12-17_test-apps-same-answers/meta.md): each pod template (`scripts/run/apps/{java,python,go}-app.yaml`, filled in from
  `smoke-search-*.toml`) with Docker instead of Kubernetes, init container then app, on the pinned images, with the pod's CPU and memory limits; Python with 1 worker (each worker
  keeps its own cache). The build containers were told to trust this machine's proxy certificate.
- Settings: `app=search items=20000 words=12 vocab=50000 queries=10000 result_kib=64 ttl_s=60`.
- Commands: `python3 apps/compare.py search 1000 http://<java> http://<python> http://<go>` against freshly started apps; then one more request to each, a 62 s wait, and one more request.
- Files: `search_compare.txt` (the result), `*_build.log` (init container output, the jar's and the binary's SHA-256), `*_app.log` (the apps' start-up lines).

## Result
- **1000 of 1000** requests gave the same answer in all three: the same search and words, hit or miss, the same 10 products with the same scores, the same cache size and page check.
  After 1001 requests each app held 935 answers, so 66 requests were hits, the same ones in all three.
- **Expiry:** after 62 s without requests, the next request found 1 answer in the cache in all three (its own): every older answer had expired after 60 s.
- Asking for a search outside 0 to 9999 gave 400, and the other apps' addresses 404, in all three.
