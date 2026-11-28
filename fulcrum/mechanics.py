import math

from . import sim
from .core import G, family, num, sig, u


def _landing_time(vy, h):
    return (vy + math.sqrt(vy * vy + 2 * G * h)) / G


@family("projectile")
def projectile(rng, level, say):
    v = u(rng, 8, 30)
    th = rng.choice([20, 25, 30, 35, 40, 50, 55, 60, 65, 70])
    vx, vy = v * math.cos(math.radians(th)), v * math.sin(math.radians(th))
    obj = "stone" if level == 2 else "ball"
    noise = [
        f"The {obj} has a mass of {u(rng, 0.1, 0.6)} kg.",
        f"The {obj} is painted bright orange.",
        f"The air temperature is {rng.randint(5, 30)} °C.",
    ]
    tail = "Ignore air resistance and use g = 9.81 m/s²."
    meta = {"v": v, "theta": th}
    if level == 1:
        setup = f"A ball is launched from level ground at {say(v, 'm/s')} at {th}° above the horizontal. {tail}"
        kind = rng.choice(["range", "height", "time"])
        if kind == "range":
            ask, ans, unit = "How far from the launch point does it land?", v * v * math.sin(math.radians(2 * th)) / G, "m"
        elif kind == "height":
            ask, ans, unit = "What is its maximum height above the ground?", vy * vy / (2 * G), "m"
        else:
            ask, ans, unit = "How long is it in the air?", 2 * vy / G, "s"
    elif level == 2:
        h = u(rng, 5, 40)
        meta["h"] = h
        setup = (f"A stone is thrown from the edge of a cliff {say(h, 'm')} high at {say(v, 'm/s')} "
                 f"at {th}° above the horizontal. The ground below the cliff is flat. {tail}")
        if rng.random() < 0.6:
            ask, ans, unit = "How far from the base of the cliff does it land?", vx * _landing_time(vy, h), "m"
        else:
            ask, ans, unit = "How fast is it moving just before it hits the ground?", math.sqrt(v * v + 2 * G * h), "m/s"
    else:
        if rng.random() < 0.5:
            h0 = u(rng, 1, 2)
            x_land = vx * _landing_time(vy, h0)
            while True:
                d = u(rng, 0.3, 0.85) * x_land
                d = round(d, 1)
                y = h0 + d * math.tan(math.radians(th)) - G * d * d / (2 * vx * vx)
                if y > 0.3:
                    break
            meta.update(h=h0, d=d)
            setup = (f"A ball is thrown from {say(h0, 'm')} above flat ground at {say(v, 'm/s')} and {th}° above "
                     f"the horizontal, toward a tall vertical wall {say(d, 'm')} away horizontally. {tail}")
            ask, ans, unit = "At what height above the ground does the ball hit the wall?", y, "m"
        else:
            w = u(rng, 2, 8)
            back = rng.random() < 0.4
            meta.update(w=w, back=back)
            direction = "backward, against the cart's motion" if back else "forward, in the direction the cart moves"
            setup = (f"A cart rolls along flat ground at a constant {say(w, 'm/s')}. A launcher on the cart, at ground "
                     f"level, fires a ball at {say(v, 'm/s')} relative to the cart, aimed {direction}, at {th}° above "
                     f"the horizontal. {tail}")
            gx = w - vx if back else w + vx
            ask = "How far from the point on the ground where it was fired does the ball land?"
            ans, unit = abs(gx) * 2 * vy / G, "m"
    return dict(setup=setup, ask=ask, answer=ans, unit=unit, noise=noise, meta=meta)


def _signed(say, v, unit="m/s"):
    s = say(abs(v), unit)
    return ("-" if v < 0 else "+") + s


