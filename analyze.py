import argparse
import gzip
import json
import math
import os
from collections import defaultdict

import numpy as np

from fulcrum.score import grade

MODELS = {"inkling-2-mini": "Inkling 2 Mini", "qwen3.8-27b": "Qwen3.8-27B"}
SIZES = {"deep-gears": "2 to 10 links", "deep-blocks": "2 to 6 blocks", "deep-lenses": "1 to 5 lenses",
         "deep-ladder": "1 to 5 sections", "deep-stack": "2 to 10 blocks"}


def load(paths):
    rows = []
    for p in paths:
        with (gzip.open(p, "rt") if p.endswith(".gz") else open(p)) as f:
            rows += [json.loads(line) for line in f]
    return rows


def boot(x, n=4000, seed=0):
    x = np.asarray(x, float)
    if len(x) == 0:
        return float("nan"), float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    means = x[rng.integers(0, len(x), (n, len(x)))].mean(1)
    return float(x.mean()), float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def per_item(runs, model, tol=None, probs=None):
    acc = defaultdict(list)
    for r in runs:
        if r["model"] != model:
            continue
        ok = r["correct"]
        if tol is not None and probs[r["id"]]["kind"] == "num":
            p = probs[r["id"]]
            ok = r["pred"] is not None and abs(r["pred"] - p["answer"]) <= max(tol * abs(p["answer"]), p["atol"])
        acc[r["id"]].append(float(ok))
    return {k: sum(v) / len(v) for k, v in acc.items()}


def plain(p):
    return p["style"] == "base" and not p["family"].startswith(("deep-", "hard-"))


def why(r, p):
    if r["finish"] == "length":
        return "token limit"
    if r["pred"] is None:
        return "no answer"
    if p["kind"] != "num" or p["answer"] == 0:
        return "other"
    a, x = p["answer"], r["pred"]
    close = lambda u, v: abs(u - v) <= max(p["rtol"] * abs(v), p["atol"])
    if close(-x, a):
        return "sign flipped"
    if x != 0 and any(close(x * 10 ** k, a) for k in (-6, -3, -2, -1, 1, 2, 3, 6)):
        return "power of ten off"
    if any(close(x * f, a) for f in (2, 0.5)):
        return "factor of two off"
    if abs(x - a) <= 0.1 * abs(a):
        return "within 10%"
    return "other"


def pct(t):
    m, lo, hi = t
    return f"{100 * m:.1f} ({100 * lo:.1f} to {100 * hi:.1f})"


