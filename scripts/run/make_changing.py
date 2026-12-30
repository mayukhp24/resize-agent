"""Write the changing-load configs scripts/run/configs/changing-<app>-<runtime>-<pattern>[-aws].toml (CHECKLIST phase 8, dataset). No sudo.

    python3 scripts/run/make_changing.py

A base load of R/3 for the whole run, plus load steps (each its own wrk2 at a steady rate, scripts/run/README.md) that bring it to
2/3 R, R or 1.2 R, where R is the pilot's rate for that app and runtime. Three patterns: steps (levels held 30 to 50 s), spikes
(mostly 2/3 R, 10 s spikes to 1.2 R, 20 s dips to 1/3 R), waves (a staircase up and down, 20 s a step, 120 s a wave). The same
pattern every repeat, so repeats can be compared. Load changes stay 10 s or more away from the resizes at 160 and 320 s.
Each layer of the load (base, +1/3 R, +1/3 R, +0.2 R) is one wrk2 while that layer is on, so a level change starts or stops one or two wrk2.
Two pod sizes, as the steady runs (D-025): normal (2 -> 3 -> 2 CPUs and GiB) and AWS size (D-011: 400m -> 800m -> 400m CPUs, 1 -> 2 -> 1 GiB,
files ending -aws), where R is the AWS-size rate of steady-<app>-<runtime>-aws.toml. The ML is tested at AWS size, so it trains on both.
"""
from pathlib import Path
out = Path(__file__).resolve().parent / "configs"
FILES = {"python": '["apps/python/requirements.txt", "apps/python/testapp.py", "apps/python/common.py", "apps/python/keywords.py", "apps/python/sessions.py", "apps/python/search.py"]',
         "go": '["apps/go/go.mod", "apps/go/main.go", "apps/go/splitmix.go", "apps/go/keywords.go", "apps/go/sessions.go", "apps/go/search.go", "apps/go/rows.go"]',
         "java": '["apps/java/pom.xml", "apps/java/src/main/resources/application.properties", "apps/java/src/main/java/app/TestApp.java", "apps/java/src/main/java/app/Settings.java", "apps/java/src/main/java/app/SplitMix64.java", "apps/java/src/main/java/app/Keywords.java", "apps/java/src/main/java/app/Sessions.java", "apps/java/src/main/java/app/Search.java", "apps/java/src/main/java/app/Rows.java"]'}
ARGS = {"keywords": "app=keywords docs=1000 words=10000 vocab=50000", "sessions": "app=sessions size_kib=16 ttl_s=60 reads=4"}
PILOT = {("java", "keywords"): (335, 20), ("java", "sessions"): (600, 50), ("python", "keywords"): (165, 10),
         ("python", "sessions"): (600, 50), ("go", "keywords"): (535, 30), ("go", "sessions"): (600, 50)}
AWS = {("java", "keywords"): (55, 8), ("java", "sessions"): (200, 20), ("python", "keywords"): (35, 4),     # AWS-size rates, as
       ("python", "sessions"): (200, 20), ("go", "keywords"): (100, 12), ("go", "sessions"): (200, 20)}   # steady-*-aws.toml
WARMUP, DURATION, UP, DOWN = 90, 480, 160, 320
# Per size: name suffix, pod at start / after the resize up, cores, starting settings, settings after the resize up and back down
SIZES = {
    "normal": dict(suffix="", rates=PILOT, small=('"2"', '"2Gi"'), big=('"3"', '"3Gi"'), cores="0,2,4,6",
                   text="2 -> 3 -> 2 CPUs and GiB", rtext="the pilot's rate (about two thirds of 2 CPUs busy for the keyword finder)",
                   start={"java": ['xmx = "3Gi"            # the resize ceiling (D-002)', 'softmax = "1Gi"'], "python": ["workers = 2"],
                          "go": ['gomemlimit = "1536Mi"   # 75% of the pod\'s memory', 'gogc = "100"']},
                   up={"java": "knob_share = 0.75", "python": "knob = 3", "go": "knob_share = 0.75"},
                   down={"java": 'knob = "1Gi"', "python": "knob = 2", "go": 'knob = "1536Mi"'}),
    "aws": dict(suffix="-aws", rates=AWS, small=('"400m"', '"1Gi"'), big=('"800m"', '"2Gi"'), cores="0,2",
                text="AWS size (D-011: 400m -> 800m -> 400m CPUs, 1 -> 2 -> 1 GiB)",
                rtext="the AWS-size rate of the steady runs (about two thirds of 400m busy for the keyword finder)",
                start={"java": ['xmx = "2Gi"            # the resize ceiling (D-002)', 'softmax = "512Mi"'], "python": ["workers = 1"],
                       "go": ['gomemlimit = "768Mi"   # 75% of the pod\'s memory', 'gogc = "100"']},
                up={"java": "knob_share = 0.75", "python": "knob = 2", "go": "knob_share = 0.75"},
                down={"java": 'knob = "512Mi"', "python": "knob = 1", "go": 'knob = "768Mi"'}),
}
LEVELS = ["1/3", "2/3", "1", "1.2"]           # of the pilot rate R; level index i: base + layers 1..i
SHARE = [1 / 3, 1 / 3, 1 / 3, 0.2]             # base, layer 1, layer 2, layer 3, as shares of R

