"""Which heap need formula is best? Compares the project's four (ml/formulas.py) and draws the graphs.

    python ml/compare_formulas.py       about 1 minute. Writes ml/results/formulas/

1. Against reality: 30 situations in which the right heap limit was measured on the laptop by trying limits one by one (formula_tests.csv).
   Right = bigger than the largest limit that was too small, and at most 25% above the smallest one that was big enough.
   A formula's score on situations it was made from says little; the score on the ones measured after it was chosen is the real test.
2. As the ML's teacher: the answers the ML learns come from the formula. For each formula the answers are made again, LightGBM is trained on them, and its
   error is compared with the guess "same as now". Cross-validation on the 34 training runs; the test runs aren't used.
   A small error here does NOT make a formula good: a wrong formula can be easy to predict. Part 1 decides, part 2 shows what it means for the ML.
"""
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import features  # noqa: E402
import labels  # noqa: E402
from charts import AQUA, BAD, BLUE, GOOD, GRAY, INK, ORANGE, SOFT, plt, save, title  # noqa: E402
from formulas import FORMULAS, IN_USE  # noqa: E402
from train import REPO, fit, out_of_fold  # noqa: E402

OUT = REPO / "ml/results/formulas"
WHEN = ("December", "December, study apps", "test 1", "test 2", "test 3")
COLORS = [ORANGE, AQUA, GRAY, BLUE, "#6a4ce2", "#ee7fac", "#008a17"]       # the formulas in order; the last three are for your own
labels.gc_log = lru_cache(maxsize=None)(labels.gc_log)       # read each run's log once, not once per formula


def against_reality():
    """One row per situation and formula: the limit it asks for (median over the steps that say something) and whether that is right."""
    d, out = pd.read_csv(REPO / "ml/formula_tests.csv"), []
    for situation, g in d.groupby("situation", sort=False):
        small, sweet, measured = g.too_small.iloc[0], g.sweet_spot.iloc[0], g.measured.iloc[0]
        for name, f in FORMULAS.items():
            limit = float(np.median(f.to_limit(f.need(g.live, g.garbage, g.app_cpu, g.cpus))))
            how = "too low" if limit <= small else "too high" if limit > 1.25 * sweet else "right"
            out.append(dict(situation=situation, measured=measured, cpus=g.cpus.iloc[0], too_small=small, sweet_spot=sweet, most_allowed=1.25 * sweet, formula=name, limit=limit,
                            verdict=how, new_to_it=measured not in f.made_from))
    return pd.DataFrame(out)


def as_teacher(rows, split):
    """For each formula: labels and inputs made with it, then LightGBM's out-of-fold predictions. Returns the scores and each formula's need, second by second."""
    jobs = [(k, g.source.iloc[0], g.reset_index(drop=True)) for k, g in rows.groupby("run_id")]
    scores, needs, original = [], {}, (labels.need, features.need)
    for name, f in FORMULAS.items():
        try:
            labels.need = features.need = f.need
            m = pd.DataFrame([r for j in jobs for r in labels.one_run(j)], columns=["run_id", "time", "t", "need30", "known", "nonheap", "live", "need"]).join(split, on="run_id")
            inputs = features.table(rows)
        finally:
            labels.need, features.need = original
        at = rows.reset_index().set_index(["run_id", "time"])["index"].loc[pd.MultiIndex.from_frame(m[["run_id", "time"]])].to_numpy()
        inputs = inputs.loc[at].reset_index(drop=True)
        y, base, mixed = m.need30.to_numpy(), inputs.need_now.to_numpy(), (m.kind == "mixed").to_numpy()
        p = base * np.exp(out_of_fold(features.scale_free(inputs), np.log(y / base), m.group, fit))
        error = lambda x: np.abs(y - x)[mixed].mean()
        scores.append(dict(formula=name, average_limit=f.to_limit(y[mixed]).mean(), same_as_now=error(base), lightgbm=error(p), average_need=y[mixed].mean()))
        needs[name] = m.assign(limit=f.to_limit(m.need))
        print(f"  {name}: LightGBM {error(p):.1f} MiB off, same as now {error(base):.1f} MiB")
    return pd.DataFrame(scores).set_index("formula"), needs


