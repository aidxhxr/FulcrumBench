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
            setup = (f"A sealed rigid steel tank holds an ideal gas at {say(p1 * 1000, 'Pa')} and {say(t1, '°C')}. "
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
