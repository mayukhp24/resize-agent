"""Train the heap need model, compare it with simple guesses, add the ACI margin.

    python3 ml/train.py cv OUT_FOLDER      cross-validation on the training runs only: every choice is made here. Writes cv.md
    python3 ml/train.py test OUT_FOLDER    train on all training runs, then look at the test runs. Writes summary.md, test_predictions.csv and the model

Runs are split in ml/split.csv by setup: all repeats of a setup, and both steady kinds with the same load, are on the same side, because repeats have the
same traffic and nearly the same numbers. Cross-validation keeps them together too. The set "new" holds the varied runs with the two settings that no model trains on
(D-030); ml/compare_varied.py uses them.
"""
import sys
import time
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.linear_model import RidgeCV
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "ml"))
from aci import bounds  # noqa: E402
from features import scale_free, table  # noqa: E402
from heap_need import to_limit  # noqa: E402
from labels import java_rows  # noqa: E402

MODEL = dict(objective="l2", num_leaves=15, min_child_samples=200, learning_rate=0.04, feature_fraction=0.5, bagging_fraction=0.7, bagging_freq=1,
             verbose=-1, num_threads=4, seed=1, deterministic=True, force_row_wise=True)
ROUNDS = 300
GAMMA, GAMMAS = 0.01, (0.002, 0.005, 0.01, 0.02)      # ACI's step, and the values tried in cross-validation
FOLDS = 6
GUESSES = {"Same as now": "need_now", "Highest of last 30 s": "need_now_max30", "Highest of last 60 s": "need_now_max60"}
CHOSEN = f"LightGBM, ACI {GAMMA}"


def data():
    d = java_rows()
    labels = pd.read_csv(REPO / "ml/labels.csv").join(pd.read_csv(REPO / "ml/split.csv").set_index("run_id"), on="run_id")
    keys = ["run_id", "time"]
    row = d.reset_index().set_index(keys)["index"].loc[pd.MultiIndex.from_frame(labels[keys])].to_numpy()     # each label's row in the dataset
    f = table(d).loc[row].reset_index(drop=True)
    labels["mem_limit"] = d.mem_limit_mib.loc[row].to_numpy()
    return f, scale_free(f), labels


def fit(X, y):
    return lgb.train(MODEL, lgb.Dataset(X, y), ROUNDS)


def linear(X, y):
    return make_pipeline(StandardScaler(), RidgeCV(np.logspace(0, 5, 11))).fit(X, y)


def out_of_fold(X, y, groups, how):
    """Predictions for every training row from models that never saw its setup."""
    p = np.empty(len(y))
    for a, b in GroupKFold(FOLDS).split(X, groups=groups):
        p[b] = how(X.iloc[a], np.asarray(y)[a]).predict(X.iloc[b])
    return p


def with_margin(m, pred, scores, gamma):
    """The bound on the next 30 s' need for every row; each run starts ACI afresh, as the agent would with a new pod."""
    up, known = np.empty(len(m)), m.known_30s_mib.to_numpy()
    for _, i in m.groupby("run_id").indices.items():
        up[i] = bounds(pred[i], known[i], scores, gamma)
    return up


def line(name, m, pred, up):
    """One row of the result table. extra: how much the bound lies above the real need, on average."""
    y, mixed = m.heap_need_30s_mib.to_numpy(), (m.kind != "steady").to_numpy()
    r = dict(name=name)
    for k, w in (("changing", mixed), ("steady", ~mixed)):
        r[f"error_{k}"] = np.abs(y - pred)[w].mean() if pred is not None else np.nan
        r[f"extra_{k}"], r[f"low_{k}"] = (up - y)[w].mean(), 100 * (up < y)[w].mean()
    r["low_all"] = 100 * (up < y).mean()
    r["worst_run"] = 100 * pd.Series(up < y).groupby(m.run_id.to_numpy()).mean().max()
    r["short_by"] = np.where(up < y, y - up, 0).max()
    return r


def predictions(f, X, m, f2, X2):
    """For the guesses and models: out-of-fold predictions on the training rows, predictions for rows 2 after training on all of them, and the model."""
    y, base = m.heap_need_30s_mib.to_numpy(), f.need_now.to_numpy()
    ratio = np.log(y / base)              # the models learn how much more (or less) than now, so they work at any size
    model = fit(X, ratio)
    oof = {k: f[c].to_numpy() for k, c in GUESSES.items()}
    oof |= {"Linear model": base * np.exp(out_of_fold(X, ratio, m.group, linear)), "LightGBM": base * np.exp(out_of_fold(X, ratio, m.group, fit))}
    pred = {k: f2[c].to_numpy() for k, c in GUESSES.items()}
    base2 = f2.need_now.to_numpy()
    pred |= {"Linear model": base2 * np.exp(linear(X, ratio).predict(X2)), "LightGBM": base2 * np.exp(model.predict(X2))}
    return oof, pred, model


