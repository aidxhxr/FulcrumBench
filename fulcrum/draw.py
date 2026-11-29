import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, FancyArrowPatch, Polygon, Rectangle

INK = "#1f2933"
BLUE = "#2563eb"


def canvas(w=7.5, h=4.2):
    fig, ax = plt.subplots(figsize=(w, h), dpi=110)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def save(fig, ax, path):
    ax.autoscale_view()
    ax.margins(0.08)
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def arrow(ax, a, b, color=INK, lw=1.6, style="-|>"):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle=style, mutation_scale=14, color=color, lw=lw))


def dim(ax, x0, x1, y, label, color=INK, size=11):
    arrow(ax, (x0, y), (x1, y), color=color, lw=1.1, style="<|-|>")
    ax.text((x0 + x1) / 2, y, label, ha="center", va="bottom", fontsize=size, color=color,
            bbox=dict(fc="white", ec="none", pad=1))


def vdim(ax, x, y0, y1, label, size=11):
    arrow(ax, (x, y0), (x, y1), lw=1.1, style="<|-|>")
    ax.text(x, (y0 + y1) / 2, label, ha="left", va="center", fontsize=size, bbox=dict(fc="white", ec="none", pad=1))


def box(ax, cx, y, w, h, label, color="#dbeafe", above=False, below=False):
    ax.add_patch(Rectangle((cx - w / 2, y), w, h, fc=color, ec=INK, lw=1.2))
    if below:
        ax.text(cx, y - h * 0.15, label, ha="center", va="top", fontsize=11)
    elif above:
        ax.text(cx, y + h * 1.15, label, ha="center", va="bottom", fontsize=11)
    else:
        ax.text(cx, y + h / 2, label, ha="center", va="center", fontsize=10)


def seesaw(m, path):
    L, d1, m1, m2 = m["L"], m["d1"], m["m1"], m["m2"]
    fig, ax = canvas()
    t = 0.06 * L
    ax.add_patch(Rectangle((-L / 2, 0), L, t * 0.6, fc="#e5e7eb", ec=INK))
    ax.add_patch(Polygon([(0, 0), (-0.06 * L, -0.12 * L), (0.06 * L, -0.12 * L)], fc="#9ca3af", ec=INK))
    s = 0.09 * L
    box(ax, -d1, t * 0.6, s, s, f"{m1:g} kg", above=True)
    box(ax, L / 2 + 0.25 * L, 0.35 * L, s, s, f"second child\n{m2:g} kg", color="#fde68a", above=True)
    ax.plot([-d1, -d1], [0, -0.16 * L], ls=":", color=INK, lw=1)
    ax.plot([0, 0], [-0.12 * L, -0.16 * L], ls=":", color=INK, lw=1)
    dim(ax, -d1, 0, -0.16 * L, f"{d1:g} m")
    dim(ax, -L / 2, L / 2, 0.28 * L, f"plank length {L:g} m")
    save(fig, ax, path)


def beam(m, path):
    L, M, mc, x = m["L"], m["M"], m["m"], m["x"]
    fig, ax = canvas()
    t = 0.04 * L
    ax.add_patch(Rectangle((0, 0), L, t, fc="#e5e7eb", ec=INK))
    ax.text(L / 2, t / 2, f"uniform beam, {M:g} kg", ha="center", va="center", fontsize=9)
    for sx in (0, L):
        ax.add_patch(Polygon([(sx, 0), (sx - 0.04 * L, -0.08 * L), (sx + 0.04 * L, -0.08 * L)], fc="#9ca3af", ec=INK))
    s = 0.1 * L
    box(ax, x, t, s, s * 0.8, f"{mc:g} kg", color="#fde68a")
    ax.plot([x, x], [0, -0.14 * L], ls=":", color=INK, lw=1)
    dim(ax, 0, x, -0.14 * L, f"{x:g} m")
    dim(ax, 0, L, 0.22 * L, f"{L:g} m")
    ax.text(L, -0.1 * L, "right support", ha="center", va="top", fontsize=9)
    save(fig, ax, path)


