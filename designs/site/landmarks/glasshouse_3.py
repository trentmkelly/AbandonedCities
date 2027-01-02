"""The same unit under water: lily ponds, paddies, breeding tanks, and a pump pit that is connected to the pond.

  Quarters  north-west: the lily pond, a crooked boardwalk and a hut in the middle of it | north-east: paddies with boards across
            south-west: round tanks of glass and a shallow basin with great leaves       | south-east: the pump pit
  Under the crossing a culvert leads from the pump pit to the pond. Half way it has a chamber with air in it.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from glasshouse_kit import *

d = Design("glasshouse_3", "Glasshouse, ponds", type="glasshouse", size=47, world="site")
shell(d, 3, open_vents=0.35, ladders=((35, 14), (11, 32)))
nw, ne, sw, se = quarters(d)
BED = lambda x, y, z: ("clay", "mud", "gravel", "mossy_cobblestone")[int(chance(x, y, z, 6) * 4)]
BOARD, JOIST = slab("spruce"), "spruce_planks"


def pool(x1, z1, x2, z2, depth, shape=None):
    """Water from layer 0 down. `depth(x, z)` says how deep; 0 leaves the floor."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            n = depth(x, z)
            if n <= 0:
                continue
            d.box(x, 1 - n, z, x, 0, z, "water")
            d.set(x, -n, z, BED(x, -n, z))


def growing(x, z, share=0.3):
    """Something in the water here: weeds below, pads on top."""
    low = 0
    while d.get(x, low - 1, z) == "water":
        low -= 1
    c = chance(x, 1, z, 61)
    if d.get(x, 0, z) != "water" or d.get(x, 1, z) is not None:
        return
    if c < share:
        d.set(x, 1, z, "lily_pad")
    elif c > 0.72 and low < 0:
        d.set(x, low, z, "seagrass")


