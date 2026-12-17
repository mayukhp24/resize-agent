"""Read Java's ZGC log (-Xlog:gc*:file=...:timemillis) into one dict per cleanup, and turn it into per-second values.

Used by the run driver (scripts/run/merge.py) and the heap need checks (scripts/checks/java-heap-need/summarize.py).
The two values D-020's heap need is made from come from here:
  data in use (L)   = old generation alive at the last major cleanup + young generation alive at the latest cleanup
  garbage rate (g)  = how fast the young generation fills between two cleanups, in MiB/s
"""
import gzip
import re


def gc_log(path):
    """One dict per cleanup: start (Unix s), heap used at its start, young used at start and end, young live; old live for major cleanups.

    done: when the cleanup's last line was written (Unix s). Its numbers are only known from then on.
    """
    cycles, block = {}, None
    opener = gzip.open if str(path).endswith(".gz") else open
    for line in opener(path, "rt"):
        m = re.match(r"\[(\d+)ms\] GC\((\d+)\) (?:([YyO]): )?(.*)", line)
        if not m:
            continue
        ms, n, gen, text = int(m[1]), int(m[2]), (m[3] or "").upper(), m[4].strip()  # y: minor, Y: young part of a major cleanup
        c = cycles.setdefault(n, {"start": ms / 1000})
        if text.endswith("Generation Statistics:"):
            block = (n, gen)
        elif text.endswith("Statistics:") or not gen:
            block = None
        nums = [int(x) for x in re.findall(r"(\d+)M \(", text)]
        if text.startswith("Used:") and block is None and gen == "Y" and "heap_start" not in c:
            c["heap_start"] = nums[0]
        if gen == "Y" and text.startswith("Young Generation") and "->" in text:
            c["end"] = ms / 1000
        if block == (n, "Y") and text.startswith("Used:"):
            c["used_start"], c["used_end"] = nums[0], nums[-1]
        elif block == (n, gen) and text.startswith("Live:"):
            c["young_live" if gen == "Y" else "old_live"] = nums[0]
        if not gen and "Collection" in text and "->" in text:
            c["done"] = ms / 1000
    return [cycles[n] for n in sorted(cycles) if "used_start" in cycles[n]]


def per_second(cycles, seconds):
    """For each Unix second E: {'cycles': cleanups that finished in (E-1, E], 'live': L in MiB, 'garbage': g in MiB/s}.

    Only cleanups finished by E count, so a value never uses anything from after its second. g is from the latest gap between two
    finished cleanups (not smoothed). Before the first major cleanup L is unknown (None), and so is g before the second cleanup.
    """
    done = sorted((c for c in cycles if "done" in c), key=lambda c: c["done"])
    out, i, old, last, rate = {}, 0, None, None, None
    for e in sorted(seconds):
        count = 0
        while i < len(done) and done[i]["done"] <= e:
            c = done[i]
            count += c["done"] > e - 1
            if "old_live" in c:
                old = c["old_live"]
            # Garbage made between the end of the previous cleanup and the start of this one (ZGC's own "Allocated" also counts copied objects).
            if last is not None and "end" in last and c["start"] > last["end"]:
                rate = (c["used_start"] - last["used_end"]) / (c["start"] - last["end"])
            last, i = c, i + 1
        live = old + last["young_live"] if old is not None and last is not None and "young_live" in last else None
        out[e] = {"cycles": count, "live": live, "garbage": rate}
    return out
