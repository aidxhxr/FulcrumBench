import math
import random
from dataclasses import dataclass, field, asdict

G = 9.81
FAMILIES = {}
DEEP = {}
HARD = {}


def family(name, deep=False, group=None):
    reg = {"deep": DEEP, "hard": HARD}.get(group or ("deep" if deep else ""), FAMILIES)

    def wrap(fn):
        reg[name] = fn
        return fn
    return wrap


@dataclass
class Problem:
    id: str
    family: str
    level: int
    text: str
    answer: object
    unit: str = ""
    kind: str = "num"
    choices: list = None
    rtol: float = 0.02
    atol: float = 0.0
    style: str = "base"
    absolute: bool = False
    meta: dict = field(default_factory=dict)
    image: str = None

    def to_dict(self):
        return asdict(self)


def sig(x, n=3):
    if x == 0:
        return 0.0
    return round(x, n - 1 - int(math.floor(math.log10(abs(x)))))


def u(rng, lo, hi, n=3):
    return sig(rng.uniform(lo, hi), n)


def num(x):
    if isinstance(x, int):
        return str(x)
    if x != 0 and (abs(x) >= 1e6 or abs(x) < 1e-3):
        e = int(math.floor(math.log10(abs(x))))
        m = x / 10 ** e
        return f"{m:.6g} × 10^{e}"
    return f"{x:.6g}"


ALT = {
    "m": [("cm", lambda x: x * 100), ("mm", lambda x: x * 1000), ("km", lambda x: x / 1000)],
    "cm": [("m", lambda x: x / 100), ("mm", lambda x: x * 10)],
    "km": [("m", lambda x: x * 1000)],
    "kg": [("g", lambda x: x * 1000)],
    "m/s": [("km/h", lambda x: x * 3.6), ("cm/s", lambda x: x * 100)],
    "s": [("ms", lambda x: x * 1000)],
    "N": [("kN", lambda x: x / 1000)],
    "J": [("kJ", lambda x: x / 1000)],
    "Pa": [("kPa", lambda x: x / 1000)],
    "kPa": [("Pa", lambda x: x * 1000), ("MPa", lambda x: x / 1000)],
    "°C": [("K", lambda x: x + 273.15)],
    "kg/m³": [("g/cm³", lambda x: x / 1000)],
    "N/m": [("N/cm", lambda x: x / 100)],
    "m²": [("cm²", lambda x: x * 1e4)],
    "m³": [("L", lambda x: x * 1000)],
    "Ω": [("kΩ", lambda x: x / 1000)],
    "rpm": [("degrees per second", lambda x: x * 6)],
    "hours": [("minutes", lambda x: x * 60)],
    "days": [("hours", lambda x: x * 24)],
}


class Say:
    def __init__(self, style, seed):
        self.style = style
        self.seed = seed
        self.rng = random.Random(seed * 7919 + 17)

    def __call__(self, x, unit):
        if self.style == "units" and unit in ALT and self.rng.random() < 0.75:
            opts = [(name, f(x)) for name, f in ALT[unit] if 0.1 <= abs(f(x)) < 1e7]
            if opts:
                name, y = self.rng.choice(opts)
                return f"{num(y)} {name}"
        return f"{num(x)} {unit}"


def raw(name, level, seed, style="base"):
    fn = DEEP.get(name) or HARD.get(name) or FAMILIES[name]
    return fn(random.Random(f"{name}:{level}:{seed}"), level, Say(style, seed))


def build(name, level, seed, style="base"):
    d = raw(name, level, seed, style)
    setup = d["setup"]
    if style == "distractor":
        noise = list(d.get("noise", []))
        random.Random(seed + 101).shuffle(noise)
        setup = setup + " " + " ".join(noise[:2])
    return Problem(
        id=f"{name}-{level}-{seed}-{style}",
        family=name,
        level=level,
        text=f"{setup} {d['ask']}".strip(),
        answer=d["answer"],
        unit=d.get("unit", ""),
        kind=d.get("kind", "num"),
        choices=d.get("choices"),
        rtol=d.get("rtol", 0.02),
        atol=d.get("atol", 0.0),
        style=style,
        absolute=d.get("absolute", False),
        meta=d.get("meta", {}),
    )


def prompt(p):
    lines = [p.text]
    if p.kind == "mc":
        lines.append("")
        lines += [f"{chr(65 + i)}) {c}" for i, c in enumerate(p.choices)]
        lines.append("")
        lines.append("Finish with a last line of the form ANSWER: <letter>.")
    elif p.kind == "int":
        lines.append("")
        lines.append("Finish with a last line of the form ANSWER: <integer>.")
    else:
        lines.append("")
        lines.append(f"Finish with a last line of the form ANSWER: <number>, with the number in {p.unit}.")
    return "\n".join(lines)
