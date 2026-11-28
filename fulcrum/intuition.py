from .core import family, u

RACERS = {
    "a solid sphere": 2 / 5,
    "a solid cylinder": 1 / 2,
    "a thin-walled hollow sphere": 2 / 3,
    "a thin hoop": 1.0,
    "a small block that slides without friction": 0.0,
}

PUZZLES = [
    ("An ice cube floats in a glass of fresh water. The ice melts completely.",
     "What happens to the water level in the glass?", ["It rises", "It falls", "It stays the same"], 2),
    ("An ice cube floats in a glass of very salty water. The ice melts completely and the meltwater does not mix in yet.",
     "Compared with just before melting, what happens to the liquid level?", ["It rises", "It falls", "It stays the same"], 0),
    ("A floating ice cube has a small pebble frozen inside it. The ice melts and the pebble sinks to the bottom.",
     "What happens to the water level in the glass?", ["It rises", "It falls", "It stays the same"], 1),
    ("A floating ice cube has a small piece of cork frozen inside it. The ice melts and the cork floats.",
     "What happens to the water level in the glass?", ["It rises", "It falls", "It stays the same"], 2),
    ("A rowboat floats in a small pond. Someone in the boat throws a heavy iron anchor overboard and it sinks to the bottom.",
     "What happens to the pond's water level?", ["It rises", "It falls", "It stays the same"], 1),
    ("A rowboat floats in a small pond. Someone in the boat throws a dry wooden log overboard and it floats.",
     "What happens to the pond's water level?", ["It rises", "It falls", "It stays the same"], 2),
    ("A rowboat floats in a small pond. Someone scoops a bucket of pond water into the boat, which stays afloat.",
     "What happens to the pond's water level?", ["It rises", "It falls", "It stays the same"], 2),
    ("A rowboat floats in a small pond. Someone lowers a heavy stone on a rope over the side until the stone hangs "
     "fully underwater without touching the bottom, still held from the boat.",
     "Compared with when the stone was in the boat, what happens to the pond's water level?",
     ["It rises", "It falls", "It stays the same"], 2),
    ("A rowboat floats in a small pond. Someone reaches down, picks a heavy stone up off the pond bottom and puts it in "
     "the boat, which stays afloat.", "What happens to the pond's water level?",
     ["It rises", "It falls", "It stays the same"], 0),
    ("A helium balloon on a string is tied to the floor of a closed car with the windows up. The car accelerates "
     "forward from rest.", "Which way does the balloon lean relative to the car?",
     ["Toward the front of the car", "Toward the back of the car", "It stays vertical"], 0),
    ("A small weight hangs from a string tied to the roof of a closed car. The car accelerates forward from rest.",
     "Which way does the weight swing relative to the car?",
     ["Toward the front of the car", "Toward the back of the car", "It stays vertical"], 1),
    ("A glass of water sits on a kitchen scale. You dip a finger into the water without touching the glass and without "
     "spilling any water.", "What happens to the scale reading?", ["It increases", "It decreases", "It stays the same"], 0),
    ("A beaker of water sits on a scale. A steel weight hanging from a separate stand on a string is lowered into the "
     "water until it is fully submerged, without touching the beaker.", "What happens to the scale reading?",
     ["It increases", "It decreases", "It stays the same"], 0),
    ("A sealed jar with a fly inside sits on a sensitive scale. The fly takes off and hovers steadily in the middle of "
     "the jar.", "Compared with when the fly was resting on the bottom, what happens to the scale reading once the "
     "hovering is steady?", ["It increases", "It decreases", "It stays the same"], 2),
]

TRAIN = [
    ("speeding up", "Farther toward the back of the train", 0),
    ("moving at a steady speed", "Directly below the release point", 1),
    ("braking", "Farther toward the front of the train", 2),
]


def _support(k, L, x):
    return (-1e9, 0.0) if k == 0 else (x[k - 1], x[k - 1] + L[k - 1])


def _inside(X, lo, hi):
    return lo + 0.5 < X < hi - 0.5


def _clear(X, lo, hi):
    return min(abs(X - lo), abs(X - hi)) >= 0.5


def _com(m, pos):
    return sum(a * b for a, b in zip(m, pos)) / sum(m)


