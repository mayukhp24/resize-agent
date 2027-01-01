"""Write the configs and the run list of the varied Java runs: the two training apps with other settings, each run with its own traffic (D-030). No sudo.

    python3 scripts/run/make_varied.py

Why: trained on one app, the heap need model is no better than "same as now" on the other (D-027). In the dataset both Java apps have one setting each, so the model has
seen two kinds of behaviour only: data in use that never moves (keywords) and data in use that follows the last 60 s of traffic with almost no garbage (sessions).
Here the amount of data, the garbage per request, the CPU per request and how fast the data follows the traffic all change. The two apps only: nothing is taken from the
held-out search app (D-005, D-022).
Pods and resizes as in make_changing.py: normal (2 -> 3 -> 2 CPUs and GiB) and AWS size (400m -> 800m -> 400m, 1 -> 2 -> 1 GiB) at 160 and 320 s, heap limit following.
Traffic: the same four levels (1/3, 2/3, 1 and 1.2 of the rate R), but levels and how long each is held (10 to 80 s) are drawn at random, from a fixed seed per run.
9 settings x 2 pod sizes x 2 traffics = 36 runs, about 6 h 30 min. One setting per app is only for testing: TEST in ml/compare_varied.py, fixed before the run.

    bash scripts/run/unattended.sh scripts/run/campaigns/varied.txt
"""
import math
import random
from pathlib import Path

from make_changing import DOWN, DURATION, FILES, LEVELS, SHARE, SIZES, UP, level_at

here = Path(__file__).resolve().parent
KW, SS = "app=keywords docs={} words={} vocab=50000", "app=sessions size_kib={} ttl_s={} reads={}"
# app, setting: settings of the app and rate R per pod size, warmup s, what is different. The dataset has 1000 documents of 10000 words; sessions of 16 KiB kept 60 s, 4 read.
# R keeps the keyword finder's pod about 60% busy, as in the pilot; CPU per request from tries in the cloud next to the dataset's settings. For the session store R sets the data in use.
CASES = {
    ("keywords", "few"): (KW.format(300, 10000), 335, KW.format(300, 10000), 55, 90, "a third of the documents: little data in use"),
    ("keywords", "many"): (KW.format(4000, 10000), 300, KW.format(2000, 10000), 55, 90, "4 times the documents (2 times at AWS size): much data in use, and garbage"),
    ("keywords", "short"): (KW.format(4000, 2500), 1050, KW.format(4000, 2500), 175, 90, "short documents: many small requests"),
    ("keywords", "long"): (KW.format(500, 40000), 90, KW.format(500, 40000), 16, 90, "long documents: few big requests, garbage in bursts"),
    ("sessions", "small"): (SS.format(2, 60, 4), 2500, SS.format(2, 60, 4), 1200, 90, "sessions of 2 KiB: many requests, more CPU and garbage for the same data"),
    ("sessions", "big"): (SS.format(64, 20, 4), 400, SS.format(64, 20, 4), 150, 90, "sessions of 64 KiB kept 20 s"),
    ("sessions", "reads"): (SS.format(16, 30, 400), 900, SS.format(16, 30, 400), 200, 90, "400 sessions read per request: busy CPU and moving data"),
    ("sessions", "brief"): (SS.format(16, 10, 4), 1800, SS.format(16, 10, 4), 900, 90, "sessions kept 10 s: the data follows the traffic quickly"),
    ("sessions", "lasting"): (SS.format(16, 120, 4), 250, SS.format(16, 120, 4), 100, 150, "sessions kept 120 s: the data follows the traffic slowly"),
}
TRAFFICS = (1, 2)
# The settings that ask most of the CPU, the heap or the load generator come first, so that mistakes in the rates show in the first hour and a half
ORDER = ("short", "reads", "small", "many", "long", "brief", "big", "few", "lasting")


def traffic(seed):
    """(start, level) from t = 0. Levels never repeat in a row; changes stay 10 s or more from the resizes and from the end."""
    rng, t, plan = random.Random(seed), 0, []
    while t <= DURATION - 10:
        plan.append((t, rng.choice([i for i in range(len(LEVELS)) if not plan or i != plan[-1][1]])))
        t += round(10 * 8 ** rng.random())
        for r in (UP, DOWN):
            if abs(t - r) < 10:
                t = r + 10
    return plan


