"""Merge one run's raw files into run.csv, one row per second, and check the run.

run.py calls this at the end of every run. To make run.csv and checks.md again from the raw files:

    python3 scripts/run/merge.py RUN_FOLDER

A row's time E (a Unix second) covers the second before it, from E-1 to E. Every value in the row was known at time E, so features made
from rows up to E never use the future (leakage rule in CLAUDE.md). Every column is explained in scripts/run/README.md.
"""
import csv
import datetime
import json
import math
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts/monitoring"))
from zgc_log import gc_log, per_second  # noqa: E402

MIB = 1 << 20
MAX_LATE_MS = 500    # a cgroup sample later than this would describe a different half second
APP_EVENTS_SKIPPED = {"cpu.max", "memory.max"}   # the Go app's own view of the limits: the driver already marks when they change


def table(path):
    if not path.exists():
        return []
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def keyed(rows):
    """{second E: row}. A sampler writes its row for second E a few ms after E."""
    return {int(float(r["time"])): r for r in rows}


def app_rows(path):
    """The rows the app prints itself once a second: a header line starting with 'time,' (Go: 'row,time,'), then values.
    Also the Go app's 'change,<ms>,<what>,<old>,<new>' lines."""
    header, rows, changes = None, {}, []
    if not path.exists():
        return [], rows, changes
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith("change,"):
            changes.append(line.split(","))
            continue
        fields = line.removeprefix("row,").strip().split(",")
        if fields[0] == "time":
            header = fields
        elif header and len(fields) == len(header) and fields[0].isdigit():
            rows[int(fields[0])] = dict(zip(header, fields))
    return (header or ["time"])[1:], rows, changes


def kubelet_events(path):
    """The kubelet's resize events for the pod: [(Unix time, text)]. Kubernetes keeps their time in whole seconds (cut, not rounded), so each
    is put at the end of its second, the row it most likely belongs to. Repeats of the same message are merged into one event with a count,
    so a repeat shows only its first and last time."""
    if not path.exists() or not path.read_text().strip():
        return []
    out = []
    unix = lambda ts: datetime.datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp() + 0.999
    for ev in json.loads(path.read_text()).get("items", []):
        if not ev.get("reason", "").startswith("Resize"):
            continue
        why = re.search(r'"error":"([^:"]+)', ev.get("message", ""))
        text = f"kubelet {ev['reason']}" + (f": {why[1]}" if why else "")
        first, last, count = ev.get("firstTimestamp") or ev.get("eventTime"), ev.get("lastTimestamp"), ev.get("count") or 1
        out.append((unix(first), text))
        if count > 1 and last and last != first:
            out.append((unix(last), f"{text} (again; {count} times in all)"))
    return out


def per_s(rows, e, key, scale=1.0):
    """Change of a running total from second E-1 to E, per second of real time between the two samples, times scale."""
    a, b = rows.get(e - 1), rows.get(e)
    if not a or not b or "" in (a.get(key, ""), b.get(key, "")):
        return None
    dt = float(b["time"]) - float(a["time"])
    return (float(b[key]) - float(a[key])) / dt * scale if dt > 0 else None


def diff(rows, e, key):
    """Change of a counter from second E-1 to E."""
    a, b = rows.get(e - 1), rows.get(e)
    return int(b[key]) - int(a[key]) if a and b and a.get(key) and b.get(key) else None


def num(x, digits):
    return "" if x is None or x == "" else f"{float(x):.{digits}f}"


