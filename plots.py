import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

STYLE = {"inkling-2-mini": ("Inkling 2 Mini", "#257de0", "o"), "qwen3.8-27b": ("Qwen3.8-27B", "#f47230", "D")}
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"


def axes(ax):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(colors=MUTED, length=0)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def dots(ax, labels, series, xlabel, zero=None):
    n = len(series)
    for j, (model, vals) in enumerate(series.items()):
        name, color, marker = STYLE[model]
        off = (j - (n - 1) / 2) * 0.22
        for i, (m, lo, hi) in enumerate(vals):
            y = len(labels) - 1 - i + off
            ax.plot([lo, hi], [y, y], color=color, lw=2, solid_capstyle="round")
            ax.plot([m], [y], marker=marker, ms=8, color=color, mec="white", mew=2,
                    label=name if i == 0 else None)
    if zero is not None:
        ax.axvline(zero, color=MUTED, lw=1)
    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(labels[::-1], color=TEXT)
    ax.set_xlabel(xlabel, color=MUTED)
    axes(ax)
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=n, labelcolor=TEXT)


def main(res):
    s = json.load(open(os.path.join(res, "summary.json")))
    models = [m for m in STYLE if f"{m}/overall" in s]
    figs = os.path.join(res, "figs")
    os.makedirs(figs, exist_ok=True)

    fams = sorted({k.split("/")[2] for k in s if "/family/" in k})
    fams.sort(key=lambda f: -sum(s[f"{m}/family/{f}"][0] for m in models))
    fig, ax = plt.subplots(figsize=(7, 6.5), dpi=150)
    dots(ax, fams, {m: [[100 * v for v in s[f"{m}/family/{f}"]] for f in fams] for m in models},
         "accuracy on base problems, % (95% bootstrap interval)")
    fig.savefig(os.path.join(figs, "families.png"), bbox_inches="tight")
    plt.close(fig)

    rows = [("level 1", "level/1"), ("level 2", "level/2"), ("level 3", "level/3"), ("all base", "overall")]
    fig, ax = plt.subplots(figsize=(7, 2.8), dpi=150)
    dots(ax, [r[0] for r in rows], {m: [[100 * v for v in s[f"{m}/{k}"]] for _, k in rows] for m in models},
         "accuracy, % (95% bootstrap interval)")
    fig.savefig(os.path.join(figs, "levels.png"), bbox_inches="tight")
    plt.close(fig)

    rows = [("units restated", "units"), ("irrelevant facts added", "distractor"), ("numbers moved into a figure", "image")]
    rows = [r for r in rows if all(f"{m}/{r[1]}" in s for m in models)]
    if rows:
        fig, ax = plt.subplots(figsize=(7, 2.6), dpi=150)
        dots(ax, [r[0] for r in rows], {m: [[100 * v for v in s[f"{m}/{k}"]["diff"]] for _, k in rows]
                                        for m in models},
             "change against the plain text version, points (95% interval)", zero=0)
        fig.savefig(os.path.join(figs, "robustness.png"), bbox_inches="tight")
        plt.close(fig)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results")