def cables(m, path):
    mass, a, b = m["m"], m["a"], m["b"]
    fig, ax = canvas(6.5, 4.2)
    top = 3.0
    xl, xr = -top / math.tan(math.radians(a)), top / math.tan(math.radians(b))
    ax.plot([xl - 0.3, xr + 0.3], [top, top], color=INK, lw=3)
    ax.plot([xl, 0], [top, 0], color=INK, lw=1.5)
    ax.plot([0, xr], [0, top], color=INK, lw=1.5)
    ax.add_patch(Arc((xl, top), 1.6, 1.6, theta1=-a, theta2=0, color=BLUE))
    ax.add_patch(Arc((xr, top), 1.6, 1.6, theta1=180, theta2=180 + b, color=BLUE))
    ax.text(xl + 1.0, top - 0.35, f"{a}°", color=BLUE, fontsize=11)
    ax.text(xr - 1.3, top - 0.35, f"{b}°", color=BLUE, fontsize=11)
    ax.text(xl / 2 - 0.5, top / 2, "left cable", fontsize=9, ha="right")
    ax.plot([0, 0], [0, -0.4], color=INK, lw=1.5)
    box(ax, 0, -1.4, 1.8, 1.0, f"sign\n{mass:g} kg", color="#fde68a")
    save(fig, ax, path)


def offset_plank(m, path):
    L, M, p, ml = m["L"], m["M"], m["p"], m["ml"]
    fig, ax = canvas()
    t = 0.04 * L
    ax.add_patch(Rectangle((0, 0), L, t, fc="#e5e7eb", ec=INK))
    ax.text(L / 2 + 0.1 * L, t / 2, f"uniform plank, {M:g} kg", ha="center", va="center", fontsize=9)
    ax.add_patch(Polygon([(p, 0), (p - 0.04 * L, -0.08 * L), (p + 0.04 * L, -0.08 * L)], fc="#9ca3af", ec=INK))
    ax.plot([0, 0], [0, -0.12 * L], color=INK, lw=1)
    box(ax, 0, -0.24 * L, 0.1 * L, 0.1 * L, f"{ml:g} kg", color="#fde68a", below=True)
    ax.plot([L, L], [0, -0.12 * L], color=INK, lw=1)
    box(ax, L, -0.24 * L, 0.1 * L, 0.1 * L, "?", color="#fde68a")
    dim(ax, 0, p, 0.1 * L, f"{p:g} m")
    dim(ax, 0, L, 0.2 * L, f"{L:g} m")
    save(fig, ax, path)


def launch(m, path):
    v, th, h = m["v"], m["theta"], m.get("h", 0.0)
    fig, ax = canvas()
    H = max(h, 1.0)
    span = 2.2 * max(H, 6)
    if h:
        ax.add_patch(Rectangle((-0.5 * span, 0), 0.5 * span, h, fc="#e7e5e4", ec=INK))
        ax.plot([0, span], [0, 0], color=INK, lw=2)
        vdim(ax, -0.53 * span, 0, h, f"{h:g} m")
        ax.plot([-0.55 * span, 0], [h, h], ls=":", color=INK, lw=0.8)
    else:
        ax.plot([-0.3 * span, span], [0, 0], color=INK, lw=2)
    r = 0.3 * span
    c, s = math.cos(math.radians(th)), math.sin(math.radians(th))
    arrow(ax, (0, h), (r * c, h + r * s), color=BLUE, lw=2.2)
    ax.text(r * c + 0.03 * span, h + r * s, f"{v:g} m/s", color=BLUE, fontsize=12)
    ax.plot([0, 0.25 * span], [h, h], ls="--", color=INK, lw=0.8)
    ax.add_patch(Arc((0, h), 0.3 * span, 0.3 * span, theta1=0, theta2=th, color=BLUE))
    ax.text(0.17 * span * math.cos(math.radians(th / 2)), h + 0.17 * span * math.sin(math.radians(th / 2)),
            f"{th}°", fontsize=11, color=BLUE)
    ax.add_patch(Circle((0, h), 0.012 * span, color=INK))
    save(fig, ax, path)


