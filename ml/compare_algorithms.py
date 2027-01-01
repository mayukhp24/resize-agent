"""Which algorithm predicts Java's heap need best? Trains each one, compares them and draws the graphs.

    python ml/compare_algorithms.py                    all algorithms, about 1 minute. Writes ml/results/algorithms/
    python ml/compare_algorithms.py LightGBM XGBoost   only these

To change an algorithm's settings or add one, edit ALGORITHMS below. An algorithm is a function (X, y) that returns something trained, with .predict(X).

Fair comparison: every algorithm gets the same inputs, the same answers and the same folds. This is cross-validation on the 34 training runs: the predictions for a setup always
come from a model that never saw that setup. The 14 test runs are NOT used here: looking at them again and again while choosing would make their score worthless. They are
for `ml/train.py test`, once, after the choice. LightGBM's settings were chosen in December by this same cross-validation; the others have sensible settings that
weren't searched as long, so a small difference (a few MiB) doesn't prove much.
"""
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.neighbors import KNeighborsRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeRegressor
from xgboost import XGBRegressor

sys.path.insert(0, str(Path(__file__).resolve().parent))
from charts import AQUA, BLUE, GRAY, INK, ORANGE, SOFT, bars, plt, save, title  # noqa: E402
from train import GAMMA, GUESSES, REPO, data, fit, line, linear, out_of_fold, with_margin  # noqa: E402

OUT = REPO / "ml/results/algorithms"
CHOSEN = "LightGBM"         # the project's choice (D-027), highlighted in the graphs


def neighbours(X, y):
    return make_pipeline(StandardScaler(), KNeighborsRegressor(n_neighbors=200, weights="distance", n_jobs=4)).fit(X, y)


def tree(X, y):
    return DecisionTreeRegressor(max_depth=8, min_samples_leaf=200, random_state=1).fit(X, y)


def forest(X, y):
    return RandomForestRegressor(n_estimators=200, min_samples_leaf=50, max_features=0.33, n_jobs=4, random_state=1).fit(X, y)


def network(X, y):
    return make_pipeline(StandardScaler(), MLPRegressor(hidden_layer_sizes=(32, 16), alpha=1.0, learning_rate_init=1e-3, max_iter=30, random_state=1)).fit(X, y)


def xgboost(X, y):
    return XGBRegressor(n_estimators=300, max_leaves=15, max_depth=0, grow_policy="lossguide", learning_rate=0.04, min_child_weight=200, colsample_bynode=0.5,
                        subsample=0.7, tree_method="hist", n_jobs=4, random_state=1).fit(X, y)


ALGORITHMS = {"Linear model": linear, "Nearest neighbours": neighbours, "Decision tree": tree, "Random forest": forest, "Neural network": network,
              "XGBoost": xgboost, "LightGBM": fit}


def other_app(f, X, m, how):
    """Train on one app's runs, predict the other app's changing-load runs: {app: error in MiB}. how=None: the guess "same as now"."""
    y, base, out = m.heap_need_30s_mib.to_numpy(), f.need_now.to_numpy(), {}
    for app in ("keywords", "sessions"):
        a, b = (m.app != app).to_numpy(), ((m.app == app) & (m.kind == "mixed")).to_numpy()
        p = base[b] * np.exp(how(X[a], np.log(y[a] / base[a])).predict(X[b])) if how else base[b]
        out[app] = np.abs(y[b] - p).mean()
    return out


def colors(names):
    return [BLUE if n == CHOSEN else GRAY for n in names]


def graph_error(s):
    s = s.sort_values("error_changing")
    fig, ax = plt.subplots(figsize=(8.5, 0.42 * len(s) + 1.5))
    title(fig, "How far off is each algorithm?", "Average error in MiB while the traffic changes. Shorter is better. Names with * are simple guesses, not ML.")
    bars(ax, [n + " *" * (n in GUESSES) for n in s.index], s.error_changing, colors(s.index), "{:.1f}")
    ax.set_xlabel("Average error, MiB")
    save(fig, OUT, "1_error.png")


