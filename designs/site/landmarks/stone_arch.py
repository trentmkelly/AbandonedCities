"""Halfway down the wall of the pit: the diggers laid bare an arch that nobody of theirs had made, put their machines away and took out their brushes.

  North   the bench on layer -10, which goes on to the west and the east
  Middle  the arch in the face of the rock, its western shoulder still buried; a passage of six blocks, and a wall
  South   the bench above, with stairs cut down through the rock in the east
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from depths_kit import *
from kit import Design

d = Design("stone_arch", "Stone arch", size=25, world="site", cliff=(13, 10))
F = -10                                                           # The floor of the bench
M, SPRING = 12, -6                                                # The middle of the arch, and where its curve begins
DARK_STONE, PALE_STONE, NEEDLE = "smooth_basalt", "smooth_quartz", "waxed_copper_block"
STRATA = {0: "stone", -1: "stone", -2: "andesite", -3: "stone", -4: "stone", -5: "tuff", -6: "tuff", -7: "stone", -8: "andesite", -9: "deepslate", -10: "deepslate"}


def rock(x, y, z):
    """Layers that dip a little to the east."""
    n = lumps(x, y, z, 2.2, 3)
    layer = STRATA[max(-10, min(0, y + round((x - 12) / 9 + n - .5)))]
    return "cobblestone" if n > .8 else layer


def around(x, y):
    """How far a place lies from the middle line of the arch."""
    return abs(x - M) if y < SPRING else math.hypot(x - M, y - SPRING)


# ------------------------------------------------------------------------------------------------ The rock and the bench

d.box(0, F, 13, 24, 0, 24, rock)
d.box(0, 0, 13, 24, 0, 24, lambda x, y, z: pick(((.5, "gravel"), (.3, "cobblestone"), (.2, "coarse_dirt")), lumps(x, 0, z, 3, 5) * 1.6 - .3))
d.box(0, F, 0, 24, F, 12, lambda x, y, z: pick(((.5, "gravel"), (.25, "cobblestone"), (.25, "packed_mud")), lumps(x, 0, z, 3, 6) * 1.6 - .3))
for x in range(25):                                               # The face is not flat: shelves, and what fell from them
    for y in range(F + 1, 1):
        n = lumps(x, y * 1.3, 0, 2.6, 9)
        if n < .36:
            d.set(x, y, 13, "air")
    if (x < 4 or x > 23) and lumps(x, 0, 0, 2, 12) > .45:
        d.set(x, F + 1, 12, "cobblestone" if x % 2 else "andesite")
# The bay they dug by hand, two deep. It follows the stone, and they had not come to the end of it in the west
for x in range(4, 21):
    for y in range(F + 1, 1):
        west = 7.2 + max(0, y + 7) * .42 + (lumps(x, y, 1, 2, 14) - .5) * 2
        east = 19.4 + (lumps(x, y, 2, 2, 15) - .5) * 1.6
        if west < x < east:
            d.box(x, y, 13, x, y, 14, "air")
        elif x <= west and x > 4:
            d.set(x, y, 14, rock(x, y, 14)), d.set(x, y, 13, rock(x, y, 13) if lumps(x, y, 3, 2, 16) > .42 or y < -7 and x < 7 else "air")

# ------------------------------------------------------------------------------------------------ The arch

for x in range(M - 7, M + 8):
    for y in range(F + 1, 2):
        r = around(x, y)
        if 2.6 < r <= 6.5:
            ring = int(r - 2.5)                                   # Dark, pale, dark, pale: one within another
            for z in range(15, 18):
                d.set(x, y, z, PALE_STONE if ring % 2 else DARK_STONE)
            if ring % 2 == 0 and d.get(x, y, 14) == "air":
                d.set(x, y, 14, DARK_STONE)
# The needle, through all of them and a little above: a groove of dark stone, and a slim rod standing in it
for y in range(SPRING + 3, 2):
    d.set(M, y, 15, DARK_STONE if y < 1 else NEEDLE)
    d.set(M, y, 14, "lightning_rod[facing=up]")
d.set(M, SPRING + 3, 14, NEEDLE), d.set(M, 2, 15, "lightning_rod[facing=up]"), d.set(M, 1, 14, None), d.clear(M, 1, 14, M, 1, 14)

# The passage: ribs of pale stone, a floor without a joint, and no dust on it
for z in range(15, 25):
    for x in range(M - 4, M + 5):
        for y in range(F, SPRING + 5):
            r = around(x, y)
            rib = z % 2 == 1
            if z >= 17 and r > 2.6 and y > F and r < 4.2:
                d.set(x, y, z, PALE_STONE if r < 3.6 and not rib else DARK_STONE)
            if r <= 2.6 and y > F:
                d.set(x, y, z, "air" if z <= 22 else DARK_STONE)
    d.box(M - 2, F, z, M + 2, F, z, PALE_STONE), d.box(M, F, z, M, F, z, DARK_STONE)
# The wall at its end: the same rings again, and in the middle of them one line of light
for x in range(M - 3, M + 4):
    for y in range(F + 1, SPRING + 4):
        r = around(x, y)
        if r <= 2.6:
            d.set(x, y, 23, PALE_STONE if 1.4 < r else "polished_tuff" if r > .5 else DARK_STONE)
for y in range(F + 1, SPRING + 2):
    d.set(M, y, 23, "end_rod[facing=up]")
    d.set(M, y, 24, DARK_STONE)
d.box(M - 1, F + 1, 24, M + 1, SPRING + 2, 24, DARK_STONE)

# In front of it the same rings lie in the ground. They had swept a part of them clean
for x in range(3, 22):
    for z in range(6, 16):
        r = math.hypot(x - M, z - 15)
        clean = lumps(x, 0, z, 2.4, 21) + (x - 8) * .05 - max(0, 11 - z) * .1 > .42
        if r <= 2.6:
            d.set(x, F, z, PALE_STONE if x != M else DARK_STONE)
        elif r < 8.5 and clean and d.get(x, F + 1, z) in (None, "air"):
            d.set(x, F, z, DARK_STONE if int(r - 2.5) % 2 == 0 else PALE_STONE if r < 6.5 or int(r - 2.5) % 2 else "calcite")

# ------------------------------------------------------------------------------------------------ The stairs in the east

for i in range(10):
    for x in (21, 22):
        z, y = 13 + i, F + 1 + i
        d.box(x, y + 1, z, x, 0, z, "air") if y < 0 else None
        d.set(x, y, z, stairs("cobblestone", "south"))
        d.set(x, y - 1, z, rock(x, y - 1, z))
    for x in (20, 23):
        if d.get(x, 0, 13 + i) != "air":
            d.set(x, 1, 13 + i, "wood_fence")
d.box(21, F + 1, 12, 22, F + 3, 12, "air")
for x in range(0, 21):                                            # A fence along the edge above, where the edge is
    z = next(z for z in range(13, 20) if d.get(x, 0, z) not in (None, "air")) if x not in range(5, 20) else 17
    if x in range(5, 20):
        z = 15 if x < 8 else 16 if x != M else 17
    while d.get(x, 0, z) in (None, "air"):
        z += 1
    d.set(x, 1, z, "wood_fence")
for (x, z), (x2, z2) in zip([(x, z) for x in range(21) for z in range(13, 19) if d.get(x, 1, z) == "wood_fence"], [(x, z) for x in range(21) for z in range(13, 19) if d.get(x, 1, z) == "wood_fence"][1:]):
    for zz in range(min(z, z2), max(z, z2) + 1):                  # Closes the steps in its line
        if d.get(x2, 1, zz) is None and d.get(x2, 0, zz) not in (None, "air"):
            d.set(x2, 1, zz, "wood_fence")
d.set(23, 1, 23, "wood_fence"), d.set(24, 1, 13, "wood_fence")

# ------------------------------------------------------------------------------------------------ What they left here

# Planks, laid on the ground and never nailed to it
for x in range(0, 25):
    for z in (3, 4):
        d.set(x, F + 1, z, "wood_slab[type=bottom]")
for z in range(5, 13):
    for x in (M - 1, M, M + 1):
        if z < 11 or x != M + 1:
            d.set(x, F + 1, z, "wood_slab[type=bottom]")
# A little fence, its gate open
for x in range(4, 21):
    if abs(x - M) > 1:
        d.set(x, F + 1, 8, "wood_fence")
for z in range(9, 13):
    d.set(4, F + 1, z, "wood_fence"), d.set(20, F + 1, z, "wood_fence")
d.set(M - 1, F + 1, 8, "wood_fence_gate[facing=north,open=true]"), d.set(M + 1, F + 1, 8, "wood_fence_gate[facing=north,open=true]")
# Lamps on stands
for x, z in ((8, 11), (17, 12)):
    d.box(x, F + 1, z, x, F + 2, z, "wood_fence"), d.set(x, F + 3, z, LAMP)
    d.set(x, F + 1, z - 1 if x == 8 else z, "wood_fence")
# The table with the brushes, a stool, and a roof of cloth over them
for x in (16, 17, 18):
    d.set(x, F + 1, 10, "wood_slab[type=top]")
d.set(16, F + 2, 10, "lever[face=floor,facing=north,powered=false]"), d.set(17, F + 2, 10, "lever[face=floor,facing=east,powered=false]"), d.set(18, F + 2, 10, "candle[candles=3,lit=false]")
d.set(17, F + 1, 9, "wood_stairs[facing=north]")
d.set(19, F + 1, 10, "barrel[facing=up]"), d.set(19, F + 2, 10, "flower_pot"), d.loot(19, F + 1, 11, "books", "west")
# Sieve, buckets, and everything that had gone through the sieve
d.set(6, F + 1, 10, "composter[level=5]"), d.set(6, F + 2, 10, "iron_trapdoor[facing=north,half=bottom,open=false]")
d.set(7, F + 1, 9, "cauldron"), d.set(5, F + 1, 9, "water_cauldron[level=2]")
for x, z, h in ((1, 10, 2), (2, 10, 1), (1, 11, 2), (2, 11, 2), (0, 11, 2), (0, 10, 1), (1, 9, 1), (3, 11, 1), (0, 12, 2), (1, 12, 3), (2, 12, 2), (3, 12, 1)):
    d.box(x, F + 1, z, x, F + h, z, "gravel")
d.loot(7, F + 1, 11, "tools", "north")
# A scaffold at the buried shoulder, with a ladder
d.box(4, F + 1, 12, 4, F + 5, 12, "wood_fence"), d.box(7, F + 1, 12, 7, F + 5, 12, "wood_fence")
d.box(4, F + 6, 12, 7, F + 6, 12, "wood_slab[type=top]"), d.box(4, F + 6, 13, 7, F + 6, 13, lambda x, y, z: "wood_slab[type=top]" if d.get(x, y, z) in (None, "air") else None)
d.box(5, F + 1, 12, 5, F + 6, 12, "wood"), d.set(5, F + 1, 11, "air"), d.box(5, F + 1, 11, 5, F + 6, 11, "ladder[facing=north]")
d.set(7, F + 7, 12, "lever[face=floor,facing=west,powered=false]"), d.set(4, F + 7, 12, "cauldron")
# Flowers: one pot by the gate, two before the arch, and more the further one goes in
for x, y, z, flower in ((9, F + 1, 13, "potted_poppy"), (15, F + 1, 13, "potted_oxeye_daisy"), (10, F + 1, 18, "potted_cornflower"), (14, F + 1, 20, "potted_dandelion"),
                        (10, F + 1, 22, "potted_azure_bluet"), (14, F + 1, 22, "potted_lily_of_the_valley"), (11, F + 1, 22, "white_candle[candles=3,lit=false]"), (13, F + 1, 22, "candle[candles=2,lit=false]")):
    d.set(x, y, z, flower)
# Somebody sat in there, close to the wall, and somebody had slept beside it
d.set(13, F + 1, 20, "wood_stairs[facing=north]"), d.set(14, F + 1, 21, None)
d.set(10, F + 1, 20, "brown_carpet"), d.set(10, F + 1, 21, "white_carpet")
d.set(14, F + 1, 17, "lectern[facing=west]")
# Above: a winch on three legs, and boxes
d.set(16, 1, 19, "wood_log[axis=y]"), d.set(18, 1, 19, "wood_log[axis=y]"), d.box(16, 2, 19, 18, 2, 19, "wood_log[axis=x]"), d.set(17, 1, 19, CHAIN), d.set(17, 1, 20, "barrel[facing=up]")
d.set(4, 1, 20, "barrel[facing=up]"), d.set(5, 1, 20, "barrel[facing=north]"), d.set(4, 2, 20, "flower_pot"), d.set(3, 1, 21, "wood_stairs[facing=west]")
for x in (1, 7, 13):                                              # Stakes with orange tops: here the next row of charges would have gone
    d.set(x, 1, 22, "wood_fence"), d.set(x, 2, 22, ORANGE)
d.mark(0, F + 1, 6, "path", "west"), d.mark(24, F + 1, 6, "path", "east")
d.save()