def build(out):
    """Write run.csv and checks.md. Returns (the checks as markdown, the failed checks)."""
    out = Path(out)
    raw = out / "raw"
    info = json.loads((raw / "run.json").read_text())
    rt, t0, duration = info["runtime"], info["t0"], info["duration_s"]
    load = {int(r["time"]) + 1: r for r in table(raw / "load_1s.csv")}   # wrk2's second S holds the requests due from S to S+1
    if not load:
        raise ValueError("no load data in raw/load_1s.csv")
    cg, host, gcc, wk = (keyed(table(raw / f)) for f in ("cgroup.csv", "host.csv", "gc_cpu.csv", "workers.csv"))
    app_header, app, changes = app_rows(raw / "app.log")
    seconds = range(min(load), max(load) + 1)
    gc = per_second(gc_log(raw / "gc.log.gz"), seconds) if rt == "java" and (raw / "gc.log.gz").exists() else {}

    # events: the driver's, plus the Go app's own view of GOMAXPROCS and GOMEMLIMIT changing
    events = [(float(r["time"]), r["event"], r["knob"]) for r in table(out / "events.csv")]
    events += [(int(c[1]) / 1000, f"app saw {c[2]}: {c[3] or '-'} -> {c[4]}", "") for c in changes if len(c) == 5 and c[2] not in APP_EVENTS_SKIPPED]
    events += [(t, what, "") for t, what in kubelet_events(raw / "pod_events.json")]
    events.sort(key=lambda ev: ev[0])   # by time only: same-time events keep the order they were written in
    knob, k, row_events = "", 0, {}
    for t, what, _ in events:
        row_events.setdefault(math.ceil(t), []).append(what)

    extra = {"java": ["gc_cpu_cores", "jvm_cpu_cores", "gc_cycles", "gc_live_mib", "gc_garbage_mib_s"],
             "python": ["workers", "workers_rss_mib", "worker_rss_max_mib", "main_rss_mib"], "go": []}[rt]
    columns = (["run_id", "time", "t", "phase", "event", info["knob_column"], "cpu_limit_cores", "mem_limit_mib",
                "req_due", "req_sent", "req_answered", "req_failed", "req_unanswered",
                "lat_mean_ms", "lat_p50_ms", "lat_p90_ms", "lat_p99_ms", "lat_max_ms",
                "cpu_used_cores", "cpu_user_cores", "cpu_system_cores", "cpu_throttled_ms", "cpu_throttled_periods", "cpu_pressure_ms",
                "mem_current_mib", "mem_anon_mib", "mem_file_mib", "mem_shmem_mib", "mem_kernel_mib", "mem_max_hits", "mem_oom_kills",
                "mem_pressure_some_ms", "mem_pressure_full_ms", "cgroup_late_ms", "clock_ghz", "temp_c", "speed_limit_pct", "on_charger"]
               + extra + [f"app_{h}" for h in app_header])
    rows = []
    for e in seconds:
        while k < len(events) and events[k][0] <= e:
            knob = events[k][2] if events[k][2] != "" else knob
            k += 1
        t = e - t0
        c, ld, h = cg.get(e, {}), load.get(e, {}), host.get(e, {})
        mib = lambda key: num(int(c[key]) / MIB, 1) if c.get(key) else ""
        r = {"run_id": info["run_id"], "time": e, "t": t, "phase": "warmup" if t <= 0 else "measured" if t <= duration else "after",
             "event": "; ".join(row_events.get(e, [])), info["knob_column"]: knob,
             "cpu_limit_cores": num(c.get("cpu_limit_cores"), 3), "mem_limit_mib": mib("memory_limit_bytes"),
             "req_due": ld.get("due", ""), "req_sent": ld.get("sent", ""), "req_answered": ld.get("answered", ""),
             "req_failed": ld.get("failed", ""), "req_unanswered": ld.get("unanswered", ""),
             **{f"lat_{p}_ms": ld.get(f"latency_{p}_ms", "") for p in ("mean", "p50", "p90", "p99", "max")},
             "cpu_used_cores": num(per_s(cg, e, "cpu_usage_us_total", 1e-6), 3),
             "cpu_user_cores": num(per_s(cg, e, "cpu_user_us_total", 1e-6), 3),
             "cpu_system_cores": num(per_s(cg, e, "cpu_system_us_total", 1e-6), 3),
             "cpu_throttled_ms": num(per_s(cg, e, "cpu_throttled_us_total", 1e-3), 1),
             "cpu_throttled_periods": num(diff(cg, e, "cpu_throttled_periods_total"), 0),
             "cpu_pressure_ms": num(per_s(cg, e, "cpu_pressure_some_us_total", 1e-3), 1),
             "mem_current_mib": mib("memory_current_bytes"), "mem_anon_mib": mib("memory_anon_bytes"), "mem_file_mib": mib("memory_file_bytes"),
             "mem_shmem_mib": mib("memory_shmem_bytes"), "mem_kernel_mib": mib("memory_kernel_bytes"),
             "mem_max_hits": num(diff(cg, e, "memory_events_max_total"), 0), "mem_oom_kills": num(diff(cg, e, "memory_events_oom_kill_total"), 0),
             "mem_pressure_some_ms": num(per_s(cg, e, "memory_pressure_some_us_total", 1e-3), 1),
             "mem_pressure_full_ms": num(per_s(cg, e, "memory_pressure_full_us_total", 1e-3), 1),
             "cgroup_late_ms": c.get("late_ms", ""), "clock_ghz": h.get("clock_ghz", ""), "temp_c": h.get("temp_c", ""),
             "speed_limit_pct": h.get("speed_limit_pct", ""), "on_charger": h.get("on_charger", "")}
        if rt == "java":
            g = gc.get(e, {})
            r |= {"gc_cpu_cores": num(per_s(gcc, e, "gc_cpu_s_total"), 3), "jvm_cpu_cores": num(per_s(gcc, e, "java_cpu_s_total"), 3),
                  "gc_cycles": g.get("cycles", ""), "gc_live_mib": num(g.get("live"), 0), "gc_garbage_mib_s": num(g.get("garbage"), 1)}
        if rt == "python":
            w = wk.get(e, {})
            r |= {key: w.get(key, "") for key in extra}
        r |= {f"app_{h}": app.get(e, {}).get(h, "") for h in app_header}
        rows.append(r)
    with open(out / "run.csv", "w", newline="") as f:
        w = csv.DictWriter(f, columns)
        w.writeheader()
        w.writerows(rows)
    return check(out, info, rows, {"kernel cgroup files": cg, "wrk2": load, "laptop clock": host,
                                   **({"Java GC CPU": gcc} if rt == "java" else {}), **({"Gunicorn workers": wk} if rt == "python" else {})},
                 app, bool(app_header and app), events)


