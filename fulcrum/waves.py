import math

from .core import G, family, u


@family("oscillations")
def oscillations(rng, level, say):
    noise = [
        f"The lab is at an altitude of {rng.randint(50, 900)} m.",
        "The mounting bracket is made of brass.",
        f"The spring is {u(rng, 5, 30)} cm long when relaxed.",
    ]
    g = "Use g = 9.81 m/s²."
    if level == 1:
        if rng.random() < 0.5:
            m, k = u(rng, 0.1, 5), u(rng, 10, 500)
            setup = f"A {say(m, 'kg')} mass on a frictionless table is attached to a spring of stiffness {say(k, 'N/m')}."
            return dict(setup=setup, ask="What is the period of its oscillation?", answer=2 * math.pi * math.sqrt(m / k),
                        unit="s", noise=noise[:2], meta=dict(m=m, k=k))
        L = u(rng, 0.2, 3)
        setup = f"A simple pendulum has a light string {say(L, 'm')} long and swings with small amplitude. {g}"
        return dict(setup=setup, ask="What is its period?", answer=2 * math.pi * math.sqrt(L / G), unit="s",
                    noise=noise[:2], meta=dict(L=L))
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
                        answer=2 * math.pi * math.sqrt(L / geff), unit="s", noise=noise[:2], meta=dict(L=L, a=a, up=up))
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
        return dict(setup=setup, ask="What is its period?", answer=T, unit="s", noise=noise[:2], meta=dict(L=L, d=d))
    m, k, h = u(rng, 0.2, 3), u(rng, 100, 2000), u(rng, 0.05, 1)
    x = (m * G + math.sqrt((m * G) ** 2 + 2 * k * m * G * h)) / k
    setup = (f"A {say(m, 'kg')} ball is dropped from rest {say(h, 'm')} above the top of a light vertical spring of "
             f"stiffness {say(k, 'N/m')}. It lands on the spring and compresses it. {g}")
    return dict(setup=setup, ask="What is the maximum compression of the spring?", answer=x, unit="m",
                noise=noise[:2], meta=dict(m=m, k=k, h=h))


MEDIA = {"air": 1.00, "water": 1.33, "ethanol": 1.36, "acrylic": 1.49, "crown glass": 1.52, "flint glass": 1.62,
         "sapphire": 1.77, "diamond": 2.42}


def _image(o, f):
    return o * f / (o - f)


@family("optics")
def optics(rng, level, say):
    noise = [
        f"The room lights are {rng.choice(['on', 'off'])}.",
        f"The optical bench is {u(rng, 1, 2.5)} m long.",
        f"The lens holder has a mass of {u(rng, 50, 300)} g.",
    ]
    thin = "Use the thin lens approximation."
    if level == 1:
        f = u(rng, 5, 30)
        o = round(rng.uniform(1.3, 4) * f, 1)
        di = _image(o, f)
        setup = f"An object stands {say(o, 'cm')} in front of a converging lens with focal length {say(f, 'cm')}. {thin}"
        if rng.random() < 0.6:
            return dict(setup=setup, ask="How far from the lens is the image?", answer=di, unit="cm", noise=noise,
                        meta=dict(f=f, o=o))
        h = u(rng, 1, 10)
        setup = setup.replace("An object stands", f"An object {say(h, 'cm')} tall stands")
        return dict(setup=setup, ask="How tall is the image?", answer=h * di / o, unit="cm", noise=noise,
                    absolute=True, meta=dict(f=f, o=o, h=h))
    if level == 2:
        kind = rng.choice(["snell", "critical", "diverging"])
        if kind == "snell":
            while True:
                a, b = rng.sample(list(MEDIA), 2)
                t1 = rng.randint(10, 70)
                x = MEDIA[a] * math.sin(math.radians(t1)) / MEDIA[b]
                if x < 0.97:
                    break
            setup = (f"A ray of light travels from {a} (refractive index {MEDIA[a]:.2f}) into {b} (refractive index "
                     f"{MEDIA[b]:.2f}), meeting the flat boundary at {t1}° from the normal.")
            return dict(setup=setup, ask="What angle does the refracted ray make with the normal?",
                        answer=math.degrees(math.asin(x)), unit="degrees", noise=noise[:2], meta=dict(a=a, b=b, t1=t1))
        if kind == "critical":
            a, b = sorted(rng.sample(list(MEDIA), 2), key=lambda k: -MEDIA[k])
            setup = (f"Light inside {a} (refractive index {MEDIA[a]:.2f}) strikes a flat boundary with {b} "
                     f"(refractive index {MEDIA[b]:.2f}).")
            return dict(setup=setup, ask="Above what angle of incidence, measured from the normal, is it totally "
                        "internally reflected?", answer=math.degrees(math.asin(MEDIA[b] / MEDIA[a])),
                        unit="degrees", noise=noise[:2], meta=dict(a=a, b=b))
        f = -u(rng, 5, 30)
        o = u(rng, 5, 60)
        setup = (f"An object stands {say(o, 'cm')} in front of a diverging lens with a focal length of magnitude "
                 f"{say(-f, 'cm')}. {thin}")
        ask = ("Where is the image? Give its distance from the lens as a signed number: positive on the far side of "
               "the lens, negative on the same side as the object.")
        return dict(setup=setup, ask=ask, answer=_image(o, f), unit="cm", noise=noise, meta=dict(f=f, o=o))
    if rng.random() < 0.6:
        while True:
            f1 = u(rng, 5, 25)
            f2 = u(rng, 5, 25) * rng.choice([1, 1, -1])
            o = round(rng.uniform(1.2, 3.5) * f1, 1)
            s = round(rng.uniform(0.5, 3) * f1, 1)
            d1 = _image(o, f1)
            o2 = s - d1
            if abs(o2 - f2) < 0.15 * abs(f2) or abs(o2) < 1:
                continue
            d2 = _image(o2, f2)
            if 1 < abs(d2) < 150:
                break
        kind2 = "converging" if f2 > 0 else "diverging"
        setup = (f"An object stands {say(o, 'cm')} in front of a converging lens of focal length {say(f1, 'cm')}. A second, "
                 f"{kind2} lens with a focal length of magnitude {say(abs(f2), 'cm')} sits {say(s, 'cm')} beyond the first "
                 f"lens on the same axis. {thin}")
        ask = ("Where is the final image? Give its distance from the second lens as a signed number: positive on the "
               "side away from the first lens, negative on the side toward it.")
        return dict(setup=setup, ask=ask, answer=d2, unit="cm", noise=noise, meta=dict(f1=f1, f2=f2, o=o, s=s))
    t, n, t1 = u(rng, 1, 6), rng.choice([1.45, 1.5, 1.52, 1.6, 1.65, 1.7]), rng.randint(20, 70)
    t2 = math.asin(math.sin(math.radians(t1)) / n)
    shift = t * math.sin(math.radians(t1) - t2) / math.cos(t2)
    setup = (f"A ray in air hits a flat glass slab {say(t, 'cm')} thick at {t1}° from the normal. The glass has refractive "
             f"index {n} and the ray leaves through the parallel opposite face back into air.")
    return dict(setup=setup, ask="How far is the outgoing ray shifted sideways from the line of the incoming ray, "
                "measured perpendicular to the rays?", answer=shift * 10, unit="mm", noise=noise[:2],
                meta=dict(t=t, n=n, t1=t1))
