"""Shared by the pictures: colours, and words as outlines, because an image on GitHub cannot load a font."""
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).parent
SIGNAL, DEEP = "#ff4a2e", "#2b0810"
THEMES = {
    "light": {"ground": "#e8eaeb", "text": "#141113", "line": DEEP},
    "dark": {"ground": DEEP, "text": "#ffffff", "line": "#e8d3d2"},
}
OUT = "cubic-bezier(.16,1,.3,1)"

_font = instantiateVariableFont(TTFont(HERE / "host-grotesk.woff2"), {"wght": 500})
_glyphs, _names, _em = _font.getGlyphSet(), _font.getBestCmap(), _font["head"].unitsPerEm


def letters(words, x, y, size, tight=-0.02):
    """The outline of every letter, and where the last one ends."""
    shapes, scale = [], size / _em
    for char in words:
        glyph = _glyphs[_names[ord(char)]]
        pen = SVGPathPen(_glyphs, ntos=lambda n: f"{n:.1f}".removesuffix(".0"))
        glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
        shapes.append(pen.getCommands())
        x += (glyph.width * scale) + size * tight
    return shapes, x


def text(words, x, y, size, fill, extra=""):
    return f'<path fill="{fill}" {extra}d="{"".join(letters(words, x, y, size)[0])}"/>'


def save(name, height, style, body, width=860):
    """Without movement (the visitor's own setting) each picture shows its last frame."""
    (HERE / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">'
        f"<style>{style}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{body}</svg>\n",
        encoding="utf-8",
    )
