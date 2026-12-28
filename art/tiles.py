"""Draws one tile for every project: an engraved thing, and one flat shape that moves and tells what the project does.

python art/tiles.py [finch tickets ...]      (needs: pip install fonttools brotli numpy)
"""
import sys

import numpy as np

from engraving import LINES, WIPE, drawn, engrave, ramp
from kit import DEEP, OUT, SIGNAL, save, text

WIDE, HIGH, ART = 414, 326, 228  # the tile, and how much of it is the drawing
FULL = 2 * (WIDE + 8)  # a tile as wide as two
INK = "#141113"
GROUNDS = {  # ground, lines, words, quiet words, the flat shape, its shaded side
    "signal": (SIGNAL, DEEP, INK, DEEP, "#ffffff", DEEP),
    "pale": ("#e8eaeb", DEEP, INK, "#55504f", SIGNAL, DEEP),
    "blush": ("#e4c6c5", DEEP, INK, "#5a3a3c", SIGNAL, DEEP),
    "deep": (DEEP, "#e8d3d2", "#ffffff", "#dcbfc1", SIGNAL, "#a82412"),
}


# ---------------------------------------------------------------- shapes: how far point p is from their skin
def box(p, at, half, round_=0.04):
    q = np.abs(p - at) - (np.array(half) - round_)
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - round_


def disc(p, at, r, half, round_=0.03):
    q = p - at
    d = np.stack([np.hypot(q[..., 0], q[..., 2]) - r + round_, np.abs(q[..., 1]) - half + round_], -1)
    return np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(d.max(-1), 0) - round_


def bone(p, a, b, r):
    a, b = np.array(a), np.array(b)
    t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(p - a - t[..., None] * (b - a), axis=-1) - r


def melt(a, b, k=0.07):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def union(*shapes):
    return np.minimum.reduce(shapes)


def soften(a, r):
    bell = np.exp(-(np.arange(-3 * r, 3 * r + 1) ** 2) / (2 * r * r))
    for axis in (0, 1):
        a = np.apply_along_axis(lambda row: np.convolve(np.pad(row, 3 * r, "edge"), bell / bell.sum(), "valid"), axis, a)
    return a


def over(a, u, v):
    """The value of `a` at places in the tile, for the lines to bend by."""
    wide = a.shape[1]
    return a[np.clip(v * wide, 0, ART - 1).astype(int), np.clip(u * wide, 0, wide - 1).astype(int)]


class View:
    """A camera without perspective, and the light. `at` gives the place of a point in the tile."""

    def __init__(self, turn, tilt, scale, cx, cy, floor=None, wide=WIDE):
        t, s = np.radians(turn), np.radians(tilt)
        self.right = np.array([np.cos(t), 0, -np.sin(t)])
        self.toward = np.array([np.sin(t) * np.cos(s), np.sin(s), np.cos(t) * np.cos(s)])
        self.up = np.cross(self.toward, self.right)
        self.scale, self.cx, self.cy, self.floor, self.wide = scale, cx, cy, floor, wide

    def at(self, *p):
        return self.cx + self.scale * (np.array(p) @ self.right), self.cy - self.scale * (np.array(p) @ self.up)

    def path(self, *points):
        return "M" + "L".join("{:.1f} {:.1f}".format(*self.at(*p)) for p in points) + "z"

    def look(self, shape):
        """Light (0 to 1), nearness, what is hit, and the shadow on the floor, for every pixel of the drawing."""
        y, x = np.mgrid[0:ART, 0 : self.wide] + 0.5
        start = ((x - self.cx) / self.scale)[..., None] * self.right + ((self.cy - y) / self.scale)[..., None] * self.up + 6 * self.toward
        start, far = start.reshape(-1, 3), np.zeros(x.size)
        todo = np.arange(x.size)
        for _ in range(110):
            step = shape(start[todo] - far[todo, None] * self.toward) * 0.9
            far[todo] += step
            todo = todo[(step > 1e-4) & (far[todo] < 12)]
        hit = far < 12
        hit[todo] = False  # still on their way: they only pass close by
        p = start[hit] - far[hit, None] * self.toward
        e = 1e-3
        normal = np.stack([shape(p + e * axis) - shape(p - e * axis) for axis in np.eye(3)], -1)
        normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-9)
        lamp = -0.55 * self.right + 0.75 * np.array([0, 1, 0]) + 0.5 * self.toward
        lamp /= np.linalg.norm(lamp)

        def lit(p):
            way, least = np.full(len(p), 0.05), np.ones(len(p))
            for _ in range(30):
                d = shape(p + way[:, None] * lamp)
                least = np.minimum(least, 9 * d / way)
                way += np.clip(d, 0.02, 0.4)
            return np.clip(least, 0, 1)

        light, shadow, near = np.zeros(x.size), np.zeros(x.size), np.where(hit, 6 - far, 0)
        light[hit] = 0.16 + 0.84 * np.clip(normal @ lamp, 0, 1) * (0.25 + 0.75 * lit(p + normal * 0.01))
        if self.floor is not None:
            ground = start[~hit] - ((start[~hit, 1] - self.floor) / self.toward[1])[:, None] * self.toward
            shadow[~hit] = 1 - lit(ground)
        return [a.reshape(x.shape) for a in (light, near, hit, shadow)]


