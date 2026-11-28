import numpy as np

from .core import family, u

E12 = [10, 12, 15, 18, 22, 27, 33, 39, 47, 56, 68, 82]


def _r(rng):
    return float(rng.choice(E12) * rng.choice([1, 10]))


def _tree(rng, leaves, op):
    if len(leaves) == 1:
        return leaves[0]
    k = rng.randint(1, len(leaves) - 1)
    nxt = "P" if op == "S" else "S"
    return (op, _tree(rng, leaves[:k], nxt), _tree(rng, leaves[k:], nxt))


def _value(t, vals):
    if isinstance(t, str):
        return vals[t]
    a, b = _value(t[1], vals), _value(t[2], vals)
    return a + b if t[0] == "S" else a * b / (a + b)


def _say(t, top=True):
    if isinstance(t, str):
        return t
    a, b = _say(t[1], False), _say(t[2], False)
    s = f"{a} in series with {b}" if t[0] == "S" else f"{a} in parallel with {b}"
    return s if top else f"[{s}]"


def solve(branches, nodes):
    idx = {n: i for i, n in enumerate(nodes)}
    A = np.zeros((len(nodes), len(nodes)))
    b = np.zeros(len(nodes))
    for p, q, R, E in branches:
        for node, sign in ((p, 1), (q, -1)):
            if node not in idx:
                continue
            i = idx[node]
            if p in idx:
                A[i, idx[p]] += sign / R
            if q in idx:
                A[i, idx[q]] -= sign / R
            b[i] -= sign * E / R
    v = np.linalg.solve(A, b)
    return {n: v[idx[n]] for n in nodes} | {"G": 0.0}


@family("circuits")
def circuits(rng, level, say):
    noise = [
        f"The wires are {u(rng, 10, 80)} cm long.",
        "The resistors are color coded.",
        f"The battery has been in storage for {rng.randint(2, 24)} months.",
    ]
    ideal = "Treat the batteries as ideal and the wires as resistance-free."
    if level == 1:
        V = float(rng.choice([3, 4.5, 6, 9, 12, 18, 24]))
        R1, R2 = _r(rng), _r(rng)
        par = rng.random() < 0.5
        how = "in parallel" if par else "in series"
        Rt = R1 * R2 / (R1 + R2) if par else R1 + R2
        setup = f"A {V:g} V battery is connected across two resistors, {say(R1, 'Ω')} and {say(R2, 'Ω')}, wired {how}. {ideal}"
        pick = rng.choice(["current", "power"])
        if pick == "current":
            return dict(setup=setup, ask="What current does the battery supply?", answer=1000 * V / Rt, unit="mA",
                        noise=noise, meta=dict(V=V, R1=R1, R2=R2, par=par))
        p2 = V * V / R2 if par else (V / Rt) ** 2 * R2
        return dict(setup=setup, ask=f"How much power is dissipated in the {R2:g} Ω resistor?", answer=1000 * p2,
                    unit="mW", noise=noise, meta=dict(V=V, R1=R1, R2=R2, par=par))
    if level == 2:
        n = rng.randint(4, 6)
        names = [f"R{i + 1}" for i in range(n)]
        vals = {k: _r(rng) for k in names}
        t = _tree(rng, names, rng.choice("SP"))
        Rt = _value(t, vals)
        listing = ", ".join(f"{k} = {say(vals[k], 'Ω')}" for k in names)
        setup = f"A network is built from resistors {listing}. The network is {_say(t)}. Square brackets group sub-networks."
        if rng.random() < 0.5:
            return dict(setup=setup, ask="What is the equivalent resistance of the network?", answer=Rt, unit="Ω",
                        noise=noise, meta=dict(tree=t, vals=vals))
        V = float(rng.choice([5, 9, 12, 24]))
        setup += f" A {V:g} V battery is connected across the whole network. {ideal}"
        return dict(setup=setup, ask="What current does the battery supply?", answer=1000 * V / Rt, unit="mA",
                    noise=noise, meta=dict(tree=t, vals=vals, V=V))
    while True:
        pairs = [("A", "G"), ("B", "G"), ("A", "B")]
        extra = rng.sample([("A", "G"), ("B", "G"), ("A", "B")], rng.randint(1, 2))
        branches = []
        for p, q in pairs + extra:
            E = float(rng.choice([0, 0, 1.5, 3, 5, 6, 9, 12])) * rng.choice([1, -1])
            branches.append((p, q, _r(rng), E))
        if sum(1 for b in branches if b[3]) == 0:
            continue
        v = solve(branches, ["A", "B"])
        currents = [(v[p] - v[q] + E) / R for p, q, R, E in branches]
        if all(abs(c) > 1e-4 for c in currents) and abs(v["A"]) > 0.05:
            break
    lines = []
    for i, (p, q, R, E) in enumerate(branches):
        a, b = ("ground" if p == "G" else f"node {p}"), ("ground" if q == "G" else f"node {q}")
        s = f"Branch {i + 1} runs from {a} to {b} through a {say(R, 'Ω')} resistor"
        if E:
            side = b if E > 0 else a
            s += f" in series with a {abs(E):g} V battery whose positive terminal faces {side}"
        lines.append(s + ".")
    setup = "A circuit has two nodes, A and B, plus a ground node at 0 V. " + " ".join(lines) + " " + ideal
    if rng.random() < 0.5:
        return dict(setup=setup, ask="What is the voltage of node A relative to ground?", answer=v["A"], unit="V",
                    atol=0.01, noise=noise, meta=dict(branches=branches))
    k = rng.randrange(len(branches))
    p, q, R, E = branches[k]
    ask = (f"What current flows through branch {k + 1}? Give a signed value: positive if it flows in the direction "
           f"the branch is listed (from its first end to its second), negative otherwise.")
    return dict(setup=setup, ask=ask, answer=1000 * currents[k], unit="mA", atol=0.05, noise=noise,
                meta=dict(branches=branches))