def compare(m, pred, y_oof, oof, gammas):
    """Every guess and model, with a margin learned from its own out-of-fold errors on the training rows."""
    rows, ups = [], {}
    for name, p in pred.items():
        for g in (0, *gammas):
            label = f"{name}, ACI {g}" if g else f"{name}, fixed margin"
            ups[label] = with_margin(m, p, y_oof - oof[name], g)
            rows.append(line(label, m, p, ups[label]))
    return rows, ups


HEAD = ("| Method | Error, changing load | Extra heap, changing load | Too low, changing load | Error, steady | Extra, steady | Too low, steady | Too low, all | Worst run | Most it was short |",
        "|---|---|---|---|---|---|---|---|---|---|")


def markdown(rows):
    f1, mib = (lambda v: f"{v:.1f}%"), (lambda v: "" if np.isnan(v) else f"{v:.0f} MiB")
    return [*HEAD] + [f"| {'**' + r['name'] + '**' if r['name'] == CHOSEN else r['name']} | {mib(r['error_changing'])} | {mib(r['extra_changing'])} | {f1(r['low_changing'])} | {mib(r['error_steady'])} | "
                      f"{mib(r['extra_steady'])} | {f1(r['low_steady'])} | {f1(r['low_all'])} | {f1(r['worst_run'])} | {mib(r['short_by'])} |" for r in rows]


def nonheap(f_a, m_a, f_b, m_b):
    """Label 2: memory outside the heap. The same comparison with a fixed margin; the model gets every input."""
    y_a, y_b, out = m_a.nonheap_30s_mib.to_numpy(), m_b.nonheap_30s_mib.to_numpy(), []
    ratio = np.log(y_a / f_a.nonheap)
    pairs = {"Same as now": (f_a.nonheap, f_b.nonheap), "Highest of last 30 s": (f_a.nonheap_max30, f_b.nonheap_max30),
             "LightGBM": (f_a.nonheap * np.exp(out_of_fold(f_a, ratio, m_a.group, fit)), f_b.nonheap * np.exp(fit(f_a, ratio).predict(f_b)))}
    for name, (a, b) in pairs.items():
        up = b + np.quantile(y_a - a, 1 - 0.01)
        out.append(f"| {name} | {np.abs(y_b - b).mean():.1f} MiB | {(up - y_b).mean():.1f} MiB | {100 * (up < y_b).mean():.1f}% |")
    return ["| Method | Error | Extra with a 1% margin | Too low |", "|---|---|---|---|", *out]


def fixed_rules(m, up):
    """The heap limit each rule would set, against the limit the label asks for. JVM default 25% and the fixed 75% rule are the project's baselines."""
    want, out = to_limit(m.heap_need_30s_mib.to_numpy()), []
    for name, limit in {"JVM default, 25% of the pod's memory": 0.25 * m.mem_limit, "Fixed 75% rule": 0.75 * m.mem_limit, CHOSEN: to_limit(up)}.items():
        for app, i in m.groupby("app").indices.items():
            out.append(f"| {name} | {app} | {np.mean(limit[i]):.0f} MiB | {np.mean(want[i]):.0f} MiB | {100 * np.mean(limit[i] < want[i]):.1f}% |")
    return ["| Rule | App | Heap limit it sets, average | Limit really needed, average | Seconds too low |", "|---|---|---|---|---|", *out]


def learning_curve(f_a, X_a, m_a, f_b, X_b, m_b):
    """Error on the test runs after training on fewer runs (D-012); 5 random picks of runs per size."""
    rng, y_b, runs = np.random.default_rng(1), m_b.heap_need_30s_mib.to_numpy(), m_a.run_id.unique()
    ratio, mixed, out = np.log(m_a.heap_need_30s_mib / f_a.need_now).to_numpy(), (m_b.kind == "mixed").to_numpy(), []
    for n in (5, 10, 20, 30, 40, 50, len(runs)):
        e = []
        for _ in range(5 if n < len(runs) else 1):
            w = m_a.run_id.isin(rng.choice(runs, n, replace=False)).to_numpy()
            e.append(np.abs(y_b - f_b.need_now * np.exp(fit(X_a[w], ratio[w]).predict(X_b)))[mixed].mean())
        out.append(f"| {n} | {np.mean(e):.1f} MiB | {min(e):.1f} to {max(e):.1f} MiB |")
    return ["| Training runs | Error on the changing-load test runs, average | Range over 5 picks |", "|---|---|---|", *out]


def other_app(f, X, m):
    """Train on one app, predict the other: the hardest test of whether the model works on an app it has never seen. All runs of both apps."""
    y, base, out = m.heap_need_30s_mib.to_numpy(), f.need_now.to_numpy(), []
    for app in ("keywords", "sessions"):
        a, b = ((m.app != app) & (m.set != "new")).to_numpy(), ((m.app == app) & (m.kind == "mixed")).to_numpy()
        p = base[b] * np.exp(fit(X[a], np.log(y[a] / base[a])).predict(X[b]))
        out.append(f"| {app} | {np.abs(y[b] - base[b]).mean():.0f} MiB | {np.abs(y[b] - f.need_now_max60[b]).mean():.0f} MiB | {np.abs(y[b] - p).mean():.0f} MiB |")
    return ["| Tested on (never trained on) | Same as now | Highest of last 60 s | LightGBM |", "|---|---|---|---|", *out]


