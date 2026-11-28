from . import sim
from .core import DEEP, family, u
from .intuition import stack_problem
from .mechanics import train
from .waves import _image

NOISE = ["The room is quiet.", "Nothing else is nearby."]


@family("deep-gears", deep=True)
def gears(rng, level, say):
    target = 2 * level
    while True:
        d = train(rng, target + 1, float(rng.randint(6, 60) * 10), True, True, say)
        if len(d["meta"]["links"]) == target:
            return dict(d, noise=NOISE)


@family("deep-blocks", deep=True)
def blocks(rng, level, say):
    n = level + 1
    while True:
        m = [rng.choice([1, 1.5, 2, 2.5, 3, 4, 5]) for _ in range(n)]
        x = sorted(rng.sample(range(1, 4 * n + 4), n))
        v = [rng.choice([-3, -2, -1, 0, 1, 2, 3]) * 1.0 for _ in range(n)]
        out = sim.chain(m, x, v, wall=True)
        if out and n <= out[1] <= 40:
            break
    final, count = out
    names = [chr(65 + i) for i in range(n)]
    parts = [f"block {names[i]} ({say(float(m[i]), 'kg')}) starts at x = {say(float(x[i]), 'm')} with velocity "
             f"{'' if v[i] == 0 else '+' if v[i] > 0 else '-'}{say(abs(v[i]), 'm/s')}" for i in range(n)]
    text = "; ".join(parts)
    setup = (f"{n} small blocks slide on a straight frictionless track and every collision is perfectly elastic. "
             "Positions and velocities are positive to the right. Treat the blocks as points. "
             + text[0].upper() + text[1:] + ". A rigid wall stands at x = 0 m, to the left of every block, and blocks "
             "bounce off it elastically.")
    k = rng.randrange(n)
    return dict(setup=setup, ask=f"What is the final velocity of block {names[k]} after all collisions are over?",
                answer=final[k], unit="m/s", atol=0.01, noise=NOISE, meta=dict(m=m, x=x, v=v, count=count))


@family("deep-lenses", deep=True)
def lenses(rng, level, say):
    while True:
        fs, gaps = [], []
        o = None
        ok = True
        for i in range(level):
            f = u(rng, 5, 25) * (1 if i == 0 or rng.random() < 0.65 else -1)
            if i == 0:
                o = round(rng.uniform(1.3, 3.5) * f, 1)
                obj = o
            else:
                g = round(rng.uniform(0.5, 3) * abs(fs[0]), 1)
                gaps.append(g)
                obj = g - img
            if abs(obj - f) < 0.15 * abs(f) or abs(obj) < 1:
                ok = False
                break
            img = _image(obj, f)
            if abs(img) > 300:
                ok = False
                break
            fs.append(f)
        if ok and abs(img) > 1:
            break
    lines = [f"An object stands {say(o, 'cm')} in front of lens 1."]
    for i, f in enumerate(fs):
        kind = "converging" if f > 0 else "diverging"
        lines.append(f"Lens {i + 1} is {kind} with a focal length of magnitude {say(abs(f), 'cm')}.")
        if i < len(gaps):
            lines.append(f"Lens {i + 2} sits {say(gaps[i], 'cm')} beyond lens {i + 1} on the same axis.")
    setup = " ".join(lines) + " Use the thin lens approximation."
    ask = (f"Where is the final image? Give its distance from lens {level} as a signed number: positive on the side "
           f"away from the object, negative on the side toward it.")
    return dict(setup=setup, ask=ask, answer=img, unit="cm", noise=NOISE, meta=dict(o=o, f=fs, gaps=gaps))


@family("deep-ladder", deep=True)
def ladder(rng, level, say):
    E12 = [10, 12, 15, 18, 22, 27, 33, 39, 47, 56, 68, 82]
    r = lambda: float(rng.choice(E12) * rng.choice([1, 10]))
    V = float(rng.choice([5, 9, 12, 24]))
    A = [r() for _ in range(level)]
    B = [r() for _ in range(level)]
    eq = [0.0] * level
    for i in range(level - 1, -1, -1):
        sub = B[i] if i == level - 1 else B[i] * eq[i + 1] / (B[i] + eq[i + 1])
        eq[i] = A[i] + sub
    v = V
    for i in range(level):
        sub = eq[i] - A[i]
        v = v * sub / eq[i]
    lines = [f"A {V:g} V battery drives a ladder network of resistors. Its negative terminal is connected to a "
             f"return wire."]
    for i in range(level):
        src = "the battery's positive terminal" if i == 0 else f"junction J{i}"
        lines.append(f"Resistor A{i + 1} ({say(A[i], 'Ω')}) runs from {src} to junction J{i + 1}, and resistor B{i + 1} "
                     f"({say(B[i], 'Ω')}) runs from J{i + 1} to the return wire.")
    setup = " ".join(lines) + " Treat the battery as ideal and the wires as resistance-free."
    return dict(setup=setup, ask=f"What is the voltage across resistor B{level}?", answer=1000 * v, unit="mV",
                noise=NOISE, meta=dict(V=V, A=A, B=B))


@family("deep-stack", deep=True)
def stack(rng, level, say):
    return stack_problem(rng, say, NOISE, size=2 * level, bias=0.1)