def lines(light, near, hit, shadow, dark, bend=0.09):
    """Turns light into lines that run over the shape."""
    tone = np.where(hit, np.clip(light * 1.02, 0.1, 0.92), 0) if dark else np.where(hit, np.clip(1.08 - 1.05 * light, 0.12, 0.95), shadow * 0.5)
    soft, wide = soften(near, 9), tone.shape[1]
    # The drawing fades where it meets the words.
    tone = tone * (1 - ramp(ART - 26, ART - 2, np.mgrid[0:ART, 0:wide][0]))
    return engrave(tone, 0, wide, lambda u, v: bend * WIDE / wide * over(soft, u, v), round(LINES * wide / WIDE))


def edge(d, c, wide=2.6):
    return f'<path class="k" d="{d}" fill="none" stroke="{c}" stroke-width="{wide}" stroke-linejoin="round" stroke-linecap="round"/>'


def beat(name, frames, extra=""):
    """A movement of 6 seconds that starts when the drawing is there. The third round stops at its last picture (90%).
    Without movement a shape stands where its own style puts it: give that in `extra` if it is not where it was drawn."""
    return f".{name}{{transform-box:fill-box;transform-origin:center;{extra}animation:{name} 6s 1.4s {OUT} 2.9 both}}@keyframes {name}{{{frames}}}"


GONE = "95%,to{opacity:0}"
EDGES = ".k{animation:k .8s .8s both}@keyframes k{from{opacity:0}}"  # the clean edges come with the last lines


# ---------------------------------------------------------------- the projects: (what is behind, the lines, what is in front, movement)
def finch(c):
    v = View(0, 24, 104, 207, 196, floor=0)
    r, thick, stacks = 0.52, 0.24, [(-1.24, 1), (0, 3), (1.24, 5)]
    bands = lines(*v.look(lambda p: union(*[disc(p, (x, thick * (i + 0.5), 0), r, thick / 2) for x, n in stacks for i in range(n)])), False, 0.05)
    rx, ry, h = r * v.scale, r * v.scale * v.toward[1], thick * v.scale * v.up[1]

    def coin(x, i, top, side):
        x, y = v.at(x, thick * (i + 1), 0)
        body = f"M{x - rx:.1f} {y:.1f}v{h:.1f}a{rx:.1f} {ry:.1f} 0 0 0 {2 * rx:.1f} 0v{-h:.1f}"
        face = f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{top}" stroke="{c[1]}" stroke-width="2.6"/>'
        return f'<path d="{body}" fill="{side}" stroke="{c[1]}" stroke-width="2.6"/>' + (face if top != "none" or i + 1 in [n for _, n in stacks] else "")

    rims = "".join(coin(x, i, "none", "none") for x, n in stacks for i in range(n))
    rims = rims.replace('fill="none" stroke', 'class="k" fill="none" stroke')
    new = f'<g class="m">{coin(1.24, 5, c[4], c[4])}</g>'
    return "", bands, rims + new, beat("m", "0%{opacity:0;transform:translateY(-70px)}5%{opacity:1}14%,90%{opacity:1;transform:none}" + GONE)


