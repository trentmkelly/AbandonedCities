"""A lighthouse for whoever comes from below."""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../.."), os.path.join(HERE, "../landmarks")]
from kit import Design, SIDES, log, opposite, slab, stairs
from rimwork import *

S = 11
LX, LZ = 4, 5                                   # Under the lens
d = Design("far_lamp", "Lamp that looks down", type="islet", size=S, monument=True, world="end")
CELLS = [(x, z) for x in range(S) for z in range(S)]
for x, z in CELLS:
    r = math.hypot(x - LX, z - LZ)
    d.set(x, 0, z, "trim" if r < 2.6 else "paving" if r < 3.6 else "paving_2" if r < 4.6 else "grass")
d.box(4, 0, 9, 6, 0, 10, "paving")
# ---- A shaft through the island, for the light
for x, z in CELLS:
    r = math.hypot(x - LX, z - LZ)
    if r < 1.6:
        d.box(x, -20, z, x, 0, z, "air")
    elif r < 2.6:
        d.box(x, -20, z, x, -1, z, lambda x, y, z: "accent" if y % 4 == 0 else "trim")
        d.set(x, 1, z, "trim_wall")
for x, z in ((2, 3), (6, 3), (2, 7), (6, 7)):
    d.set(x, 1, z, "trim")
    d.set(x, 2, z, slab("roof"))
# ---- The stem: as thin as it can be, and bent like a stalk with a flower on it
for x, z, side in ((8, 5, "east"), (10, 5, "west"), (9, 4, "south"), (9, 6, "north")):
    d.set(x, 1, z, "trim")
    d.set(x, 2, z, stairs("trim", side))
for x, z, side in ((7, 5, "east"), (9, 3, "south"), (9, 7, "north"), (8, 4, "south"), (10, 4, "south"), (8, 6, "north"), (10, 6, "north")):
    d.set(x, 1, z, stairs("trim", side))
d.box(9, 1, LZ, 9, 12, LZ, lambda x, y, z: "trim" if y < 3 or y == 9 else "accent")
for x, y, block in ((8, 12, stairs("trim", "east", top=True)), (9, 13, stairs("trim", "west")), (8, 13, "accent"), (7, 13, stairs("trim", "east", top=True)),
                    (8, 14, stairs("trim", "west")), (7, 14, "accent"), (6, 14, "accent"), (5, 14, "accent"), (4, 14, "trim"), (4, 13, "accent"), (5, 13, stairs("trim", "west", top=True)),
                    (3, 14, stairs("roof", "east", top=True)), (2, 14, slab("roof", top=True)), (2, 15, "end_rod[facing=up]"), (7, 15, slab("trim")), (6, 15, slab("trim")), (5, 15, slab("trim")),
                    (8, 9, stairs("trim", "east", top=True)), (10, 9, stairs("trim", "west", top=True))):
    d.set(x, y, LZ, block)
# ---- The bell
for y, r in ((12, 1.1), (11, 1.6), (10, 2.3), (9, 3.2)):
    for x, z in CELLS:
        off = math.hypot(x - LX, z - LZ)
        if off <= r:
            above = {12: 0, 11: 1.1, 10: 1.6, 9: 2.3}[y]
            d.set(x, y, z, stairs("roof", opposite(towards(x - LX, z - LZ))) if off > above else "roof")
for x, z in ((LX - 3, LZ), (LX, LZ - 3), (LX, LZ + 3), (LX + 3, LZ)):
    d.set(x, 9, z, "roof")
    d.set(x, 10, z, slab("roof"))
for x, z in CELLS:                              # The lens: light behind glass, coming to a point
    off = math.hypot(x - LX, z - LZ)
    if off <= 2.3:
        d.set(x, 8, z, "lamp" if off < 1.1 else "white_stained_glass" if off < 1.6 else stairs("trim", opposite(towards(x - LX, z - LZ)), top=True))
    if off < 1.6:
        d.set(x, 7, z, "lamp" if off < 1 else "light_blue_stained_glass" if off < 1.1 else "white_stained_glass")
    if off < 1.1:
        d.set(x, 6, z, "white_stained_glass" if off < 1 else "light_blue_stained_glass_pane")
d.set(LX, 5, LZ, "end_rod[facing=down]")
d.set(LX, 14, LZ, "trim")
d.set(LX, 15, LZ, "trim_wall")
d.set(LX, 16, LZ, "end_rod[facing=up]")
# ---- Whoever looked after it: rungs that begin above our heads, a tall seat, a pot of oil
for y in range(3, 9):
    if d.get(9, y, LZ) and d.get(9, y, LZ + 1) is None:
        d.set(9, y, LZ + 1, "ladder[facing=south]")
stool(d, 8, 1, 8)
d.set(9, 1, 8, "barrel[facing=up]")
d.set(9, 2, 8, "honey_block")
d.set(8, 1, 9, "decorated_pot")
d.set(1, 1, 1, "trim")
d.set(1, 2, 1, "clay")
d.set(1, 3, 1, "glass")
d.save()
