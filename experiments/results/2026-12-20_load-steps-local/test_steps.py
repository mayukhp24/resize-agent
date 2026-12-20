import sys, time, csv, shutil
from pathlib import Path
sys.path.insert(0, "/home/user/resize-agent/scripts/run")
import run
out = Path("/tmp/steptest/out"); shutil.rmtree(out, ignore_errors=True); (out / "raw").mkdir(parents=True)
cfg = {"name": "t", "runtime": "go", "warmup_s": 10, "duration_s": 40, "app": {"port": 18080, "path": "/", "files": [], "pod": "x"},
       "pod": {"cpu": "2", "memory": "2Gi"}, "start": {}, "event": [],
       "load": {"rate": 100, "connections": 5, "step": sorted([
           {"at_s": -5, "for_s": 10, "rate": 100, "connections": 5},
           {"at_s": 10, "for_s": 15, "rate": 200, "connections": 10},
           {"at_s": 20, "for_s": 15, "rate": 50, "connections": 2}], key=lambda x: x["at_s"])}}
r = run.Run(cfg, out, True)
r.ip = "127.0.0.1"
r.measure()
t0 = r.info["t0"]
rows = list(csv.DictReader(open(out / "raw/load_1s.csv")))
def expect(t):  # wrk2 second S holds requests due in [S, S+1); t relative to t0
    e = 100
    for x in cfg["load"]["step"]:
        if x["at_s"] <= t < x["at_s"] + x["for_s"]:
            e += x["rate"]
    return e
bad = 0
for row in rows:
    t = int(row["time"]) - t0
    if -10 <= t < 40:
        e = expect(t)
        flag = "" if abs(int(row["due"]) - e) <= 0.03 * e + 2 else "  <-- off"
        bad += bool(flag)
        print(t, row["due"], e, row["answered"], row["unanswered"], row["latency_p99_ms"], flag)
print("seconds off:", bad)
print(open(out / "events.csv").read())