@family("collisions")
def collisions(rng, level, say):
    noise = [
        f"The track is {u(rng, 2, 6)} m long.",
        "The carts are painted different colors.",
        f"The collision lasts about {rng.randint(5, 40)} ms.",
    ]
    if level == 1:
        m1, m2 = u(rng, 0.5, 4), u(rng, 0.5, 4)
        v1 = u(rng, 1, 6)
        v2 = u(rng, 0.5, 5) * rng.choice([-1, 1])
        vf = (m1 * v1 + m2 * v2) / (m1 + m2)
        while abs(vf) < 0.2:
            v1 = u(rng, 1, 6)
            vf = (m1 * v1 + m2 * v2) / (m1 + m2)
        setup = (f"On a frictionless track, a {say(m1, 'kg')} cart moving at {say(v1, 'm/s')} to the right collides "
                 f"with a {say(m2, 'kg')} cart moving at {say(abs(v2), 'm/s')} to the {'right' if v2 > 0 else 'left'}. "
                 f"The carts stick together.")
        if rng.random() < 0.5:
            ask, ans, unit = "What is their velocity just after the collision, taking rightward as positive?", vf, "m/s"
        else:
            lost = 0.5 * m1 * v1 ** 2 + 0.5 * m2 * v2 ** 2 - 0.5 * (m1 + m2) * vf ** 2
            ask, ans, unit = "How much kinetic energy is lost in the collision?", lost, "J"
        return dict(setup=setup, ask=ask, answer=ans, unit=unit, noise=noise, atol=0.01,
                    meta=dict(m1=m1, m2=m2, v1=v1, v2=v2))
    if level == 2:
        if rng.random() < 0.5:
            m, M, v = u(rng, 0.005, 0.03), u(rng, 1, 5), u(rng, 200, 600)
            h = (m * v / (m + M)) ** 2 / (2 * G)
            setup = (f"A {say(m, 'kg')} bullet moving horizontally at {say(v, 'm/s')} embeds itself in a "
                     f"{say(M, 'kg')} wooden block hanging at rest from a long light string. Use g = 9.81 m/s².")
            return dict(setup=setup, ask="How high does the block rise above its starting point?", answer=h * 100,
                        unit="cm", noise=noise, meta=dict(m=m, M=M, v=v))
        m1, m2 = u(rng, 0.5, 4), u(rng, 0.5, 4)
        v1, v2 = u(rng, 1, 6), -u(rng, 0.3, 4)
        e = rng.choice([0.3, 0.4, 0.5, 0.6, 0.7, 0.8])
        v2f = (m1 * v1 + m2 * v2 + m1 * e * (v1 - v2)) / (m1 + m2)
        setup = (f"On a frictionless track, cart A ({say(m1, 'kg')}) moves right at {say(v1, 'm/s')} toward cart B "
                 f"({say(m2, 'kg')}), which moves left at {say(abs(v2), 'm/s')}. The coefficient of restitution "
                 f"for the collision is {e}.")
        return dict(setup=setup, ask="What is the velocity of cart B after the collision, taking rightward as positive?",
                    answer=v2f, unit="m/s", noise=noise, atol=0.01, meta=dict(m1=m1, m2=m2, v1=v1, v2=v2, e=e))
    while True:
        wall = rng.random() < 0.5
        m = [rng.choice([1, 1.5, 2, 2.5, 3, 4, 5]) for _ in range(3)]
        x = sorted(rng.sample(range(1, 10), 3))
        v = [rng.choice([-3, -2, -1, 0, 1, 2, 3]) * 1.0 for _ in range(3)]
        out = sim.chain(m, x, v, wall)
        if out and 2 <= out[1] <= 9:
            break
    final, count = out
    names = "ABC"
    parts = [f"block {names[i]} ({say(float(m[i]), 'kg')}) starts at x = {say(float(x[i]), 'm')} with velocity "
             f"{_signed(say, v[i])}" for i in range(3)]
    setup = ("Three small blocks slide on a straight frictionless track and every collision is perfectly elastic. "
             "Positions and velocities are positive to the right. Treat the blocks as points. "
             + "; ".join(parts).capitalize()[0] + "; ".join(parts)[1:] + ".")
    if wall:
        setup += " A rigid wall stands at x = 0 m, to the left of every block, and blocks bounce off it elastically."
    meta = dict(m=m, x=x, v=v, wall=wall)
    if rng.random() < 0.5:
        ask = "How many collisions happen in total" + (", counting bounces off the wall?" if wall else "?")
        return dict(setup=setup, ask=ask, answer=count, kind="int", noise=noise, meta=meta)
    k = rng.randrange(3)
    return dict(setup=setup, ask=f"What is the final velocity of block {names[k]} after all collisions are over?",
                answer=final[k], unit="m/s", atol=0.01, noise=noise, meta=meta)


