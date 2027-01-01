"""The look all graphs share, and saving them."""
import matplotlib

matplotlib.use("Agg")       # graphs go to files; no window needed
import matplotlib.pyplot as plt  # noqa: E402

INK, SOFT, GRID = "#191919", "#666666", "#e4e4e4"
BLUE, ORANGE, AQUA, GRAY = "#257de0", "#f47230", "#00b894", "#b3b3b3"
GOOD, BAD = "#0aac23", "#dc3c3d"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9.5, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": GRID, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.7, "axes.axisbelow": True, "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 11, "axes.titlelocation": "left",
    "axes.titleweight": "bold", "legend.frameon": False, "xtick.major.size": 0, "ytick.major.size": 0, "figure.constrained_layout.use": True, "savefig.dpi": 160})


def title(fig, text, below=""):
    """A heading over the whole figure: what the graph shows, and under it how to read it."""
    fig.suptitle(text + ("\n" if below else ""), x=0.01, ha="left", fontsize=13, fontweight="bold")
    if below:
        fig.text(0.01, 1 - 0.36 / fig.get_figheight(), below, ha="left", va="top", fontsize=9.5, color=SOFT)


def bars(ax, names, values, colors, label="{:.0f}"):
    """Horizontal bars, first name on top, each with its value at the end."""
    ax.barh(range(len(names)), values, color=colors, height=0.62)
    for i, v in enumerate(values):
        ax.annotate(label.format(v), (v, i), xytext=(5, 0), textcoords="offset points", va="center", fontsize=9, color=INK, zorder=4,
                    bbox=dict(facecolor="white", edgecolor="none", pad=0.6, alpha=0.85))
    ax.set_yticks(range(len(names)), names, color=INK)
    ax.invert_yaxis()
    ax.grid(False, axis="y")
    ax.set_xlim(0, max(values) * 1.13)


def save(fig, folder, name):
    fig.savefig(folder / name)
    plt.close(fig)
    print("  graph:", folder / name)