def steps():     # (start, level index) from t = 0; held until the next start. Changes kept away from the resizes at 160 and 320 s
    return [(0, 1), (45, 3), (85, 0), (125, 2), (175, 3), (215, 1), (255, 0), (290, 2), (340, 0), (380, 3), (420, 1), (450, 2)]
def spikes():    # mostly 2/3 R, 10 s spikes to 1.2 R, three 20 s dips to 1/3 R
    s = [(0, 1)]
    for a in (30, 95, 140, 200, 245, 290, 360, 410, 450):
        s += [(a, 3), (a + 10, 1)]
    for a in (60, 220, 385):
        s += [(a, 0), (a + 20, 1)]
    return sorted(s)
def waves():     # staircase up and down, 20 s per step, 120 s per wave, starting 10 s in
    cycle = [0, 1, 2, 3, 2, 1]
    s, t, k = [(0, 1)], 10, 0
    while t < DURATION:
        s.append((t, cycle[k % 6])); t += 20; k += 1
    return s
PATTERNS = {"steps": steps, "spikes": spikes, "waves": waves}

def level_at(plan, t):
    if t < 0:
        return 2                               # warmup at the pilot rate, as in the pilot
    return [i for a, i in plan if a <= t][-1]

for size, Z in (SIZES.items() if __name__ == "__main__" else ()):     # make_heapneed.py imports the settings above
  for (rt, app), (R, C) in Z["rates"].items():
    for pname, pat in PATTERNS.items():
        plan = pat()
        for a, _ in plan:
            assert not any(abs(a - r) < 10 for r in (UP, DOWN)) or a == 0, (pname, a)
        rates = [max(1, round(R * f)) for f in SHARE]
        conns = [max(1, min(rates[k], round(C * SHARE[k]))) for k in range(4)]
        stepl = []
        for layer in (1, 2, 3):
            on = None
            for t in range(-WARMUP, DURATION + 1):
                active = t < DURATION and level_at(plan, t) >= layer
                if active and on is None:
                    on = t
                elif not active and on is not None:
                    stepl.append((on, t - on, rates[layer], conns[layer])); on = None
        stepl.sort()
        name = f"changing-{app}-{rt}-{pname}{Z['suffix']}"
        size_lines = [f"cpu = {Z['small'][0]}", f"memory = {Z['small'][1]}", f"cores = \"{Z['cores']}\""]
        start = Z["start"][rt]
        vars_ = f'{{APP_ARGS = "{ARGS[app]}"' + (', UNCOMMIT_DELAY = "10"}' if rt == "java" else "}")
        up, down = Z["up"][rt], Z["down"][rt]
        ztext = Z["text"]
        lv = ", ".join(f"{a} s {LEVELS[i]}" for a, i in plan)
        L = [f"# Changing load (CHECKLIST phase 8, dataset), {rt} {app} app, pattern \"{pname}\". Made by scripts/run/make_changing.py; change that, not this file.",
             f"# Load: a base of R/3 the whole run, plus steps (each its own wrk2, scripts/run/README.md) that bring it to 2/3 R, R or 1.2 R,",
             f"# where R = {R} requests/s is {Z['rtext']}. Warmup at R.",
             f"# Level from t = 0 (start s, share of R): {lv}.",
             f"# Pod: {Z['text']} at 160 and 320 s, knob following each resize as in the pilot; 480 s measured. Load changes stay 10 s or more from a resize.",
             f'name = "{name}"', f'runtime = "{rt}"', f"warmup_s = {WARMUP}", f"duration_s = {DURATION}",
             f'notes = "Dataset, changing load (CHECKLIST phase 8): {rt} {app}, pattern {pname}, R = {R} requests/s; {ztext}."',
             "", "[app]", f'pod = "scripts/run/apps/{rt}-app.yaml"', f"files = {FILES[rt]}", "port = 8080", f'path = "/{app}"', f"vars = {vars_}",
             "", "[pod]", *size_lines, "", "[start]", *start, "", "[load]", f"rate = {rates[0]}            # base: R/3", f"connections = {conns[0]}", ""]
        for a, f, r, c in stepl:
            L += ["[[load.step]]", f"at_s = {a}", f"for_s = {f}", f"rate = {r}", f"connections = {c}", ""]
        L += ["[[event]]", f"at_s = {UP}", f"cpu = {Z['big'][0]}", f"memory = {Z['big'][1]}", up, "", "[[event]]", f"at_s = {DOWN}",
              f"cpu = {Z['small'][0]}", f"memory = {Z['small'][1]}", down]
        (out / f"{name}.toml").write_text("\n".join(L) + "\n")
        print(name, "base", rates[0], conns[0], "layers", rates[1:], conns[1:], "steps", len(stepl))
