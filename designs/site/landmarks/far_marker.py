"""What one sees from the chair: a stone as high as a man on the opposite ridge, with a hole at the height of his eyes. Behind it stands a
chair like the other one, and whoever sits there looks back through the hole.

The hole runs from north to south. The chair is on the south side, so the north side should face the dish.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, slab, stairs

d = Design("far_marker", "Stone on the ridge", size=9, world="site")
rnd = d.random
C = 4
# A low rise, where the rock comes through the grass
for x in range(9):
    for z in range(9):
        r = math.hypot(x - C, (z - 3.6) * .85) + rnd.random() * .4
        d.set(x, 0, z, "grass")
        if r < 3.5:
            d.set(x, 1, z, "tuff" if r > 2.9 and rnd.random() < .35 else "grass")
        if r < 2.1:
            d.set(x, 1, z, "stone"), d.set(x, 2, z, "grass")
# Worn by feet: a way up from the south, and the ground between the chair and the stone
for z in range(0, 9):
    d.set(4, 0, z, "coarse_dirt" if z > 6 else "stone")
d.set(4, 1, 7, slab("tuff")), d.blocks.pop((4, 2, 7), None), d.set(4, 1, 6, "coarse_dirt"), d.set(4, 2, 6, None), d.blocks.pop((4, 2, 6), None)
d.set(4, 2, 5, "coarse_dirt"), d.set(4, 2, 4, "packed_mud"), d.set(4, 2, 3, "packed_mud"), d.set(4, 2, 2, "stone")
d.set(4, 1, 5, "stone"), d.set(4, 1, 1, "stone")
# The stone: one piece once, as high as a man and a half, its western shoulder worn away
Z = 2
for x in (3, 4, 5):
    d.set(x, 1, Z, "stone"), d.set(x, 2, Z, "tuff"), d.set(x, 3, Z, "tuff")
d.set(3, 4, Z, "tuff"), d.set(5, 4, Z, "tuff")
d.set(3, 5, Z, stairs("tuff", "east")), d.set(4, 5, Z, "tuff"), d.set(5, 5, Z, "tuff")
d.set(5, 6, Z, slab("tuff")), d.set(4, 6, Z, slab("tuff"))
d.set(6, 2, Z, "mossy_cobblestone"), d.set(6, 3, Z, stairs("tuff", "west"))
# The chair. Its feet have sunk in
d.set(4, 2, 5, None), d.blocks.pop((4, 2, 5), None)
d.set(4, 1, 5, "coarse_dirt"), d.set(4, 2, 5, stairs("birch", "south"))
d.set(3, 2, 5, slab("tuff")) if d.get(3, 2, 5) is None else None
for x in range(9):
    for z in range(9):
        y = max(y for a, y, c in d.blocks if (a, c) == (x, z))
        if d.get(x, y, z) == "grass" and rnd.random() < .3:
            d.set(x, y + 1, z, "short_grass")
d.save()