# ---- The lily pond
def pond(x, z):
    edge = min(x - 2, 19 - x, z - 2, 19 - z) + (chance(x // 2, 2, z // 2, 62) - 0.5) * 1.4
    if (x - 2 < 3 or 19 - x < 3) and (z - 2 < 3 or 19 - z < 3):      # Round corners
        edge = 4 - math.hypot(min(x - 5, 0) + max(x - 16, 0), min(z - 5, 0) + max(z - 16, 0))
    return 0 if edge < 0.2 else 1 if edge < 1 else 2 if edge < 2.2 else 3 if edge < 4 else 4


pool(1, 1, 19, 19, pond)
for x, z in ((11, 5), (12, 5), (11, 10), (12, 10), (11, 15), (12, 15)):  # The frames stand in it
    d.box(x, -4, z, x, 0, z, "smooth_stone")
    d.set(x, 1, z, WHITE)
for x in range(1, 20):
    for z in range(1, 20):
        growing(x, z, 0.34)
        if d.get(x, 0, z) == "paving":
            d.set(x, 0, z, "moss_block" if chance(x, 3, z, 63) < 0.7 else "gravel")
            if chance(x, 4, z, 63) < 0.4:
                d.set(x, 1, z, "fern" if chance(x, 5, z) < 0.5 else "blue_orchid" if chance(x, 6, z) < 0.4 else "short_grass")


def boards(path, under=True):
    """A boardwalk two wide along these corners, on posts."""
    for (x1, z1), (x2, z2) in zip(path, path[1:]):
        for x in range(min(x1, x2), max(x1, x2) + 2):
            for z in range(min(z1, z2), max(z1, z2) + 2):
                here = d.get(x, 1, z)
                if here is None or here in ("lily_pad", "fern", "blue_orchid", "short_grass"):
                    d.set(x, 1, z, BOARD)
                if (x + z) % 4 == 0 and d.get(x, 0, z) == "water":
                    y = 0
                    while d.get(x, y, z) == "water":
                        d.set(x, y, z, "spruce_fence")
                        y -= 1


boards([(19, 16), (14, 16), (14, 12), (9, 12), (9, 9)])
boards([(9, 7), (9, 3), (15, 3), (15, 1)])
boards([(9, 7), (4, 7), (4, 2), (2, 2)])
# A hut in the middle: a roof on four posts, cushions, tea
d.box(6, 1, 6, 11, 1, 11, JOIST)
for x in (6, 11):
    for z in (6, 11):
        for y in range(-3, 1):
            if d.get(x, y, z) == "water":
                d.set(x, y, z, "spruce_log[axis=y]")
        d.box(x, 2, z, x, 4, z, "spruce_fence")
d.hip_roof(5, 5, 12, 12, 5, material="spruce", height=2)
d.box(7, 7, 7, 10, 7, 10, slab("spruce"))
d.box(7, 6, 7, 10, 6, 10, "air")
d.box(7, 7, 8, 7, 7, 9, slab("spruce"))
for x, z, b in ((7, 7, "lime_carpet"), (7, 9, "white_carpet"), (9, 10, "lime_carpet"), (8, 8, slab("bamboo", top=True))):
    d.set(x, 2, z, b)
d.set(8, 3, 8, "flower_pot")
d.set(10, 2, 7, "decorated_pot[facing=west]")
d.loot(7, 2, 10, "home", "east")
d.box(8, 5, 8, 9, 5, 8, LAMP)
d.box(8, 6, 8, 9, 6, 8, "spruce_planks")
for z in (9, 10):                                                     # Steps up onto it
    if d.get(12, 1, z) is None:
        d.set(12, 1, z, BOARD)

# ---- Paddies: narrow dikes of mud, water between them, young rice and old
for u in range(2, 20):
    for v in range(2, 20):
        dike = v in (2, 7, 13, 19) or u in (2, 10, 19)
        if u in (11, 12):
            ne.set(u, 0, v, "packed_mud")
        elif dike:
            ne.set(u, 0, v, "packed_mud" if chance(u, 0, v, 64) < 0.6 else "mud")
        else:
            row = (u + (v > 7)) % 2 == 0
            ne.set(u, -1, v, "mud")
            ne.set(u, 0, v, SOIL if row else "water")
            if row:
                age = 7 if v < 7 else 4 if v < 13 else 2
                ne.set(u, 1, v, f"wheat[age={max(0, min(7, age - int(chance(u, 1, v, 65) * 3)))}]" if chance(u, 2, v, 65) > 0.06 else None)
ne.box(14, 1, 8, 14, 1, 12, BOARD)
ne.box(6, 1, 14, 6, 1, 18, BOARD)
ne.box(5, 1, 3, 5, 1, 6, BOARD)
for v in range(3, 19):                                                # Canes along the outer wall
    ne.set(1, 0, v, "mud")
    for y in range(1, 2 + int(chance(1, 1, v, 66) * 4)):
        ne.set(1, y, v, "sugar_cane")
    ne.set(2, 0, v, "water")
    ne.set(2, -1, v, "mud")
    if v % 5 == 0:
        ne.set(2, 1, v, BOARD)
for v in range(8, 13):
    for u in range(3, 10):                                            # This one is ready for planting, with the bundles laid out
        if chance(u, 7, v, 67) < 0.5 and "wheat" in (ne.get(u, 1, v) or ""):
            ne.set(u, 1, v, None)
ne.box(11, 1, 8, 12, 1, 9, "hay_block[axis=x]")
ne.set(11, 2, 8, "hay_block[axis=x]")
ne.set(12, 1, 7, LIME)
ne.loot(12, 1, 17, "tools", "south")
for u in (5, 8, 15):
    sprinklers(ne, u, 2, 19, drop=True)

# ---- Round tanks, with glass sides, one of them with steps to look in
def tank(cx, cz, r, top, plants):
    for x in range(cx - r, cx + r + 1):
        for z in range(cz - r, cz + r + 1):
            n = math.hypot(x - cx, z - cz)
            if n > r + 0.4:
                continue
            if n > r - 0.6:
                d.set(x, 1, z, WHITE)
                d.box(x, 2, z, x, top, z, "glass" if (x + z) % 5 else "lime_stained_glass")
            else:
                d.set(x, 1, z, "sand" if chance(x, 1, z, 68) < 0.6 else "gravel")
                d.box(x, 2, z, x, top, z, "water")
                c = chance(x, 2, z, 68)
                if c < plants:
                    high = 2 + int(chance(x, 3, z, 68) * (top - 2))
                    d.box(x, 2, z, x, high, z, "kelp_plant")
                    d.set(x, high, z, "kelp[age=20]")
                elif c < plants + 0.25:
                    d.set(x, 2, z, "seagrass")
                elif c > 0.93:
                    d.set(x, 2, z, "dead_brain_coral_block")


tank(6, 40, 4, 4, 0.3)
tank(6, 30, 3, 3, 0.15)
d.box(10, 1, 41, 10, 1, 42, stairs("polished_andesite", "west"))      # Steps to the rim, and into it
d.box(11, 1, 41, 11, 1, 42, None)
for z in (41, 42):
    d.set(10, 1, z, slab("spruce", top=True) if z == 42 else stairs("spruce", "north"))
d.set(10, 1, 40, "spruce_planks")
d.set(10, 2, 41, None)
d.set(10, 2, 40, stairs("spruce", "north"))
d.set(10, 1, 39, "spruce_planks")
d.set(10, 2, 39, "spruce_planks")
d.set(10, 3, 39, slab("spruce"))
d.box(10, 1, 38, 10, 2, 38, "spruce_planks")
d.set(10, 3, 38, slab("spruce"))
for x, z in ((3, 35), (4, 35), (5, 35), (6, 35), (7, 35), (8, 35)):   # Pipes between them
    d.set(x, 1, z, "andesite_wall")
d.set(5, 1, 34, "andesite_wall")
d.set(5, 1, 36, None)
valve(sw, 9, 11)
d.loot(1, 1, 45, "warehouse", "east")
d.set(2, 1, 45, "barrel[facing=up]")
d.set(2, 2, 45, "barrel[facing=up]")
d.set(3, 1, 45, WHITE)
# The basin with the great leaves
pool(13, 27, 19, 44, lambda x, z: 1)
for x in range(13, 20):
    for z in range(27, 45):
        if d.get(x, 0, z) != "water":
            continue
        c = chance(x, 0, z, 70)
        if c < 0.2:
            d.set(x, 0, z, "big_dripleaf_stem[facing=north,waterlogged=true]")
            high = 1 + int(chance(x, 1, z, 70) * 4)
            d.box(x, 1, z, x, high, z, "big_dripleaf_stem[facing=north]")
            d.set(x, high, z, f"big_dripleaf[facing={ORDER[int(chance(x, 2, z, 70) * 4)]},tilt=none]")
            d.set(x, -1, z, "clay")
        elif c < 0.35:
            d.set(x, 1, z, "lily_pad")
d.box(13, 1, 35, 19, 1, 36, BOARD)
for x in range(13, 20):
    for z in (35, 36):
        d.set(x, 0, z, "water")
        for y in (2, 3, 4):
            if "dripleaf" in (d.get(x, y, z) or ""):
                d.set(x, y, z, "air")

# ---- The pump pit: a square shaft with a landing half way down, and the culvert
d.box(28, -6, 29, 43, -6, 42, "smooth_stone")
for y in range(-5, 1):
    d.walls(28, y, 29, 43, y, 42, "smooth_stone" if y > -2 else "stone_bricks")
d.dig(29, -5, 30, 42, 0, 41)
d.box(29, -5, 30, 42, -3, 41, "water")
d.walls(28, 1, 29, 43, 1, 42, BARS)
for z in (31, 36, 41):                                                # The frames go down to the bottom
    for x in (34, 35):
        d.box(x, -5, z, x, 0, z, "smooth_stone")
d.box(29, -2, 30, 31, -2, 41, "smooth_stone")                         # A quay along the west side
d.box(29, -2, 39, 42, -2, 41, "smooth_stone")
d.box(29, -5, 30, 31, -3, 41, "stone_bricks")
d.box(32, -5, 39, 42, -3, 41, "stone_bricks")
d.clear(30, 1, 29, 31, 1, 29)                                         # Steps down from the north
for w in (30, 31):
    for n, y in enumerate((0, -1)):
        d.box(w, y + 1, 29 + n, w, 3, 29 + n, "air")
        d.set(w, y, 29 + n, stairs("polished_andesite", "north"))
d.box(32, -1, 30, 32, -1, 38, BARS)
d.clear(32, -1, 34, 32, -1, 35)
d.box(32, -1, 34, 32, -1, 35, "air")
for y in range(-5, -1):
    d.set(32, y, 35, "ladder[facing=east]")
for x in (36, 39):                                                    # Two pumps on the south quay, with pipes into the water and up
    d.box(x, -1, 39, x + 1, 0, 40, STEEL)
    d.set(x, 1, 40, LIME)
    d.set(x + 1, 1, 40, "andesite_wall")
    d.set(x, 1, 39, "hopper[facing=down]")
    d.set(x + 1, 1, 39, "lever[face=floor,facing=north]")
    d.box(x, -5, 38, x, 0, 38, STEEL)
    d.set(x + 1, 0, 38, "iron_trapdoor[facing=north,half=top,open=false]")
d.box(42, -1, 41, 42, 3, 41, "andesite_wall")
d.set(41, -1, 41, "andesite_wall")
d.loot(30, -1, 41, "tools", "north")
d.set(29, -1, 41, "barrel[facing=up]")
d.set(29, -1, 38, stairs("spruce", "west"))
d.box(44, 1, 28, 45, 1, 28, LIME)
for x in range(33, 43):
    for z in range(30, 39):
        if d.get(x, -3, z) == "water" and chance(x, 0, z, 71) < 0.15:
            d.set(x, -2, z, "lily_pad")
        elif d.get(x, -5, z) == "water" and chance(x, 2, z, 71) < 0.3:
            d.set(x, -5, z, "seagrass")
# The culvert: north along x 33-34 to the middle, a chamber, and west into the pond
d.box(32, -6, 14, 35, -2, 29, "stone_bricks")
d.box(19, -6, 13, 35, -1, 17, "stone_bricks")
d.box(33, -5, 15, 34, -3, 29, "water")
d.box(16, -4, 15, 34, -3, 16, "water")
d.box(27, -5, 14, 31, -2, 16, "air")
d.box(27, -5, 14, 31, -3, 16, "water")
d.box(27, -6, 13, 31, -6, 17, "stone_bricks")
d.box(27, -2, 14, 31, -1, 16, "air")
d.box(26, 0, 13, 32, 0, 17, lambda x, y, z: "paving_2" if x == 26 else d.get(x, 0, z) if "water" not in (d.get(x, 0, z) or "") and d.get(x, 0, z) != SOIL else "packed_mud")
for x in range(27, 33):
    for z in range(13, 18):
        d.set(x, 1, z, None if d.get(x, 1, z) is None or "wheat" not in d.get(x, 1, z) else "hay_block[axis=x]" if x == 30 else "air")
d.box(27, -3, 14, 31, -3, 14, "smooth_stone")                         # A ledge above the water
d.box(27, -5, 14, 31, -4, 14, "stone_bricks")
d.loot(31, -2, 14, "treasure", "west")
d.set(27, -2, 14, "white_candle[candles=3]")
d.set(28, -2, 14, "lime_carpet")
d.set(29, -1, 13, LAMP)
for x in (30, 31):
    d.set(x, 1, 28, None)
for a in range(2, 10):
    se.set(1, 1, a, "andesite_wall")
sliding_doors(d)
d.save()
