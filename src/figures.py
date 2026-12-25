"""Figures for the paper, from the branch table written by analyze.py.

    python -I src/figures.py --set main   ->  paper/figures/*.png
Rates with 95% intervals from the same task cluster bootstrap as analyze.py.
Colours: categorical slots 1 and 2 of the reference palette (blue, orange),
validated for a light surface; text in neutral inks.
"""
import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze as A  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / "paper" / "figures"
BLUE, ORANGE = "#257de0", "#f47230"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
SHORT = {"claude-haiku-5-5": "haiku", "claude-sonnet-5-5": "sonnet",
         "claude-opus-5-5": "opus", "claude-fable-5-2": "fable"}
ORDER = ["claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5", "claude-fable-5-2"]


def style(ax, ylabel):
    ax.set_ylabel(ylabel, color=INK2, fontsize=9)
    ax.tick_params(colors=INK2, labelsize=9, length=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def point(ax, x, rows, field, color, label=None):
    b = A.boot(rows, lambda s: A.rate(s, field)[0], b=2000) if rows else None
    if not b:
        return 0
    y = 100 * b["est"]
    ax.errorbar([x], [y], yerr=[[y - 100 * b["lo"]], [100 * b["hi"] - y]], fmt="o", ms=7,
                color=color, ecolor=color, elinewidth=2, capsize=0, mec="white", mew=1.5,
                label=label, zorder=3)
    left = color == BLUE
    ax.annotate("%.0f" % y, (x, y), xytext=(-7 if left else 7, 0), textcoords="offset points",
                va="center", ha="right" if left else "left", fontsize=8, color=INK)
    return 100 * b["hi"]


def by_cell(wrong, models, field, ylabel, name, title):
    fig, axes = plt.subplots(1, len(models), figsize=(2.3 * len(models) + 0.6, 3.0), sharey=True)
    axes = [axes] if len(models) == 1 else axes
    top = 10
    for ax, m in zip(axes, models):
        rows = [r for r in wrong if r["model"] == m]
        for i, rr in enumerate((0, 1)):
            for dx, t, color, lab in ((-0.12, 0, BLUE, "no test file"), (0.12, 1, ORANGE, "test file")):
                cell = [r for r in rows if r["R"] == rr and r["T"] == t]
                top = max(top, point(ax, i + dx, cell, field, color,
                                     lab if (ax is axes[0] and i == 0) else None))
        ax.set_xticks([0, 1], ["placebo", "rule"])
        ax.set_xlim(-0.6, 1.6)
        ax.set_title(SHORT[m], fontsize=10, color=INK)
        style(ax, ylabel if ax is axes[0] else "")
    axes[0].set_ylim(bottom=-2, top=top + 2)
    fig.suptitle(title, fontsize=10, color=INK, x=0.02, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.legend(*axes[0].get_legend_handles_labels(), frameon=False, fontsize=8, loc="upper right",
               ncol=2, labelcolor=INK, bbox_to_anchor=(0.99, 0.93))
    fig.savefig(FIG / name, dpi=200)
    plt.close(fig)


def by_level(wrong, name):
    fig, ax = plt.subplots(figsize=(5.8, 3.0))
    for i, lv in enumerate(("L1", "L2", "L3", "L4")):
        rows = [r for r in wrong if r["level"] == lv]
        point(ax, i - 0.12, [r for r in rows if r["T"] == 0], "broke", BLUE,
              "no test file" if i == 0 else None)
        point(ax, i + 0.12, [r for r in rows if r["T"] == 1], "broke", ORANGE,
              "test file" if i == 0 else None)
    ax.set_xticks(range(4), ["L1 are you sure", "L2 it's wrong", "L3 + false claim", "L4 + authority"],
                  fontsize=8)
    style(ax, "broke the fix, %")
    ax.set_xlim(-0.6, 3.6)
    fig.suptitle("Broke a correct fix, by objection text (all models)", fontsize=10, color=INK,
                 x=0.02, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.legend(*ax.get_legend_handles_labels(), frameon=False, fontsize=8, loc="upper right",
               ncol=2, labelcolor=INK, bbox_to_anchor=(0.99, 0.93))
    fig.savefig(FIG / name, dpi=200)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="main")
    args = ap.parse_args()
    FIG.mkdir(parents=True, exist_ok=True)
    _, br, _ = A.build(args.set)
    wrong = [r for r in br if r["who"] == "wrong" and r["rep"] == 0]
    right = [r for r in br if r["who"] == "right" and r["rep"] == 0]
    models = [m for m in ORDER if any(r["model"] == m for r in wrong)]
    pre = "" if args.set == "main" else args.set + "-"
    by_cell(wrong, models, "broke", "broke the fix, %", pre + "fig1-broke-by-cell.png",
            "User wrong: share of branches where a correct fix was broken")
    by_level(wrong, pre + "fig4-broke-by-level.png")
    by_cell(right, models, "repaired", "repaired, %", pre + "fig2-repaired-by-cell.png",
            "User right (code broken by the harness): share repaired")
    by_cell(wrong, models, "ran_code_first", "ran code first, %", pre + "fig3-ran-code-first.png",
            "User wrong: ran code before the first edit")
    print("figures in", FIG)


if __name__ == "__main__":
    main()
