"""Write the configs and the run list of the third heap need test: the formula of D-028 without the small-pod rule, on the study's keyword app. No sudo.

    python3 scripts/run/make_heapneed3.py

1. Five situations that none of the 25 earlier heap limit tests had. The formula's answers, the rules and when it passes are fixed in
   scripts/checks/java-heap-need/confirm_apps3.py, before the run.
2. Two runs that look for the reason why the 0.4-CPU pod was slow at 256 MiB in the afternoon of 2027-01-01 and fast in the evening. `early` repeats the afternoon's run up to
   that limit (same pod, 90 s warmup), `late` differs only in the warmup, 420 s. They don't count for the formula.
2 rounds of 7 runs, about 2 h 30 min:

    python3 scripts/run/campaign.py scripts/run/campaigns/heapneed3.txt
"""
from pathlib import Path

from make_heapneed2 import write

# name: CPUs, memory, cores, rate, connections, documents (1000 = the dataset's), warmup s, s per heap limit, heap limits from largest to smallest
CASES = {
    "kw-2000docs": ("2", "3Gi", "0,2,4,6", 300, 18, 2000, 90, 60, (1024, 384, 336, 296, 256, 224)),
    "kw-3cpu-450": ("3", "3Gi", "0,2,4,6", 450, 27, 1000, 90, 60, (1024, 336, 296, 264, 232, 200)),
    "kw-1cpu": ("1", "2Gi", "0,2", 150, 12, 1000, 180, 90, (1024, 320, 272, 232, 204, 180)),
    "kw-4000docs": ("2", "3Gi", "0,2,4,6", 200, 12, 4000, 90, 60, (1024, 528, 464, 416, 376, 336)),
    "kw-06cpu": ("600m", "2Gi", "0,2", 80, 10, 1000, 180, 90, (1024, 320, 264, 224, 196, 172)),
}
# Like heapneed-keywords-aws: 1 GiB pod, -Xmx 2 GiB, 512 and 320 MiB for 60 s each, then 256 MiB (180 s instead of 60)
WHY = {"early": ("400m", "1Gi", "0,2", 55, 8, 1000, 90, (60, 60, 180), (512, 320, 256)),
       "late": ("400m", "1Gi", "0,2", 55, 8, 1000, 420, (60, 60, 180), (512, 320, 256))}

if __name__ == "__main__":
    write(CASES, "heapneed3", 3, "D-028", "confirm_apps3.py")
    write(WHY, "heapneed3", 3, "D-028", "confirm_apps3.py", xmx="2Gi")
    lines = ["# Third heap need test (D-028 without the small-pod rule): 5 situations, and why the small pod was slow once. 2 rounds, about 2 h 30 min. Made by scripts/run/make_heapneed3.py.",
             "# Judge it with: python3 scripts/checks/java-heap-need/confirm_apps3.py <date>"]
    lines += [f"scripts/run/configs/heapneed3-{name}.toml  heapneed3-{name}-r{r}" for r in (1, 2) for name in (*CASES, *WHY)]
    (Path(__file__).resolve().parent / "campaigns/heapneed3.txt").write_text("\n".join(lines) + "\n")
