"""Draws the moving pictures of the profile: python vectors/draw.py

Every picture brings its own dark ground, so it fits GitHub's light and dark theme alike.
"""
from pathlib import Path

HERE = Path(__file__).parent
GROUND, EDGE, INK, QUIET, LIVE, LATER = "#0f1720", "#30363d", "#e6edf3", "#9fadba", "#35c9b3", "#e9c07a"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace"


def save(name, width, height, style, body, corner=14):
    """Without movement (the visitor's own setting) each picture shows its finished state."""
    (HERE / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">'
        f"<style>{style}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"
        f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="{corner}" fill="{GROUND}" stroke="{EDGE}"/>{body}</svg>\n',
        encoding="utf-8",
        newline="\n",
    )


# ---------------------------------------------------------------- the trace: one invoice on its way through the system
STEPS = [  # who, does what, from and until (in hundredths of the way), in the background
    ("SAP", "sends an invoice", 0, 14, False),
    ("FastAPI", "checks it and answers", 12, 32, False),
    ("Redis", "holds the job", 32, 44, True),
    ("Celery", "works out the points", 42, 74, True),
    ("PostgreSQL", "saves them", 64, 84, True),
    ("Celery", "tells the member", 82, 100, True),
]
ANSWER = 32  # where the answer goes back
LOOP, RUN = 10, 60  # seconds, and how many hundredths of them the invoice is on its way


def trace(name, width, left, top, row, bar, place, crossing=True):
    """Without `crossing`, the upright lines only show on the bars, because the words stand between them."""
    long = width - left - 28
    x = lambda t: left + long * t / 100
    when = lambda t: f"{4 + t * (RUN - 4) / 100:.1f}%"
    bottom = top + row * len(STEPS)
    css = [
        f"text{{font:15px {MONO};fill:{QUIET}}}.b{{fill:{INK};font-weight:600}}g,rect,line{{transform-box:fill-box;transform-origin:0 50%}}"
        f".head{{animation:head {LOOP}s linear infinite}}@keyframes head{{0%,4%{{transform:none;opacity:1}}{RUN}%{{transform:translateX({long}px);opacity:1}}{RUN + 3}%,100%{{transform:translateX({long}px);opacity:0}}}}"
        f".back{{animation:back {LOOP}s infinite}}@keyframes back{{0%,{when(ANSWER)}{{opacity:0}}{when(ANSWER + 4)},96%{{opacity:1}}100%{{opacity:0}}}}"
    ]
    body = [f'<text class="b" x="28" y="36">One invoice becomes points</text>']
    for i, (who, what, start, end, later) in enumerate(STEPS):
        y = top + i * row
        css.append(
            f".r{i}{{animation:r{i} {LOOP}s linear infinite}}@keyframes r{i}{{0%,{when(start)}{{transform:scaleX(0)}}{when(end)},100%{{transform:none}}}}"
            f".t{i}{{animation:t{i} {LOOP}s infinite}}@keyframes t{i}{{0%,{when(start)}{{opacity:.4}}{when(start + 3)},96%{{opacity:1}}100%{{opacity:.4}}}}"
        )
        (wx, wy), (sx, sy), by = place(y)
        body += [
            f'<rect x="{left}" y="{by}" width="{long}" height="{bar}" rx="{bar / 2}" fill="#ffffff" opacity=".06"/>',
            f'<g class="t{i}"><text class="b" x="{wx}" y="{wy}">{who}</text><text x="{sx}" y="{sy}">{what}</text></g>',
            f'<rect class="r{i}" x="{x(start):.1f}" y="{by}" width="{long * (end - start) / 100:.1f}" height="{bar}" rx="{bar / 2}" fill="{LATER if later else LIVE}"/>',
        ]
    # The answer leaves here; the rest happens while nobody waits for it.
    a, first = x(ANSWER), place(top)[2] - 4
    cut = "" if crossing else f'stroke-dasharray="{bar + 8} {row - bar - 8}"'
    y1 = top - 8 if crossing else first
    body += [
        f'<g class="back"><line x1="{a:.1f}" x2="{a:.1f}" y1="{y1}" y2="{bottom + 4}" stroke="{LIVE}" stroke-width="1.5" {cut or 'stroke-dasharray="3 4"'}/>'
        f'<text x="{width - 28}" y="36" text-anchor="end" style="fill:{LIVE};font-weight:600">202 Accepted</text></g>',
        f'<text x="{left}" y="{bottom + 24}" style="fill:{LIVE}">answers</text><text x="{a + 10:.1f}" y="{bottom + 24}" style="fill:{LATER}">works in the background</text>',
        f'<line class="head" x1="{left}" x2="{left}" y1="{y1}" y2="{bottom + 4}" stroke="{INK}" stroke-width="2" {cut} opacity="0"/>',
    ]
    save(name, width, bottom + 44, "".join(css), "".join(body))


