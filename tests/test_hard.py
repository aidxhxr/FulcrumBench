import math

import numpy as np
import pytest

from fulcrum import build
from fulcrum.core import G
from fulcrum.mechanics import MU, RE

scipy = pytest.importorskip("scipy")
from scipy import linalg, optimize, special  # noqa: E402

SEEDS = range(20)


def test_modes_by_generalized_eigenproblem():
    for s in SEEDS:
        p = build("hard-modes", 1, s)
        m, k = p.meta["m"], p.meta["k"]
        K = np.array([[k[0] + k[1], -k[1], 0], [-k[1], k[1] + k[2], -k[2]], [0, -k[2], k[2] + k[3]]])
        w = np.sqrt(linalg.eigh(K, np.diag(m), eigvals_only=True))
        assert p.answer == pytest.approx(w[0] if "lowest" in p.text else w[-1])


def test_kepler_by_root_finding():
    for s in SEEDS:
        p = build("hard-kepler", 1, s)
        rp, ra = RE + p.meta["hp"] * 1000, RE + p.meta["ha"] * 1000
        a, e = (rp + ra) / 2, (ra - rp) / (ra + rp)
        M = math.sqrt(MU / a ** 3) * p.meta["t"] * 60 % (2 * math.pi)
        E = optimize.brentq(lambda E: E - e * math.sin(E) - M, 0, 2 * math.pi)
        assert p.answer == pytest.approx((a * (1 - e * math.cos(E)) - RE) / 1000, rel=1e-9)


def test_pendulum_by_elliptic_integral():
    for s in SEEDS:
        p = build("hard-pendulum", 1, s)
        k = math.sin(math.radians(p.meta["th"]) / 2)
        assert p.answer == pytest.approx(4 * math.sqrt(p.meta["L"] / G) * special.ellipk(k * k), rel=1e-9)


def test_tripod_forces_balance():
    for s in SEEDS:
        p = build("hard-tripod", 1, s)
        h, pts = p.meta["h"], p.meta["pts"]
        U = np.array([[x, y, h] for x, y in pts], float)
        U /= np.linalg.norm(U, axis=1)[:, None]
        T = optimize.nnls(U.T, np.array([0, 0, p.meta["m"] * G]))[0]
        assert T[0] == pytest.approx(p.answer, rel=1e-6)


def test_billiard_by_stepping():
    for s in SEEDS:
        p = build("hard-billiard", 1, s)
        m = p.meta
        x, y, vx, vy, dt = m["x0"], m["y0"], m["vx"], m["vy"], 1e-4
        for _ in range(int(round(m["t"] / dt))):
            x, y = x + vx * dt, y + vy * dt
            if not 0 <= x <= m["W"]:
                vx, x = -vx, min(max(x, 0), m["W"]) * 2 - x
            if not 0 <= y <= m["H"]:
                vy, y = -vy, min(max(y, 0), m["H"]) * 2 - y
        got = x if "x coordinate" in p.text else y
        assert got == pytest.approx(p.answer, abs=2e-3)


def test_drag_range_by_integration():
    for s in range(8):
        p = build("hard-drag", 1, s)
        m = p.meta
        c = m["b"] / m["m"]
        vx, vy = m["v0"] * math.cos(math.radians(m["th"])), m["v0"] * math.sin(math.radians(m["th"]))
        x = y = 0.0
        dt = 1e-5
        while True:
            vx, vy = vx - c * vx * dt, vy - (G + c * vy) * dt
            x, y = x + vx * dt, y + vy * dt
            if y < 0:
                break
        assert x == pytest.approx(p.answer, rel=2e-3)
