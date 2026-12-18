"""The pilot's verdicts (CHECKLIST phase 5, D-006, D-023), with every rule fixed here BEFORE the runs.

    python3 scripts/checks/pilot/summarize.py <date>        e.g. 2026-12-18; reads experiments/results/<date>_pilot-*
                                                            and writes experiments/results/<date>_pilot/summary.md

1. Repeatability. Each setup (keyword finder and session store x Java, Python, Go) ran 3 times. Each run has three stretches:
   - before:          t in (20, 100], at 2 CPUs / 2 GiB
   - after increase:  from 20 s after the pod has its new limits and knob (3 CPUs / 3 GiB) to t = 200
   - after decrease:  from 20 s after the pod is back at 2 CPUs / 2 GiB (a Java decrease can wait ~40 s for the kubelet) to t = 300
   In each stretch: CPU used (mean), memory in use (mean), median and p99 latency (over every request due in the stretch,
   counted from the moment it was due, D-017). A metric repeats if (highest - lowest) / mean of the 3 repeats is at most 10%;
   for the two latencies a difference of at most 1 ms also counts, because wrk2 can't measure finer (D-017).
   GO for the pilot: every metric repeats in every stretch of every setup, and all 18 runs have status ok. A run that failed before its
   load started (nothing measured), or that ran partly on battery (SET_ASIDE below), is kept and replaced by its redo, rNb
   (added 2026-12-18 after the Python installs failed on DNS and the mains power went off; decided without looking at the runs' numbers).
2. AWS-size rates (D-011): the keyword finder at 0.4 CPUs should keep about two thirds of its CPUs busy, as at the normal size
   (60 to 64%, LOG 2026-12-18). Passes if CPU used / CPU limit for t in (10, 50] is 55 to 75%; otherwise the rate that would give
   65% is printed (rate x 65% / measured share). The session store's numbers are shown for information.
3. k (D-020) on the study's Java apps. In each k run the heap limit steps through 11 values, 45 s each. For each step, the last
   30 s: cleanup CPU (mean gc_cpu_cores), data in use L (median gc_live_mib) and cleanups per second (gc_cycles / 30).
   Fit, as in D-020: cleanup CPU = a + k x L x cleanups per second, one k for both apps and an a for each app (they are different
   apps, so the CPU their cleanup threads use between cleanups may differ). Each app's own k is shown too.
   D-020 STAYS (k = 29.6 us) if the pooled k is within 15% of it (25.2 to 34.0 us). Otherwise the pooled k replaces it (new
   DECISIONS entry). k only matters where garbage comes fast: the share it adds to the heap need, g x k / (x x S), is shown per app.
"""
import csv
import gzip
import json
import statistics as st
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
LIMIT, LAT_MS = 0.10, 1.0
AWS_BAND, AWS_TARGET = (0.55, 0.75), 0.65
K_OLD, K_BAND, X_D020 = 29.6e-6, 0.15, 0.035
# Runs set aside although their status is ok, decided from the laptop's state alone (never from their numbers); their redo rNb counts instead.
SET_ASIDE = {"pilot-keywords-java-r3": "the mains power went off during its measured part, about 16:54 to 16:58 IST; its sampler didn't yet record the charger",
             "pilot-keywords-python-r1b": "the run driver crashed at t = 213 s on a negative sleep, a bug in run.py, fixed after it"}
SETUPS = [(a, r) for a in ("keywords", "sessions") for r in ("java", "python", "go")]
METRICS = [("CPU used", "CPUs", False), ("memory in use", "MiB", False), ("median latency", "ms", True), ("p99 latency", "ms", True)]


def rows(run):
    with open(run / "run.csv", newline="") as f:
        return list(csv.DictReader(f))


def val(r, c):
    return float(r[c]) if r.get(c) not in (None, "") else None


def mean_of(rs, c):
    v = [x for x in (val(r, c) for r in rs) if x is not None]
    return st.mean(v) if v else float("nan")


def status(run):
    return next((l[len("- Status: "):] for l in (run / "meta.md").read_text().splitlines() if l.startswith("- Status: ")), "unknown")


