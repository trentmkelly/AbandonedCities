"""The church of the village under the lake. Its weathercock is the only thing the water left alone.

The yard was emptied before the valley was filled, row by row, and nobody filled the holes."""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drowned_kit import *

d = village("drowned_church", "Drowned church", 31)
CX = 15

# ------------------------------------------------------------------------------------------------ The yard, and what was dug there

for z in range(2, 29):
    for x in (0, 30):
        garden_wall(d, [(x, z)])
garden_wall(d, [(x, 0) for x in range(31)] + [(x, 29) for x in range(31) if not 13 <= x <= 17] + [(0, 1), (30, 1)])
d.box(13, 0, 27, 17, 0, 30, "cobbles")
d.box(8, 0, 2, 22, 0, 27, lambda x, y, z: d.get(x, y, z) if (x + z) % 5 else "cobbles")
for x0 in (2, 5, 24, 27):
    for z in range(3, 27, 2):
        if (x0, z) in ((27, 25), (2, 3)):                         # Two that were never used
            continue
        d.box(x0, -2, z, x0 + 1, -2, z, "clay")
        d.box(x0, -1, z, x0 + 1, 0, z, "air")
        for x in range(x0 - 1, x0 + 3):
            for zz in (z - 1, z + 1):
                d.set(x, -1, zz, "dirt")
for x0 in (11, 18):                                               # And two in front of the choir, a little larger
    d.box(x0, -1, 1, x0 + 1, 0, 1, "air")
d.box(13, 1, 29, 13, 3, 29, "wood_beam[axis=y]")                  # The gate in the wall, with its little roof
d.box(17, 1, 29, 17, 3, 29, "wood_beam[axis=y]")
d.box(12, 4, 29, 18, 4, 29, "wood_beam[axis=x]")
for x in range(12, 19):
    d.set(x, 5, 28, stairs("roof", "south"))
    d.set(x, 5, 30, stairs("roof", "north"))
    d.set(x, 5, 29, "wood")
    d.set(x, 6, 29, slab("roof"))
stump(d, 9, 27)
stump(d, 22, 2)
d.set(21, 1, 28, stairs("trim", "north"))                         # A bench of stone
d.set(22, 1, 28, stairs("trim", "north"))

# ------------------------------------------------------------------------------------------------ Nave and choir

ring(d, CX, 8, 0, 0, -1, 5.6, "foundation")
ring(d, CX, 8, 1, 7, 4.5, 5.6, lambda x, y, z: ("foundation" if y < 2 else "wall") if z < 9 else None)
d.box(8, 0, 8, 22, 0, 20, "foundation")
d.walls(9, 1, 8, 21, 8, 20, lambda x, y, z: None if z == 8 and 10 < x < 20 else "foundation" if y < 2 else "wall")
d.box(10, 1, 9, 20, 8, 19, "air")
for x in range(10, 21):                                           # Floor: stone in the aisle, boards where the pews stood, paler than the rest
    for z in range(9, 20):
        d.set(x, 0, z, "paving_2" if abs(x - CX) <= 1 else ("birch_planks" if z % 2 == 0 else "spruce_planks") if z > 9 and abs(x - CX) < 5 else "paving")
ring(d, CX, 8, 0, 0, -1, 4.5, lambda x, y, z: ("polished_diorite" if (x + z) % 2 else "polished_andesite") if z < 9 else None)
for z in (8, 12, 16, 20):                                         # Buttresses
    for x, side in ((8, "east"), (22, "west")):
        d.box(x, 1, z, x, 5, z, "foundation")
        d.set(x, 6, z, stairs("trim", side))
for z in (10, 14, 18):                                            # Pointed windows, two wide. The glass went first
    for side, plane in (("west", 9), ("east", 21)):
        put = face(d, side, plane)
        for a in (z, z + 1) if z < 18 else (z,):
            for y in range(3, 7):
                put(a, y, 0, "air")
            put(a, 2, 1, slab("trim", top=True))
            put(a, 7, 0, "trim")
        put(z - 1, 6, 0, "trim") if z > 10 else None
for a, x, z in ((0, CX, 3), (1, CX - 4, 5), (2, CX + 4, 5)):      # The choir looks out on three sides
    for dx in (-1, 0, 1) if a == 0 else (0,):
        for y in range(3, 7):
            d.set(x + dx, y, z, "air")
            if a:
                d.set(x + (1 if x < CX else -1), y, z - 1, "air")
                d.set(x, y, z + 1, "air")
