"""The engraving of the portfolio (src/arm/engraving.ts), as outlines instead of a shader: lines side by side, thick where
it is dark, pushed aside so that they run round a shape. Places are shares of the picture's width."""
import numpy as np

LINES, PER_BAND = 116, 6
COS, SIN = np.cos(0.42), np.sin(0.42)


def ramp(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def height(line, u, push, count=LINES):
    """How far down line number `line` is at `u`. It bends gently, so a few rounds find it."""
    v = np.full_like(u, 0.3)
    for _ in range(12):
        v = (line / count + u * SIN - push(u, v)) / COS
    return v


def engrave(tone, left, size, push, count=LINES):
    """`count` is how many lines go into a square as wide as the picture. One outline for every band of lines, and the way of the pen along the middle of them, there and back."""
    (rows, n), u = tone.shape, np.linspace(0, 1, round(181 * count / LINES))
    bands = []
    for band in range(int(-0.6 * count / PER_BAND), int((COS * rows / n + 0.3) * count / PER_BAND) + 1):
        d, inked = "", []
        for line in range(band * PER_BAND, (band + 1) * PER_BAND):
            v = height(line, u, push, count)
            inside = (v >= 0) & (v < rows / n)
            t = np.where(inside, tone[np.clip(v * n, 0, rows - 1).astype(int), np.clip(u * n, 0, n - 1).astype(int)], 0)
            half = t / 2 / count / COS
            on = np.flatnonzero(np.diff(np.r_[0, t > 0.03, 0].astype(int)))
            for a, b in zip(on[::2], on[1::2]):
                if b - a < 2:
                    continue
                edge = np.r_[np.c_[u, v - half][a:b], np.c_[u, v + half][a:b][::-1]] * size * 10 + [left * 10, 0]
                edge = np.rint(edge).astype(int)
                d += "M{} {}l".format(*edge[0]) + " ".join(f"{x} {y}" for x, y in np.diff(edge, axis=0)) + "z"
                inked += [a, b - 1]
        if d:
            a, b = min(inked), max(inked) + 1
            way = np.c_[u, height((band + 0.5) * PER_BAND, u, push, count)][a:b:5] * size + [left, 0]
            bands.append((d, way[::-1] if len(bands) % 2 else way))
    return bands


WIPE = (
    ".a,.b{animation:a linear both}.b{animation-name:b}@keyframes a{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0)}}"
    "@keyframes b{from{clip-path:inset(0 0 0 100%)}to{clip-path:inset(0)}}"
)


def drawn(bands, color, start, takes):
    """The bands, appearing one after the other at an even speed. Needs the style WIPE."""
    far = np.r_[0, np.cumsum(np.hypot(*np.diff(np.vstack([w for _, w in bands]), axis=0).T))]
    body, at = f'<g transform="scale(.1)" fill="{color}">', 0
    for i, (d, w) in enumerate(bands):
        begin, end = far[at] / far[-1], far[at + len(w) - 1] / far[-1]
        at += len(w)
        body += f'<path class="{"ab"[i % 2]}" style="animation-delay:{start + begin * takes:.2f}s;animation-duration:{(end - begin) * takes:.2f}s" d="{d}"/>'
    return body + "</g>"