def tickets(c):
    v = View(-17, 7, 118, 207, 146)
    a, b = 1.12, 0.62
    light, near, hit, shadow = v.look(lambda p: box(p, (0, 0, 0), (a, b, 0.05), 0.03))
    # The four folds of an envelope catch the light differently.
    y, x = np.mgrid[0:ART, 0:WIDE]
    corners, middle = [v.at(-a, b, 0.05), v.at(a, b, 0.05), v.at(a, -b, 0.05), v.at(-a, -b, 0.05)], v.at(0, -0.1, 0.05)
    for p, q, shine in zip(corners, corners[1:] + corners[:1], (0.86, 0.3, 0.62, 0.5)):
        (px, py), (qx, qy), (mx, my) = p, q, middle
        side = [(x - ax) * (by - ay) - (y - ay) * (bx - ax) for ax, ay, bx, by in ((px, py, qx, qy), (qx, qy, mx, my), (mx, my, px, py))]
        light = np.where(hit & np.logical_and.reduce([s <= 0 for s in side]), shine, light)
    ring = v.path((-a, b, 0.05), (a, b, 0.05), (a, -b, 0.05), (-a, -b, 0.05))
    folds = "M{:.1f} {:.1f}L{:.1f} {:.1f}L{:.1f} {:.1f}M{:.1f} {:.1f}L{:.1f} {:.1f}L{:.1f} {:.1f}".format(*corners[0], *middle, *corners[1], *corners[3], *middle, *corners[2])

    w, h = 0.8, 0.5  # half the ticket
    e = np.array([v.at(-w, 0.72 + h, 0), v.at(w, 0.72 + h, 0), v.at(-w, 0.72 - h, 0)])
    m = [*((e[1] - e[0]) / 196), *((e[2] - e[0]) / 122), *e[0]]
    stub = f'<g class="m"><g transform="matrix({" ".join(f"{n:.3f}" for n in m)})"><path fill="{c[4]}" d="M8 0h42a10 10 0 0 0 20 0h118q8 0 8 8v114H0V8q0-8 8-8"/><path d="M60 18v100" stroke="{c[0]}" stroke-width="3.5" stroke-dasharray="7 7"/><path d="M84 28h86M84 48h52" stroke="{c[0]}" stroke-width="8"/></g></g>'
    behind = stub + f'<path fill="{c[0]}" d="{ring}"/>'
    return behind, lines(light, near, hit, shadow, False, 0), edge(ring + folds, c[1]), beat("m", "0%{transform:translateY(84px)}16%,90%{transform:none}96%,to{transform:translateY(84px)}")


def medibook(c):
    v = View(32, 40, 92, 214, 104)
    pitch, a, t = 0.96, 0.4, 0.16

    def shape(p):  # the same block over and over
        q = p.copy()
        for axis in (0, 2):
            q[..., axis] -= pitch * np.clip(np.round(p[..., axis] / pitch), -4, 4)
        return union(box(q, (0, 0, 0), (a, t, a), 0.06), p[..., 1] + t)

    light, near, hit, shadow = v.look(shape)
    bands = lines(light, near, hit, shadow, False, 0)

    def ring(i, k):
        x, z, n = i * pitch, k * pitch, a - 0.04
        return [(x - n, z - n), (x + n, z - n), (x + n, z + n), (x - n, z + n)]

    tops = "".join(edge(v.path(*[(x, t, z) for x, z in ring(i, k)]), c[1], 2.2) for i in range(-3, 4) for k in range(-3, 3) if v.at(i * pitch, t, k * pitch)[1] < ART - 34)

    def slot(i, k, name):
        r = ring(i, k)
        side = "".join(f'<path d="{v.path((p[0], t, p[1]), (q[0], t, q[1]), (q[0], -t, q[1]), (p[0], -t, p[1]))}"/>' for p, q in zip(r, r[1:] + r[:1]))
        return f'<g class="{name}" stroke-width="7" stroke-linejoin="round"><g fill="{c[5]}" stroke="{c[5]}">{side}</g><path fill="{c[4]}" stroke="{c[4]}" d="{v.path(*[(x, t, z) for x, z in r])}"/></g>'

    # The first one books. The second asks for the same time, which shakes its head, and gets the next one.
    pop = "opacity:0;transform:translateY(-30px)"
    style = beat("m", f"0%{{{pop}}}8%,34%{{opacity:1;transform:none}}36%{{transform:translateX(-7px)}}38%{{transform:translateX(7px)}}40%{{transform:translateX(-4px)}}43%,90%{{opacity:1;transform:none}}{GONE}")
    return "", bands, tops + slot(0, 0, "m") + slot(1, 0, "o"), style + beat("o", f"0%,46%{{{pop}}}56%,90%{{opacity:1;transform:none}}{GONE}")


