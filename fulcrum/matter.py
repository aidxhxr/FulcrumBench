import math

from .core import G, family, u

CW, CI, LF = 4186.0, 2100.0, 334000.0
METALS = {"aluminum": 900, "copper": 385, "iron": 450, "lead": 128, "silver": 235}


@family("thermo")
def thermo(rng, level, say):
    noise = [
        f"The container is {u(rng, 10, 30)} cm tall.",
        "The experiment is done on a Tuesday.",
        f"The thermometer reads to {rng.choice([0.1, 0.5])} °C.",
    ]
    cw = f"The specific heat of water is {CW:g} J/(kg·K)."
    ins = "Ignore heat exchange with the container and the surroundings."
    if level == 1:
        if rng.random() < 0.5:
            m1, m2 = u(rng, 0.1, 2), u(rng, 0.1, 2)
            t1, t2 = float(rng.randint(5, 40)), float(rng.randint(45, 95))
            setup = (f"{say(m1, 'kg').capitalize()} of water at {say(t1, '°C')} is mixed with {say(m2, 'kg')} of water "
                     f"at {say(t2, '°C')}. {ins}")
            return dict(setup=setup, ask="What is the final temperature of the mixture?",
                        answer=(m1 * t1 + m2 * t2) / (m1 + m2), unit="°C", atol=0.3, noise=noise,
                        meta=dict(m1=m1, m2=m2, t1=t1, t2=t2))
        m, t1, t2 = u(rng, 0.2, 5), float(rng.randint(5, 30)), float(rng.randint(40, 99))
        setup = f"{say(m, 'kg').capitalize()} of water is heated from {say(t1, '°C')} to {say(t2, '°C')}. {cw}"
        return dict(setup=setup, ask="How much heat does this take?", answer=m * CW * (t2 - t1) / 1000, unit="kJ",
                    noise=noise, meta=dict(m=m, t1=t1, t2=t2))
    if level == 2:
        kind = rng.choice(["metal", "gas", "carnot"])
        if kind == "metal":
            metal = rng.choice(list(METALS))
            c = METALS[metal]
            while True:
                mm, mw = u(rng, 0.1, 2), u(rng, 0.2, 2)
                tm, tw = float(rng.randint(80, 300)), float(rng.randint(5, 30))
                tf = (mm * c * tm + mw * CW * tw) / (mm * c + mw * CW)
                if tf < 90:
                    break
            setup = (f"A {say(mm, 'kg')} block of {metal} (specific heat {c} J/(kg·K)) at {say(tm, '°C')} is dropped "
                     f"into {say(mw, 'kg')} of water at {say(tw, '°C')}. {cw} {ins} No water boils.")
            return dict(setup=setup, ask="What is the final temperature?", answer=tf, unit="°C", atol=0.3,
                        noise=noise, meta=dict(metal=metal, mm=mm, mw=mw, tm=tm, tw=tw))
        if kind == "gas":
            p1, t1, t2 = u(rng, 80, 400), float(rng.randint(-20, 40)), float(rng.randint(50, 400))
            setup = (f"A sealed rigid steel tank holds an ideal gas at {say(p1, 'kPa')} and {say(t1, '°C')}. "
                     f"The tank is heated to {say(t2, '°C')}.")
            return dict(setup=setup, ask="What is the new pressure?", answer=p1 * (t2 + 273.15) / (t1 + 273.15),
                        unit="kPa", noise=noise, meta=dict(p1=p1, t1=t1, t2=t2))
        th, tc = float(rng.randint(150, 800)), float(rng.randint(-10, 60))
        setup = f"An ideal reversible heat engine runs between a hot reservoir at {say(th, '°C')} and a cold one at {say(tc, '°C')}."
        return dict(setup=setup, ask="What is its efficiency?", answer=100 * (1 - (tc + 273.15) / (th + 273.15)),
                    unit="percent", noise=noise, meta=dict(th=th, tc=tc))
    want = rng.choice(["all", "partial", "partial_mass"])
    while True:
        mi, mw = u(rng, 0.02, 0.5), u(rng, 0.1, 1)
        ti, tw = -float(rng.randint(2, 30)), float(rng.randint(10, 80))
        qw, q1, q2 = mw * CW * tw, mi * CI * -ti, mi * LF
        if qw <= q1 * 1.1:
            continue
        if want == "all" and qw > (q1 + q2) * 1.05:
            ans, unit, ask = (qw - q1 - q2) / ((mi + mw) * CW), "°C", "What is the final temperature?"
            break
        if want == "partial" and q1 + 0.1 * q2 < qw < q1 + 0.9 * q2:
            ans, unit, ask = 0.0, "°C", "What is the final temperature?"
            break
        if want == "partial_mass" and q1 + 0.1 * q2 < qw < q1 + 0.9 * q2:
            ans, unit = 1000 * (mi - (qw - q1) / LF), "g"
            ask = "How much ice, if any, is left once everything reaches equilibrium?"
            break
    setup = (f"{say(mi, 'kg').capitalize()} of ice at {say(ti, '°C')} is dropped into {say(mw, 'kg')} of water at "
             f"{say(tw, '°C')} in an insulated cup. The specific heat of ice is {CI:g} J/(kg·K), {cw[0].lower() + cw[1:-1]}, "
             f"and the latent heat of fusion of ice is {LF:g} J/kg. {ins}")
    return dict(setup=setup, ask=ask, answer=ans, unit=unit, atol=0.3, noise=noise,
                meta=dict(mi=mi, mw=mw, ti=ti, tw=tw, regime=want))


