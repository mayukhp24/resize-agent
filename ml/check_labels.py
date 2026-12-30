"""Is the data in use behind the labels right?   python3 ml/check_labels.py OUT_FOLDER   writes label_check.md

In the session store every request saves one 16 KiB session that lives 60 s, so the sessions really alive are the requests answered in the last 60 s x 16 KiB.
The JVM and Spring need some memory on top, always about the same: that is the offset. Changing-load runs, where the data in use moves.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from labels import REPO, java_rows  # noqa: E402

d = java_rows()
d["alive"] = d.groupby("run_id").req_answered.transform(lambda x: x.rolling(60, min_periods=60).sum()) * 16 / 1024
m = pd.read_csv(REPO / "ml/labels.csv").merge(d[(d.app == "sessions") & (d.kind == "mixed")], on=["run_id", "time"])
lines = ["# Data in use in the session store, against the sessions really alive", "", f"{m.run_id.nunique()} changing-load runs, {len(m)} seconds. `ml/check_labels.py`", "",
         "| Data in use from | Offset | Average error after the offset | Largest too low | Largest too high |", "|---|---|---|---|---|"]
for name, x in (("The last finished cleanup (what an agent knows)", m.gc_live_mib), ("A straight line between major cleanups (the labels)", m.true_live_mib)):
    e = x - m.alive
    e, offset = e - e.median(), e.median()
    lines.append(f"| {name} | {offset:.0f} MiB | {e.abs().mean():.1f} MiB | {-e.min():.0f} MiB | {e.max():.0f} MiB |")
(Path(sys.argv[1]) / "label_check.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
