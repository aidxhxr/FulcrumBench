import math

from .core import G, family, u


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