trace("trace", 860, 380, 64, 34, 12, lambda y: ((28, y + 15), (138, y + 15), y + 4))
trace("trace-phone", 400, 28, 66, 46, 10, lambda y: ((28, y + 12), (134, y + 12), y + 22), crossing=False)


# ---------------------------------------------------------------- a small picture for every project
def icon(name, seconds, frames, body):
    """`frames` holds the movement of every class: when, and what. It starts finished, and the pictures repeat one after the other."""
    begin = next(_begin)
    css = f"*{{transform-box:fill-box}}.i{{fill:none;stroke:{INK};stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}}.a{{stroke:{LIVE}}}.f{{fill:{LIVE}}}.w{{stroke:{LATER}}}"
    for part, (origin, steps) in frames.items():
        css += f".{part}{{transform-origin:{origin};animation:{part} {seconds}s ease-in-out {begin * seconds:.1f}s infinite}}@keyframes {part}{{{steps}}}"
    save(name, 72, 72, css, body, 16)


_begin = iter((-0.85, -0.7, -0.6, -0.8, -0.85, -0.75, -0.65, -0.85))  # how far along each one starts


def comes(at, gone, there="transform:none;opacity:1", until=92):
    return f"0%,{at}%{{{gone}}}{at + 7}%,{until}%{{{there}}}100%{{{gone}}}"


# An invoice is read, and points pile up.
icon("finch", 6, {f"c{i}": ("50% 50%", comes(18 + i * 13, "transform:translateY(-14px);opacity:0")) for i in range(3)}
     | {"scan": ("50% 50%", "0%,6%{transform:none;opacity:0}9%{opacity:1}40%{transform:translateY(25px);opacity:1}45%,100%{transform:translateY(25px);opacity:0}")},
     '<path class="i" d="M14 15h23v40l-3.8-3-3.8 3-3.9-3-3.8 3-3.9-3-3.8 3zM20 24h11M20 32h11M20 40h6"/><path class="i a scan" opacity="0" d="M11 21h29"/>'
     + "".join(f'<ellipse class="c{i} f" cx="51" cy="{51 - i * 8}" rx="9" ry="3.4" stroke="{GROUND}" stroke-width="1"/>' for i in range(3)))

# An email arrives, and a ticket comes out of it.
icon("tickets", 6, {"up": ("50% 100%", comes(18, "transform:translateY(11px)", "transform:none"))},
     f'<path class="i" d="M13 34l23-17 23 17"/><g class="up"><path class="f" d="M22 18h28v8a4 4 0 0 0 0 8v12H22V34a4 4 0 0 0 0-8z"/><path stroke="{GROUND}" stroke-width="2.4" stroke-linecap="round" d="M31 26h12M31 33h8"/></g>'
     f'<path fill="{GROUND}" d="M13 34l23 14 23-14v23H13z"/><path class="i" d="M13 34v23h46V34L36 48z"/>')

# A free time is taken, once.
icon("medibook", 6, {"slot": ("50% 50%", comes(16, "transform:scale(0)", "transform:none")),
                     "tick": ("50% 50%", "0%,28%{stroke-dashoffset:20}40%,92%{stroke-dashoffset:0}100%{stroke-dashoffset:20}")},
     f'<path class="i" d="M14 19h44v38H14zM14 29h44M25 14v9M47 14v9"/><g fill="{QUIET}">'
     + "".join(f'<circle cx="{x}" cy="{y}" r="2"/>' for x, y in ((23, 38), (23, 49), (36, 49), (49, 38), (49, 49)))
     + f'</g><rect class="slot f" x="28.5" y="31.5" width="15" height="13" rx="3.5"/><path class="tick" fill="none" stroke="{GROUND}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="20" d="M32.500 38l2.800 2.800 5-5.300"/>')

