"""Turn wrk2's request log into one row per second.

    python3 scripts/loadgen/per_second.py RUN_requests.csv.gz RUN_1s.csv
    python3 scripts/loadgen/per_second.py BASE_requests.csv.gz STEP1_requests.csv.gz ... RUN_1s.csv    (several wrk2 at once: one table)

Latency counts from the moment a request was due, not from when it was sent, so time spent waiting behind a stalled app is
included. A request belongs to the second it was due in. Columns:

    time            Unix time, the start of the second
    due             requests that should have been sent in this second
    sent, answered  requests really sent, and answers really received, in this second
    failed          requests due in this second that got an HTTP error
    unanswered      requests due in this second that had no answer when the load stopped (a few are normal in the last second)
    latency_*_ms    of the answered requests due in this second
"""
import csv
import gzip
import sys
from collections import Counter, defaultdict


def read_log(path):
    """[(due, sent, done, status), ...] in the order they were due. Times in microseconds, 0 = didn't happen."""
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt", newline="") as f:
        rows = csv.reader(f)
        next(rows)
        return sorted(tuple(map(int, r)) for r in rows)


def percentile(ordered, p):
    """The smallest value that at least p% of the values don't exceed (the same definition wrk2 uses)."""
    return ordered[max(0, int(-(-len(ordered) * p // 100)) - 1)]


def main(sources, target):
    log = sorted(r for source in sources for r in read_log(source))
    second = lambda us: us // 1_000_000
    due, sent, answered, failed, unanswered = (Counter() for _ in range(5))
    latency = defaultdict(list)
    for d, s, a, status in log:
        due[second(d)] += 1
        sent[second(s)] += 1
        answered[second(a)] += 1
        unanswered[second(d)] += not a
        failed[second(d)] += bool(a) and not 200 <= status < 400
        if a:
            latency[second(d)].append((a - d) / 1000)
    last = max(second(log[-1][0]), max(second(r[2]) for r in log))
    with open(target, "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["time", "due", "sent", "answered", "failed", "unanswered"] + [f"latency_{n}_ms" for n in ("mean", "p50", "p90", "p99", "max")])
        for t in range(second(log[0][0]), last + 1):
            ms = sorted(latency[t])
            stats = [sum(ms) / len(ms), percentile(ms, 50), percentile(ms, 90), percentile(ms, 99), ms[-1]] if ms else []
            out.writerow([t, due[t], sent[t], answered[t], failed[t], unanswered[t]] + ([f"{v:.3f}" for v in stats] or [""] * 5))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1:-1], sys.argv[-1])