def lens(m, path):
    f, o, hh = m["f"], m["o"], m.get("h")
    fig, ax = canvas(8, 3.6)
    ext = max(o * 1.2, 2.5 * f)
    ax.plot([-ext, ext], [0, 0], color=INK, lw=0.8)
    H = 0.35 * ext
    ax.add_patch(matplotlib.patches.Ellipse((0, 0), 0.05 * ext, 2 * H, fc="#bfdbfe", ec=BLUE))
    for x in (-f, f):
        ax.plot([x], [0], "o", color=INK, ms=4)
        ax.text(x, -0.07 * ext, "F", ha="center", va="top", fontsize=10)
    oh = 0.2 * ext
    arrow(ax, (-o, 0), (-o, oh), color="#b91c1c", lw=2.2)
    ax.text(-o, oh + 0.03 * ext, "object" + (f", {hh:g} cm tall" if hh else ""), ha="center", fontsize=10)
    dim(ax, -o, 0, -0.2 * ext, f"{o:g} cm")
    ax.plot([0, 0], [-H, -H - 0.12 * ext], ls=":", color=INK, lw=1)
    ax.plot([f, f], [0, -H - 0.12 * ext], ls=":", color=INK, lw=1)
    dim(ax, 0, f, -H - 0.12 * ext, "")
    ax.text(f + 0.04 * ext, -H - 0.12 * ext, f"focal length {f:g} cm", ha="left", va="center", fontsize=11)
    ax.text(0, H + 0.03 * ext, "converging lens", ha="center", fontsize=9)
    save(fig, ax, path)


