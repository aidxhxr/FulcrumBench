import json
import sys
from collections import Counter

from fulcrum import DEEP, FAMILIES, HARD, build, prompt
from fulcrum import visual

N_BASE, N_VAR = 16, 6


def items():
    out, seen = [], set()
    for fam in FAMILIES:
        for lv in (1, 2, 3):
            for s in range(N_BASE):
                base = build(fam, lv, s)
                if base.text in seen:
                    continue
                seen.add(base.text)
                out.append(base)
                if s >= N_VAR:
                    continue
                for style in ("units", "distractor"):
                    p = build(fam, lv, s, style)
                    if p.text not in seen:
                        seen.add(p.text)
                        out.append(p)
    return out


def deep(seeds=12):
    return [build(f, lv, s) for f in DEEP for lv in range(1, 6) for s in range(seeds)]


def hard(seeds=20):
    return [build(f, 1, s) for f in HARD for s in range(seeds)]


def write(path, ps):
    with open(path, "w") as f:
        for p in ps:
            f.write(json.dumps(p.to_dict() | {"prompt": prompt(p)}, ensure_ascii=False) + "\n")
    print(path, len(ps), dict(Counter(p.style for p in ps)))


if __name__ == "__main__":
    root = sys.argv[1] if len(sys.argv) > 1 else "data"
    write(f"{root}/text.jsonl", items())
    write(f"{root}/visual.jsonl", visual.items(root))
    write(f"{root}/depth.jsonl", deep())
    write(f"{root}/hard.jsonl", hard())