def by_traffic(m, oof):
    """Errors in cross-validation per kind of traffic, and per setting of the varied runs: where does the model beat "same as now"?"""
    y, names = m.heap_need_30s_mib, ("Same as now", "Linear model", "LightGBM")
    e = pd.DataFrame({k: (y - oof[k]).abs() for k in names}).assign(need=y, kind=m.kind, app=m.app, setup=m.setup)
    e["what"] = e.kind.map({"steady": "steady load", "mixed": "regular patterns (steps, spikes)", "varied": "random traffic"})
    table = [*e[e.kind != "steady"].groupby(["what", "app"]), *((("random traffic, setting " + k[1], k[0]), g) for k, g in e[e.kind == "varied"].groupby(["app", "setup"]))]
    return ["| Traffic | App | Need, average | " + " | ".join(names) + " |", "|---|---|---|" + "---|" * len(names),
            *(f"| {what} | {app} | {g.need.mean():.0f} MiB | " + " | ".join(f"{g[k].mean():.0f} MiB" for k in names) + " |" for (what, app), g in table)]


def split_info(m):
    return ", ".join(f"{m.run_id[m.set == s].nunique()} {s} runs ({m.group[m.set == s].nunique()} setups, {(m.set == s).sum()} seconds)" for s in ("train", "test"))


if __name__ == "__main__":
    mode, out = sys.argv[1], Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    f, X, m = data()
    pick = lambda w: (f[w].reset_index(drop=True), X[w].reset_index(drop=True), m[w].reset_index(drop=True))
    a = pick((m.set == "train").to_numpy())
    y_a = a[2].heap_need_30s_mib.to_numpy()
    if mode == "cv":
        oof, *_ = predictions(*a, a[0], a[1])
        rows, _ = compare(a[2], oof, y_a, oof, GAMMAS)
        p = a[0].need_now * np.exp(out_of_fold(a[0], np.log(y_a / a[0].need_now), a[2].group, fit))
        raw = np.abs(y_a - p)[a[2].kind != "steady"].mean()
        (out / "cv.md").write_text("\n".join(["# Cross-validation on the training runs", "", f"Split: {split_info(m)}. The test runs aren't used here. {FOLDS} folds, whole setups left out.",
                                   "The fixed margins are learned from these same rows, so their 1% is by construction; the test runs show the real rate.", "", *markdown(rows), "",
                                   f"The same LightGBM with inputs in MiB, CPUs and requests instead of ratios: error {raw:.0f} MiB under changing load.", "",
                                   "## Where the model is better: average error per kind of traffic", "", *by_traffic(a[2], oof)]) + "\n")
        print((out / "cv.md").read_text())
        sys.exit()
    b = pick((m.set == "test").to_numpy())
    oof, pred, model = predictions(*a, b[0], b[1])
    rows, ups = compare(b[2], pred, y_a, oof, (GAMMA,))
    gain = pd.Series(model.feature_importance("gain"), X.columns).sort_values(ascending=False)
    start = time.perf_counter()
    for i in range(300):
        model.predict(b[1].iloc[[i]], num_threads=1)
    each = (time.perf_counter() - start) / 300 * 1000
    lines = ["# Heap need model on the test runs", "", f"Split by setup (ml/split.csv): {split_info(m)}. Every choice about the model was made in cross-validation on the training runs (cv.md) and committed before this run.",
             "Error: average distance between prediction and real need. Extra heap: how far the bound (prediction + margin) lies above the real need, on average. Target for \"too low\": 1%.", "",
             *markdown(rows), "", "## Against the fixed rules", "", *fixed_rules(b[2], ups[CHOSEN]), "", "## Memory outside the heap", "", *nonheap(a[0], a[2], b[0], b[2]), "",
             "## Learning curve", "", *learning_curve(*a, *b), "", "## Trained on one app, tested on the other", "", *other_app(f, X, m), "",
             "## Inputs that mattered most (share of the trees' gain)", "", *[f"- `{k}` {100 * v / gain.sum():.0f}%" for k, v in gain.head(8).items()], "",
             f"One prediction takes {each:.2f} ms on one CPU (cloud machine)."]
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    b[2].assign(need_now=b[0].need_now.round(1), predicted=pred["LightGBM"].round(1), bound=ups[CHOSEN].round(1))[
        ["run_id", "time", "t", "heap_need_30s_mib", "need_now", "predicted", "bound"]].to_csv(out / "test_predictions.csv", index=False)
    (REPO / "ml/models").mkdir(exist_ok=True)
    model.save_model(str(REPO / "ml/models/heap_need.txt"))
    np.savetxt(REPO / "ml/models/heap_need_scores.txt", np.sort(y_a - oof["LightGBM"]), fmt="%.2f", header="Out-of-fold errors on the training rows, MiB: what the ACI margin is taken from")
    print("\n".join(lines))
