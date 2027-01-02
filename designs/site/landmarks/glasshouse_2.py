"""The same unit as an orchard: fruit trees in tubs, which were left to themselves and went through the roof.

  Sixteen tubs under the ridges. The oldest tree, in the north-west, has rungs in its trunk and a platform over the glass.
  Quarters  north-west: the old tree | north-east: blossom | south-west: young trees, the nursery | south-east: crates and the fruit press
"""
import math
import os
import random
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from glasshouse_kit import *

d = Design("glasshouse_2", "Glasshouse, orchard", type="glasshouse", size=47, world="site")
shell(d, 2, open_vents=0.25, ladders=((11, 32), (35, 14)))
rnd = random.Random(5)
nw, ne, sw, se = quarters(d)
for q in (nw, ne, sw, se):
    heating(q)
    q.box(2, 0, 2, 19, 0, 19, lambda u, y, v, q=q: ("moss_block" if chance(u, 1, v, 3) < 0.5 else "podzol" if chance(u, 2, v, 3) < 0.5 else "coarse_dirt")
          if chance(u // 2, q.west * 2 + q.north, v // 2, 11) < 0.62 and u not in (11, 12) else None)


def tub(cx, cz, burst=False):
    """A big white pot, or what the roots have left of it."""
    for x in range(cx - 1, cx + 2):
        for z in range(cz - 1, cz + 2):
            corner = x != cx and z != cz
            d.set(x, 1, z, "rooted_dirt" if x == cx and z == cz else stairs("smooth_quartz", "south" if z < cz else "north", top=True) if corner else "white_terracotta")
            d.set(x, 0, z, "rooted_dirt")
    if burst:
        side = rnd.choice(((1, 0), (-1, 0), (0, 1), (0, -1)))
        d.set(cx + side[0], 1, cz + side[1], "mangrove_roots")
        for n in range(2, 4):
            x, z = cx + side[0] * n, cz + side[1] * n
            if d.get(x, 1, z) is None:
                d.set(x, 1, z, "mangrove_roots" if n == 2 else "moss_carpet")
            d.set(x, 0, z, "muddy_mangrove_roots[axis=y]")
    else:
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            d.set(cx + dx, 1, cz + dz, "white_terracotta")


def blob(cx, cy, cz, r, tall, leaves, bare=0.1):
    for x in range(math.floor(cx - r), math.ceil(cx + r) + 1):
        for y in range(math.floor(cy - tall), math.ceil(cy + tall) + 1):
            for z in range(math.floor(cz - r), math.ceil(cz + r) + 1):
                n = math.sqrt(((x - cx) / r) ** 2 + ((y - cy) / tall) ** 2 + ((z - cz) / r) ** 2) + chance(x, y, z, 21) * 0.28
                if n > 1.08 or not (0 <= x <= 46 and 0 <= z <= 46) or y < 3 or chance(x, y, z, 22) < bare:
                    continue
                here = d.get(x, y, z)
                if here is None or "glass" in here:
                    kind = leaves if isinstance(leaves, str) else leaves[int(chance(x, y, z, 23) * len(leaves))]
                    d.set(x, y, z, kind + "[persistent=true]")


def tree(x, z, top, r, leaves, trunk="oak", burst=True, low=None):
    """Stands in a tub. If it is taller than the house, it takes the roof with it."""
    tub(x, z, burst)
    log_ = trunk + "_log[axis=y]"
    if top > 12:                                                     # The hole that it made
        hole = r * 0.72
        for a in range(-5, 6):
            for b in range(-5, 6):
                if math.hypot(a, b) + chance(x + a, 0, z + b, 31) * 1.2 < hole:
                    for y in range(8, 14):
                        if slope(x + a) is not None:
                            d.clear(x + a, y, z + b, x + a, y, z + b)
    bend = rnd.choice((-1, 1))
    px, pz = x, z
    for y in range(2, top - 1):
        if y == top * 2 // 3:
            d.set(px, y, pz, log_)
            pz += bend
        d.set(px, y, pz, log_)
    arms = 4 if r > 3 else 2
    turn = rnd.random() * 6
    for n in range(arms):                                            # Branches, each with its own cloud
        a = turn + n * 2 * math.pi / arms
        y = round(top * 0.62 + n * top * 0.06)
        ex, ez = x + math.cos(a) * r * 0.62, z + math.sin(a) * r * 0.62
        d.line(x, y - 1, z, round(ex), y, round(ez), f"{trunk}_log[axis={'x' if abs(math.cos(a)) > 0.7 else 'z'}]")
        blob(ex, y + 1, ez, r * 0.6, r * 0.42, leaves)
    blob(px, top - r * 0.45, pz, r, r * 0.55, leaves)
    if low:                                                          # Shoots under the glass
        blob(x + bend, low, z, r * 0.6, 1.6, leaves, 0.25)


PINK, GREEN, BLOOM = "cherry_leaves", "oak_leaves", ("azalea_leaves", "azalea_leaves", "flowering_azalea_leaves")
# West half
tree(6, 15, 15, 3.8, GREEN)
tree(17, 15, 17, 4.6, PINK, "cherry", low=7)
tree(18, 5, 10, 3.0, GREEN, burst=False)
# North-east
tree(28, 5, 18, 4.9, PINK, "cherry", low=7)
tree(29, 15, 11, 3.2, GREEN, burst=False)
tree(41, 6, 15, 4.0, PINK, "cherry")
tree(40, 16, 19, 4.8, GREEN, low=6)
# South-west, where most are still young
tree(5, 31, 7, 2.3, BLOOM, burst=False)
tree(6, 41, 9, 2.7, GREEN, burst=False)
tree(17, 30, 16, 4.3, BLOOM)
tree(18, 40, 7, 2.3, PINK, "cherry", burst=False)
# South-east
tree(29, 31, 8, 2.6, PINK, "cherry", burst=False)
tree(28, 41, 17, 4.6, GREEN, low=7)
tree(40, 30, 14, 3.9, PINK, "cherry")

# ---- The old one. Two blocks thick, with rungs, and a deck of crate boards above the ridge
cx, cz = 5, 5
for x in range(cx - 2, cx + 4):
    for z in range(cz - 2, cz + 4):
        edge = x in (cx - 2, cx + 3) or z in (cz - 2, cz + 3)
        corner = x in (cx - 2, cx + 3) and z in (cz - 2, cz + 3)
        d.set(x, 0, z, "rooted_dirt")
        if not corner:
            d.set(x, 1, z, "white_terracotta" if edge and chance(x, 1, z, 4) < 0.7 else "mangrove_roots" if edge else "rooted_dirt")
for x in range(1, 11):
    for z in range(1, 11):
        if math.hypot(x - 5.5, z - 5.5) + chance(x, 0, z, 41) < 4.2:
            d.clear(x, 8, z, x, 13, z)
for dx, dz, y, r in ((-4, -1, 15, 2.8), (4, -2, 16, 3.0), (-1, 5, 15, 2.9), (4, 4, 17, 2.8), (-3, -3, 17, 2.4), (-3, 3, 18, 2.5), (1, -4, 18, 2.4)):
    ex, ez = max(1, cx + dx), max(1, cz + dz)
    d.line(cx + (dx > 0), y - 3, cz + (dz > 0), ex, y - 1, ez, "oak_log[axis=x]" if abs(dx) >= abs(dz) else "oak_log[axis=z]")
    blob(ex, y, ez, r, r * 0.62, GREEN)
blob(5.5, 19.2, 5.5, 3.2, 1.6, GREEN)
blob(8, 6, 8, 2.4, 1.5, GREEN, 0.3)
d.clear(3, 14, 3, 8, 16, 8)
d.box(3, 13, 3, 8, 13, 8, "birch_planks")
d.box(5, 1, 5, 6, 18, 6, "oak_log[axis=y]")
d.clear(7, 2, 5, 7, 14, 5)
d.box(7, 2, 5, 7, 13, 5, "ladder[facing=east]")
d.set(7, 1, 5, "rooted_dirt")
d.clear(8, 1, 5, 8, 4, 5)
d.set(8, 1, 5, stairs("birch", "west"))
d.clear(9, 1, 5, 9, 4, 5)
for a in range(3, 9):
    for at in ((a, 14, 3), (a, 14, 8), (3, 14, a), (8, 14, a)):
        d.set(*at, "birch_fence")
d.clear(8, 14, 6, 8, 14, 6)                                          # The way onto the glass
d.set(9, 13, 6, slab("birch"))
d.set(9, 12, 6, d.get(9, 12, 6) or "birch_planks")
d.set(4, 14, 4, stairs("birch", "west"))
d.set(4, 14, 6, "barrel[facing=up]")
d.set(4, 15, 6, "flower_pot")
d.loot(7, 14, 7, "treasure", "north")
d.set(6, 14, 7, LAMP)

# ---- What people used here
for x in range(21, 26):
    for z in range(1, 46):
        if chance(x, 7, z, 50) < 0.12 and d.get(x, 1, z) is None:
            d.set(x, 1, z, "moss_carpet" if chance(x, 8, z) < 0.5 else "pink_petals[facing=north,flower_amount=3]")
for x in range(14, 46):
    for z in range(1, 46):
        if d.get(x, 1, z) is None and d.get(x, 0, z) in ("moss_block", "podzol", "coarse_dirt"):
            c = chance(x, 9, z, 51)
            d.set(x, 1, z, "pink_petals[facing=east,flower_amount=4]" if c < 0.22 else "short_grass" if c < 0.36 else "fern" if c < 0.42 else "azure_bluet" if c < 0.45 else None)
# Crates and the press
for u, y, v, block in ((14, 1, 15, "barrel[facing=up]"), (15, 1, 15, "barrel[facing=up]"), (14, 2, 15, "barrel[facing=up]"), (18, 1, 9, LIME), (19, 1, 9, WHITE),
                       (19, 2, 9, LIME), (19, 1, 10, LIME), (8, 1, 10, WHITE), (9, 1, 10, LIME), (9, 2, 10, WHITE)):
    se.set(u, y, v, block)
for u in (16, 18):                                                    # The press: a screw in a frame over a tub
    se.box(u, 1, 17, u, 3, 17, "stripped_spruce_log[axis=y]")
se.box(16, 4, 17, 18, 4, 17, "stripped_spruce_log[axis=x]")
se.set(17, 1, 17, "cauldron")
se.set(17, 2, 17, "spruce_trapdoor[facing=south,half=top,open=false]")
se.set(17, 3, 17, chain())
se.loot(16, 1, 15, "kitchen", "south")
# The nursery bench
bench(sw, 7, 9, 9, 10, lambda u, y, v: ("potted_cherry_sapling", "potted_oak_sapling", "flower_pot")[(u + v) % 3])
sw.set(9, 1, 11, "composter")
sw.loot(8, 1, 11, "tools", "south")
sliding_doors(d)
d.save()
