"""A dead tree twisted out of three stems, taller than the houses, hung with cages. All but one of them are empty, and
the lowest is open and has a step in front of it. In the hollow of the trunk somebody kept the keys, and a light."""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../.."), os.path.join(HERE, "../../monuments")]
from kit import Design, slab, stairs
from sculpt import carve, curve, egg, minus, union

d = Design("gibbet_tree", "Gibbet tree", type="park", size=13, monument=True, world="nether")
rnd = d.random
CHAIN = "iron_chain[axis=y]"
M = 6.5


def way(angle, r, y, wide=1.0):
    """A point r blocks from the middle; angle 0 is east, 90 south."""
    a = math.radians(angle)
    return M + r * math.cos(a) * wide, y, M + r * math.sin(a)


# ---- The ground: a round bed of soul soil inside a kerb
for x in range(13):
    for z in range(13):
        far = math.hypot(x - 6, z - 6)
        d.set(x, 0, z, "soul_soil" if far < 4.7 else "trim" if far < 5.8 else "paving_2" if far < 6.8 else "paving")

# ---- The tree
stems = []
for start, turn in ((90, 215), (210, 235), (330, 200)):                 # Three stems wound round each other
    pts, thick = [], []
    for i in range(8):
        t = i / 7
        r = 1.5 * (1 - t) ** 2.2 + 0.95 - 0.3 * t
        pts.append(way(start + turn * t, r, -0.5 + 13.5 * t))
        thick.append(1.05 - 0.35 * t)
    stems.append(curve(pts, thick, 5))
roots = [curve([way(a, 1.6, 1.8), way(a + 9, 3.2, 1.0), way(a + 26, 4.6, 0.7), way(a + 34, 5.9, -0.5)], [1.0, 0.8, 0.55, 0.3], 5)
         for a in (20, 62, 128, 170, 232, 290)]
BOUGHS = [
    ([(6.9, 11, 6.4), (9.0, 14.2, 5.0), (11.0, 16.6, 3.2), (11.4, 17.6, 1.8), (10.6, 18.6, 0.7)], [1.1, 0.9, 0.65, 0.52, 0.35]),          # North-east
    ([(6.2, 10, 6.9), (3.9, 11.4, 8.8), (2.4, 12.6, 10.6), (1.2, 12.3, 11.6), (0.5, 10.9, 11.4)], [1.1, 0.85, 0.7, 0.52, 0.35]),          # South-west, the lowest
    ([(6.4, 12.4, 6.2), (4.2, 16.0, 4.6), (2.4, 19.0, 3.0), (1.6, 19.4, 1.8), (0.7, 18.3, 1.0)], [1.0, 0.85, 0.65, 0.52, 0.35]),          # North-west
    ([(6.8, 12.8, 6.8), (8.8, 15.6, 8.6), (10.4, 19.2, 10.2), (11.6, 20.0, 11.2), (12.3, 19.0, 11.9)], [1.0, 0.8, 0.6, 0.52, 0.35]),      # South-east
    ([(6.4, 12.6, 6.4), (6.9, 16.6, 7.2), (5.9, 20.0, 6.0), (7.2, 22.8, 5.2), (6.4, 25.6, 6.4)], [1.0, 0.8, 0.6, 0.52, 0.35]),          # The top
]
TWIGS = [
    ([(9.4, 14.8, 4.6), (9.8, 17.6, 5.6), (11.4, 19.8, 6.2), (11.0, 21.6, 7.0)], [0.65, 0.55, 0.5, 0.3]),
    ([(4.0, 16.2, 4.4), (4.0, 18.8, 6.4), (2.2, 20.6, 7.4), (2.6, 22.2, 8.2)], [0.65, 0.55, 0.5, 0.3]),
    ([(3.6, 11.6, 9.0), (2.2, 13.6, 7.6), (0.9, 15.4, 7.4)], [0.6, 0.52, 0.3]),
    ([(6.5, 19.2, 6.4), (8.4, 20.8, 4.2), (8.0, 22.6, 2.8)], [0.6, 0.5, 0.3]),
    ([(8.6, 15.4, 8.4), (7.2, 17.6, 10.6), (7.4, 19.4, 11.8)], [0.6, 0.52, 0.3]),
]
hole = egg((M, 2.6, 8.6), (0.9, 1.9, 2.2))
old, pale = union(*stems[:2], *roots, *(curve(p, r, 5) for p, r in BOUGHS + TWIGS)), stems[2]
carve(d, [(minus(old, hole), "trim"), (minus(pale, hole), "roof")], 1, 24, bias=0.42)

# ---- The hollow, which looks like something else from afar
d.clear(6, 1, 7, 6, 3, 9)
d.loot(6, 1, 7, "treasure", "south")
d.set(6, 3, 7, "soul_lantern[hanging=true]")
d.set(6, 4, 7, "trim")
for x in (5, 7):
    d.set(x, 1, 7, "trim"), d.set(x, 2, 7, "trim")
d.box(5, 1, 6, 7, 3, 6, "trim")
for x in (5, 7):                                                        # Something still smoulders behind the eyes
    z = max(z for z in range(4, 10) if d.get(x, 6, z))
    d.set(x, 6, z, "shroomlight"), d.set(x, 7, z, "trim")
    d.set(x, 7, z + 1, stairs("trim", "north", top=True))


# ---- The cages
def cage(x, y, z, inside=None, tall=2, open_to=None):
    """Three blocks wide, its floor on layer y, hanging from whatever is above."""
    top = y + tall + 1
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            d.set(x + dx, y, z + dz, slab("trim", top=True))
            d.set(x + dx, top, z + dz, "trim" if not (dx or dz) else slab("trim") if not (dx and dz) else None)
            if dx or dz:
                d.box(x + dx, y + 1, z + dz, x + dx, top - 1, z + dz, "iron_bars")
    d.clear(x, y + 1, z, x, top - 1, z)
    if open_to:
        d.clear(x + open_to[0], y + 1, z + open_to[1], x + open_to[0], top - 1, z + open_to[1])
    if inside:
        d.set(x, y + 1, z, inside)
    hang(x, top + 1, z)


def hang(x, y, z, end=None):
    """A chain upwards from here until it meets the tree. With `end`, whatever hangs on its lowest link."""
    found = next(up for up in range(y + 1, 25) if d.get(x, up, z))
    if end:
        d.set(x, y, z, end)
        y += 1
    d.box(x, y, z, x, found - 1, z, CHAIN)


cage(2, 1, 10, open_to=(1, 0))                                          # The open one, close to the ground, with its step
d.set(4, 1, 10, slab("wood"))
cage(11, 7, 2, "skeleton_skull[rotation=6]", tall=1)
cage(10, 10, 10, tall=3)
d.set(10, 13, 10, "soul_lantern[hanging=true]")
LANTERN = "soul_lantern[hanging=true]"
for x, y, z in ((1, 11, 2), (3, 7, 3), (10, 14, 5), (7, 14, 10), (2, 16, 7), (4, 6, 9)):
    hang(x, y, z, LANTERN)
d.save()
