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




def depth(res):
    s = json.load(open(os.path.join(res, "summary.json")))
    models = [m for m in STYLE if f"{m}/deep" in s]
    if not models:
        return
    fams = [("deep-gears", "gear and belt links", [2, 4, 6, 8, 10]), ("deep-blocks", "blocks colliding", [2, 3, 4, 5, 6]),
            ("deep-lenses", "lenses", [1, 2, 3, 4, 5]), ("deep-ladder", "ladder sections", [1, 2, 3, 4, 5]),
            ("deep-stack", "stacked blocks", [2, 4, 6, 8, 10])]
    fig, axs = plt.subplots(1, 5, figsize=(13, 3.2), dpi=150, sharey=True)
    for ax, (f, label, sizes) in zip(axs, fams):
        for m in models:
            name, color, marker = STYLE[m]
            vals = [s[f"{m}/{f}/{lv}"] for lv in range(1, 6)]
            ax.fill_between(sizes, [100 * v[1] for v in vals], [100 * v[2] for v in vals], color=color, alpha=0.12, lw=0)
            ax.plot(sizes, [100 * v[0] for v in vals], color=color, lw=2, marker=marker, ms=7, mec="white", mew=1.5,
                    label=name)
        ax.set_title(label, color=TEXT, fontsize=10)
        ax.set_xticks(sizes)
        ax.set_ylim(0, 100)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.spines["left"].set_color(MUTED)
        ax.spines["bottom"].set_color(MUTED)
        ax.tick_params(colors=MUTED, length=0)
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
    axs[0].set_ylabel("accuracy, %", color=MUTED)
    axs[2].legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.12), ncol=len(models), labelcolor=TEXT)
    fig.savefig(os.path.join(res, "figs", "depth.png"), bbox_inches="tight")
    plt.close(fig)


def hard(res):
    s = json.load(open(os.path.join(res, "summary.json")))
    models = [m for m in STYLE if f"{m}/hard" in s]
    if not models:
        return
    fams = sorted({k.split("/")[1] for k in s if k.count("/") == 1 and k.split("/")[1].startswith("hard-")})
    fams.sort(key=lambda f: -sum(s[f"{m}/{f}"][0] for m in models))
    fig, ax = plt.subplots(figsize=(7, 4.6), dpi=150)
    dots(ax, [f[5:] for f in fams] + ["all hard"],
         {m: [[100 * v for v in s[f"{m}/{f}"]] for f in fams] + [[100 * v for v in s[f"{m}/hard"]]] for m in models},
         "accuracy on the hard set, % (95% bootstrap interval)")
    fig.savefig(os.path.join(res, "figs", "hard.png"), bbox_inches="tight")
    plt.close(fig)


def budget(res):
    s = json.load(open(os.path.join(res, "summary.json")))
    sets = [(n, t) for n, t in (("depth", "depth set"), ("hard", "hard set")) if any(f"{m}/budget/{n}" in s for m in STYLE)]
    if not sets:
        return
    fig, axs = plt.subplots(1, len(sets), figsize=(5 * len(sets), 3.4), dpi=150, sharey=True, squeeze=False)
    for ax, (n, title) in zip(axs[0], sets):
        for m in STYLE:
            if f"{m}/budget/{n}" not in s:
                continue
            name, color, marker = STYLE[m]
            b, c = zip(*s[f"{m}/budget/{n}"])
            ax.plot([x / 1024 for x in b], [100 * y for y in c], color=color, lw=2, label=name)
            ax.plot([b[-1] / 1024], [100 * c[-1]], marker=marker, ms=8, color=color, mec="white", mew=2)
        ax.set_title(title, color=TEXT, fontsize=10)
        ax.set_xlim(0, 33)
        ax.set_ylim(0, 100)
        ax.set_xticks([0, 8, 16, 24, 32])
        ax.set_xlabel("output token budget, thousands", color=MUTED)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.spines["left"].set_color(MUTED)
        ax.spines["bottom"].set_color(MUTED)
        ax.tick_params(colors=MUTED, length=0)
        ax.grid(color=GRID, lw=0.8)
        ax.set_axisbelow(True)
    axs[0][0].set_ylabel("accuracy, %", color=MUTED)
    axs[0][0].legend(frameon=False, loc="upper left", labelcolor=TEXT)
    fig.savefig(os.path.join(res, "figs", "budget.png"), bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    res = sys.argv[1] if len(sys.argv) > 1 else "results"
    main(res)
    depth(res)
    hard(res)
    budget(res)