@family("statics")
def statics(rng, level, say):
    noise = [
        f"The room is {u(rng, 2.5, 4)} m tall.",
        "The plank is made of oak.",
        f"The experiment takes {rng.randint(2, 15)} minutes.",
    ]
    g = "Use g = 9.81 m/s²."
    if level == 1:
        L = u(rng, 3, 5)
        m1, m2 = u(rng, 20, 45), u(rng, 25, 60)
        d1 = round(rng.uniform(0.3, 0.95) * L / 2, 2)
        while m1 * d1 / m2 > 0.95 * L / 2:
            d1 = round(rng.uniform(0.2, 0.95) * L / 2, 2)
        setup = (f"A uniform plank {say(L, 'm')} long is balanced on a pivot at its middle. A child of mass "
                 f"{say(m1, 'kg')} sits {say(d1, 'm')} to the left of the pivot.")
        ask = f"How far to the right of the pivot must a second child of mass {say(m2, 'kg')} sit to keep the plank level?"
        return dict(setup=setup, ask=ask, answer=m1 * d1 / m2, unit="m", noise=noise,
                    meta=dict(L=L, m1=m1, m2=m2, d1=d1, kind="seesaw"))
    if level == 2:
        kind = rng.choice(["beam", "cables", "offset"])
        if kind == "beam":
            L, M, m = u(rng, 3, 8), u(rng, 10, 60), u(rng, 20, 120)
            x = round(rng.uniform(0.1, 0.9) * L, 2)
            fr = (M * G * L / 2 + m * G * x) / L
            setup = (f"A uniform beam of mass {say(M, 'kg')} and length {say(L, 'm')} rests on two supports, one at each "
                     f"end. A {say(m, 'kg')} crate sits on the beam {say(x, 'm')} from the left end. {g}")
            return dict(setup=setup, ask="What upward force does the right support exert on the beam?", answer=fr,
                        unit="N", noise=noise, meta=dict(L=L, M=M, m=m, x=x, kind=kind))
        if kind == "cables":
            m = u(rng, 5, 40)
            a, b = rng.sample([20, 25, 30, 35, 40, 45, 50, 55, 60, 65], 2)
            t1 = m * G * math.cos(math.radians(b)) / math.sin(math.radians(a + b))
            setup = (f"A {say(m, 'kg')} sign hangs at rest from two cables tied at the same point above it. The left cable "
                     f"makes {a}° with the horizontal and the right cable makes {b}° with the horizontal. {g}")
            return dict(setup=setup, ask="What is the tension in the left cable?", answer=t1, unit="N", noise=noise,
                        meta=dict(m=m, a=a, b=b, kind=kind))
        while True:
            L, M = u(rng, 3, 6), u(rng, 5, 30)
            p = round(rng.uniform(0.15, 0.45) * L, 2)
            ml = u(rng, 20, 80)
            mr = (ml * p - M * (L / 2 - p)) / (L - p)
            if mr > 1:
                break
        setup = (f"A uniform plank of mass {say(M, 'kg')} and length {say(L, 'm')} rests on a pivot {say(p, 'm')} from "
                 f"its left end. A {say(ml, 'kg')} weight hangs from the left end.")
        return dict(setup=setup, ask="What mass must hang from the right end so that the plank stays level?",
                    answer=mr, unit="kg", noise=noise, meta=dict(L=L, M=M, p=p, ml=ml, kind=kind))
    while True:
        L, M, m = u(rng, 3, 6), u(rng, 8, 25), u(rng, 50, 95)
        th = rng.choice([50, 55, 60, 65, 70, 75])
        mu = rng.choice([0.25, 0.3, 0.35, 0.4, 0.45, 0.5])
        s = L * (mu * (M + m) * math.tan(math.radians(th)) - M / 2) / m
        if 0.15 * L < s < 0.9 * L:
            break
    setup = (f"A uniform ladder of mass {say(M, 'kg')} and length {say(L, 'm')} leans against a frictionless vertical "
             f"wall, making {th}° with the floor. The coefficient of static friction between the ladder and the floor is "
             f"{mu}. A person of mass {say(m, 'kg')} starts climbing. {g}")
    ask = "How far along the ladder, measured from its base, can the person climb before the ladder starts to slip?"
    return dict(setup=setup, ask=ask, answer=s, unit="m", noise=noise, meta=dict(L=L, M=M, m=m, th=th, mu=mu))