d.box(CX - 1, 2, 3, CX + 1, 2, 3, "trim")
d.gable_roof(8, 8, 22, 21, 8, ridge="z", gable="wall")
for z in (11, 15, 18):                                            # Trusses, seen from below
    d.box(10, 8, z, 20, 8, z, "wood_beam[axis=x]")
    d.box(CX, 9, z, CX, 13, z, "wood_beam[axis=y]")
    for i in (2, 3):
        d.set(CX - i, 9, z, "wood_fence")
        d.set(CX + i, 9, z, "wood_fence")
# The half cone over the choir
for y in range(8, 14):
    r = 6.3 - (y - 8) * 1.05
    ring(d, CX, 8, y, y, r - 1.3 if y < 13 else -1, r, lambda x, y, z: "roof" if z < 9 else None)
d.box(11, 9, 9, 19, 12, 9, lambda x, y, z: "air" if abs(x - CX) < 12 - y and y < 12 else d.get(x, y, z))
d.box(12, 8, 8, 18, 8, 9, "air")
for x in (10, 20):                                                # The arch before the choir
    d.box(x, 1, 9, x, 7, 9, "trim")
d.box(10, 8, 9, 20, 8, 9, "trim")
d.set(11, 7, 9, stairs("trim", "west", top=True))
d.set(19, 7, 9, stairs("trim", "east", top=True))
d.box(11, 1, 8, 19, 1, 8, lambda x, y, z: slab("trim"))
d.box(12, 1, 5, 18, 1, 7, lambda x, y, z: slab("trim") if math.hypot(x - CX, z - 8) <= 4.5 else None)
d.box(CX - 1, 1, 5, CX + 1, 1, 5, "trim")                         # The altar table, too heavy to move
d.box(CX - 1, 2, 5, CX + 1, 2, 5, slab("trim"))
for x, side in ((11, "east"), (19, "west")):                      # Seats cut from the wall
    d.set(x, 1, 7, stairs("trim", opposite(side)))
# Pulpit and font
d.box(11, 1, 11, 11, 2, 11, "trim")
d.set(11, 1, 12, stairs("trim", "north"))

d.set(12, 2, 11, "trim_wall")
d.set(11, 3, 10, "trim_wall")
d.set(19, 1, 18, "trim")
d.set(19, 2, 18, "cauldron")
d.set(18, 1, 11, "lectern[facing=north]")                         # Somebody was asked to fetch it
# A gallery over the door, and its stair
d.box(10, 5, 17, 20, 5, 19, "wood")
d.box(10, 6, 17, 20, 6, 17, "wood_fence")
for x in (12, 18):
    d.box(x, 1, 17, x, 4, 17, "wood_beam[axis=y]")
for i in range(5):
    d.box(10, 1 + i, 12 + i, 10, 1 + i, 12 + i, stairs("wood", "south"))
    for y in range(2 + i, 6 + i):
        if d.get(10, y, 12 + i) not in (None, "air") and y <= 6:
            d.set(10, y, 12 + i, "air")
d.set(10, 6, 17, "air")
d.box(10, 5, 14, 10, 5, 15, "air")

# ------------------------------------------------------------------------------------------------ The crypt under the choir, swept

d.box(12, -5, 4, 18, -1, 9, "foundation")
d.box(13, -4, 5, 17, -2, 8, "air")
d.box(13, -5, 5, 17, -5, 8, "paving_2")
for x in (13, 17):
    for z in (5, 7):
        d.box(x, -4, z, x, -4, z, slab("trim"))
d.box(14, -1, 7, 16, 0, 8, "air")                                 # Its stone was lifted and not put back
d.box(14, 1, 7, 16, 1, 8, "air")
d.box(12, 1, 6, 12, 1, 7, lambda x, y, z: "paving_2")
for i, y in enumerate((-1, -2, -3, -4)):
    d.set(14 + min(i, 3), y, 8, stairs("trim", "west")) if 14 + i <= 17 else None
    for under in range(-4, y):
        d.set(14 + i, under, 8, "foundation")
d.loot(15, -4, 5, "treasure", "south")

# ------------------------------------------------------------------------------------------------ The tower