def graph_tradeoff(s):
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    title(fig, "Memory spent on safety, against how often it still wasn't enough", "With the ACI margin, traffic changing. Best is bottom left: little extra memory and rarely too low.")
    ax.axhline(1, color=SOFT, lw=1)
    ax.annotate("target: 1% of the seconds", (1, 1), xycoords=("axes fraction", "data"), ha="right", va="bottom", fontsize=9, color=SOFT)
    ax.scatter(s.extra_changing, s.low_changing, s=75, c=colors(s.index), edgecolor="white", linewidth=1.5, zorder=3)
    placed = []
    for n, r in s.sort_values("low_changing").iterrows():      # names beside the dots, moved up where two would overlap
        x, y = r.extra_changing, r.low_changing
        while any(abs(x - a) < 0.17 * np.ptp(s.extra_changing) and abs(y - b) < 0.05 * s.low_changing.max() for a, b in placed):
            y += 0.01 * s.low_changing.max()
        placed.append((x, y))
        ax.annotate(n, (x, y), xytext=(8, 0), textcoords="offset points", va="center", fontsize=9, color=INK, fontweight="bold" if n == CHOSEN else "normal")
    ax.set_xlim(s.extra_changing.min() - 4, s.extra_changing.max() + 0.22 * np.ptp(s.extra_changing) + 2)
    ax.set_ylim(0, s.low_changing.max() * 1.15 + 0.1)
    ax.set_xlabel("Extra heap above the real need, MiB on average")
    ax.set_ylabel("Seconds in which it was too low, %")
    save(fig, OUT, "2_memory_or_safety.png")


def graph_by_setup(by):
    """Error of each algorithm in each changing-load setup: shows whether the winner wins everywhere."""
    fig, ax = plt.subplots(figsize=(10, 0.42 * len(by) + 2.3))
    title(fig, "Does the best one win everywhere?", "Average error in MiB per setup, traffic changing. The best ML algorithm or guess of each column is bold.")
    ax.imshow(by, cmap=plt.matplotlib.colors.LinearSegmentedColormap.from_list("b", ["#f4f9ff", "#84b9f3", "#1b64be"]), aspect="auto", vmin=0)
    for (i, j), v in np.ndenumerate(by.to_numpy()):
        ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=9, color="white" if v > 0.7 * by.to_numpy().max() else INK, fontweight="bold" if v == by.iloc[:, j].min() else "normal")
    ax.set_xticks(range(by.shape[1]), [c.replace("-", "\n") for c in by.columns], color=INK)
    ax.set_yticks(range(len(by)), by.index, color=INK)
    ax.grid(False)
    save(fig, OUT, "3_by_setup.png")


def graph_one_run(m, pred, up, run_id):
    """The real need in one run, what two algorithms said 30 s ahead, and the limit's safe bound."""
    w = (m.run_id == run_id).to_numpy()
    fig, ax = plt.subplots(figsize=(10, 4.6))
    title(fig, f"One run, second by second: {run_id[11:]}", "The highest heap need of the next 30 s, and what was predicted for it. This run's setup wasn't in the training.")
    t = m.t[w]
    ax.plot(t, m.heap_need_30s_mib[w], color=INK, lw=2, label="Real need")
    best = CHOSEN if CHOSEN in pred else list(pred)[-1]
    ax.plot(t, pred[best][w], color=BLUE, lw=2, label=best)
    ax.plot(t, up[best][w], color=AQUA, lw=2, label=f"{best} + ACI margin")
    ax.plot(t, pred["Same as now"][w], color=ORANGE, lw=1.3, label="Guess: same as now")
    for at, what in ((160, "pod made bigger"), (320, "pod made smaller")):
        ax.axvline(at, color=SOFT, lw=0.8)
        ax.annotate(what, (at, 1), xycoords=("data", "axes fraction"), xytext=(4, -2), textcoords="offset points", va="top", fontsize=9, color=SOFT)
    ax.set_xlabel("Seconds since the start of the measured part")
    ax.set_ylabel("Heap, MiB")
    ax.set_ylim(0, ax.get_ylim()[1] * 1.08)
    fig.legend(loc="outside lower center", ncols=4)
    save(fig, OUT, "4_one_run.png")


