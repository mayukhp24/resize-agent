"""Summary of scripts/checks/gunicorn-wait/run.sh: latency per test and phase, and the longest waits in the strace."""
import csv
import gzip
import re
import statistics
import sys
from pathlib import Path

PHASES = {"old": ["1 worker (the first)", "2 workers (after TTIN)", "1 worker (the TTIN one, after TTOU)"],
          "new": ["1 worker (the first)", "2 workers (after TTIN)", "1 worker (the TTIN one, after TTOU)"],
          "old-fresh": ["1 worker (the TTIN one), fresh load"]}


def main(out):
    out = Path(out)
    lines = ["# Gunicorn's slow first worker: the cause and wrk2 patch 0004", "",
             f"Made by `scripts/checks/gunicorn-wait/run.sh`; {(out / 'versions.txt').read_text().strip()}. "
             "Latency in ms, median and 90th percentile; \"from sent\" is what the LOG of 2026-12-17 quoted.", "",
             "| Test | wrk2 | Phase | Requests | From sent: median | p90 | From due: median | p90 |", "|---|---|---|---|---|---|---|---|"]
    for test, phases in PHASES.items():
        rows = list(csv.DictReader(gzip.open(out / f"{test}_requests.csv.gz", "rt")))
        t0 = int(rows[0]["due_us"])
        for i, name in enumerate(phases):
            sel = [r for r in rows if i * 20 <= (int(r["due_us"]) - t0) / 1e6 < (i + 1) * 20 and r["status"] == "200"]
            sent = sorted((int(r["done_us"]) - int(r["sent_us"])) / 1000 for r in sel)
            due = sorted((int(r["done_us"]) - int(r["due_us"])) / 1000 for r in sel)
            p90 = lambda v: v[int(0.9 * len(v))]
            lines.append(f"| {test} | {'with 0004' if test == 'new' else '0000-0003'} | {name} | {len(sel)} | {statistics.median(sent):.1f} | "
                         f"{p90(sent):.1f} | {statistics.median(due):.1f} | {p90(due):.1f} |")
    trace = out / "old_first_worker_strace.txt"
    if trace.exists():
        # reads that returned a request (not the empty read when the client closes)
        waits = [(float(m[2]), line[:15]) for line in trace.read_text().splitlines()
                 if line.split(" ", 1)[1].startswith("recvfrom(") and (m := re.search(r"= (\d+) <([\d.]+)>$", line)) and int(m[1]) > 0]
        accepts = sum(" accept4(" in line for line in trace.read_text().splitlines())
        long = sorted(waits, reverse=True)[:5]
        lines += ["", f"**strace of the first worker** in test old, 1.5 s with 1 worker: {accepts} connections taken, {len(waits)} requests read. "
                  "The longest waits inside reading a request, on a connection already taken whose request wrk2 had not sent yet:",
                  ", ".join(f"{w * 1000:.1f} ms at {t}" for w, t in long) + "."]
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1])
