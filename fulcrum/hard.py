import math

import numpy as np

from . import sim
from .circuits import E12, solve
from .core import G, family, u
from .mechanics import EARTH, MU, RE

NOISE = ["The room is quiet.", "Nothing else is nearby."]


def agm(a, b):
    while abs(a - b) > 1e-15 * a:
        a, b = (a + b) / 2, math.sqrt(a * b)
    return a


def kepler(M, e):
    E = M if e < 0.8 else math.pi
    for _ in range(100):
        E -= (E - e * math.sin(E) - M) / (1 - e * math.cos(E))
    return E


@family("hard-modes", group="hard")
def modes(rng, level, say):
    m = [u(rng, 0.5, 4) for _ in range(3)]
    k = [u(rng, 50, 800) for _ in range(4)]
    K = np.array([[k[0] + k[1], -k[1], 0], [-k[1], k[1] + k[2], -k[2]], [0, -k[2], k[2] + k[3]]])
    s = np.diag(1 / np.sqrt(m))
    w = np.sqrt(np.sort(np.linalg.eigvalsh(s @ K @ s)))
    which = rng.choice(["lowest", "highest"])
    setup = (f"Three blocks of mass {say(m[0], 'kg')}, {say(m[1], 'kg')} and {say(m[2], 'kg')} sit in a row on a "
             f"frictionless track between two fixed walls. Springs join the left wall to block 1 "
             f"({say(k[0], 'N/m')}), block 1 to block 2 ({say(k[1], 'N/m')}), block 2 to block 3 ({say(k[2], 'N/m')}) "
             f"and block 3 to the right wall ({say(k[3], 'N/m')}). Motion is along the track only.")
    ans = w[0] if which == "lowest" else w[2]
    return dict(setup=setup, ask=f"What is the {which} normal-mode angular frequency of the system?", answer=float(ans),
                unit="rad/s", noise=NOISE, meta=dict(m=m, k=k))


@family("hard-kepler", group="hard")
def orbit(rng, level, say):
    hp, ha = float(rng.randint(30, 200) * 10), float(rng.randint(50, 400) * 100)
    rp, ra = RE + hp * 1000, RE + ha * 1000
    a, e = (rp + ra) / 2, (ra - rp) / (ra + rp)
    T = 2 * math.pi * math.sqrt(a ** 3 / MU)
    t = round(rng.uniform(0.08, 0.92) * T / 60, 1)
    E = kepler(math.sqrt(MU / a ** 3) * t * 60, e)
    alt = (a * (1 - e * math.cos(E)) - RE) / 1000
    setup = (f"A satellite moves on an elliptical orbit around Earth with its closest point {say(hp, 'km')} above the "
             f"surface and its farthest point {say(ha, 'km')} above the surface. It passes its closest point at time "
             f"zero. {EARTH}")
    return dict(setup=setup, ask=f"How high above Earth's surface is it {t:g} minutes later?", answer=alt, unit="km",
                noise=NOISE, meta=dict(hp=hp, ha=ha, t=t))


@family("hard-pendulum", group="hard")
def pendulum(rng, level, say):
    L, th = u(rng, 0.5, 3), rng.randint(20, 34) * 5
    k = math.sin(math.radians(th) / 2)
    T = 4 * math.sqrt(L / G) * math.pi / (2 * agm(1, math.sqrt(1 - k * k)))
    setup = (f"A small heavy bob on a light rigid rod of length {say(L, 'm')} swings without friction. It is released "
             f"from rest with the rod at {th}° from straight down. Use g = 9.81 m/s².")
    return dict(setup=setup, ask="What is the period of the swing? Do not use the small-angle approximation.",
                answer=T, unit="s", noise=NOISE, meta=dict(L=L, th=th))


@family("hard-mesh", group="hard")
def mesh(rng, level, say):
    nodes = ["A", "B", "C"]
    pairs = [("A", "G"), ("B", "G"), ("C", "G"), ("A", "B"), ("B", "C"), ("A", "C")]
    while True:
        chosen = pairs + rng.sample(pairs, 1)
        branches = []
        for p, q in chosen:
            E = float(rng.choice([0, 0, 0, 1.5, 3, 5, 6, 9, 12])) * rng.choice([1, -1])
            branches.append((p, q, float(rng.choice(E12) * rng.choice([1, 10])), E))
        if sum(1 for b in branches if b[3]) < 2:
            continue
        v = solve(branches, nodes)
        target = rng.choice(nodes)
        if abs(v[target]) > 0.1:
            break
    lines = []
    for i, (p, q, R, E) in enumerate(branches):
        a, b = ("ground" if p == "G" else f"node {p}"), ("ground" if q == "G" else f"node {q}")
        s = f"Branch {i + 1} runs from {a} to {b} through a {say(R, 'Ω')} resistor"
        if E:
            s += f" in series with a {abs(E):g} V battery whose positive terminal faces {b if E > 0 else a}"
        lines.append(s + ".")
    setup = ("A circuit has three nodes, A, B and C, plus a ground node at 0 V. " + " ".join(lines)
             + " Treat the batteries as ideal and the wires as resistance-free.")
    return dict(setup=setup, ask=f"What is the voltage of node {target} relative to ground?", answer=float(v[target]),
                unit="V", atol=0.01, noise=NOISE, meta=dict(branches=branches, target=target))


