"""Sets a name in source code: python name/draw.py path/to/opspulse/src/opspulse/sync.py

The letters are solid, and the code runs through them in the colour of the page. Needs: pip install fonttools
"""
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).parent
THEMES = {"light": ("#1f2328", "#ffffff"), "dark": ("#f0f6fc", "#0d1117")}  # GitHub's own colours for text and page
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace"
SIZE, LEAD = 7.6, 7.6  # of the code
SECONDS_A_LINE = 1.6

font = instantiateVariableFont(TTFont(HERE / "schibsted-grotesk.ttf"), {"wght": 900})
glyphs, names = font.getGlyphSet(), font.getBestCmap()


def outline(word, width, top, tight=-0.02):
    """The word exactly as wide as the picture, measured from ink to ink. Returns its shape and its lower edge."""
    em, x, placed = font["head"].unitsPerEm, 0, []
    for char in word:
        placed.append((names[ord(char)], x))
        x += glyphs[names[ord(char)]].width + (tight * em if char != " " else -0.06 * em)
    edges = []
    for name, at in placed:
        pen = BoundsPen(glyphs)
        glyphs[name].draw(pen)
        if pen.bounds:
            edges.append((at + pen.bounds[0], pen.bounds[1], at + pen.bounds[2], pen.bounds[3]))
    left, low, right, high = min(e[0] for e in edges), min(e[1] for e in edges), max(e[2] for e in edges), max(e[3] for e in edges)
    scale = width / (right - left)
    pen = SVGPathPen(glyphs, ntos=lambda n: f"{n:.1f}".removesuffix(".0"))
    for name, at in placed:
        glyphs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, (at - left) * scale, top + high * scale)))
    return pen.getCommands(), top + (high - low) * scale


def draw(name, words, width, code):
    shape, bottom = "", 0
    for i, word in enumerate(words):
        part, bottom = outline(word, width, bottom + (width * 0.045 if i else 0))
        shape += part
    height = round(bottom + 1)
    long = round(width / (SIZE * 0.55))
    count = min(len(code) // long, 60)
    lines = [code[i * long:(i + 1) * long] for i in range(count)]
    text = "".join(f'<text y="{(i + 1) * LEAD:.1f}" textLength="{width}" lengthAdjust="spacingAndGlyphs">{escape(line)}</text>' for i, line in enumerate(lines))
    for theme, (ink, page) in THEMES.items():
        (HERE / f"{name}-{theme}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}"><style>'
            f"text{{font:600 {SIZE}px {MONO};fill:{page};fill-opacity:.4;white-space:pre}}"
            f".run{{animation:run {count * SECONDS_A_LINE:.0f}s linear infinite}}@keyframes run{{to{{transform:translateY({-count * LEAD:.1f}px)}}}}"
            f"@media(prefers-reduced-motion:reduce){{.run{{animation:none}}}}</style>"
            f'<clipPath id="n"><path d="{shape}"/></clipPath><path d="{shape}" fill="{ink}"/>'
            f'<g clip-path="url(#n)"><g class="run"><g id="c">{text}</g><use href="#c" y="{count * LEAD:.1f}"/></g></g></svg>\n',
            encoding="utf-8",
            newline="\n",
        )


code = re.sub(r"\s+", " ", Path(sys.argv[1]).read_text(encoding="utf-8")).strip() + " "
assert code.isascii(), "only plain characters, so that every line is as long as the next"
draw("wide", ["Affan Jamal"], 846, code)
draw("phone", ["Affan", "Jamal"], 400, code)