def tapito(c):
    v = View(20, 9, 104, 150, 139)
    a, b, n = 1.16, 0.7, 5
    light, near, hit, shadow = v.look(lambda p: union(*[box(p, (0.3 * i, 0.2 * i, -0.3 * i), (a, b, 0.03), 0.02) for i in range(n)]))
    bands = lines(light * (1 - 0.62 * ramp(6.1, 4.9, near)), near, hit, shadow, True, 0)
    rims = ""
    for i in reversed(range(n)):
        x, y, z = 0.3 * i, 0.2 * i, 0.03 - 0.3 * i
        far = [v.at(x - a, y + b, z), v.at(x + a, y + b, z), v.at(x + a, y - b, z)]
        rims += edge("M" + "L".join(f"{px:.1f} {py:.1f}" for px, py in far), c[1], 2.2) if i else edge(v.path((-a, b, z), (a, b, z), (a, -b, z), (-a, -b, z)), c[1])
    e = np.array([v.at(-a, b, 0.03), v.at(a, b, 0.03), v.at(-a, -b, 0.03)])
    m = [*((e[1] - e[0]) / 232), *((e[2] - e[0]) / 140), *e[0]]
    bars = ""
    for i, h in enumerate((34, 52, 44, 74, 100)):
        bars += f'<rect class="m" style="animation-delay:{1.4 + i * 0.12:.2f}s" x="{22 + i * 40}" y="{126 - h}" width="28" height="{h}"/>'
    style = beat("m", "0%{transform:scaleY(0)}14%,90%{transform:none}97%,to{transform:scaleY(0)}").replace("transform-origin:center", "transform-origin:bottom")
    screen = f'<g transform="matrix({" ".join(f"{k:.3f}" for k in m)})"><path fill="{c[0]}" d="M12 14h208v112H12z"/><g fill="{c[4]}">{bars}</g></g>'
    return "", bands, rims + screen, style


def linguoscope(c):
    v = View(-14, 6, 116, 178, 178)

    def shape(p):
        hand = box(p, (0, -0.05, 0), (0.44, 0.5, 0.17), 0.15)
        hand = melt(hand, bone(p, (0, -0.4, 0), (-0.02, -1.6, 0), 0.27), 0.2)
        hand = melt(hand, bone(p, (0.3, 0.35, 0), (0.32, 1.3, 0), 0.135))
        hand = melt(melt(hand, bone(p, (0.3, -0.3, 0.05), (0.66, -0.02, 0.1), 0.15), 0.12), bone(p, (0.66, -0.02, 0.1), (1.12, 0.02, 0.08), 0.125))
        for x, top in ((0.05, 0.47), (-0.17, 0.44), (-0.37, 0.36)):
            hand = melt(hand, union(bone(p, (x, top - 0.05, 0.02), (x, top, 0.24), 0.12), bone(p, (x, top, 0.24), (x, 0.06, 0.27), 0.115)), 0.03)
        return hand

    z = 0.15
    joints = [(0.02, -0.3, z), (0.3, 0.38, z), (0.31, 0.75, z), (0.315, 1.03, z), (0.32, 1.3, z), (0.34, -0.22, z), (0.66, -0.02, 0.24), (0.9, 0, 0.24), (1.12, 0.02, 0.22)]
    at, out = [v.at(*j) for j in joints], ""
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8)):
        out += '<path class="o" d="M{:.1f} {:.1f}L{:.1f} {:.1f}" stroke="{}" stroke-width="4.5"/>'.format(*at[a], *at[b], c[4])
    out += "".join(f'<circle class="m" style="animation-delay:{1.4 + 0.09 * i:.2f}s" cx="{x:.1f}" cy="{y:.1f}" r="8" fill="{c[4]}"/>' for i, (x, y) in enumerate(at))
    return "", lines(*v.look(shape), True, 0.06), out, beat("m", "0%{opacity:0;transform:scale(0)}8%,90%{opacity:1;transform:none}" + GONE) + beat("o", "0%,16%{opacity:0}24%,90%{opacity:1}" + GONE)