T1, T2, S1, S2 = 12, 18, 21, 27
d.box(T1, 0, S1, T2, 0, S2, "foundation")
d.walls(T1, 1, S1, T2, 18, S2, lambda x, y, z: "foundation" if y < 3 else "wall")
d.box(T1 + 1, 1, S1 + 1, T2 - 1, 18, S2 - 1, "air")
stones(d, T1, 3, S1, T2, 17, S2)
for x, z in ((11, 22), (11, 26), (19, 22), (19, 26)):
    d.box(x, 1, z, x, 7, z, "foundation")
    d.set(x, 8, z, stairs("trim", "east" if x < CX else "west"))
for x in (13, 17):
    d.box(x, 1, 28, x, 6, 28, "foundation")
    d.set(x, 7, 28, stairs("trim", "north"))
for y in (8, 13):
    d.walls(T1, y, S1, T2, y, S2, "trim")
d.box(CX - 1, 1, S2, CX + 1, 4, S2, "air")                        # West door in the south, tall enough for a banner
d.set(CX - 1, 4, S2, stairs("trim", "west", top=True))
d.set(CX + 1, 4, S2, stairs("trim", "east", top=True))
d.box(CX - 1, 5, S2, CX + 1, 5, S2, "trim")
d.box(CX - 1, 1, S1 - 1, CX + 1, 4, S1, "air")
d.box(CX - 1, 0, S1 - 1, CX + 1, 0, S2, "paving_2")
d.box(CX - 1, 5, S1, CX + 1, 5, S1, "trim")
d.box(CX - 1, 6, S1 - 1, CX + 1, 8, S1, "air")                    # From the gallery into the tower
for side, plane, a in (("south", S2, CX), ("west", T1, 24), ("east", T2, 24)):
    put = face(d, side, plane)
    for y in range(9, 12):                                        # Slits for the stair
        put(a, y, 0, "air")
    if side == "south":
        for y in range(9, 12):
            for b in (-1, 1):
                put(a + b, y, 0, "trim" if y == 9 else "wall")
for side, plane, m in (("south", S2, CX), ("north", S1, CX), ("west", T1, 24), ("east", T2, 24)):
    put = face(d, side, plane)
    for a in (m - 1, m, m + 1):                                   # The belfry, open on all sides
        for y in range(14, 18 if a == m else 17):
            put(a, y, 0, "air")
        put(a, 13, 1, slab("trim", top=True))
    put(m - 1, 17, 0, "trim")
    put(m + 1, 17, 0, "trim")
    put(m, 14, 0, "trim_wall")
    put(m - 1, 14, 0, "trim_wall")
    put(m + 1, 14, 0, "trim_wall")
d.box(T1 + 1, 5, S1 + 1, T2 - 1, 5, S2 - 1, "wood")
d.box(T1 + 1, 13, S1 + 1, T2 - 1, 13, S2 - 1, "wood")
for y in range(1, 14):
    d.set(13, y, 23, ladder("east"))
d.box(14, 5, 23, 14, 5, 24, "air")
d.box(13, 17, 24, 17, 17, 24, "wood_beam[axis=x]")
d.set(CX, 16, 24, "bell[attachment=ceiling,facing=north]")
d.set(14, 14, 25, "wood_fence")
# The spire
d.box(T1 - 1, 18, S1 - 1, T2 + 1, 18, S2 + 1, lambda x, y, z: slab("trim", top=True) if x in (T1 - 1, T2 + 1) or z in (S1 - 1, S2 + 1) else None)
d.walls(T1, 18, S1, T2, 18, S2, "trim")
for x in (T1, T2):
    for z in (S1, S2):
        d.set(x, 19, z, "trim")
        d.set(x, 20, z, "trim_wall")
for y in range(19, 32):
    r = 3.35 - (y - 19) * 0.235
    ring(d, CX, 24, y, y, r - 1.25 if r > 1.5 else -1, r, "roof")
d.box(CX, 31, 24, CX, 32, 24, "waxed_cut_copper")
for side, (dx, dz) in SIDES.items():                              # Small gables at its foot
    d.set(CX + 3 * dx, 19, 24 + 3 * dz, "roof")
    d.set(CX + 3 * dx, 20, 24 + 3 * dz, slab("roof"))
d.set(CX, 33, 24, "lightning_rod[facing=up]")
d.set(CX, 34, 24, "waxed_copper_block")                           # The weathercock
d.set(CX - 1, 34, 24, "waxed_cut_copper_stairs[facing=west,half=bottom]")
d.set(CX + 1, 34, 24, "waxed_cut_copper_slab[type=top]")
d.set(CX + 1, 35, 24, "waxed_cut_copper_slab[type=bottom]")

finish(d)
