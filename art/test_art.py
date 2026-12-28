"""python art/test_art.py"""
import re

import numpy as np

from draw import round_the_face
from engraving import COS, LINES, SIN, engrave, height
from tiles import View, box

# A line stays on its own number all the way across, so lines never cross.
u = np.linspace(0, 1, 50)
for line, count in ((0, LINES), (40, LINES), (100, LINES), (100, 2 * LINES)):
    v = height(line, u, round_the_face, count)
    assert np.allclose((v * COS - u * SIN + round_the_face(u, v)) * count, line, atol=0.04)

# An empty picture has no lines. A full one has them inside the picture only, and the pen turns round at every band.
assert engrave(np.zeros((90, 90)), 0, 100, round_the_face) == []
bands = engrave(np.full((90, 90), 0.5), 0, 100, round_the_face)
starts = np.array([[int(n) for n in m] for d, _ in bands for m in re.findall(r"M(-?\d+) (-?\d+)", d)])
assert starts.min() >= -10 and starts.max() <= 1010
assert all((way[0][0] < way[-1][0]) == (i % 2 == 0) for i, (_, way) in enumerate(bands) if len(way) > 1)

# The camera sees a box where `at` says it is, so the flat shapes land on the engraved ones.
view = View(0, 0, 50, 200, 100)
hit = view.look(lambda p: box(p, (1, 0, 0), (0.5, 0.5, 0.5)))[2]
rows, columns = np.nonzero(hit)
assert view.at(1, 0, 0) == (250, 100)
assert abs(columns.mean() + 0.5 - 250) < 1 and abs(rows.mean() + 0.5 - 100) < 1 and abs(len(rows) - 2500) < 120

print("ok")