def check(out, info, rows, sources, app, has_app_rows, events):
    """The checks on every run (CHECKLIST phase 3). FAIL marks the run failed; NOTE is information."""
    measured = [r for r in rows if r["phase"] == "measured"]
    n, results = len(measured), []
    add = lambda name, ok, details: results.append((name, "PASS" if ok is True else "FAIL" if ok is False else "NOTE", details))
    add("measured seconds", n == info["duration_s"], f"{n} of {info['duration_s']}")
    for name, src in sources.items():
        missing = [r["t"] for r in measured if r["time"] not in src]
        add(f"no second missing: {name}", not missing, f"{n - len(missing)} of {n}" + (f"; missing at t = {', '.join(map(str, missing[:10]))}" if missing else ""))
    if has_app_rows:  # the app's own clock isn't on the full second (Go's ticker), so a gap here is information only
        missing = [r["t"] for r in measured if r["time"] not in app]
        add("no second missing: the app's own rows", True if not missing else None, f"{n - len(missing)} of {n}" + (f"; missing at t = {', '.join(map(str, missing[:10]))}" if missing else ""))
    late = [float(r["cgroup_late_ms"]) for r in measured if r["cgroup_late_ms"] != ""]
    add(f"cgroup samples at most {MAX_LATE_MS} ms late", bool(late) and max(late) <= MAX_LATE_MS,
        f"latest {max(late):.1f} ms, median {sorted(late)[len(late) // 2]:.1f} ms" if late else "no samples")
    speeds = sorted({r["speed_limit_pct"] for r in measured})
    add("speed limit 65 in every measured second (D-018)", None if info.get("trial") else speeds == ["65"], f"seen: {', '.join(speeds) or 'none'}")
    power = sorted({r["on_charger"] for r in measured})
    add("on the charger in every measured second (D-023)", None if info.get("trial") or power in ([], [""]) else power == ["1"],
        "yes" if power == ["1"] else "not recorded (older sampler)" if power in ([], [""]) else
        f"on battery in {sum(r['on_charger'] == '0' for r in measured)} of {n} seconds")
    total = lambda key: sum(int(r[key]) for r in measured if r[key] != "")
    add("requests answered", None, f"{total('req_answered')} answered of {total('req_due')} due, {total('req_sent')} sent; "
        f"{total('req_failed')} failed, {total('req_unanswered')} unanswered")
    add("OOM kills", None, str(total("mem_oom_kills")))
    t0 = info["t0"]
    add("events", None, "; ".join(f"t = {t - t0:.1f} s {what}" for t, what, _ in events) or "none")
    text = "| Check | Result | Details |\n|---|---|---|\n" + "\n".join(f"| {a} | {b} | {c} |" for a, b, c in results)
    (out / "checks.md").write_text(f"# Checks of run {info['run_id']}\n\n{text}\n")
    return text, [f"check failed: {a} ({c})" for a, b, c in results if b == "FAIL"]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    text, failed = build(sys.argv[1])
    print(text)
    sys.exit(1 if failed else 0)