# A shop's numbers grow.
icon("tapito", 6, {f"b{i}": ("50% 100%", comes(8 + i * 6, "transform:scaleY(.15)", "transform:none")) for i in range(4)}
     | {"line": ("50% 50%", "0%,38%{stroke-dashoffset:64}58%,92%{stroke-dashoffset:0}100%{stroke-dashoffset:64}")},
     f'<g fill="{QUIET}">' + "".join(f'<rect class="b{i}" x="{15 + i * 11.3:.1f}" y="{57 - h}" width="8" height="{h}" rx="2"/>' for i, h in enumerate((12, 17, 15, 26)))
     + '</g><path class="i a line" stroke-dasharray="60 70" d="M17 36l12-7 11 4 15-16"/>')

# A cable finds its port, and the light goes on.
icon("portholder", 5, {"plug": ("50% 50%", comes(12, "transform:translateY(17px)", "transform:none")),
                       "lamp": ("50% 50%", "0%,21%{opacity:.25}24%{opacity:1}29%{opacity:.25}34%{opacity:1}42%{opacity:.25}47%,92%{opacity:1}100%{opacity:.25}")},
     f'<path class="i" d="M14 13h44v32h-8v6H22v-6h-8z"/><path stroke="{QUIET}" stroke-width="2.4" stroke-linecap="round" d="M25 19v5M32.300 19v5M39.700 19v5M47 19v5"/>'
     '<g class="plug"><path class="f" d="M24 29h24v13h-5v5H29v-5h-5z"/><path class="i a" d="M36 47v24"/></g><circle class="lamp f" cx="60" cy="57" r="3"/>')

# A row is missing on the right. It comes across, and both sides are equal again.
icon("opspulse", 6, {"row": ("50% 50%", "0%,14%{transform:translateX(-26px);opacity:0}20%{transform:translateX(-26px);opacity:1}40%,92%{transform:none;opacity:1}100%{transform:none;opacity:0}")},
     f'<g fill="{INK}">' + "".join(f'<rect x="13" y="{y}" width="20" height="6" rx="3"/>' + (f'<rect x="39" y="{y}" width="20" height="6" rx="3"/>' if y != 39 else f'<rect x="39.800" y="39.800" width="18.400" height="4.400" rx="2.200" fill="none" stroke="{QUIET}" stroke-dasharray="2 3"/>') for y in (17, 28, 39, 50))
     + '</g><rect class="row f" x="39" y="39" width="20" height="6" rx="3"/>')

# The points on a hand are found, one after the other.
FINGERS = [((25, 49), (17, 38)), ((29, 37), (26, 26), (24, 16)), ((36, 35), (36, 23), (36, 12)), ((43, 37), (45, 26), (47, 16)), ((49, 41), (53, 33), (56, 25))]
JOINTS = [(36, 58)] + [p for finger in FINGERS for p in finger]
icon("linguoscope", 6, {f"j{i}": ("50% 50%", comes(6 + i * 3, "transform:scale(0)", "transform:none")) for i in range(len(JOINTS))},
     f'<path class="i" style="stroke:{QUIET}" d="' + "".join("M36 58" + "".join(f"L{x} {y}" for x, y in finger) for finger in FINGERS) + '"/>'
     + "".join(f'<circle class="j{i} f" cx="{x}" cy="{y}" r="3.100"/>' for i, (x, y) in enumerate(JOINTS)))

# The eyes blink, then stay closed, and the alarm sounds.
icon("cognivue", 7, {"eye": ("50% 50%", "0%,12%{transform:none;opacity:1}14%{transform:scaleY(.1);opacity:1}16%,36%{transform:none;opacity:1}40%{transform:scaleY(.1);opacity:1}40.1%,74%{transform:scaleY(.1);opacity:0}74.1%{transform:scaleY(.1);opacity:1}78%,100%{transform:none;opacity:1}"),
                     "lid": ("50% 50%", "0%,40%{opacity:0}40.1%,74%{opacity:1}74.1%,100%{opacity:0}"),
                     "ring": ("50% 100%", "0%,50%{opacity:0}53%{opacity:1}57%{opacity:.2}61%{opacity:1}65%{opacity:.2}69%{opacity:1}76%,100%{opacity:0}")},
     '<g class="eye"><path class="i" d="M12 40Q36 17 60 40Q36 63 12 40z"/><circle class="i a" cx="36" cy="40" r="7.500"/><circle class="f" cx="36" cy="40" r="2.800"/></g><path class="i lid" opacity="0" d="M12 40Q36 50 60 40M22 44.500l-2.500 5M36 46v5.500M50 44.500l2.500 5"/>'
     '<path class="i w ring" d="M36 11v7M20 15l3.500 6M52 15l-3.500 6"/>')