SHAPES = {
    "solid sphere": 2 / 5,
    "thin-walled hollow sphere": 2 / 3,
    "solid cylinder": 1 / 2,
    "thin hoop": 1.0,
}


@family("rotation")
def rotation(rng, level, say):
    noise = [
        f"The object was manufactured {rng.randint(2, 20)} years ago.",
        f"The lab floor is {u(rng, 5, 30)} m wide.",
        "The surface is painted blue.",
    ]
    g = "Use g = 9.81 m/s²."
    if level == 1:
        shape = rng.choice(list(SHAPES))
        h, m, r = u(rng, 0.5, 4), u(rng, 0.5, 5), u(rng, 0.05, 0.3)
        v = math.sqrt(2 * G * h / (1 + SHAPES[shape]))
        setup = (f"A {shape} of mass {say(m, 'kg')} and radius {say(r, 'm')} is released from rest and rolls without "
                 f"slipping down a ramp, dropping a vertical height of {say(h, 'm')}. {g}")
        return dict(setup=setup, ask="How fast is its center moving at the bottom?", answer=v, unit="m/s",
                    noise=noise, meta=dict(shape=shape, h=h))
    if level == 2:
        m1, m2, M = u(rng, 2, 8), u(rng, 0.5, 6), u(rng, 0.5, 6)
        if m2 >= m1:
            m1, m2 = m2 + 1.0, m1
        a = (m1 - m2) * G / (m1 + m2 + M / 2)
        setup = (f"Two blocks of {say(m1, 'kg')} and {say(m2, 'kg')} hang from a light rope over a pulley that is a "
                 f"uniform solid disk of mass {say(M, 'kg')}. The rope does not slip on the pulley and the axle is "
                 f"frictionless. The system is released from rest. {g}")
        if rng.random() < 0.5:
            return dict(setup=setup, ask="What is the magnitude of the blocks' acceleration?", answer=a,
                        unit="m/s²", noise=noise, meta=dict(m1=m1, m2=m2, M=M))
        return dict(setup=setup, ask="What is the tension in the rope segment attached to the lighter block?",
                    answer=m2 * (G + a), unit="N", noise=noise, meta=dict(m1=m1, m2=m2, M=M))
    if rng.random() < 0.5:
        shape = rng.choice(["solid sphere", "solid cylinder", "thin hoop", "thin-walled hollow sphere"])
        k = SHAPES[shape]
        v0, mu = u(rng, 2, 9), rng.choice([0.1, 0.15, 0.2, 0.25, 0.3])
        t = v0 * k / ((1 + k) * mu * G)
        setup = (f"A {shape} is set down on a flat floor moving at {say(v0, 'm/s')} with no spin at all. The coefficient "
                 f"of kinetic friction between it and the floor is {mu}. {g}")
        pick = rng.choice(["time", "speed", "dist"])
        if pick == "time":
            ask, ans, unit = "How long does it slide before it starts rolling without slipping?", t, "s"
        elif pick == "speed":
            ask, ans, unit = "What is its speed once it rolls without slipping?", v0 / (1 + k), "m/s"
        else:
            ask = "How far does it travel before it starts rolling without slipping?"
            ans, unit = v0 * t - 0.5 * mu * G * t * t, "m"
        return dict(setup=setup, ask=ask, answer=ans, unit=unit, noise=noise, meta=dict(shape=shape, v0=v0, mu=mu))
    L = u(rng, 0.5, 2)
    d = round(rng.uniform(0.1, 0.45) * L, 3)
    w = math.sqrt(2 * G * d / (L * L / 12 + d * d))
    setup = (f"A uniform thin rod of length {say(L, 'm')} can swing freely in a vertical plane about a horizontal axle "
             f"through a point {say(d, 'm')} from its center. It is held horizontal and released from rest. {g}")
    return dict(setup=setup, ask="What is its angular speed when the rod first hangs vertically?", answer=w,
                unit="rad/s", noise=noise, meta=dict(L=L, d=d))


