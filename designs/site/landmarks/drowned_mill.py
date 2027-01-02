"""The mill. Its stream was led round it in the last summer, so the wheel stood still and dry when the lake came.

  West    the race, a ditch of stone with the wheel in it, and the wooden trough that fed it from above
  Inside  the gears below, two pairs of stones above, the sack loft under the roof with its hoist over the yard
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drowned_kit import *

d = village("drowned_mill", "Drowned mill", 25)
X1, X2, Z1, Z2 = 10, 20, 6, 18

# ------------------------------------------------------------------------------------------------ The race

d.box(4, -5, 0, 9, 0, 24, "foundation")
d.box(5, -4, 0, 9, 0, 24, "air")
d.box(5, -5, 0, 9, -5, 24, lambda x, y, z: "gravel" if (x * 5 + z * 3) % 7 < 3 else "clay")
d.box(10, -5, 0, 10, 0, 24, "foundation")
d.box(5, -4, 0, 9, -2, 4, lambda x, y, z: "foundation" if y < -z // 2 - 1 else "air")
for z in range(20, 24):                                           # Steps down to the bottom of it
    d.box(5, -4, z, 5, z - 24, z, "foundation")
    d.set(5, z - 24, z, stairs("trim", "south"))
for z in range(0, 25):
    for x in (4, 10):
        if (x == 4 or z < 6 or z > 19) and z not in (21, 22):
            d.set(x, 1, z, "trim_wall" if z % 4 else "trim")
d.box(4, 0, 21, 10, 0, 22, "wood_beam[axis=x]")                   # A bridge of beams

# ------------------------------------------------------------------------------------------------ The house, stone below and timber above

shell(d, X1, Z1, X2, Z2, 5, floor="paving_2")
d.walls(X1, 6, Z1, X2, 11, Z2, "wood")
for x in range(X1, X2 + 1):
    for z in range(Z1, Z2 + 1):
        if (x in (X1, X2) or z in (Z1, Z2)):
            post = x in (X1, X2) and z in (Z1, 10, 14, Z2) or z in (Z1, Z2) and x in (X1, 13, 17, X2)
            for y in range(6, 12):
                if y in (6, 11):
                    d.set(x, y, z, "trim" if y == 6 else "wood_beam[axis=" + ("z" if x in (X1, X2) else "x") + "]")
                elif post:
                    d.set(x, y, z, "wood_beam[axis=y]")
                else:
                    d.set(x, y, z, "wall")
d.gable_roof(X1 - 1, Z1 - 1, X2 + 1, Z2 + 1, 12, ridge="z", gable="wall")
for z in (Z1, Z2):
    d.box(15, 12, z, 15, 17, z, "wood_beam[axis=y]")
    for i in range(1, 6):
        d.box(X1 + i, 11 + i, z, X1 + i, 11 + i, z, "wood_beam[axis=y]")
        d.box(X2 - i, 11 + i, z, X2 - i, 11 + i, z, "wood_beam[axis=y]")
beams(d, 11, 19, 6, 7, 17)
beams(d, 11, 19, 11, 7, 17)

doorway(d, "south", Z2, 12, 13)
d.box(12, 0, 19, 13, 0, 24, "cobbles")
d.box(10, 0, 21, 14, 0, 22, "cobbles")
d.box(14, 0, 19, 19, 0, 23, "cobbles")
opening(d, "south", Z2, 16, 17, 2, 3)
opening(d, "north", Z1, 12, 13, 2, 3)
opening(d, "north", Z1, 17, 18, 2, 3)
opening(d, "east", X2, 8, 9, 2, 3)
opening(d, "east", X2, 14, 15, 2, 3)
for side, plane, a in (("south", Z2, 11), ("south", Z2, 18), ("north", Z1, 11), ("north", Z1, 18), ("east", X2, 11), ("east", X2, 7), ("east", X2, 15), ("west", X1, 15), ("west", X1, 7)):
    opening(d, side, plane, a, a + 1, 8, 9, shutters=side == "south")
opening(d, "north", Z1, 14, 14, 13, 14, shutters=False, sill=False)
opening(d, "north", Z1, 16, 16, 13, 14, shutters=False, sill=False)

# The hoist: a little house that leans out over the yard
d.box(14, 12, Z2, 16, 14, Z2, "air")
d.box(13, 11, 19, 17, 11, 21, "wood")
d.box(14, 11, 20, 16, 11, 20, "air")
d.box(13, 12, 19, 13, 14, 21, "wood")
d.box(17, 12, 19, 17, 14, 21, "wood")
d.box(14, 12, 21, 16, 12, 21, "wood_fence")
for i, x in enumerate((12, 13, 14)):
    d.box(x, 14 + i, 19, x, 14 + i, 22, stairs("roof", "east"))
    d.box(30 - x, 14 + i, 19, 30 - x, 14 + i, 22, stairs("roof", "west"))
d.box(15, 17, 19, 15, 17, 22, slab("roof"))
d.box(15, 15, 17, 15, 15, 21, "wood_beam[axis=z]")
d.box(14, 15, 21, 16, 15, 21, "wood")
d.box(15, 15, 21, 15, 15, 21, "wood_beam[axis=z]")
d.box(15, 9, 20, 15, 14, 20, chain())
for x in (13, 17):
    d.set(x, 10, 19, stairs("wood", "north", top=True))

# ------------------------------------------------------------------------------------------------ The wheel, eleven across

d.box(X1, 1, 7, X1, 10, 17, "foundation")                         # Behind it the wall is stone all the way up, because of the spray
d.box(X1, 6, 7, X1, 6, 17, "trim")
d.box(X1, 8, 16, X1, 9, 17, "air")

AY, AZ = 4, 12
for x in range(6, 9):
    for y in range(AY - 6, AY + 7):
        for z in range(AZ - 6, AZ + 7):
            r = math.hypot(y - AY, z - AZ)
            a = (math.atan2(y - AY, z - AZ) / math.tau * 12) % 1
            if x != 7 and 4.4 < r <= 5.5:
                d.set(x, y, z, "dark_oak_planks")
            elif x == 7 and 3.9 < r <= 5.5 and min(a, 1 - a) * r * math.tau / 12 < 0.5:
                d.set(x, y, z, "spruce_planks")                   # Boards that made the buckets
            elif x == 7 and 3.9 < r <= 4.5:
                d.set(x, y, z, slab("dark_oak", top=y > AY))
for x in (6, 8):
    for y, z in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        d.box(x, AY + y, AZ + z, x, AY + 4 * y, AZ + 4 * z, "stripped_dark_oak_log[axis=" + ("y" if y else "z") + "]")
    for y, z in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        for i in (1, 2, 3):
            d.set(x, AY + i * y, AZ + i * z, "dark_oak_fence")
d.box(4, 1, AZ, 4, 3, AZ, "foundation")                   # The outer bearing stands on the wall of the race
d.set(4, 1, AZ - 1, stairs("trim", "south"))
d.set(4, 1, AZ + 1, stairs("trim", "north"))
d.box(4, AY, AZ, 13, AY, AZ, "wood_log[axis=x]")
d.set(4, AY + 1, AZ, slab("trim"))

# The trough that brought the water over the top
for z in range(0, 11):
    d.box(6, 10, z, 8, 10, z, "wood")
    d.set(5, 10, z, "wood_slab[type=top]")
    d.set(9, 10, z, "wood_slab[type=top]")
    for x in (5, 9):
        d.set(x, 11, z, "wood_trapdoor[facing=" + ("west" if x == 5 else "east") + ",half=bottom,open=true]")
for z in (1, 5):
    for x in (4, 10):
        d.box(x, 1, z, x, 9, z, "wood_beam[axis=y]")
    d.box(4, 9, z, 10, 9, z, "wood_beam[axis=x]")
d.box(6, 11, 9, 8, 11, 9, "wood_trapdoor[facing=north,half=bottom,open=true]")

# ------------------------------------------------------------------------------------------------ Inside: wheels that turn wheels

for y in range(1, 8):                                             # The pit wheel
    for z in range(8, 17):
        r = math.hypot(y - AY, z - AZ)
        if r <= 3.7 and (r > 2.4 or z == AZ or y == AY):
            d.set(12, y, z, "wood" if r > 2.4 else "wood_beam[axis=y]")
d.box(12, 6, 8, 12, 6, 16, "wood")
d.set(12, AY, AZ, "wood_log[axis=x]")
d.box(15, 1, AZ, 15, 10, AZ, "wood_log[axis=y]")                  # The upright shaft, with its crown and its great spur wheel
d.set(15, 1, AZ, "trim")
for x in range(12, 19):
    for z in range(9, 16):
        r = math.hypot(x - 15, z - AZ)
        if 0 < r <= 1.5:
            d.set(x, 4, z, "wood")
        if 1.5 < r <= 2.5 and x > 12:
            d.set(x, 5, z, slab("wood"))
d.box(13, AY, AZ, 13, AY, AZ, "wood_log[axis=x]")
d.clear(12, 7, 8, 12, 8, 16)

for z in (9, 15):                                                 # Two pairs of stones
    for x in range(14, 18):
        for zz in range(z - 1, z + 2):
            r = math.hypot(x - 15, zz - z)
            if r <= 1.5:
                round_off = r > 1.1
                d.set(x, 7, zz, slab("smooth_stone") if round_off else "smooth_stone")
                d.set(x, 8, zz, None if round_off else slab("smooth_stone"))
    d.set(15, 8, z, "chiseled_stone_bricks")
    for a in (-1, 1):
        d.set(15 + a, 9, z, "wood_fence")
    d.set(15, 9, z, "hopper[facing=down,enabled=true]")
    d.set(15, 10, z, "composter")

d.flight(18, 1, 16, "north", 6, width=2, material="wood", under=None)
for z in range(11, 17):
    d.set(17, 7, z, "wood_fence")
d.flight(11, 7, 9, "south", 5, width=1, material="wood", under=None)
d.box(11, 14, 9, 11, 14, 13, stairs("roof", "east"))              # The stair cut a hole in the roof
for z in range(9, 14):
    d.set(12, 12, z, "wood_fence")
d.set(11, 12, 8, "wood_fence")
d.box(14, 11, 16, 16, 11, 16, "wood_trapdoor[facing=north,half=top,open=false]")
for x, z in ((18, 8), (18, 9), (17, 8)):                          # Bins for the grain, empty to the boards
    d.set(x, 12, z, "composter")
d.loot(19, 7, 8, "tools", "west")
d.set(11, 1, 7, "cauldron")

# ------------------------------------------------------------------------------------------------ The yard

for y in range(1, 4):                                             # Old stones against the wall
    for z in range(10, 13):
        if math.hypot(y - 2, z - 11) <= 1.5:
            d.set(21, y, z, "smooth_stone" if (y, z) != (2, 11) else "chiseled_stone_bricks")
stump(d, 23, 3)
stump(d, 2, 5)
stump(d, 2, 16)
garden_wall(d, [(24, z) for z in range(0, 25)] + [(x, 24) for x in range(20, 24)] + [(x, 0) for x in range(12, 24)])
d.set(21, 1, 16, stairs("trim", "west"))
d.set(21, 1, 17, stairs("trim", "west"))
finish(d)