def graph_situations(d):
    """A panel per formula: its limit in each situation as a share of the sweet spot, with the allowed range behind it."""
    order = d.drop_duplicates("situation").reset_index(drop=True)
    x = {s: i for i, s in enumerate(order.situation)}
    top = 2.2
    fig, axes = plt.subplots(len(FORMULAS), 1, figsize=(11, 2.05 * len(FORMULAS) + 2), sharex=True)
    title(fig, "Each formula's heap limit in the 30 measured situations", "1.0 = smallest limit that was big enough. Gray bar: allowed range. Green dot: right. Red cross: wrong. Blue area: new to this formula.")
    for ax, (name, g) in zip(axes, d.groupby("formula", sort=False)):
        for i, r in order.iterrows():
            ax.bar(i, r.most_allowed / r.sweet_spot - r.too_small / r.sweet_spot, bottom=r.too_small / r.sweet_spot, width=0.62, color="#d9d9d9", zorder=1)
        for _, r in g.iterrows():
            if r.new_to_it:
                ax.axvspan(x[r.situation] - 0.5, x[r.situation] + 0.5, color="#eaf3fd", lw=0, zorder=0)
            share, ok = r.limit / r.sweet_spot, r.verdict == "right"
            ax.scatter(x[r.situation], min(share, top), marker="o" if ok else "X", s=42 if ok else 62, color=GOOD if ok else BAD, edgecolor="white", linewidth=0.8, zorder=3, clip_on=False)
            if share > top:
                ax.annotate(f"{share:.1f}", (x[r.situation], top), xytext=(7, 0), textcoords="offset points", va="center", fontsize=8)
        ax.axhline(1, color=SOFT, lw=0.8, zorder=2)
        ax.set_ylim(0, top)
        ax.set_xlim(-0.6, len(order) - 0.4)
        ax.grid(False, axis="x")
        ax.set_title(f"{name}:  {(g.verdict == 'right').sum()} of {len(g)} right", fontsize=10)
    axes[-1].set_xticks(range(len(order)), order.situation, rotation=60, ha="right", rotation_mode="anchor", fontsize=8.5, color=INK)
    fig.supylabel("Heap limit / sweet spot", fontsize=9.5, color=SOFT)
    save(fig, OUT, "1_situations.png")


def graph_score(score):
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.3), sharey=True)
    title(fig, "How often is each formula right?", "Only the right-hand side is a real test: those situations were measured after the formula was chosen.")
    for ax, k, what in zip(axes, ("known", "new"), ("Situations it was made from", "Situations new to it")):
        n, ok = score[f"{k}_all"], score[f"{k}_right"]
        ax.barh(range(len(score)), 100 * ok / n.where(n > 0), color=[BLUE if f == IN_USE else GRAY for f in score.index], height=0.6)
        for i, (a, b) in enumerate(zip(ok, n)):
            ax.annotate(f"{a} of {b}", (100 * a / b if b else 0, i), xytext=(5, 0), textcoords="offset points", va="center", fontsize=9)
        ax.set_yticks(range(len(score)), score.index, color=INK)
        ax.grid(False, axis="y")
        ax.set_xlim(0, 118)
        ax.set_xticks(range(0, 101, 25))
        ax.set_xlabel("Right, %")
        ax.set_title(what, fontsize=10)
    axes[0].invert_yaxis()
    save(fig, OUT, "2_score.png")


def graph_one_run(needs):
    runs = {"Normal pod, 2 then 3 CPUs": "2026-12-21_ch-keywords-java-steps-r1", "Small (AWS-size) pod, 0.4 then 0.8 CPUs": "2026-12-21_ch-keywords-java-steps-aws-r1"}
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4))
    title(fig, "The same run through each formula: keyword finder, traffic in steps", "The heap limit each formula would set, second by second. Where two agree, only one line shows (3 = 4 from 1 CPU up).")
    for ax, (what, run) in zip(axes, runs.items()):
        for (name, m), c in zip(needs.items(), COLORS):
            w = m[m.run_id == run]
            ax.plot(w.t, w.limit, color=c, lw=2, label=name, zorder=3 if name == IN_USE else 2)
        ax.set_title(what, fontsize=10)
        ax.set_xlabel("Seconds since the start of the measured part")
        ax.set_ylim(0)
    axes[0].set_ylabel("Heap limit, MiB")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="outside lower center", ncols=2)
    save(fig, OUT, "3_one_run.png")