@family("energy")
def energy(rng, level, say):
    noise = [
        f"The block is {u(rng, 5, 30)} cm wide.",
        "The block is made of pine.",
        f"The ramp was built {rng.randint(2, 30)} days ago.",
    ]
    g = "Use g = 9.81 m/s²."
    th = rng.choice([20, 25, 30, 35, 40, 45])
    s, c = math.sin(math.radians(th)), math.cos(math.radians(th))
    if level == 1:
        L = u(rng, 1, 8)
        mu = rng.choice([0.05, 0.1, 0.15, 0.2, 0.25])
        while mu > 0.8 * math.tan(math.radians(th)):
            mu = round(mu / 2, 3)
        setup = (f"A block starts from rest and slides {say(L, 'm')} down a ramp inclined at {th}° to the horizontal. "
                 f"The coefficient of kinetic friction is {mu}. {g}")
        return dict(setup=setup, ask="How fast is it moving at the end of that distance?",
                    answer=math.sqrt(2 * G * L * (s - mu * c)), unit="m/s", noise=noise, meta=dict(L=L, th=th, mu=mu))
    if level == 2:
        if rng.random() < 0.5:
            L = u(rng, 1, 6)
            mu1, mu2 = rng.choice([0.05, 0.1, 0.15]), rng.choice([0.2, 0.3, 0.4, 0.5])
            v2 = 2 * G * L * (s - mu1 * c)
            setup = (f"A block starts from rest and slides {say(L, 'm')} down a ramp inclined at {th}° with coefficient "
                     f"of kinetic friction {mu1}. At the bottom it moves smoothly onto a level floor where the coefficient "
                     f"of kinetic friction is {mu2}. {g}")
            return dict(setup=setup, ask="How far along the floor does it slide before stopping?",
                        answer=v2 / (2 * mu2 * G), unit="m", noise=noise, meta=dict(L=L, th=th, mu1=mu1, mu2=mu2))
        v0, mu = u(rng, 2, 10), rng.choice([0.1, 0.2, 0.3, 0.4])
        setup = (f"A block is given a push so that it starts up a ramp inclined at {th}° at {say(v0, 'm/s')}. The "
                 f"coefficient of kinetic friction is {mu}. {g}")
        return dict(setup=setup, ask="How far up the ramp does it travel before it momentarily stops?",
                    answer=v0 * v0 / (2 * G * (s + mu * c)), unit="m", noise=noise, meta=dict(v0=v0, th=th, mu=mu))
    if rng.random() < 0.5:
        while True:
            k, x, m = u(rng, 200, 2000), u(rng, 0.05, 0.3), u(rng, 0.2, 3)
            mu = rng.choice([0.1, 0.15, 0.2, 0.25, 0.3])
            dist = k * x * x / (2 * m * G * (s + mu * c))
            if dist > 1.5 * x:
                break
        setup = (f"A {say(m, 'kg')} block sits at the bottom of a ramp inclined at {th}°, pressed against a spring of "
                 f"stiffness {say(k, 'N/m')} that lies along the ramp and is compressed by {say(x, 'm')}. The block is "
                 f"released and the spring pushes it up the ramp. The coefficient of kinetic friction is {mu} along the "
                 f"whole path. {g}")
        ask = "How far along the ramp, measured from its release point, does the block travel before it stops?"
        return dict(setup=setup, ask=ask, answer=dist, unit="m", noise=noise, meta=dict(k=k, x=x, m=m, th=th, mu=mu))
    while True:
        R, m = u(rng, 0.3, 2), u(rng, 0.1, 2)
        h = round(rng.uniform(2.6, 4.5) * R, 2)
        n = m * 2 * G * (h - 2 * R) / R - m * G
        if n > 0.5:
            break
    setup = (f"A {say(m, 'kg')} bead slides without friction along a track that ends in a vertical circular loop of "
             f"radius {say(R, 'm')}. It is released from rest at a height of {say(h, 'm')} above the bottom of the loop. {g}")
    return dict(setup=setup, ask="What force does the track exert on the bead at the top of the loop?", answer=n,
                unit="N", noise=noise, meta=dict(R=R, m=m, h=h))


