"""Write the configs and the run list of the run that tests the corrected heap need formula (D-028) on the study's keyword app. No sudo.

    python3 scripts/run/make_heapneed2.py

Six situations that none of the 19 earlier heap limit tests had: other traffic, three times the data in use, and two small pods. No resize; the heap limit steps down.
The formula's answers and the rules are fixed in scripts/checks/java-heap-need/confirm_apps2.py, before the run. 2 rounds of 6 runs, about 2 h 40 min:

    python3 scripts/run/campaign.py scripts/run/campaigns/heapneed2.txt
"""
from pathlib import Path

from make_changing import ARGS, FILES     # the same app and settings as the dataset

here = Path(__file__).resolve().parent
# name: CPUs, memory, cores, rate, connections, documents (1000 = the dataset's), warmup s, s per heap limit, heap limits from largest to smallest
# Small pods: a longer warmup (Java compiles slowly there) and longer steps (a major cleanup comes only once in a minute or more), and 2 GiB so that a 1 GiB heap fits.
CASES = {
    "kw-250": ("2", "2Gi", "0,2,4,6", 250, 15, 1000, 90, 60, (1024, 320, 272, 240, 216, 192, 168)),
    "kw-3cpu-600": ("3", "3Gi", "0,2,4,6", 600, 35, 1000, 90, 60, (1024, 512, 432, 376, 328, 288, 248)),
    "kw-data-3cpu": ("3", "3Gi", "0,2,4,6", 250, 15, 3000, 90, 60, (1024, 512, 432, 376, 328, 296, 272)),
    "kw-data-2cpu": ("2", "3Gi", "0,2,4,6", 335, 20, 3000, 90, 60, (1024, 768, 640, 544, 464, 400, 344)),
    "kw-08cpu": ("800m", "2Gi", "0,2", 110, 12, 1000, 180, 90, (1024, 512, 432, 368, 312, 256, 208)),
    "kw-04cpu": ("400m", "2Gi", "0,2", 55, 8, 1000, 240, 180, (1024, 640, 448, 352, 256)),
}

def write(cases, prefix, number, decision, judge, xmx="3Gi"):
    """One config per situation. s per heap limit: one number, or one for each limit."""
    for name, (cpu, memory, cores, rate, conns, docs, warmup, step, limits) in cases.items():
        args, held = ARGS["keywords"].replace("docs=1000", f"docs={docs}"), (step,) * len(limits) if isinstance(step, int) else step
        L = [f"# Heap need test {number} (CHECKLIST phase 8, {decision}): java keywords, {cpu} CPUs, {rate} requests/s, {docs} documents. Made by scripts/run/make_{prefix}.py; change that, not this file.",
             f"# No resize. Heap limit (SoftMaxHeapSize) {', '.join(map(str, limits))} MiB, {', '.join(map(str, sorted(set(held))))} s each. Rules fixed before the run: scripts/checks/java-heap-need/{judge}.",
             f'name = "{prefix}-{name}"', 'runtime = "java"', f"warmup_s = {warmup}", f"duration_s = {sum(held)}",
             f'notes = "Test of the corrected heap need formula ({decision}): keywords, {cpu} CPUs, {rate} requests/s, {docs} documents, heap limit stepping down from {limits[0]} to {limits[-1]} MiB."',
             "", "[app]", 'pod = "scripts/run/apps/java-app.yaml"', f"files = {FILES['java']}", "port = 8080", 'path = "/keywords"', f'vars = {{APP_ARGS = "{args}", UNCOMMIT_DELAY = "10"}}',
             "", "[pod]", f'cpu = "{cpu}"', f'memory = "{memory}"', f'cores = "{cores}"', "", "[start]", f'xmx = "{xmx}"', f'softmax = "{limits[0]}Mi"',
             "", "[load]", f"rate = {rate}", f"connections = {conns}"]
        for i, limit in enumerate(limits[1:], 1):
            L += ["", "[[event]]", f"at_s = {sum(held[:i])}", f'knob = "{limit}Mi"']
        (here / f"configs/{prefix}-{name}.toml").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    write(CASES, "heapneed2", 2, "D-028", "confirm_apps2.py")
    lines = ["# Test of the corrected heap need formula (D-028) on the keyword app: 6 situations, 2 rounds, about 2 h 40 min. Made by scripts/run/make_heapneed2.py.",
             "# Judge it with: python3 scripts/checks/java-heap-need/confirm_apps2.py <date>"]
    lines += [f"scripts/run/configs/heapneed2-{name}.toml  heapneed2-{name}-r{r}" for r in (1, 2) for name in CASES]
    (here / "campaigns/heapneed2.txt").write_text("\n".join(lines) + "\n")
