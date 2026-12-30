"""Write the configs and the run list of the run that tests the new heap need formula (D-026) on the study's own Java apps. No sudo.

    python3 scripts/run/make_heapneed.py

Five situations none of the 14 earlier heap limit tests had. No resize; the heap limit steps down, 60 s each. The formula's answers and the rules are fixed in
scripts/checks/java-heap-need/confirm_apps.py, before the run. 2 rounds of 5 runs, about 1 h 45 min:

    python3 scripts/run/campaign.py scripts/run/campaigns/heapneed.txt
"""
from pathlib import Path

from make_changing import ARGS, FILES     # the same apps and settings as the dataset

here, STEP = Path(__file__).resolve().parent, 60
# name: app, CPUs, memory, cores, rate, connections, -Xmx, heap limits from largest to smallest
CASES = {
    "keywords-half": ("keywords", "2", "2Gi", "0,2,4,6", 168, 10, "3Gi", (1024, 256, 208, 176, 160, 144, 128)),
    "keywords-3cpu": ("keywords", "3", "3Gi", "0,2,4,6", 335, 20, "3Gi", (1024, 288, 240, 208, 192, 176, 160)),
    "keywords-high": ("keywords", "2", "2Gi", "0,2,4,6", 402, 24, "3Gi", (1024, 512, 432, 368, 320, 272, 240)),
    "keywords-aws": ("keywords", "400m", "1Gi", "0,2", 55, 8, "2Gi", (512, 320, 256, 224, 208, 192, 160)),
    "sessions-aws": ("sessions", "400m", "1Gi", "0,2", 200, 20, "2Gi", (512, 320, 272, 256, 240, 224, 208)),
}

if __name__ == "__main__":
    for name, (app, cpu, memory, cores, rate, conns, xmx, limits) in CASES.items():
        L = [f"# Heap need test (CHECKLIST phase 8, D-026): java {app}, {cpu} CPUs, {rate} requests/s. Made by scripts/run/make_heapneed.py; change that, not this file.",
             f"# No resize. Heap limit (SoftMaxHeapSize) {', '.join(map(str, limits))} MiB, {STEP} s each. Rules fixed before the run: scripts/checks/java-heap-need/confirm_apps.py.",
             f'name = "heapneed-{name}"', 'runtime = "java"', "warmup_s = 90", f"duration_s = {STEP * len(limits)}",
             f'notes = "Test of the heap need formula (D-026): {app}, {cpu} CPUs, {rate} requests/s, heap limit stepping down from {limits[0]} to {limits[-1]} MiB."',
             "", "[app]", 'pod = "scripts/run/apps/java-app.yaml"', f"files = {FILES['java']}", "port = 8080", f'path = "/{app}"', f'vars = {{APP_ARGS = "{ARGS[app]}", UNCOMMIT_DELAY = "10"}}',
             "", "[pod]", f'cpu = "{cpu}"', f'memory = "{memory}"', f'cores = "{cores}"', "", "[start]", f'xmx = "{xmx}"', f'softmax = "{limits[0]}Mi"',
             "", "[load]", f"rate = {rate}", f"connections = {conns}"]
        for i, limit in enumerate(limits[1:], 1):
            L += ["", "[[event]]", f"at_s = {i * STEP}", f'knob = "{limit}Mi"']
        (here / f"configs/heapneed-{name}.toml").write_text("\n".join(L) + "\n")
    lines = ["# Test of the heap need formula (D-026) on the study's Java apps: 5 situations, 2 rounds, about 1 h 45 min. Made by scripts/run/make_heapneed.py.",
             "# Judge it with: python3 scripts/checks/java-heap-need/confirm_apps.py <date>"]
    lines += [f"scripts/run/configs/heapneed-{name}.toml  heapneed-{name}-r{r}" for r in (1, 2) for name in CASES]
    (here / "campaigns/heapneed.txt").write_text("\n".join(lines) + "\n")
