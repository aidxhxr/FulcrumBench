import math

import numpy as np
import pytest

from fulcrum import build
from fulcrum.circuits import _value, solve
from fulcrum.core import G
from fulcrum.mechanics import MU, RE, SHAPES
from fulcrum.matter import CI, CW, LF
from fulcrum.sim import chain

SEEDS = range(25)


def fly(x, y, vx, vy, stop, dt=1e-5):
    while not stop(x, y):
        vy -= G * dt
        x += vx * dt
        y += vy * dt
    return x, y


def find(fam, level, word):
    for s in range(200):
        p = build(fam, level, s)
        if word in p.text:
            yield p


def take(gen, n=12):
    out = []
    for p in gen:
        out.append(p)
        if len(out) == n:
            break
    assert out
    return out


def test_cliff_landing_by_integration():
    for p in take(find("projectile", 2, "How far from the base")):
        m = p.meta
        th = math.radians(m["theta"])
        x, _ = fly(0, m["h"], m["v"] * math.cos(th), m["v"] * math.sin(th), lambda x, y: y < 0)
        assert x == pytest.approx(p.answer, rel=1e-3)


def test_wall_height_by_integration():
    for p in take(find("projectile", 3, "wall")):
        m = p.meta
        th = math.radians(m["theta"])
        _, y = fly(0, m["h"], m["v"] * math.cos(th), m["v"] * math.sin(th), lambda x, y: x >= m["d"])
        assert y == pytest.approx(p.answer, abs=2e-3)


def test_chain_conserves_energy_and_momentum():
    for s in range(300):
        rng = np.random.default_rng(s)
        m = list(rng.uniform(0.5, 5, 3))
        x = sorted(rng.uniform(1, 10, 3))
        v = list(rng.uniform(-3, 3, 3))
        out = chain(m, x, v, wall=False)
        if out is None:
            continue
        vf, _ = out
        assert sum(a * b for a, b in zip(m, vf)) == pytest.approx(sum(a * b for a, b in zip(m, v)))
        assert sum(a * b * b for a, b in zip(m, vf)) == pytest.approx(sum(a * b * b for a, b in zip(m, v)))
        assert all(vf[i] <= vf[i + 1] + 1e-9 for i in range(2))


def test_ladder_is_on_the_edge_of_slipping():
    for s in SEEDS:
        p = build("statics", 3, s)
        m = p.meta
        th = math.radians(m["th"])
        nw = (m["M"] * G * m["L"] / 2 + m["m"] * G * p.answer) * math.cos(th) / (m["L"] * math.sin(th))
        assert nw == pytest.approx(m["mu"] * (m["M"] + m["m"]) * G)


def test_slide_to_roll_by_integration():
    for p in take(find("rotation", 3, "no spin")):
        k, v, w, t, x, dt = SHAPES[p.meta["shape"]], p.meta["v0"], 0.0, 0.0, 0.0, 1e-5
        a = p.meta["mu"] * G
        while v > w:
            v -= a * dt
            w += a / k * dt
            x += v * dt
            t += dt
        got = {"How long": t, "speed": v, "How far": x}
        key = next(k for k in got if k in p.text)
        assert got[key] == pytest.approx(p.answer, rel=2e-3)


def test_two_lens_image_by_ray_matrices():
    for p in take(find("optics", 3, "second")):
        m = p.meta
        lens = lambda f: np.array([[1, 0], [-1 / f, 1]])
        gap = lambda d: np.array([[1, d], [0, 1]])
        M = lens(m["f2"]) @ gap(m["s"]) @ lens(m["f1"]) @ gap(m["o"])
        assert -M[0, 1] / M[1, 1] == pytest.approx(p.answer, rel=1e-6)