LIQUIDS = {"water": 1000, "seawater": 1025, "olive oil": 920, "glycerin": 1260, "ethanol": 789}
SOLIDS = {"pine": 500, "oak": 750, "ice": 917, "cork": 240, "balsa": 160, "polyethylene": 950}
DENSE = {"granite": 2700, "iron": 7870, "aluminum": 2700, "concrete": 2400, "lead": 11300}


@family("fluids")
def fluids(rng, level, say):
    noise = [
        f"The water is {rng.randint(8, 30)} °C, which barely changes its density.",
        "The container is made of clear plastic.",
        f"The object was painted {rng.choice(['red', 'white', 'yellow'])}.",
    ]
    g = "Use g = 9.81 m/s²."
    if level == 1:
        while True:
            s, l = rng.choice(list(SOLIDS)), rng.choice(list(LIQUIDS))
            if SOLIDS[s] < 0.95 * LIQUIDS[l]:
                break
        rs, rl = SOLIDS[s], LIQUIDS[l]
        if rng.random() < 0.5:
            setup = (f"A solid block of {s} (density {say(float(rs), 'kg/m³')}) floats in {l} (density "
                     f"{say(float(rl), 'kg/m³')}).")
            return dict(setup=setup, ask="What percentage of the block's volume is below the surface?",
                        answer=100 * rs / rl, unit="percent", noise=noise[1:], meta=dict(s=s, l=l))
        a = u(rng, 5, 40)
        setup = (f"A solid cube of {s} with sides {say(a, 'cm')} long (density {say(float(rs), 'kg/m³')}) floats upright "
                 f"in {l} (density {say(float(rl), 'kg/m³')}).")
        return dict(setup=setup, ask="How deep below the surface does its bottom face sit?", answer=a * rs / rl,
                    unit="cm", noise=noise[1:], meta=dict(s=s, l=l, a=a))
    if level == 2:
        kind = rng.choice(["scale", "raft", "press"])
        if kind == "scale":
            d = rng.choice(list(DENSE))
            m = u(rng, 0.5, 20)
            setup = (f"A {say(m, 'kg')} {d} statue (density {say(float(DENSE[d]), 'kg/m³')}) hangs from a spring scale "
                     f"and is lowered until it is fully under fresh water (density 1000 kg/m³) without touching the "
                     f"bottom. {g}")
            return dict(setup=setup, ask="What does the scale read, as a force?",
                        answer=m * G * (1 - 1000 / DENSE[d]), unit="N", noise=noise, meta=dict(d=d, m=m))
        if kind == "raft":
            s = rng.choice(["pine", "oak", "balsa", "cork"])
            V = u(rng, 0.1, 2)
            setup = (f"A raft made of solid {s} (density {say(float(SOLIDS[s]), 'kg/m³')}) has a volume of "
                     f"{say(V, 'm³')} and floats in fresh water (density 1000 kg/m³).")
            return dict(setup=setup, ask="What is the largest mass of cargo it can carry before its top goes under?",
                        answer=(1000 - SOLIDS[s]) * V, unit="kg", noise=noise, meta=dict(s=s, V=V))
        d1, d2, F = u(rng, 1, 5), u(rng, 10, 60), u(rng, 50, 500)
        setup = (f"In a hydraulic lift, a force of {say(F, 'N')} pushes down on a small piston {say(d1, 'cm')} in "
                 f"diameter. The large piston is {say(d2, 'cm')} in diameter. Both pistons are at the same height. {g}")
        return dict(setup=setup, ask="What is the largest mass the large piston can hold up?",
                    answer=F * (d2 / d1) ** 2 / G, unit="kg", noise=noise[1:], meta=dict(d1=d1, d2=d2, F=F))
    kind = rng.choice(["jet", "anchor", "pipe"])
    if kind == "jet":
        H = u(rng, 1, 5)
        h = round(rng.uniform(0.1, 0.9) * H, 2)
        setup = (f"A wide open tank stands on level ground and is filled with water to a height of {say(H, 'm')}. A small "
                 f"hole in its side, {say(h, 'm')} above the ground, lets a horizontal jet of water out. Ignore viscosity. {g}")
        return dict(setup=setup, ask="How far from the side of the tank does the jet hit the ground?",
                    answer=2 * math.sqrt(h * (H - h)), unit="m", noise=noise[:2], meta=dict(H=H, h=h))
    if kind == "anchor":
        d = rng.choice(list(DENSE))
        m, A = u(rng, 20, 400), u(rng, 10, 200)
        dh = m * (1 / DENSE[d] - 1 / 1000) / A * 1000
        setup = (f"A boat floats in a swimming pool whose water surface has an area of {say(A, 'm²')}. A {say(m, 'kg')} "
                 f"{d} anchor (density {say(float(DENSE[d]), 'kg/m³')}) is lifted out of the boat and dropped into the "
                 f"pool, where it sinks to the bottom. The pool water is fresh (density 1000 kg/m³) and none spills out.")
        ask = ("By how much does the pool's water level change? Give a signed value: positive if it rises, negative if "
               "it falls.")
        return dict(setup=setup, ask=ask, answer=dh, unit="mm", noise=noise[1:], meta=dict(d=d, m=m, A=A))
    d1 = u(rng, 5, 20)
    d2 = round(d1 * rng.uniform(0.4, 0.8), 1)
    v1, p1 = u(rng, 0.5, 3), u(rng, 150, 400)
    v2 = v1 * (d1 / d2) ** 2
    p2 = p1 - 0.5 * 1000 * (v2 * v2 - v1 * v1) / 1000
    if p2 < 20:
        p1 = round(p1 + 30 - p2)
        p2 = p1 - 0.5 * 1000 * (v2 * v2 - v1 * v1) / 1000
    setup = (f"Water (density 1000 kg/m³) flows steadily through a horizontal pipe that narrows from {say(d1, 'cm')} to "
             f"{say(d2, 'cm')} in diameter. In the wide part the speed is {say(v1, 'm/s')} and the pressure is "
             f"{say(p1, 'kPa')}. Ignore viscosity.")
    return dict(setup=setup, ask="What is the pressure in the narrow part?", answer=p2, unit="kPa", noise=noise[1:],
                meta=dict(d1=d1, d2=d2, v1=v1, p1=p1))