def layers(plan, rates, conns, warmup):
    """One wrk2 for every stretch in which a layer of the load is on: (start, seconds, rate, connections). Warmup at R."""
    out = []
    for layer in (1, 2, 3):
        on = None
        for t in range(-warmup, DURATION + 1):
            active = t < DURATION and level_at(plan, t) >= layer
            if active and on is None:
                on = t
            elif not active and on is not None:
                out.append((on, t - on, rates[layer], conns[layer]))
                on = None
    return sorted(out)


def config(app, setting, size, k):
    args, rate, args_aws, rate_aws, warmup, why = CASES[app, setting]
    if size == "aws":
        args, rate = args_aws, rate_aws
    Z, name = SIZES[size], f"vr-{app}-java-{setting}{SIZES[size]['suffix']}-{k}"
    plan = traffic(f"{app} {setting} {size} {k}")
    rates = [max(1, round(rate * f)) for f in SHARE]
    conns = [min(r, 25, math.ceil(r / 15)) for r in rates]          # about 15 requests/s per connection as in the dataset (12 to 17), at most 100 connections in all
    lines = [
        f"# Varied Java run (D-030): {app}, {why}. Made by scripts/run/make_varied.py; change that, not this file.",
        f"# Level from t = 0 (start s, share of R = {rate} requests/s), drawn at random from a fixed seed: {', '.join(f'{a} s {LEVELS[i]}' for a, i in plan)}.",
        f"# Pod: {Z['text']} at {UP} and {DOWN} s, heap limit following each resize.",
        f'name = "{name}"', 'runtime = "java"', f"warmup_s = {warmup}", f"duration_s = {DURATION}",
        f'notes = "Varied Java run for the ML (D-030): {app}, {setting} ({why}), R = {rate} requests/s, traffic {k}; {Z["text"]}."',
        "", "[app]", 'pod = "scripts/run/apps/java-app.yaml"', f"files = {FILES['java']}", "port = 8080", f'path = "/{app}"',
        f'vars = {{APP_ARGS = "{args}", UNCOMMIT_DELAY = "10"}}',
        "", "[pod]", f"cpu = {Z['small'][0]}", f"memory = {Z['small'][1]}", f"cores = \"{Z['cores']}\"", "", "[start]", *Z["start"]["java"],
        "", "[load]", f"rate = {rates[0]}            # base: R/3", f"connections = {conns[0]}", ""]
    for a, f, r, c in layers(plan, rates, conns, warmup):
        lines += ["[[load.step]]", f"at_s = {a}", f"for_s = {f}", f"rate = {r}", f"connections = {c}", ""]
    lines += ["[[event]]", f"at_s = {UP}", f"cpu = {Z['big'][0]}", f"memory = {Z['big'][1]}", Z["up"]["java"], "",
              "[[event]]", f"at_s = {DOWN}", f"cpu = {Z['small'][0]}", f"memory = {Z['small'][1]}", Z["down"]["java"]]
    return name, "\n".join(lines) + "\n"


if __name__ == "__main__":
    runs = []
    for k in TRAFFICS:                       # every setting once before any comes again, so a night cut short still has them all
        for app, setting in sorted(CASES, key=lambda c: ORDER.index(c[1])):
            for size in SIZES:
                name, text = config(app, setting, size, k)
                (here / f"configs/{name}.toml").write_text(text)
                runs.append(name)
    head = [f"# Varied Java runs for the ML (D-030): {len(CASES)} settings x {len(SIZES)} pod sizes x {len(TRAFFICS)} traffics = {len(runs)} runs, about 6 h 30 min. Made by scripts/run/make_varied.py.",
            "#   bash scripts/run/unattended.sh scripts/run/campaigns/varied.txt   (waits for the browser to close and for mains power)",
            "# Afterwards: ml/compare_varied.py, rules fixed before the run"]
    (here / "campaigns/varied.txt").write_text("\n".join(head + [f"scripts/run/configs/{n}.toml  {n[:-2]}-r{n[-1]}" for n in runs]) + "\n")
    print(len(runs), "runs")
