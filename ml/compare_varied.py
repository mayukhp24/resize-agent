"""Did the varied Java runs (D-030) make the heap need model better on new behaviour? The rules below were fixed before those runs.

After the runs of scripts/run/campaigns/varied.txt:
    python3 scripts/dataset/build.py && python3 ml/labels.py && python3 ml/test_leakage.py
    python3 ml/compare_varied.py OUT_FOLDER        writes varied.md

Two models with the same inputs and settings (ml/train.py, nothing tuned on the new runs): `before` trained on the 34 training runs of ml/split.csv, `after` on
those plus the varied runs, except the settings in TEST, which no model ever trains on.

1. New settings: both models on the varied runs of TEST. Better = `after` has the lower error.
2. Old test runs: both on the changing-load runs among the 14 test runs. Still good = the error of `after` is at most 10% above that of `before`,
   and with the ACI margin it is too low in at most 1 percentage point more of the seconds.
3. A new app: trained on every run of one app, tested on the changing-load runs of the other, as in ml/train.py, without and with the varied runs of the training app.
   Copes with a new app = at least 10% below "same as now" for both apps.

`after` becomes the model if 1 and 2 hold. Only if 3 holds too do we say that it copes with a new app. All numbers are reported, whatever comes out.
The final test is still the held-out app in phase 10 (D-005); it isn't used here.
"""
import sys
import warnings
from pathlib import Path

import numpy as np

import train

TEST = {"long", "brief"}        # one setting per app, both pod sizes and both traffics: big requests with garbage in bursts, and data that follows the traffic quickly
WORSE, GAIN, MORE_LOW = 1.10, 0.90, 1.0
warnings.filterwarnings("ignore", message="(Mean of empty slice|invalid value encountered)")     # train.line also wants steady runs; there are none here


def sets(m):
    """Row masks: old training runs, old changing-load test runs, varied runs to train on, varied runs of the TEST settings."""
    varied = (m.kind == "varied").to_numpy()
    held = varied & m.setup.isin(TEST).to_numpy()
    return ((m.set == "train") & ~varied).to_numpy(), ((m.set == "test") & (m.kind == "mixed")).to_numpy(), varied & ~held, held


def error(y, p):
    return float(np.abs(y - p).mean())


def main(out):
    f, X, m = train.data()
    runs = train.pd.read_csv(train.REPO / "dataset/runs.csv").set_index("run_id")
    for c in ("kind", "app", "setup"):
        m[c] = m.run_id.map(runs[c])
    m["group"] = m.group.fillna(m.app + "-" + m.setup + "-" + m.run_id.map(runs.pod_size))
    old, old_test, new, new_test = sets(m)
    y, base = m.heap_need_30s_mib.to_numpy(), f.need_now.to_numpy()
    if not new.any() or not new_test.any():
        raise SystemExit("no varied runs in the dataset yet (scripts/run/campaigns/varied.txt)")
    ratio = np.log(y / base)
    part = lambda w: m[w].reset_index(drop=True)
    count = lambda w: f"{m.run_id[w].nunique()} runs"
    lines = ["# Did the varied Java runs help?", "", f"Rules fixed before the runs (`ml/compare_varied.py`, D-030). Before: trained on {count(old)}. After: on {count(old | new)}. "
             f"New settings: {count(new_test)} of {', '.join(sorted(TEST))}, never trained on.", "", "## 1 and 2. New settings, and the old test runs", "",
             "| Tested on | Method | Off by | Extra memory with the ACI margin | Too low (target 1%) | Worst run |", "|---|---|---|---|---|---|"]
    err, low = {}, {}
    for where, w in (("new settings", new_test), ("old test runs", old_test)):
        guess = {"Same as now": (old, None), "Before": (old, train.fit), "After": (old | new, train.fit)}
        for name, (a, how) in guess.items():
            p = base[w] if how is None else base[w] * np.exp(how(X[a], ratio[a]).predict(X[w]))
            oof = base[a] if how is None else base[a] * np.exp(train.out_of_fold(X[a], ratio[a], m.group[a], how))
            r = train.line(name, part(w).assign(kind="mixed"), p, train.with_margin(part(w), p, y[a] - oof, train.GAMMA))
            err[where, name], low[where, name] = r["error_changing"], r["low_changing"]
            lines.append(f"| {where} | {name} | {r['error_changing']:.1f} MiB | {r['extra_changing']:.0f} MiB | {r['low_changing']:.1f}% | {r['worst_run']:.1f}% |")
    lines += ["", "## 3. A new app", "", "| Tested on (never trained on) | Same as now | Before | After |", "|---|---|---|---|"]
    copes, usual = True, (m.kind != "varied").to_numpy()
    for app in ("keywords", "sessions"):
        other, b = (m.app != app).to_numpy(), ((m.app == app) & (m.kind == "mixed")).to_numpy()
        same = error(y[b], base[b])
        e = [error(y[b], base[b] * np.exp(train.fit(X[a], ratio[a]).predict(X[b]))) for a in (other & usual, other & (usual | new))]
        copes &= e[1] <= GAIN * same
        lines.append(f"| {app} | {same:.1f} MiB | {e[0]:.1f} MiB | {e[1]:.1f} MiB |")
    better = err["new settings", "After"] < err["new settings", "Before"]
    good = err["old test runs", "After"] <= WORSE * err["old test runs", "Before"] and low["old test runs", "After"] <= low["old test runs", "Before"] + MORE_LOW
    say = lambda ok: "**yes**" if ok else "**no**"
    lines += ["", "## Verdict", "", f"1. Better on settings it never saw: {say(better)}", f"2. Still good on the old test runs: {say(good)}", f"3. Copes with a new app: {say(copes)}", "",
              "**The model trained with the varied runs is used from now on.**" if better and good else "**The model stays as it was.**"]
    out.mkdir(parents=True, exist_ok=True)
    (out / "varied.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
