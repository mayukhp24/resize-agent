"""Write the configs and the run list of the high-traffic pairs: the same traffic rise and resize, with and without telling the program (CHECKLIST phase 6). No sudo.

    python3 scripts/run/make_pairs.py

What happens in every run: the pilot's rate R, then more traffic from t = 150 s, and the pod grows from 2 to 3 CPUs and GiB at t = 160 s, as an autoscaler would do it.
  without = the program is left alone (Python keeps 2 workers, Java keeps its 1 GiB heap limit)
  with    = the program is told (Python 3 workers, Java 75% of the new memory). The scripts do it: a stand-in for the agent, which doesn't exist yet.
The steady runs had this comparison only at the pilot's rate, where the pod was never short of anything (D-025). The cases, rates and rules are fixed before the run
(rules: scripts/checks/pairs/compare.py). 4 cases x 2 x 3 rounds = 24 runs, about 4 hours:

    python3 scripts/run/campaign.py scripts/run/campaigns/pairs.txt
"""
from pathlib import Path

from make_changing import ARGS, FILES, PILOT     # the same apps, settings and rates as the dataset

here = Path(__file__).resolve().parent
WARMUP, DURATION, RISE, UP, ROUNDS = 90, 360, 150, 160, 3
# name: runtime, app, traffic after the rise as a multiple of the pilot's rate. Most important first, so a campaign stopped after a round is still useful.
CASES = {"python-keywords-double": ("python", "keywords", 2.0),
         "java-sessions-double": ("java", "sessions", 2.0),
         "python-keywords-high": ("python", "keywords", 1.4),
         "java-keywords-double": ("java", "keywords", 2.0)}
ARMS = ("without", "with")
START = {"java": ['xmx = "3Gi"            # the resize ceiling (D-002)', 'softmax = "1Gi"'], "python": ["workers = 2"]}
TOLD = {"java": "knob_share = 0.75", "python": "knob = 3"}


def config(name, arm):
    rt, app, times = CASES[name]
    rate, conns = PILOT[rt, app]
    more, more_conns = round(rate * (times - 1)), max(1, round(conns * (times - 1)))
    told = {"with": f"told about the resize ({'3 workers' if rt == 'python' else 'heap limit 75% of the new memory'})", "without": "left alone"}[arm]
    return "\n".join([
        f"# High-traffic pair (CHECKLIST phase 6): {rt} {app}, {rate} -> {rate + more} requests/s at {RISE} s, 2 -> 3 CPUs and GiB at {UP} s, the program {told}.",
        "# Made by scripts/run/make_pairs.py; change that, not this file. Rules fixed before the run: scripts/checks/pairs/compare.py.",
        f'name = "pair-{name}-{arm}"', f'runtime = "{rt}"', f"warmup_s = {WARMUP}", f"duration_s = {DURATION}",
        f'notes = "High-traffic pair: {rt} {app}, {rate} -> {rate + more} requests/s, then 2 -> 3 CPUs and GiB, the program {told}."',
        "", "[app]", f'pod = "scripts/run/apps/{rt}-app.yaml"', f"files = {FILES[rt]}", "port = 8080", f'path = "/{app}"',
        f'vars = {{APP_ARGS = "{ARGS[app]}"' + (', UNCOMMIT_DELAY = "10"}' if rt == "java" else "}"),
        "", "[pod]", 'cpu = "2"', 'memory = "2Gi"', 'cores = "0,2,4,6"', "", "[start]", *START[rt],
        "", "[load]", f"rate = {rate}", f"connections = {conns}",
        "", "[[load.step]]", f"at_s = {RISE}", f"for_s = {DURATION - RISE}", f"rate = {more}", f"connections = {more_conns}",
        "", "[[event]]", f"at_s = {UP}", 'cpu = "3"', 'memory = "3Gi"', *([TOLD[rt]] if arm == "with" else [])]) + "\n"


if __name__ == "__main__":
    for name in CASES:
        for arm in ARMS:
            (here / f"configs/pair-{name}-{arm}.toml").write_text(config(name, arm))
    lines = [f"# High-traffic pairs, with and without telling the program: {len(CASES)} cases x 2 x {ROUNDS} rounds, about 4 hours. Made by scripts/run/make_pairs.py.",
             "# The order within a pair changes every round. Judge it with: python3 scripts/checks/pairs/compare.py <date>"]
    lines += [f"scripts/run/configs/pair-{name}-{arm}.toml  pair-{name}-{arm}-r{r}" for r in range(1, ROUNDS + 1) for name in CASES for arm in (ARMS if r % 2 else ARMS[::-1])]
    (here / "campaigns/pairs.txt").write_text("\n".join(lines) + "\n")
