import os
from dataclasses import replace

from . import draw
from .core import Problem, build, raw

G = "Use g = 9.81 m/s²."
GEARS = ("The figure shows a gear train with all shafts parallel, viewed from one side. Gears drawn touching mesh "
         "with each other, and gears joined by a gray bar are fixed to the same shaft.")


def spec(name, level, d):
    m = d["meta"]
    if name == "statics" and level == 1:
        return draw.seesaw, ("The figure shows a uniform plank balanced on a pivot at its middle, with one child already "
                             "sitting on it. The second child, drawn on the right, will sit on the plank to the right of "
                             "the pivot."), "How far to the right of the pivot must the second child sit to keep the plank level?"
    if name == "statics":
        if m["kind"] == "beam":
            return draw.beam, f"The figure shows a uniform beam resting on a support at each end, with a crate on it. {G}", d["ask"]
        if m["kind"] == "cables":
            return draw.cables, f"The figure shows a sign hanging at rest from two cables tied at the same point. {G}", d["ask"]
        return draw.offset_plank, ("The figure shows a uniform plank resting on a pivot, with a weight hanging from its "
                                   "left end and a weight of unknown mass hanging from its right end."), d["ask"]
    if name == "projectile" and level == 1:
        return draw.launch, f"The figure shows a ball launched from level ground. Ignore air resistance and {G[0].lower() + G[1:]}", d["ask"]
    if name == "projectile":
        return draw.launch, ("The figure shows a stone thrown from the edge of a cliff. The ground below the cliff is "
                             f"flat. Ignore air resistance and {G[0].lower() + G[1:]}"), d["ask"]
    if name == "optics":
        return draw.lens, "The figure shows an object in front of a converging lens. Use the thin lens approximation.", d["ask"]
    if name == "mechanisms":
        return draw.gears, GEARS, d["ask"]
    if name == "intuition":
        return draw.stack, ("The figure shows uniform rectangular blocks stacked on a table whose right edge is at x = 0. "
                            "Block 1 sits on the table and each later block sits on the one before it. All blocks are "
                            "released together from rest."), d["ask"]
    if name == "circuits":
        ask = d["ask"] if "current" in d["ask"] else "How much power is dissipated in resistor R2?"
        return draw.circuit, ("The figure shows a battery connected to two resistors. Treat the battery as ideal and the "
                              "wires as resistance-free."), ask


SETS = [("statics", 1), ("statics", 2), ("projectile", 1), ("projectile", 2), ("optics", 1), ("mechanisms", 1),
        ("mechanisms", 2), ("intuition", 3), ("circuits", 1)]


def items(root, seeds=range(200, 218)):
    os.makedirs(os.path.join(root, "images"), exist_ok=True)
    out = []
    for name, level in SETS:
        for seed in seeds:
            d = raw(name, level, seed)
            fn, text, ask = spec(name, level, d)
            twin = build(name, level, seed)
            pid = f"{name}-{level}-{seed}-image"
            img = f"images/{pid}.png"
            fn(d["meta"], os.path.join(root, img))
            out.append(replace(twin, id=pid, style="image", text=f"{text} {ask}", image=img))
            out.append(replace(twin, id=f"{name}-{level}-{seed}-twin", style="twin"))
    return out