def _stack(rng, size=None, bias=0.3):
    want = rng.choice(["stable", "table", "upper"])
    while True:
        n = size or rng.randint(3, 5)
        L = [float(rng.randint(10, 40)) for _ in range(n)]
        m = [u(rng, 0.2, 3) for _ in range(n)]
        x = [-L[0] + float(rng.randint(1, int(L[0] * 0.8)))]
        for k in range(1, n):
            lo, hi = x[-1] - L[k] + 2, x[-1] + L[k - 1] - 2
            x.append(float(rng.randint(int(lo + (hi - lo) * bias), int(hi))))
        mid = [x[j] + L[j] / 2 for j in range(n)]
        coms = [_com(m[k:], mid[k:]) for k in range(n)]
        if not all(_clear(coms[k], *_support(k, L, x)) for k in range(n)):
            continue
        fails = [k for k in range(n) if not _inside(coms[k], *_support(k, L, x))]
        if len(fails) > 1:
            continue
        fail = fails[0] if fails else None
        if fail:
            lo, hi = _support(fail, L, x)
            pivot = hi if coms[fail] > hi else lo
            heavy = sum(m[fail:])
            if not all(_inside(_com(m[j:fail], mid[j:fail]), *_support(j, L, x)) and
                       _inside(_com(m[j:fail] + [heavy], mid[j:fail] + [pivot]), *_support(j, L, x))
                       for j in range(fail)):
                continue
        got = "stable" if fail is None else "table" if fail == 0 else "upper"
        if got == want:
            return n, L, m, x, fail


@family("intuition")
def intuition(rng, level, say):
    noise = [
        f"It is {rng.randint(8, 30)} °C outside.",
        "The experiment is filmed with a phone camera.",
        f"Everything sits in a room {u(rng, 3, 8)} m across.",
    ]
    if level == 1:
        if rng.random() < 0.6:
            names = rng.sample(list(RACERS), rng.randint(3, 4))
            last = rng.random() < 0.4
            parts = [f"{nm} of mass {say(u(rng, 0.2, 5), 'kg')}" + ("" if "block" in nm else f" and radius "
                     f"{say(u(rng, 0.03, 0.3), 'm')}") for nm in names]
            setup = ("These objects are released together from rest at the top of the same long ramp. Each round "
                     "object rolls without slipping. The objects are " + "; ".join(parts) + ".")
            ks = [RACERS[nm] for nm in names]
            target = ks.index(max(ks)) if last else ks.index(min(ks))
            choices = [nm[0].upper() + nm[1:] for nm in names] + ["They all arrive at the same time"]
            ask = f"Which one reaches the bottom {'last' if last else 'first'}?"
            return dict(setup=setup, ask=ask, answer=chr(65 + target), kind="mc", choices=choices, noise=noise,
                        meta=dict(names=names, last=last))
        state, _, idx = rng.choice(TRAIN)
        h = u(rng, 1, 2)
        setup = (f"A passenger stands in a train that is {state} on a straight, level track, moving forward. They hold a "
                 f"ball {say(h, 'm')} above the floor and let it go.")
        choices = [t[1] for t in TRAIN]
        return dict(setup=setup, ask="Relative to the train, where does the ball land compared with the point on the "
                    "floor directly below where it was released?", answer=chr(65 + idx), kind="mc", choices=choices,
                    noise=noise, meta=dict(state=state))
    if level == 2:
        setup, ask, choices, idx = PUZZLES[say.seed % len(PUZZLES)]
        return dict(setup=setup, ask=ask, answer=chr(65 + idx), kind="mc", choices=list(choices), noise=noise,
                    meta={})
    return stack_problem(rng, say, noise)


def stack_problem(rng, say, noise, size=None, bias=0.3):
    n, L, m, x, fail = _stack(rng, size, bias)
    lines = [f"block {k + 1} is {say(L[k], 'cm')} long, has mass {say(m[k], 'kg')}, and its left end is at "
             f"x = {x[k]:g} cm" for k in range(n)]
    setup = ("Uniform rectangular blocks are stacked on a table. The table's right edge is at x = 0 cm and the table "
             "extends to the left. Block 1 sits on the table and each later block sits on the one before it. "
             + "; ".join(lines).capitalize()[0] + "; ".join(lines)[1:] + ". All blocks are released together from rest.")
    choices = ["Nothing moves; the stack stays as it is"] + [
        "Block 1 and everything on it tips off the table" if k == 0 else
        f"Block {k + 1} and everything on it tips off block {k}, while the lower blocks stay put" for k in range(n)]
    answer = "A" if fail is None else chr(66 + fail)
    return dict(setup=setup, ask="What happens?", answer=answer, kind="mc", choices=choices, noise=noise,
                meta=dict(L=L, m=m, x=x, fail=fail))
