# Experiments

Each run's raw output goes in `results/<YYYY-MM-DD>_<short-name>/` with a `meta.md`:

```
- Commit: <git sha that produced it>
- Who / where: laptop | aws
- Runtime + app: e.g. java-memheavy
- Resize: e.g. 1Gi→2Gi, 1→2 CPU
- Load: e.g. wrk2 constant 300 requests/s, 50 connections
- Knob setting / policy:
- Notes:
```

Commit CSVs and logs as they are. If a file is over ~50 MB, keep it out of git and note where it is stored.