def graph_teacher(s):
    fig, ax = plt.subplots(figsize=(9, 4))
    title(fig, "What the ML gains with each formula as its teacher", "Average error as a share of the average need, traffic changing. Shorter is better. Easy to predict doesn't mean right: see graph 2.")
    for k, (column, c, what) in enumerate((("same_as_now", GRAY, "Guess: same as now"), ("lightgbm", BLUE, "LightGBM"))):
        v = 100 * s[column] / s.average_need
        ax.barh(np.arange(len(s)) + 0.2 * (2 * k - 1), v, height=0.36, color=c, label=what)
        for i, (share, mib) in enumerate(zip(v, s[column])):
            ax.annotate(f"{share:.0f}% ({mib:.0f} MiB)", (share, i + 0.2 * (2 * k - 1)), xytext=(5, 0), textcoords="offset points", va="center", fontsize=9)
    ax.set_yticks(range(len(s)), s.index, color=INK)
    ax.invert_yaxis()
    ax.grid(False, axis="y")
    ax.set_xlim(0, 120 * (s.same_as_now / s.average_need).max())
    ax.set_xlabel("Average error, % of the average need")
    fig.legend(loc="outside lower center", ncols=2)
    save(fig, OUT, "4_ml_error.png")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    d = against_reality()
    d.round(1).to_csv(OUT / "situations.csv", index=False)
    right = d.verdict == "right"
    score = pd.DataFrame({k: w.groupby(d.formula, sort=False).sum() for k, w in {
        "known_right": right & ~d.new_to_it, "known_all": ~d.new_to_it, "new_right": right & d.new_to_it, "new_all": d.new_to_it,
        "too_low": d.verdict == "too low", "too_high": d.verdict == "too high"}.items()})
    print("Right:", ", ".join(f"{n} {r.known_right + r.new_right} of {r.known_all + r.new_all}" for n, r in score.iterrows()))
    split = pd.read_csv(REPO / "ml/split.csv").set_index("run_id")
    rows = labels.java_rows()
    rows = rows[rows.run_id.isin(split.index[split.set == "train"])].reset_index(drop=True)
    teacher, needs = as_teacher(rows, split[["group", "kind"]])
    score.join(teacher.round(1)).to_csv(OUT / "scores.csv")
    table = ["# Heap need formulas compared", "", "`ml/compare_formulas.py`. L data in use, g garbage rate, S CPU left free; C0 = 2.08 ms, C1 = 19.1 us per MiB. Limit = (need + 31.7) / 0.9504 unless it says otherwise.", "",
             "| Formula | Heap need | Right, all 30 | Right on situations new to it | Too low | Too high | Average limit | LightGBM's error | Same as now |", "|---|---|---|---|---|---|---|---|---|"]
    for n, r in score.join(teacher).iterrows():
        table.append(f"| {n} | `{FORMULAS[n].text}` | {r.known_right + r.new_right:.0f} | {r.new_right:.0f} of {r.new_all:.0f} | {r.too_low:.0f} | {r.too_high:.0f} | {r.average_limit:.0f} MiB | "
                     f"{r.lightgbm:.1f} MiB | {r.same_as_now:.1f} MiB |")
    table += ["", "Average limit and errors: changing-load training runs, cross-validation. Each formula's errors are against its own answers, so they say how predictable it is, not how right."]
    (OUT / "summary.md").write_text("\n".join(table) + "\n", encoding="utf-8")
    print("\n" + "\n".join(table[4:]) + "\n")
    graph_situations(d)
    graph_score(score)
    graph_one_run(needs)
    graph_teacher(teacher)


if __name__ == "__main__":
    main()