def cognivue(c):
    y, x = np.mgrid[0:ART, 0:WIDE]
    x, y = (x - 207) / 118, (112 - y) / 118

    def eye(open_):
        edge = np.clip(1 - (x / 1.05) ** 2, 0, 1)
        top, low = (0.52 * edge**0.8, -0.34 * edge) if open_ else (-0.3 * edge, -0.34 * edge)
        ball = (y < top) & (y > low) & (np.abs(x) < 1.05)
        near = np.where(ball, 0.3 + 0.35 * np.sqrt(np.clip(1.3 - x**2 - y**2, 0, 2)), 0.62 * np.exp(-((x / 1.15) ** 2 + ((y - 0.08) / 0.62) ** 2)))
        gy, gx = np.gradient(soften(near, 3))
        dark = 0.42 + 9 * gx + 13 * gy
        r = np.hypot(x - 0.02, y - 0.06)
        white = 0.06 + 0.5 * ramp(0.16, 0, top - y) + 0.35 * ramp(0.55, 1.05, np.abs(x))
        iris = np.where(r < 0.17, 0.97, 0.55 + 0.35 * ramp(0.28, 0.4, r)) * (1 - 0.95 * (np.hypot(x + 0.1, y - 0.2) < 0.075))
        dark = np.where(ball, np.where(r < 0.4, np.maximum(iris, 0.6 * ramp(0.16, 0, top - y)), white), dark)
        lash = np.exp(-(((y - top) / (0.045 if open_ else 0.06)) ** 2)) * ramp(1.12, 0.95, np.abs(x)) + 0.4 * np.exp(-(((y - low) / 0.03) ** 2)) * ramp(1.05, 0.9, np.abs(x))
        fold = 0.55 * np.exp(-(((y - 0.68 * np.clip(1 - (x / 1.25) ** 2, 0, 1) - (0.04 if open_ else -0.06)) / 0.035) ** 2)) * ramp(1.15, 0.8, np.abs(x))
        dark = np.clip(dark + lash + fold, 0.08, 0.96) * ramp(1.75, 1.15, np.hypot(x, y * 1.55))
        soft = soften(near, 9)
        return engrave(dark, 0, WIDE, lambda u, v: 0.13 * over(soft, u, v))

    shut = f'<g class="s">{drawn(eye(False), c[1], 0, 0.01)}</g>'
    # The six points that are measured: two corners, and two pairs that meet when the eye shuts.
    dots, style = "", ""
    for i, (px, open_, shut_) in enumerate(((-1.05, 0, 0), (-0.42, 0.45, -0.24), (0.42, 0.45, -0.24), (1.05, 0, 0), (-0.42, -0.28, -0.29), (0.42, -0.28, -0.29))):
        cx, cy, move = 207 + px * 118, 112 - open_ * 118, (open_ - shut_) * 118
        dots += f'<circle class="p{i}" cx="{cx:.1f}" cy="{cy:.1f}" r="8" fill="{c[4]}"/>'
        style += beat(f"p{i}", f"0%,24%{{transform:none}}29%,60%{{transform:translateY({move:.0f}px)}}65%,to{{transform:none}}")
    style += beat("e", "0%,25%{opacity:1}28%,61%{opacity:0}64%,to{opacity:1}") + ".s{opacity:0}" + beat("s", "0%,25%{opacity:0}28%,61%{opacity:1}64%,to{opacity:0}")
    return "", eye(True), shut + f'<g class="k">{dots}</g>', style


