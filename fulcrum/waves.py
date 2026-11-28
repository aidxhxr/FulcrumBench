import math

from .core import G, family, u


@family("oscillations")
def oscillations(rng, level, say):
    noise = [
        f"The spring is {u(rng, 5, 30)} cm long when relaxed." if level != 3 else "The spring is painted green.",
        f"The lab is at an altitude of {rng.randint(50, 900)} m.",
        "The bob is made of brass.",
    ]
    g = "Use g = 9.81 m/s²."
    if level == 1:
        if rng.random() < 0.5:
            m, k = u(rng, 0.1, 5), u(rng, 10, 500)
            setup = f"A {say(m, 'kg')} mass on a frictionless table is attached to a spring of stiffness {say(k, 'N/m')}."
            return dict(setup=setup, ask="What is the period of its oscillation?", answer=2 * math.pi * math.sqrt(m / k),
                        unit="s", noise=noise[1:], meta=dict(m=m, k=k))
        L = u(rng, 0.2, 3)
        setup = f"A simple pendulum has a light string {say(L, 'm')} long and swings with small amplitude. {g}"
        return dict(setup=setup, ask="What is its period?", answer=2 * math.pi * math.sqrt(L / G), unit="s",
                    noise=noise[1:], meta=dict(L=L))
    if level == 2:
        kind = rng.choice(["springs", "elevator", "stretch"])
        if kind == "springs":
            m, k1, k2 = u(rng, 0.2, 4), u(rng, 20, 400), u(rng, 20, 400)
            series = rng.random() < 0.5
            k = k1 * k2 / (k1 + k2) if series else k1 + k2
            how = "joined end to end in series" if series else "side by side in parallel"
            setup = (f"A {say(m, 'kg')} mass on a frictionless table is attached to two springs of stiffness "
                     f"{say(k1, 'N/m')} and {say(k2, 'N/m')} {how}.")
            return dict(setup=setup, ask="What is the period of its oscillation?", answer=2 * math.pi * math.sqrt(m / k),
                        unit="s", noise=noise, meta=dict(m=m, k1=k1, k2=k2, series=series))
        if kind == "elevator":
            L, a = u(rng, 0.3, 2), u(rng, 0.5, 4)
            up = rng.random() < 0.5
            geff = G + a if up else G - a
            setup = (f"A simple pendulum {say(L, 'm')} long hangs inside an elevator whose acceleration is "
                     f"{a} m/s² {'upward' if up else 'downward'}. {g}")
            return dict(setup=setup, ask="What is the period of small oscillations?",
                        answer=2 * math.pi * math.sqrt(L / geff), unit="s", noise=noise[1:], meta=dict(L=L, a=a, up=up))
        m, dx = u(rng, 0.1, 3), u(rng, 0.01, 0.2)
        setup = (f"A {say(m, 'kg')} mass hung from a vertical spring stretches it by {say(dx, 'm')} at equilibrium. "
                 f"The mass is then pulled down a little and released. {g}")
        return dict(setup=setup, ask="What is the period of the resulting oscillation?",
                    answer=2 * math.pi * math.sqrt(dx / G), unit="s", noise=noise, meta=dict(m=m, dx=dx))
    if rng.random() < 0.5:
        L = u(rng, 0.3, 2)
        d = round(rng.uniform(0.05, 0.5) * L, 3)
        T = 2 * math.pi * math.sqrt((L * L / 12 + d * d) / (G * d))
        setup = (f"A uniform thin rod {say(L, 'm')} long hangs from a horizontal axle through a point {say(d, 'm')} "
                 f"from its center and swings with small amplitude. {g}")
        return dict(setup=setup, ask="What is its period?", answer=T, unit="s", noise=noise[1:], meta=dict(L=L, d=d))
    m, k, h = u(rng, 0.2, 3), u(rng, 100, 2000), u(rng, 0.05, 1)
    x = (m * G + math.sqrt((m * G) ** 2 + 2 * k * m * G * h)) / k
    setup = (f"A {say(m, 'kg')} ball is dropped from rest {say(h, 'm')} above the top of a light vertical spring of "
             f"stiffness {say(k, 'N/m')}. It lands on the spring and compresses it. {g}")
    return dict(setup=setup, ask="What is the maximum compression of the spring?", answer=x, unit="m",
                noise=noise[1:], meta=dict(m=m, k=k, h=h))