def test_hohmann_by_vis_viva():
    for p in take(find("orbits", 3, "total change")):
        r1, r2 = RE + p.meta["h1"] * 1000, RE + p.meta["h2"] * 1000
        a = (r1 + r2) / 2
        vis = lambda r: math.sqrt(MU * (2 / r - 1 / a))
        dv = vis(r1) - math.sqrt(MU / r1) + math.sqrt(MU / r2) - vis(r2)
        assert dv == pytest.approx(p.answer)


def test_ice_energy_balances():
    for s in SEEDS:
        p = build("thermo", 3, s)
        m = p.meta
        if m["regime"] == "partial_mass":
            melted = m["mi"] - p.answer / 1000
            assert m["mw"] * CW * m["tw"] == pytest.approx(m["mi"] * CI * -m["ti"] + melted * LF)
        elif m["regime"] == "all":
            t = p.answer
            heat_in = m["mi"] * CI * -m["ti"] + m["mi"] * LF + m["mi"] * CW * t
            assert heat_in == pytest.approx(m["mw"] * CW * (m["tw"] - t))


def _netlist(t, a, b, nodes, out):
    if isinstance(t, str):
        out.append((a, b, t))
        return
    if t[0] == "S":
        mid = f"n{len(nodes)}"
        nodes.append(mid)
        _netlist(t[1], a, mid, nodes, out)
        _netlist(t[2], mid, b, nodes, out)
    else:
        _netlist(t[1], a, b, nodes, out)
        _netlist(t[2], a, b, nodes, out)


def test_resistor_trees_by_nodal_analysis():
    for s in SEEDS:
        p = build("circuits", 2, s)
        tree, vals = p.meta["tree"], p.meta["vals"]
        nodes, edges = ["T"], []
        _netlist(tree, "T", "G", nodes, edges)
        branches = [(a, b, vals[r], 0.0) for a, b, r in edges] + [("G", "T", 1e-9, 1.0)]
        v = solve(branches, nodes)
        i = sum((v[a] - v[b]) / vals[r] for a, b, r in edges if a == "T")
        assert v["T"] / i == pytest.approx(_value(tree, vals), rel=1e-6)


def test_ladder_by_nodal_analysis():
    for lv in range(1, 6):
        for s in range(6):
            p = build("deep-ladder", lv, s)
            m = p.meta
            nodes = ["P"] + [f"J{i + 1}" for i in range(lv)]
            branches = [("G", "P", 1e-9, m["V"])]
            for i in range(lv):
                branches.append((nodes[i], nodes[i + 1], m["A"][i], 0.0))
                branches.append((nodes[i + 1], "G", m["B"][i], 0.0))
            v = solve(branches, nodes)
            assert 1000 * v[nodes[-1]] == pytest.approx(p.answer, rel=1e-6)


def test_lens_chain_by_ray_matrices():
    lens = lambda f: np.array([[1, 0], [-1 / f, 1]])
    gap = lambda d: np.array([[1, d], [0, 1]])
    for lv in range(1, 6):
        for s in range(6):
            p = build("deep-lenses", lv, s)
            m = p.meta
            M = gap(m["o"])
            for i, f in enumerate(m["f"]):
                M = lens(f) @ M
                if i < len(m["gaps"]):
                    M = gap(m["gaps"][i]) @ M
            assert -M[0, 1] / M[1, 1] == pytest.approx(p.answer, rel=1e-6)


def test_stacks_have_at_most_one_failing_interface():
    for fam, level, size in [("intuition", 3, None)] + [("deep-stack", lv, 2 * lv) for lv in range(1, 6)]:
        for s in range(12):
            m = build(fam, level, s).meta
            L, ms, x = m["L"], m["m"], m["x"]
            n = len(L)
            fails = []
            for k in range(n):
                X = sum(ms[j] * (x[j] + L[j] / 2) for j in range(k, n)) / sum(ms[k:])
                lo, hi = (-1e9, 0.0) if k == 0 else (x[k - 1], x[k - 1] + L[k - 1])
                if not lo < X < hi:
                    fails.append(k)
            assert len(fails) <= 1
            assert m["fail"] == (fails[0] if fails else None)