def main(args):
    probs = {p["id"]: p for p in load(args.data)}
    runs = [r for r in load(args.runs) if r["id"] in probs]
    for r in runs:
        r["pred"], r["correct"] = grade(probs[r["id"]], r["content"])
    models = [m for m in MODELS if any(r["model"] == m for r in runs)]
    acc = {m: per_item(runs, m) for m in models}
    out, md = {}, []

    def ids(f):
        return [i for i in probs if f(probs[i]) and all(i in acc[m] for m in models)]

    base = ids(plain)
    md.append("## Overall (base text problems)\n")
    md.append("| model | items | accuracy % (95% CI) |\n|---|---|---|")
    for m in models:
        t = boot([acc[m][i] for i in base])
        out[f"{m}/overall"] = t
        md.append(f"| {MODELS[m]} | {len(base)} | {pct(t)} |")

    if len(models) == 2:
        a, b = models
        d = boot([acc[b][i] - acc[a][i] for i in base])
        b_only = sum(1 for i in base if acc[b][i] > acc[a][i])
        a_only = sum(1 for i in base if acc[a][i] > acc[b][i])
        out["diff"] = dict(diff=d, b_only=b_only, a_only=a_only, p=mcnemar(a_only, b_only))
        md.append(f"\n{MODELS[b]} minus {MODELS[a]}: {100 * d[0]:+.1f} points (95% CI {100 * d[1]:+.1f} to "
                  f"{100 * d[2]:+.1f}). Items only {MODELS[b]} solved: {b_only}; only {MODELS[a]}: {a_only}; "
                  f"exact McNemar p = {out['diff']['p']:.2g}.")

    fams = sorted({probs[i]["family"] for i in base})
    md.append("\n## By family\n")
    md.append("| family | " + " | ".join(MODELS[m] for m in models) + " |\n|---|" + "---|" * len(models))
    for f in fams:
        cells = []
        for m in models:
            t = boot([acc[m][i] for i in base if probs[i]["family"] == f])
            out[f"{m}/family/{f}"] = t
            cells.append(f"{100 * t[0]:.0f} ({100 * t[1]:.0f} to {100 * t[2]:.0f})")
        md.append(f"| {f} | " + " | ".join(cells) + " |")

    md.append("\n## By level\n")
    md.append("| level | " + " | ".join(MODELS[m] for m in models) + " |\n|---|" + "---|" * len(models))
    for lv in (1, 2, 3):
        cells = []
        for m in models:
            t = boot([acc[m][i] for i in base if probs[i]["level"] == lv])
            out[f"{m}/level/{lv}"] = t
            cells.append(pct(t))
        md.append(f"| {lv} | " + " | ".join(cells) + " |")

    md.append("\n## Surface changes\n")
    md.append("Same problem and answer, restated in other units or padded with irrelevant facts. Only items where the "
              "variant text differs from the base text are counted.\n")
    md.append("| model | variant | pairs | base % | variant % | change (95% CI) | right on base, wrong on variant |"
              "\n|---|---|---|---|---|---|---|")
    for m in models:
        for style in ("units", "distractor"):
            pairs = [(i.rsplit("-", 1)[0] + "-base", i) for i in ids(lambda p: p["style"] == style)]
            pairs = [(b, v) for b, v in pairs if b in acc[m]]
            if not pairs:
                continue
            d = boot([acc[m][v] - acc[m][b] for b, v in pairs])
            right = [(b, v) for b, v in pairs if acc[m][b] > 0]
            flip = sum(acc[m][b] - min(acc[m][b], acc[m][v]) for b, v in right) / max(1e-9, sum(acc[m][b] for b, v in right))
            out[f"{m}/{style}"] = dict(n=len(pairs), base=np.mean([acc[m][b] for b, _ in pairs]),
                                       var=np.mean([acc[m][v] for _, v in pairs]), diff=d, flip=flip)
            md.append(f"| {MODELS[m]} | {style} | {len(pairs)} | {100 * out[f'{m}/{style}']['base']:.1f} | "
                      f"{100 * out[f'{m}/{style}']['var']:.1f} | {100 * d[0]:+.1f} ({100 * d[1]:+.1f} to "
                      f"{100 * d[2]:+.1f}) | {100 * flip:.1f}% |")

    img = ids(lambda p: p["style"] == "image")
    if img:
        md.append("\n## Figures versus text\n")
        md.append("Each image problem has a text twin with the same numbers and answer.\n")
        md.append("| model | pairs | text % | image % | change (95% CI) |\n|---|---|---|---|---|")
        for m in models:
            pairs = [(i.replace("-image", "-twin"), i) for i in img if i.replace("-image", "-twin") in acc[m]]
            d = boot([acc[m][v] - acc[m][t] for t, v in pairs])
            tx, im = np.mean([acc[m][t] for t, _ in pairs]), np.mean([acc[m][v] for _, v in pairs])
            out[f"{m}/image"] = dict(n=len(pairs), text=tx, image=im, diff=d)
            md.append(f"| {MODELS[m]} | {len(pairs)} | {100 * tx:.1f} | {100 * im:.1f} | {100 * d[0]:+.1f} "
                      f"({100 * d[1]:+.1f} to {100 * d[2]:+.1f}) |")
        md.append("\n| figure set | " + " | ".join(f"{MODELS[m]} text / image" for m in models) + " |\n|---|"
                  + "---|" * len(models))
        for key in sorted({i.rsplit("-", 2)[0] for i in img}):
            cells = []
            for m in models:
                sel = [i for i in img if i.startswith(key + "-")]
                cells.append(f"{100 * np.mean([acc[m][i.replace('-image', '-twin')] for i in sel]):.0f} / "
                             f"{100 * np.mean([acc[m][i] for i in sel]):.0f}")
            md.append(f"| {key} | " + " | ".join(cells) + " |")

    deep = ids(lambda p: p["family"].startswith("deep-"))
    if deep:
        md.append("\n## Depth set\n")
        md.append("Accuracy as chains get longer. Each cell pools 12 problems with 2 samples each.\n")
        md.append("| family | size at levels 1 to 5 | " + " | ".join(MODELS[m] for m in models) + " |\n|---|---|"
                  + "---|" * len(models))
        for f in sorted({probs[i]["family"] for i in deep}):
            cells = []
            for m in models:
                row = []
                for lv in range(1, 6):
                    t = boot([acc[m][i] for i in deep if probs[i]["family"] == f and probs[i]["level"] == lv])
                    out[f"{m}/{f}/{lv}"] = t
                    row.append(f"{100 * t[0]:.0f}")
                cells.append(" / ".join(row))
            md.append(f"| {f[5:]} | {SIZES[f]} | " + " | ".join(cells) + " |")
        md.append("\n| model | depth set overall % (95% CI) | level 1 | level 5 | hit the token limit % |"
                  "\n|---|---|---|---|---|")
        dset = set(deep)
        for m in models:
            t = boot([acc[m][i] for i in deep])
            l1 = boot([acc[m][i] for i in deep if probs[i]["level"] == 1])
            l5 = boot([acc[m][i] for i in deep if probs[i]["level"] == 5])
            cut = np.mean([r["finish"] == "length" for r in runs if r["model"] == m and r["id"] in dset])
            out[f"{m}/deep"] = t
            out[f"{m}/deep_cut"] = float(cut)
            md.append(f"| {MODELS[m]} | {pct(t)} | {pct(l1)} | {pct(l5)} | {100 * cut:.1f} |")
        if len(models) == 2:
            a, b = models
            d = boot([acc[b][i] - acc[a][i] for i in deep])
            out["deep_diff"] = d
            md.append(f"\nOn the depth set, {MODELS[b]} minus {MODELS[a]}: {100 * d[0]:+.1f} points (95% CI "
                      f"{100 * d[1]:+.1f} to {100 * d[2]:+.1f}).")

    hard = ids(lambda p: p["family"].startswith("hard-"))
    if hard:
        md.append("\n## Hard set\n")
        md.append("20 problems per family, one sample each.\n")
        md.append("| family | " + " | ".join(MODELS[m] for m in models) + " |\n|---|" + "---|" * len(models))
        for f in sorted({probs[i]["family"] for i in hard}):
            cells = []
            for m in models:
                t = boot([acc[m][i] for i in hard if probs[i]["family"] == f])
                out[f"{m}/{f}"] = t
                cells.append(f"{100 * t[0]:.0f} ({100 * t[1]:.0f} to {100 * t[2]:.0f})")
            md.append(f"| {f[5:]} | " + " | ".join(cells) + " |")
        md.append("\n| model | hard set overall % (95% CI) | hit the token limit % | mean output tokens |"
                  "\n|---|---|---|---|")
        for m in models:
            t = boot([acc[m][i] for i in hard])
            rs = [r for r in runs if r["model"] == m and r["id"] in set(hard)]
            out[f"{m}/hard"] = t
            md.append(f"| {MODELS[m]} | {pct(t)} | {100 * np.mean([r['finish'] == 'length' for r in rs]):.1f} | "
                      f"{np.mean([r['completion_tokens'] for r in rs]):.0f} |")
        if len(models) == 2:
            a, b = models
            d = boot([acc[b][i] - acc[a][i] for i in hard])
            out["hard_diff"] = d
            md.append(f"\nOn the hard set, {MODELS[b]} minus {MODELS[a]}: {100 * d[0]:+.1f} points (95% CI "
                      f"{100 * d[1]:+.1f} to {100 * d[2]:+.1f}).")

    grid = list(range(1024, 32769, 1024))
    shown = [4096, 8192, 16384, 24576, 32768]
    sets = [(name, set(s)) for name, s in (("depth", deep), ("hard", hard)) if s]
    if sets:
        md.append("\n## Token budget\n")
        md.append("Accuracy if every response had to finish within a smaller output budget, counting anything longer "
                  "as wrong. The last column is the budget actually used.\n")
        md.append("| model | set | " + " | ".join(f"{b // 1024}k" for b in shown) + " |\n|---|---|"
                  + "---|" * len(shown))
        for name, sel in sets:
            for m in models:
                hit = defaultdict(list)
                for r in runs:
                    if r["model"] == m and r["id"] in sel:
                        hit[r["id"]].append((r["correct"], r["completion_tokens"]))
                curve = [float(np.mean([np.mean([c and t <= b for c, t in v]) for v in hit.values()])) for b in grid]
                out[f"{m}/budget/{name}"] = [[b, c] for b, c in zip(grid, curve)]
                md.append(f"| {MODELS[m]} | {name} | " + " | ".join(
                    f"{100 * curve[grid.index(b)]:.1f}" for b in shown) + " |")

    md.append("\n## Responses that finished\n")
    md.append("How often each model answered within the token limit, and how often a finished answer was right.\n")
    md.append("| model | set | responses | finished % | right when finished % |\n|---|---|---|---|---|")
    groups = [("base", set(base)), ("image", set(img)), ("depth", set(deep)), ("hard", set(hard))]
    for m in models:
        for name, sel in groups:
            rs = [r for r in runs if r["model"] == m and r["id"] in sel]
            done = [r for r in rs if r["finish"] != "length"]
            if rs:
                fin, right = len(done) / len(rs), np.mean([r["correct"] for r in done]) if done else float("nan")
                out[f"{m}/finished/{name}"] = dict(n=len(rs), finished=fin, right=float(right))
                md.append(f"| {MODELS[m]} | {name} | {len(rs)} | {100 * fin:.1f} | {100 * right:.1f} |")

    md.append("\n## Cost and failure modes (base text problems)\n")
    md.append("| model | mean output tokens | median | hit the token limit % | no parsable answer % |"
              "\n|---|---|---|---|---|")
    for m in models:
        rs = [r for r in runs if r["model"] == m and plain(probs[r["id"]])]
        toks = [r["completion_tokens"] for r in rs]
        cut = np.mean([r["finish"] == "length" for r in rs])
        none = np.mean([r["pred"] is None for r in rs])
        out[f"{m}/tokens"] = dict(mean=float(np.mean(toks)), median=float(np.median(toks)), cut=float(cut),
                                  none=float(none))
        md.append(f"| {MODELS[m]} | {np.mean(toks):.0f} | {np.median(toks):.0f} | {100 * cut:.1f} | {100 * none:.1f} |")

    md.append("\n## How wrong answers go wrong (base text problems, all samples)\n")
    kinds = ["token limit", "no answer", "sign flipped", "power of ten off", "factor of two off", "within 10%", "other"]
    md.append("| model | wrong | " + " | ".join(kinds) + " |\n|---|---|" + "---|" * len(kinds))
    for m in models:
        counts = dict.fromkeys(kinds, 0)
        wrong = [r for r in runs if r["model"] == m and plain(probs[r["id"]]) and not r["correct"]]
        for r in wrong:
            counts[why(r, probs[r["id"]])] += 1
        out[f"{m}/errors"] = counts
        md.append(f"| {MODELS[m]} | {len(wrong)} | " + " | ".join(
            f"{100 * counts[k] / max(1, len(wrong)):.0f}%" for k in kinds) + " |")

    md.append("\n## Tolerance check (numeric base problems)\n")
    md.append("| model | 0.5% | 1% | 2% (default) | 5% |\n|---|---|---|---|---|")
    numeric = [i for i in base if probs[i]["kind"] == "num"]
    for m in models:
        cells = []
        for tol in (0.005, 0.01, 0.02, 0.05):
            a2 = per_item(runs, m, tol, probs)
            cells.append(f"{100 * np.mean([a2[i] for i in numeric]):.1f}")
        md.append(f"| {MODELS[m]} | " + " | ".join(cells) + " |")

    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "summary.json"), "w") as f:
        json.dump(out, f, indent=1, default=float)
    with open(os.path.join(args.out, "tables.md"), "w") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", nargs="+", default=["data/text.jsonl", "data/visual.jsonl", "data/depth.jsonl",
                                                  "data/hard.jsonl"])
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--out", default="results")
    main(ap.parse_args())