def graph_other_app(new):
    fig, axes = plt.subplots(1, 2, figsize=(10, 0.36 * len(new) + 1.7), sharey=True, sharex=True)
    title(fig, "And on an app it has never seen?", "Trained on one app, tested on the other. To be useful, a bar must end left of the line (the guess \"same as now\").")
    for ax, app, other in zip(axes, ("keywords", "sessions"), ("session store", "keyword finder")):
        v = new[app].drop("Same as now")
        bars(ax, list(v.index), v, colors(v.index))
        ax.axvline(new[app]["Same as now"], color=ORANGE, lw=2)
        ax.set_title({"keywords": "Keyword finder", "sessions": "Session store"}[app] + f" (trained on the {other})")
        ax.set_xlabel("Average error, MiB")
    axes[1].invert_yaxis()      # shared axis: bars() turned it over twice
    for ax in axes:
        ax.set_xlim(0, 1.13 * new.to_numpy().max())
    save(fig, OUT, "5_new_app.png")


def main(names):
    warnings.filterwarnings("ignore", message="Stochastic Optimizer")       # the neural network stops after a fixed number of rounds on purpose
    OUT.mkdir(parents=True, exist_ok=True)
    f, X, m = data()
    w = (m.set == "train").to_numpy()
    f, X, m = (x[w].reset_index(drop=True) for x in (f, X, m))
    y, base, mixed = m.heap_need_30s_mib.to_numpy(), f.need_now.to_numpy(), (m.kind == "mixed").to_numpy()
    ratio = np.log(y / base)        # what the algorithms learn: how many times the need of now (D-027)
    print(f"{m.run_id.nunique()} training runs, {len(m)} seconds, {X.shape[1]} inputs")
    pred, rows, up = {n: f[c].to_numpy() for n, c in GUESSES.items()}, [], {}
    new = {"Same as now": other_app(f, X, m, None)}
    for n in names:
        start = time.perf_counter()
        pred[n] = base * np.exp(out_of_fold(X, ratio, m.group, ALGORITHMS[n]))
        new[n] = other_app(f, X, m, ALGORITHMS[n])
        print(f"  {n}: error {np.abs(y - pred[n])[mixed].mean():.1f} MiB under changing load ({time.perf_counter() - start:.0f} s)")
    for n, p in pred.items():
        up[n] = with_margin(m, p, y - p, GAMMA)
        rows.append(line(n, m, p, up[n]))
    s = pd.DataFrame(rows).set_index("name").sort_values("error_changing")
    new = pd.DataFrame(new).T.loc[["Same as now", *(n for n in s.index if n in names)]]
    by = pd.DataFrame({n: pd.Series(np.abs(y - p)[mixed]).groupby(m.group[mixed].to_numpy()).mean() for n, p in pred.items()}).T.loc[s.index]
    s.join(new.add_prefix("new_app_")).round(2).to_csv(OUT / "scores.csv")
    m[["run_id", "time", "t", "heap_need_30s_mib"]].assign(**{n: p.round(1) for n, p in pred.items()}).to_csv(OUT / "predictions.csv", index=False)
    table = ["# Algorithms compared", "", f"Cross-validation on {m.run_id.nunique()} training runs; the test runs aren't used (`ml/compare_algorithms.py`). With the ACI margin, step {GAMMA}. Changing load unless it says steady.", "",
             "| Algorithm | Error | Extra heap for safety | Too low (target 1%) | Error, steady load | New app: keyword finder | New app: session store |", "|---|---|---|---|---|---|---|"]
    for n, r in s.iterrows():
        unseen = [f"{new.loc[n, a]:.0f} MiB" if n in new.index else "" for a in ("keywords", "sessions")]
        table.append(f"| {n} | {r.error_changing:.1f} MiB | {r.extra_changing:.0f} MiB | {r.low_changing:.1f}% | {r.error_steady:.1f} MiB | {' | '.join(unseen)} |")
    (OUT / "summary.md").write_text("\n".join(table) + "\n", encoding="utf-8")
    print("\n" + "\n".join(table[4:]) + "\n")
    graph_error(s)
    graph_tradeoff(s)
    graph_by_setup(by)
    graph_one_run(m, pred, up, "2026-12-21_ch-sessions-java-steps-r1" if "2026-12-21_ch-sessions-java-steps-r1" in set(m.run_id) else m.run_id[mixed].iloc[0])
    graph_other_app(new)


if __name__ == "__main__":
    wrong = [n for n in sys.argv[1:] if n not in ALGORITHMS]
    if wrong:
        sys.exit(f"Not in ALGORITHMS: {', '.join(wrong)}. Known: {', '.join(ALGORITHMS)}")
    main(sys.argv[1:] or list(ALGORITHMS))