def settled(run, t0, after_t):
    """t at which the first resize after after_t had both limits applied, and its knob set if that came later."""
    seen = {}
    with open(run / "events.csv", newline="") as f:
        for e in csv.DictReader(f):
            t = float(e["time"]) - t0
            if t < after_t:
                continue
            for key in ("cpu limit applied", "memory limit applied", "knob set", "resize not applied"):
                if e["event"].startswith(key) and key not in seen:
                    seen[key] = t
    if "resize not applied" in seen or not {"cpu limit applied", "memory limit applied"} <= set(seen):
        return None
    return max(v for k, v in seen.items() if k != "resize not applied")


def load_started(run):
    f = run / "raw/run.json"
    return f.exists() and "t0" in json.loads(f.read_text())


def percentile(ordered, p):
    return ordered[max(0, int(-(-len(ordered) * p // 100)) - 1)]


def stretch_numbers(run):
    info = json.loads((run / "raw/run.json").read_text())
    t0, data = info["t0"], rows(run)
    up, down = settled(run, t0, 100), settled(run, t0, 200)
    bounds = {"before": (20, 100), "after increase": (None if up is None else up + 20, 200),
              "after decrease": (None if down is None else down + 20, 300)}
    with gzip.open(run / "raw/load_requests.csv.gz", "rt", newline="") as f:
        reqs = [tuple(map(int, r)) for r in list(csv.reader(f))[1:]]
    out = {}
    for name, (a, b) in bounds.items():
        if a is None or a >= b:
            out[name] = None
            continue
        rs = [r for r in data if r["phase"] == "measured" and a < float(r["t"]) <= b]
        # a request due in [t0 + t - 1, t0 + t) belongs to row t (scripts/run/README.md), so rows (a, b] are requests due in [t0 + a, t0 + b)
        lat = sorted((done - due) / 1000 for due, sent, done, code in reqs if (t0 + a) * 1e6 <= due < (t0 + b) * 1e6 and done)
        out[name] = {"seconds": len(rs), "CPU used": mean_of(rs, "cpu_used_cores"), "memory in use": mean_of(rs, "mem_current_mib"),
                     "median latency": percentile(lat, 50) if lat else float("nan"), "p99 latency": percentile(lat, 99) if lat else float("nan")}
    return out, up, down


def repeatability(day, lines):
    lines += ["## 1. Repeatability (3 repeats of each setup)", "",
              f"A metric repeats if (highest - lowest) / mean is at most {LIMIT:.0%}; for latency, a difference of at most {LAT_MS:g} ms also counts.", "",
              "| Setup | Stretch | Metric | Repeat 1 | Repeat 2 | Repeat 3 | Spread | Repeats? |", "|---|---|---|---|---|---|---|---|"]
    every, bad_runs, waits = True, [], []
    for app, rt in SETUPS:
        runs, replaced = [], []
        for i in (1, 2, 3):
            # a run that failed before its load started, or is set aside, is kept, and its redo (rNb, then rNc, ...) counts instead
            tries = [REPO / f"experiments/results/{day}_pilot-{app}-{rt}-r{i}{x}" for x in ("", "b", "c", "d")]
            tries = [t for t in tries if (t / "meta.md").exists()] or tries[:1]
            use = tries[-1]
            for t in tries[:-1]:
                why = SET_ASIDE.get(t.name[len(day) + 1:]) or (None if load_started(t) else status(t))
                if not why:
                    use = t
                    break
                replaced.append(f"{t.name} ({why})")
            runs.append(use)
        if replaced:
            lines.append(f"| {app} {rt} | | replaced by their redo: {'; '.join(replaced)} | | | | | |")
        missing = [r.name for r in runs if not (r / "run.csv").exists()]
        if missing:
            lines.append(f"| {app} {rt} | | missing: {', '.join(missing)} | | | | | **no** |")
            every = False
            continue
        bad_runs += [f"{r.name} ({status(r)})" for r in runs if status(r) != "ok"]
        got = [stretch_numbers(r) for r in runs]
        waits.append(f"{app} {rt}: increase settled after " + ", ".join(f"{g[1] - 100:.1f}" if g[1] is not None else "never" for g in got)
                     + " s; decrease after " + ", ".join(f"{g[2] - 200:.1f}" if g[2] is not None else "never" for g in got) + " s")
        for stretch in ("before", "after increase", "after decrease"):
            for metric, unit, is_lat in METRICS:
                v = [g[0][stretch][metric] if g[0][stretch] else float("nan") for g in got]
                if any(x != x for x in v):
                    ok, spread = False, "n/a"
                else:
                    gap, m = max(v) - min(v), st.mean(v)
                    ok = (m > 0 and gap / m <= LIMIT) or (is_lat and gap <= LAT_MS)
                    spread = f"{100 * gap / m:.1f}%" + (f" ({gap:.2f} ms)" if is_lat else "")
                every &= ok
                fmt = (lambda x: f"{x:.3f}") if unit == "CPUs" else (lambda x: f"{x:.0f}") if unit == "MiB" else (lambda x: f"{x:.2f}")
                lines.append(f"| {app} {rt} | {stretch} | {metric} ({unit}) | " + " | ".join(fmt(x) for x in v) + f" | {spread} | {'yes' if ok else '**no**'} |")
    go = every and not bad_runs
    lines += ["", "Seconds from asking for a resize until the pod had its new limits (and knob):", ""] + [f"- {w}" for w in waits]
    lines += ["", f"Runs not ok: {', '.join(bad_runs) or 'none'}", "",
              f"**Verdict: {'GO' if go else 'NOT YET'}** " + ("(every metric repeats in every stretch, all runs ok)" if go else
                                                             "(see the rows marked no; fix the noise source and repeat, CHECKLIST phase 5)"), ""]
    return go


def aws(day, lines):
    lines += ["## 2. AWS-size rates (0.4 CPUs / 1 GiB at the start)", "",
              f"The keyword finder should keep {AWS_BAND[0]:.0%} to {AWS_BAND[1]:.0%} of its CPUs busy in t (10, 50].", "",
              "| Run | Status | Rate | CPU used / limit | Memory in use (MiB) | Passes? |", "|---|---|---|---|---|---|"]
    every = True
    for app, rt in SETUPS:
        run = REPO / f"experiments/results/{day}_pilot-aws-{app}-{rt}"
        if not (run / "run.csv").exists():
            lines.append(f"| {run.name} | missing | | | | **no** |")
            every = False
            continue
        rs = [r for r in rows(run) if r["phase"] == "measured" and 10 < float(r["t"]) <= 50]
        share = mean_of(rs, "cpu_used_cores") / mean_of(rs, "cpu_limit_cores")
        rate = int(next(l for l in (run / "config.toml").read_text().splitlines() if l.startswith("rate")).split("=")[1].split("#")[0])
        if app == "keywords":
            ok = AWS_BAND[0] <= share <= AWS_BAND[1] and status(run) == "ok"
            every &= ok
            verdict = "yes" if ok else f"**no**: rate {round(rate * AWS_TARGET / share)} would give {AWS_TARGET:.0%}"
        else:
            verdict = "for information"
        lines.append(f"| {run.name} | {status(run)} | {rate} | {share:.0%} | {mean_of(rs, 'mem_current_mib'):.0f} | {verdict} |")
    lines.append("")
    return every


def k_fit(day, lines):
    lines += ["## 3. k of D-020 on the study's Java apps", "",
              "| App | Heap limit (MiB) | Cleanup CPU (CPUs) | Data in use L (MiB) | Cleanups / s | L x cleanups / s |", "|---|---|---|---|---|---|"]
    pts, extra = {}, {}
    for app in ("keywords", "sessions"):
        run = REPO / f"experiments/results/{day}_pilot-k-{app}-java"
        if not (run / "run.csv").exists():
            lines.append(f"| {app} | missing | | | | |")
            continue
        data = [r for r in rows(run) if r["phase"] == "measured"]
        pts[app] = []
        for i in range(11):
            w = [r for r in data if 45 * i + 15 < float(r["t"]) <= 45 * (i + 1)]
            if not any(val(r, "gc_live_mib") is not None for r in w):
                lines.append(f"| {app} | step {i + 1}: no data | | | | |")
                continue
            live = st.median(x for x in (val(r, "gc_live_mib") for r in w) if x is not None)
            cyc = sum(val(r, "gc_cycles") or 0 for r in w) / len(w)
            cpu = mean_of(w, "gc_cpu_cores")
            limit = st.median(val(r, "knob_softmax_mib") for r in w)
            pts[app].append((live * cyc, cpu))
            lines.append(f"| {app} | {limit:.0f} | {cpu:.4f} | {live:.0f} | {cyc:.2f} | {live * cyc:.0f} |")
        g = st.median(x for x in (val(r, "gc_garbage_mib_s") for r in data) if x is not None)
        free = st.median(val(r, "cpu_limit_cores") - (val(r, "cpu_used_cores") - val(r, "gc_cpu_cores")) for r in data
                         if None not in (val(r, "cpu_limit_cores"), val(r, "cpu_used_cores"), val(r, "gc_cpu_cores")))
        extra[app] = (g, free)
    lines.append("")
    if not pts:
        lines.append("No k runs found.")
        return None

    def slope(groups):
        sxy = sum((x - st.mean(p[0] for p in g)) * (y - st.mean(p[1] for p in g)) for g in groups for x, y in g)
        sxx = sum((x - st.mean(p[0] for p in g)) ** 2 for g in groups for x, _ in g)
        k = sxy / sxx
        res = [(y - st.mean(p[1] for p in g)) - k * (x - st.mean(p[0] for p in g)) for g in groups for x, y in g]
        dof = sum(len(g) for g in groups) - len(groups) - 1
        se = (sum(e * e for e in res) / dof / sxx) ** 0.5 if dof > 0 else float("nan")
        return k, se

    k, se = slope(list(pts.values()))
    lines += [f"- Both apps together (an a for each app): **k = {1e6 * k:.1f} µs** per MiB of data in use, per cleanup "
              f"(± {1.96e6 * se:.1f} µs, 95%). D-020 used 29.6 µs."]
    for app, p in pts.items():
        ka, sa = slope([p])
        g, free = extra[app]
        lines.append(f"- {app} alone: k = {1e6 * ka:.1f} µs (± {1.96e6 * sa:.1f}); garbage {g:.0f} MiB/s, CPU left free {free:.2f}: "
                     f"k's part of the heap need, g x k / (x x S), is {100 * g * K_OLD / (X_D020 * free):.1f}% of L with D-020's k")
    keep = abs(k - K_OLD) <= K_BAND * K_OLD
    lines += ["", f"**Verdict: {'D-020 stays, k = 29.6 µs' if keep else f'k changes to {1e6 * k:.1f} µs (new DECISIONS entry)'}** "
              f"(rule: keep if within {K_BAND:.0%}, {1e6 * K_OLD * (1 - K_BAND):.1f} to {1e6 * K_OLD * (1 + K_BAND):.1f} µs)", ""]
    return keep


def main():
    day = sys.argv[1]
    out = REPO / f"experiments/results/{day}_pilot"
    out.mkdir(exist_ok=True)
    lines = [f"# Pilot, {day}: summary", "", "Rules fixed before the runs: `scripts/checks/pilot/summarize.py` (docstring). Runs: "
             f"`experiments/results/{day}_pilot-*`, made by `scripts/run/campaign.py scripts/run/campaigns/pilot.txt`.", ""]
    go = repeatability(day, lines)
    aws_ok = aws(day, lines)
    keep = k_fit(day, lines)
    lines[4:4] = [f"- Repeatability: **{'GO' if go else 'NOT YET'}**", f"- AWS-size rates: **{'confirmed' if aws_ok else 'to change'}**",
                  f"- k: **{'D-020 stays' if keep else 'missing' if keep is None else 'changes'}**", ""]
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