def gear(ax, cx, cy, r, teeth, label, color="#e5e7eb"):
    n = teeth
    pts = []
    for i in range(2 * n):
        ang = math.pi * i / n
        rr = r if i % 2 else r * 1.07
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    ax.add_patch(Polygon(pts, fc=color, ec=INK, lw=0.8))
    ax.text(cx, cy, label, ha="center", va="center", fontsize=11, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none"))


def gears(m, path):
    parts, links, w = m["parts"], m["links"], m["w"]
    fig, ax = canvas(9, 4.6)
    pos = [(0.0, 0.0)]
    rad = [parts[0][1] * 0.05]
    for (k0, s0), link, (k1, s1) in zip(parts, links, parts[1:]):
        x, y = pos[-1]
        r0, r1 = rad[-1], s1 * 0.05
        if link == "mesh":
            pos.append((x + (r0 + r1) * 1.05, y))
        else:
            pos.append((x, y + r0 * 1.07 + r1 * 1.07 + 1.4))
        rad.append(r1)
    for i, ((k, s), (x, y), r) in enumerate(zip(parts, pos, rad)):
        gear(ax, x, y, r, s, chr(65 + i), color="#fde68a" if i == 0 else "#e5e7eb")
    for i, link in enumerate(links):
        if link == "shaft":
            (x0, y0), (x1, y1) = pos[i], pos[i + 1]
            ax.plot([x0, x1], [y0, y1], color="#6b7280", lw=7, alpha=0.7, zorder=0)
    x, y = pos[0]
    r = rad[0] * 1.3
    ax.add_patch(Arc((x, y), 2 * r, 2 * r, theta1=140, theta2=220, color=BLUE, lw=2))
    arrow(ax, (x + r * math.cos(math.radians(145)), y + r * math.sin(math.radians(145))),
          (x + r * math.cos(math.radians(128)), y + r * math.sin(math.radians(128))), color=BLUE)
    key = [f"A: {parts[0][1]} teeth, turns clockwise at {w:g} rpm"]
    key += [f"{chr(65 + i)}: {s} teeth" for i, (k, s) in enumerate(parts) if i]
    ax.text(1.03, 0.5, "\n".join(key), transform=ax.transAxes, ha="left", va="center", fontsize=11, linespacing=1.6)
    save(fig, ax, path)


def stack(m, path):
    L, ms, xs = m["L"], m["m"], m["x"]
    fig, ax = canvas(9, 4.6)
    h = 4.0
    lo = min(min(xs), -45) - 5
    hi = max(x + l for x, l in zip(xs, L)) + 20
    ax.add_patch(Rectangle((lo, -6), -lo, 6, fc="#d6d3d1", ec=INK))
    ax.text(lo + 2, -3, "table", va="center", fontsize=9)
    for k, (x, l, mm) in enumerate(zip(xs, L, ms)):
        ax.add_patch(Rectangle((x, k * h), l, h, fc="#dbeafe" if k % 2 else "#bfdbfe", ec=INK))
        ax.text(x + l / 2, k * h + h / 2, f"{k + 1}", ha="center", va="center", fontsize=9, fontweight="bold")
        ax.text(x + l + 0.6, k * h + h / 2, f"block {k + 1}: {l:g} cm, {mm:g} kg", ha="left", va="center", fontsize=8,
                bbox=dict(fc="white", ec="none", pad=1))
        ax.text(x - 0.4, k * h + h / 2, f"{x:g}", ha="right", va="center", fontsize=8, color=BLUE)
    top = len(xs) * h + 2
    for gx in range(int(math.floor(lo / 5) * 5), int(hi) + 1, 5):
        ax.plot([gx, gx], [-8, top], color="#9ca3af", lw=0.4, zorder=0)
        ax.text(gx, -9, f"{gx}", ha="center", va="top", fontsize=7)
    ax.text((lo + hi) / 2, -12.5, "x (cm); blue numbers give each block's left end", ha="center", va="top", fontsize=9)
    ax.plot([0, 0], [-6, 0], color=INK, lw=2)
    save(fig, ax, path)


def _resistor(ax, x0, y0, x1, y1, label, lab_dx=0.0, lab_dy=0.25):
    n = 6
    xs = [x0 + (x1 - x0) * (i / (2 * n)) for i in range(2 * n + 1)]
    ys = [y0 + (y1 - y0) * (i / (2 * n)) for i in range(2 * n + 1)]
    horiz = abs(y1 - y0) < 1e-9
    pts = [(x + (0 if horiz else (0.12 if i % 2 else -0.12) * (0 < i < 2 * n)),
            y + ((0.12 if i % 2 else -0.12) * (0 < i < 2 * n) if horiz else 0)) for i, (x, y) in enumerate(zip(xs, ys))]
    ax.plot(*zip(*pts), color=INK, lw=1.4)
    ax.text((x0 + x1) / 2 + lab_dx, (y0 + y1) / 2 + lab_dy, label, ha="center", fontsize=10)


def circuit(m, path):
    V, R1, R2, par = m["V"], m["R1"], m["R2"], m["par"]
    fig, ax = canvas(7, 4)
    ax.plot([0, 0], [0, 0.9], color=INK, lw=1.4)
    ax.plot([0, 0], [1.3, 2.2], color=INK, lw=1.4)
    ax.plot([-0.3, 0.3], [0.9, 0.9], color=INK, lw=3)
    ax.plot([-0.15, 0.15], [1.3, 1.3], color=INK, lw=3)
    ax.plot([-0.45, 0.45], [1.1, 1.1], alpha=0)
    ax.text(-0.4, 1.1, f"{V:g} V", ha="right", va="center", fontsize=11)
    ax.text(0.35, 0.82, "+", fontsize=11)
    if par:
        ax.plot([0, 3], [2.2, 2.2], color=INK, lw=1.4)
        ax.plot([0, 3], [0, 0], color=INK, lw=1.4)
        for x, name, r in ((1.5, "R1", R1), (3.0, "R2", R2)):
            ax.plot([x, x], [2.2, 1.6], color=INK, lw=1.4)
            _resistor(ax, x, 1.6, x, 0.6, f"{name} = {r:g} Ω", lab_dx=0.6, lab_dy=0)
            ax.plot([x, x], [0.6, 0], color=INK, lw=1.4)
    else:
        ax.plot([0, 0.6], [2.2, 2.2], color=INK, lw=1.4)
        _resistor(ax, 0.6, 2.2, 1.8, 2.2, f"R1 = {R1:g} Ω")
        ax.plot([1.8, 2.4], [2.2, 2.2], color=INK, lw=1.4)
        _resistor(ax, 2.4, 2.2, 3.6, 2.2, f"R2 = {R2:g} Ω")
        ax.plot([3.6, 4.0, 4.0], [2.2, 2.2, 0], color=INK, lw=1.4)
        ax.plot([0, 4.0], [0, 0], color=INK, lw=1.4)
    save(fig, ax, path)