def opspulse(c):
    v = View(-28, 10, 74, 474, 166, floor=0, wide=FULL)
    belt, half, gate, drum, r, thick = 0.26, 0.36, -0.55, 3.3, 0.86, 0.42
    a, out, in_, high, low = 0.13, 1.08, 0.82, 1.84, 1.56  # the gate: half its depth, and its outer and inner sizes

    def shape(p):
        posts = [box(p, (gate, high / 2, z), (a, high / 2, a), 0.02) for z in (a - out, out - a)]
        stack = [disc(p, (drum, thick * (i + 0.5), 0), r, thick / 2) for i in range(3)]
        track = np.maximum(box(p, (-2.6, belt / 2, 0), (5.6, belt / 2, 0.52), 0.02), p @ v.right - drum * v.right[0] + r)  # up to the stack
        return union(track, *posts, box(p, (gate, (high + low) / 2, 0), (a, (high - low) / 2, out), 0.02), *stack)

    bands = lines(*v.look(shape), False, 0)
    rx, ry, h = r * v.scale, r * v.scale * v.toward[1], thick * v.scale * v.up[1]
    x, top = v.at(drum, 3 * thick, 0)

    def wall(y, h):
        return f"M{x - rx:.1f} {y:.1f}v{h:.1f}a{rx:.1f} {ry:.1f} 0 0 0 {2 * rx:.1f} 0v{-h:.1f}"

    def lid(fill, extra=""):
        return f'<ellipse cx="{x:.1f}" cy="{top:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{fill}" stroke="{c[1]}" stroke-width="2.6" {extra}/>'

    def on_gate(*points):
        return v.path(*[(gate + d, y, z) for d, y, z in points])

    # The front post and the stack stand before the belt, and whatever travels on it.
    post = on_gate((-a, 0, in_), (-a, 0, out), (a, 0, out), (a, high, out), (a, high, in_), (-a, high, in_))
    hole = f'<clipPath id="in"><path clip-rule="evenodd" d="M0 0H{FULL}V{ART}H0z{post}{wall(top, 3 * h)}a{rx:.1f} {ry:.1f} 0 0 0 {-2 * rx:.1f} 0z"/></clipPath>'
    hole += f'<clipPath id="gap"><path d="{on_gate((0, belt, -in_), (0, belt, in_), (0, low, in_), (0, low, -in_))}"/></clipPath>'
    rims = "".join(edge(wall(top + i * h, h), c[1]) for i in range(3)) + lid("none", 'class="k"')
    rims += '<g clip-path="url(#in)">' + "".join(edge(v.path((-8, y, z), (drum, y, z))[:-1], c[1], 2.2) for y, z in ((0, 0.52), (belt, 0.52), (belt, -0.52))) + "</g>"
    frame = on_gate((-a, 0.36, -out), (-a, high, -out), (-a, high, out), (-a, 0, out), (-a, 0, in_), (-a, low, in_), (-a, low, -in_), (-a, 0.36, -in_))[:-1]
    frame += on_gate((-a, high, -out), (a, high, -out), (a, high, out), (a, 0, out), (-a, 0, out))[:-1] + on_gate((-a, high, out), (a, high, out))[:-1]
    rims += edge(frame, c[1], 2.2)
    # What was checked arrives in the stack: its upper layer fills.
    new = f'<g class="n"><path d="{wall(top, h)}" fill="{c[4]}" stroke="{c[1]}" stroke-width="2.6"/>{lid(c[4])}</g>'

    def block(name, face, side, line, mark=""):
        n, y, up = half, belt, belt + 2 * half
        faces = [((-n, y, n), (n, y, n), (n, up, n), (-n, up, n)), ((-n, up, n), (n, up, n), (n, up, -n), (-n, up, -n)), ((-n, y, n), (-n, up, n), (-n, up, -n), (-n, y, -n))]
        body = "".join(f'<path d="{v.path(*f)}" fill="{fill}"/>' for f, fill in zip(faces, (face, face, side)))
        return f'<g class="{name}" stroke="{line}" stroke-width="2.6" stroke-linejoin="round">{body}{mark}</g>'

    def to(x):  # along the belt
        (ax, ay), (bx, by) = v.at(0, 0, 0), v.at(x, 0, 0)
        return f"transform:translate({bx - ax:.1f}px,{by - ay:.1f}px)"

    b, m = 0.17, belt + half
    cross = "".join(f'<path d="{v.path((-b, m - s, half), (b, m + s, half))[:-1]}" stroke-width="7" stroke-linecap="round"/>' for s in (b, -b))
    bar = f'<g clip-path="url(#gap)"><path class="g" d="{on_gate((0, belt, -in_), (0, belt, in_), (0, low, in_), (0, low, -in_))}" fill="{c[4]}" stroke="{c[1]}" stroke-width="5"/></g>'
    away, stop, even = to(-8.3), gate - half - 0.3, "animation-timing-function:linear"
    # Two good ones go through. Then the gate shuts, and the bad one bumps into it.
    style = beat("q", f"0%{{{away};{even}}}30%,to{{{to(drum)}}}", to(drum) + ";") + beat("r", f"0%,12%{{{away};{even}}}42%,to{{{to(drum)}}}", to(drum) + ";")
    style += beat("w", f"0%,27%{{opacity:1;{away};{even}}}53%,57%,90%{{opacity:1;{to(stop)}}}55%{{{to(stop - 0.16)}}}95%,to{{opacity:0;{to(stop)}}}", to(stop) + ";")
    style += beat("g", "0%,40%{transform:translateY(-110px)}47%,90%{transform:none}96%,to{transform:translateY(-110px)}")
    style += beat("n", "0%,29%{opacity:0;transform:translateY(-14px)}37%,90%{opacity:1;transform:none}" + GONE)
    good = block("q", c[4], c[1], c[1]) + block("r", c[4], c[1], c[1])
    return "", bands, hole + rims + new + f'<g clip-path="url(#in)">{good}</g>' + bar + block("w", c[1], c[1], c[0], cross), style


