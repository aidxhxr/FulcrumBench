import json
import sys
from collections import Counter

from fulcrum import FAMILIES, build, prompt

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


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "data/text.jsonl"
    ps = items()
    with open(path, "w") as f:
        for p in ps:
            f.write(json.dumps(p.to_dict() | {"prompt": prompt(p)}, ensure_ascii=False) + "\n")
    print(len(ps), dict(Counter(p.style for p in ps)))