MU = 3.986e14
RE = 6.371e6
EARTH = "Earth's radius is 6371 km and Earth's GM is 3.986 × 10^14 m³/s²."


@family("orbits")
def orbits(rng, level, say):
    noise = [
        f"The satellite has a mass of {rng.randint(100, 5000)} kg.",
        f"The satellite was launched {rng.randint(1, 15)} years ago.",
        "Its solar panels are 12 m across.",
    ]
    if level == 1:
        h = float(rng.randint(20, 200) * 10)
        r = RE + h * 1000
        setup = f"A satellite is in a circular orbit {say(h, 'km')} above Earth's surface. {EARTH}"
        if rng.random() < 0.5:
            return dict(setup=setup, ask="What is its orbital speed?", answer=math.sqrt(MU / r), unit="m/s",
                        noise=noise, meta=dict(h=h))
        return dict(setup=setup, ask="What is its orbital period?", answer=2 * math.pi * math.sqrt(r ** 3 / MU) / 60,
                    unit="minutes", noise=noise, meta=dict(h=h))
    if level == 2:
        kind = rng.choice(["escape", "kepler", "period"])
        if kind == "escape":
            M = sig(rng.uniform(1, 9), 3) * 10 ** rng.randint(22, 25)
            R = float(rng.randint(150, 900) * 10)
            setup = (f"A rocky planet has mass {num(M)} kg and radius {R:g} km. It has no atmosphere. "
                     f"The gravitational constant is 6.674 × 10^-11 N·m²/kg².")
            return dict(setup=setup, ask="What is the escape speed from its surface?",
                        answer=math.sqrt(2 * 6.674e-11 * M / (R * 1000)) / 1000, unit="km/s", noise=noise[1:],
                        meta=dict(M=M, R=R))
        if kind == "kepler":
            a1, t1 = float(rng.randint(100, 900)), u(rng, 1, 20)
            a2 = float(rng.randint(100, 2000))
            while abs(a2 - a1) < 50:
                a2 = float(rng.randint(100, 2000))
            setup = (f"Two small moons circle the same planet. Moon A has an orbital radius of {say(a1 * 1000, 'km')} and a "
                     f"period of {say(t1, 'days')}. Moon B has an orbital radius of {say(a2 * 1000, 'km')}.")
            return dict(setup=setup, ask="What is the orbital period of moon B?", answer=t1 * (a2 / a1) ** 1.5,
                        unit="days", noise=noise[1:], meta=dict(a1=a1, t1=t1, a2=a2))
        T = float(rng.randint(3, 30))
        r = (MU * (T * 3600) ** 2 / (4 * math.pi ** 2)) ** (1 / 3)
        setup = f"A satellite is to be placed in a circular orbit around Earth with a period of exactly {say(T, 'hours')}. {EARTH}"
        return dict(setup=setup, ask="How high above Earth's surface must the orbit be?", answer=(r - RE) / 1000,
                    unit="km", noise=noise, meta=dict(T=T))
    h1 = float(rng.randint(20, 100) * 10)
    h2 = float(rng.randint(150, 4000) * 10)
    r1, r2 = RE + h1 * 1000, RE + h2 * 1000
    a = (r1 + r2) / 2
    setup = (f"A spacecraft moves from a circular orbit {say(h1, 'km')} above Earth to a circular orbit {say(h2, 'km')} above Earth "
             f"using a Hohmann transfer with two short engine burns. {EARTH}")
    if rng.random() < 0.6:
        dv1 = math.sqrt(MU / r1) * (math.sqrt(2 * r2 / (r1 + r2)) - 1)
        dv2 = math.sqrt(MU / r2) * (1 - math.sqrt(2 * r1 / (r1 + r2)))
        return dict(setup=setup, ask="What is the total change in speed from the two burns?", answer=dv1 + dv2,
                    unit="m/s", noise=noise, meta=dict(h1=h1, h2=h2))
    return dict(setup=setup, ask="How long does the transfer take, from the first burn to the second?",
                answer=math.pi * math.sqrt(a ** 3 / MU) / 60, unit="minutes", noise=noise, meta=dict(h1=h1, h2=h2))