@family("hard-tripod", group="hard")
def tripod(rng, level, say):
    while True:
        m, h = u(rng, 5, 80), u(rng, 1, 3)
        angs = sorted(rng.uniform(0, 2 * math.pi) for _ in range(3))
        gaps = [angs[1] - angs[0], angs[2] - angs[1], 2 * math.pi - angs[2] + angs[0]]
        if max(gaps) > 0.9 * math.pi:
            continue
        pts = [(round(r * math.cos(a), 2), round(r * math.sin(a), 2)) for a, r in
               zip(angs, [rng.uniform(0.5, 2.5) for _ in range(3)])]
        U = np.array([[x, y, h] for x, y in pts]).T
        U = U / np.linalg.norm(U, axis=0)
        T = np.linalg.solve(U, np.array([0, 0, m * G]))
        if min(T) > 0.05 * m * G:
            break
    anchors = "; ".join(f"cable {i + 1} at ({say(x, 'm')}, {say(y, 'm')})" for i, (x, y) in enumerate(pts))
    setup = (f"A {say(m, 'kg')} lamp hangs at rest from three light cables that meet at a single knot. Put the knot at "
             f"the origin with the z axis pointing straight up. The cables are tied to a flat ceiling {say(h, 'm')} above "
             f"the knot, at these (x, y) points: {anchors}. Use g = 9.81 m/s².")
    return dict(setup=setup, ask="What is the tension in cable 1?", answer=float(T[0]), unit="N", noise=NOISE,
                meta=dict(m=m, h=h, pts=pts))


@family("hard-blocks", group="hard")
def blocks(rng, level, say):
    n = 7
    while True:
        m = [rng.choice([1, 1.5, 2, 2.5, 3, 4, 5]) for _ in range(n)]
        x = sorted(rng.sample(range(1, 40), n))
        v = [rng.choice([-3, -2, -1, 0, 1, 2, 3]) * 1.0 for _ in range(n)]
        out = sim.chain(m, x, v, wall=True)
        if out and 12 <= out[1] <= 80:
            break
    final, count = out
    names = [chr(65 + i) for i in range(n)]
    text = "; ".join(f"block {names[i]} ({say(float(m[i]), 'kg')}) starts at x = {say(float(x[i]), 'm')} with "
                     f"velocity {'' if v[i] == 0 else '+' if v[i] > 0 else '-'}{say(abs(v[i]), 'm/s')}" for i in range(n))
    setup = (f"{n} small blocks slide on a straight frictionless track and every collision is perfectly elastic. "
             "Positions and velocities are positive to the right. Treat the blocks as points. " + text[0].upper()
             + text[1:] + ". A rigid wall stands at x = 0 m, to the left of every block, and blocks bounce off it "
             "elastically.")
    k = rng.randrange(n)
    return dict(setup=setup, ask=f"What is the final velocity of block {names[k]} after all collisions are over?",
                answer=final[k], unit="m/s", atol=0.01, noise=NOISE, meta=dict(m=m, x=x, v=v, count=count))


def _fold(p, size):
    p = p % (2 * size)
    return p if p <= size else 2 * size - p


@family("hard-billiard", group="hard")
def billiard(rng, level, say):
    W, H = u(rng, 1, 3), u(rng, 0.8, 2)
    x0, y0 = round(rng.uniform(0.1, 0.9) * W, 2), round(rng.uniform(0.1, 0.9) * H, 2)
    vx, vy = u(rng, 0.5, 3) * rng.choice([1, -1]), u(rng, 0.5, 3) * rng.choice([1, -1])
    t = u(rng, 6, 20)
    axis = rng.choice("xy")
    ans = _fold(x0 + vx * t, W) if axis == "x" else _fold(y0 + vy * t, H)
    setup = (f"A puck slides without friction inside a rectangular box that spans 0 ≤ x ≤ {say(W, 'm')} and "
             f"0 ≤ y ≤ {say(H, 'm')}. It starts at ({say(x0, 'm')}, {say(y0, 'm')}) with velocity components "
             f"vx = {vx:g} m/s and vy = {vy:g} m/s, and bounces elastically off the walls. Treat it as a point.")
    return dict(setup=setup, ask=f"What is its {axis} coordinate {say(t, 's')} later?", answer=ans, unit="m",
                atol=0.02, noise=NOISE, meta=dict(W=W, H=H, x0=x0, y0=y0, vx=vx, vy=vy, t=t))


def _drag_range(v0, th, tau):
    vx, vy = v0 * math.cos(math.radians(th)), v0 * math.sin(math.radians(th))
    y = lambda t: (vy + G * tau) * tau * (1 - math.exp(-t / tau)) - G * tau * t
    lo, hi = 1e-9, 2 * vy / G + 1
    while y(hi) > 0:
        hi *= 2
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if y(mid) > 0 else (lo, mid)
    return vx * tau * (1 - math.exp(-lo / tau))


@family("hard-drag", group="hard")
def drag(rng, level, say):
    m, v0 = u(rng, 0.1, 2), u(rng, 10, 40)
    th = rng.choice([20, 30, 35, 40, 45, 50, 60])
    flight = 2 * v0 * math.sin(math.radians(th)) / G
    b = sig_b = max(0.001, round(m / (rng.uniform(0.4, 2.5) * flight), 3))
    R = _drag_range(v0, th, m / b)
    setup = (f"A {say(m, 'kg')} ball is launched from level ground at {say(v0, 'm/s')} and {th}° above the horizontal. "
             f"Air drag on it is linear in velocity: the drag force is -b·v with b = {sig_b:g} kg/s. Use g = 9.81 m/s².")
    return dict(setup=setup, ask="How far from the launch point does it land?", answer=R, unit="m", noise=NOISE,
                meta=dict(m=m, v0=v0, th=th, b=b))