# In pairs, as they stand in the README. The gap between two tiles is part of the pictures, so that nothing but the width decides it.
TILES = [
    (finch, "signal", "Finch Reward", "Turns invoices into points"),
    (tickets, "pale", "Ticket Management", "Turns email into tickets"),
    (medibook, "blush", "Medibook", "Never books a time twice"),
    (tapito, "deep", "Tapito", "80+ new screens in React"),
    (linguoscope, "deep", "Linguoscope", "Reads hand signs aloud"),
    (cognivue, "pale", "Cognivue", "Sees a driver nod off"),
    (opspulse, "signal", "OpsPulse", "Killed 100 times, and not one order lost"),
]

if __name__ == "__main__":
    for i, (make, ground, name, what) in enumerate(TILES):
        if sys.argv[1:] and make.__name__ not in sys.argv[1:]:
            continue
        c = GROUNDS[ground]
        behind, bands, front, style = make(c)
        wide, gap = (FULL, 0) if make is opspulse else (WIDE, 8)
        body = f'<g transform="translate({i % 2 * gap} 0)"><clipPath id="t"><rect width="{wide}" height="{HIGH}" rx="16"/></clipPath><g clip-path="url(#t)"><rect width="{wide}" height="{HIGH}" fill="{c[0]}"/>{behind}<g class="e">{drawn(bands, c[1], 0.1, 1.5)}</g>{front}</g>'
        body += text(name, 26, 266, 38, c[2]) + text(what, 26, 302, 28, c[3]) + "</g>"
        save(make.__name__, HIGH + 8, WIPE + EDGES + style, body, wide + gap)