@family("mechanisms")
def mechanisms(rng, level, say):
    noise = [
        "The gears are made of steel.",
        f"The machine weighs {rng.randint(20, 400)} kg.",
        f"The room temperature is {rng.randint(15, 30)} °C.",
    ]
    w = float(rng.randint(6, 60) * 10)
    n = {1: rng.randint(3, 5), 2: rng.randint(4, 6), 3: rng.randint(5, 8)}[level]
    return dict(train(rng, n, w, level > 1, level == 3, say), noise=noise)


def train(rng, n, w, shafts, pulleys, say):
    parts = [("gear", rng.randint(10, 80))]
    links = []
    while len(parts) < n:
        kind, size = parts[-1]
        opts = ["mesh"] if kind == "gear" else ["open", "crossed"]
        if shafts and (not links or links[-1] != "shaft"):
            opts.append("shaft")
        link = rng.choice(opts)
        if link == "shaft":
            nk = "pulley" if pulleys and rng.random() < 0.5 else "gear"
        else:
            nk = kind
        links.append(link)
        parts.append((nk, rng.randint(10, 80) if nk == "gear" else rng.randint(5, 40)))
    if links[-1] == "shaft":
        links.pop()
        parts.pop()
    speed = w
    for (k0, s0), link, (k1, s1) in zip(parts, links, parts[1:]):
        if link != "shaft":
            speed = speed * s0 / s1
        if link in ("mesh", "crossed"):
            speed = -speed
    names = [chr(65 + i) for i in range(len(parts))]

    def desc(i):
        k, s = parts[i]
        return f"{k} {names[i]} ({s} teeth)" if k == "gear" else f"{k} {names[i]} ({say(float(s), 'cm')} diameter)"

    words = {"mesh": "meshes with", "shaft": "is fixed to the same shaft as", "open": "drives, by an open belt,",
             "crossed": "drives, by a crossed belt,"}
    lines = [f"{desc(0)} turns clockwise at {say(w, 'rpm')}."]
    for i, link in enumerate(links):
        if link == "shaft":
            lines.append(f"{desc(i + 1)} is fixed to the same shaft as {parts[i][0]} {names[i]}.")
        else:
            lines.append(f"{parts[i][0].capitalize()} {names[i]} {words[link]} {desc(i + 1)}.")
    lines = [x[0].upper() + x[1:] for x in lines]
    if "open" in links or "crossed" in links:
        lines.append("Belts do not slip.")
    setup = "In a machine, all shafts are parallel and everything is viewed from the same side. " + " ".join(lines)
    ask = (f"How fast does {parts[-1][0]} {names[-1]} turn? Give a signed value in rpm: positive for clockwise, "
           f"negative for counterclockwise.")
    return dict(setup=setup, ask=ask, answer=speed, unit="rpm", meta=dict(parts=parts, links=links, w=w))
