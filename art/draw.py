"""Draws the banner, once for light and once for dark.

python art/draw.py path/to/portrait.webp      (needs: pip install fonttools brotli pillow numpy)
"""
import sys

import numpy as np
from PIL import Image, ImageFilter

from engraving import WIPE, drawn, engrave, ramp
from kit import OUT, SIGNAL, THEMES, letters, save, text

CROP = (100, 20, 640, 560)  # head and shoulders, in the 720 x 851 photo


def round_the_face(u, v):
    return 0.113 * np.exp(-((u - 0.463) ** 2 / 0.098 + (v - 0.574) ** 2 / 0.178))


def tones(photo, dark):
    """How thick a line is at every pixel, 0 to 1: thick in the shadows, or in the light when the ground is dark."""
    img = Image.open(photo).convert("RGBA")
    img = img.crop(CROP)

    def light(blur):
        a = np.asarray(img, float) / 255
        flat = Image.fromarray((np.dstack([a[..., :3] * a[..., 3:], a[..., 3]]) * 255).astype("uint8"), "RGBA")
        a = np.asarray(flat.filter(ImageFilter.GaussianBlur(blur)), float) / 255
        return np.clip(a[..., :3] @ [0.299, 0.587, 0.114] / np.maximum(a[..., 3], 0.02), 0, 1) ** 0.62, a[..., 3]

    (l, alpha), (low, _) = light(1.2), light(11)
    detail = (l - low) * (1.6 - 0.4 * ramp(0.1, 0.4, low))
    v, u = np.mgrid[0 : img.width, 0 : img.width] / img.width
    if dark:
        tone = np.clip(1.12 * l - 0.12 + detail, 0.1, 0.9)
    else:
        tone = np.clip((1.14 - 1.24 * l - detail) * (1 - 0.3 * ramp(0.79, 0.92, v) * (1 - ramp(0.3, 0.5, l))), 0.1, 0.97)
    return tone * alpha * ramp(0, 0.05, u)


def banner(theme, c, photo):
    high, size = 420, 420
    bands = engrave(tones(photo, theme == "dark"), 860 - size, size, round_the_face)
    style, body = "", f'<rect width="860" height="{high}" rx="16" fill="{c["ground"]}"/>'

    start, takes = 0.5, 4.8
    body += f'<clipPath id="panel"><rect width="860" height="{high}" rx="16"/></clipPath><g clip-path="url(#panel)">{drawn(bands, c["line"], start, takes)}</g>'
    style += WIPE

    # The name rises out of its own line.
    for row, (word, y) in enumerate((("Affan", 158), ("Jamal", 282))):
        body += f'<clipPath id="r{row}"><rect y="{y - 122}" width="560" height="{126 if row == 0 else 160}"/></clipPath><g clip-path="url(#r{row})" fill="{c["text"]}">'
        for i, d in enumerate(letters(word, 34, y, 148, -0.035)[0]):
            body += f'<path class="n" style="animation-delay:{0.1 + row * 0.12 + i * 0.05:.2f}s" d="{d}"/>'
        body += "</g>"
    style += f".n{{animation:n .9s {OUT} both}}@keyframes n{{from{{transform:translateY(165px)}}}}"

    body += text("I build backends, APIs", 40, 338, 31, c["text"], 'class="t" ')
    words, stop = letters("and integrations", 40, 376, 31)
    body += f'<path class="t" fill="{c["text"]}" d="{"".join(words)}"/>'
    style += f".t{{animation:t .8s .7s {OUT} both}}@keyframes t{{from{{opacity:0;transform:translateY(14px)}}}}"

    # When the portrait is done, the pen comes over and is the full stop.
    way = np.vstack([w for _, w in bands])
    engraved = np.hypot(*np.diff(way, axis=0).T).sum()
    end, dot = way[-1], (stop + 5, 372.5)
    path = "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in way) + f"C{end[0] - 60:.0f} {end[1] - 150:.0f} {dot[0] + 90:.0f} {dot[1] - 130:.0f} {dot[0]:.1f} {dot[1]}"
    body += '<circle class="pen" r="4.5" fill="%s"/>' % SIGNAL
    curve = [(1 - t) ** 3 * end + 3 * (1 - t) ** 2 * t * (end + [-60, -150]) + 3 * (1 - t) * t * t * np.array([dot[0] + 90, dot[1] - 130]) + t**3 * np.array(dot) for t in np.linspace(0, 1, 60)]
    there = engraved / (engraved + np.hypot(*np.diff(curve, axis=0).T).sum()) * 100
    done = takes / (takes + 0.9) * 100
    style += (
        f'.pen{{offset-path:path("{path}");offset-distance:100%;animation:pen {takes + 0.9}s {start}s both}}'
        f"@keyframes pen{{0%{{offset-distance:0%;animation-timing-function:linear}}{done:.1f}%{{offset-distance:{there:.2f}%;animation-timing-function:cubic-bezier(.5,0,.2,1)}}100%{{offset-distance:100%}}}}"
    )
    save(f"banner-{theme}", high, style, body)


if __name__ == "__main__":
    for theme, c in THEMES.items():
        banner(theme, c, sys.argv[1])
