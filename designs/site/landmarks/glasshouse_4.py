"""The same unit for raising and trying things: seedlings on tables, a laboratory in a glass box, and one experiment under purple glass.

  Quarters  north-west: the laboratory | north-east: seedlings on tables, shade cloth
            south-west: tents for cuttings, potting bench | south-east: the experiment
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from glasshouse_kit import *

d = Design("glasshouse_4", "Glasshouse, trials", type="glasshouse", size=47, world="site")
shell(d, 4, open_vents=0.3, ladders=((35, 14), (11, 32)))
nw, ne, sw, se = quarters(d)
for q in (nw, ne, sw):
    heating(q)

# ---- The laboratory: a white floor and a glass box of its own, with a lock of two doors
d.box(2, 0, 2, 18, 0, 18, lambda x, y, z: "white_concrete" if (x + z) % 2 else "smooth_quartz")
d.box(2, 5, 2, 18, 5, 18, lambda x, y, z: WHITE if x in (2, 18) or z in (2, 18) or x % 4 == 2 else "glass" if (z // 4) % 3 else "white_stained_glass")
d.walls(2, 1, 2, 18, 4, 18, lambda x, y, z: WHITE if (x in (2, 18) and z in (2, 18)) or y == 1 else "glass")
for a in (6, 10, 14):
    for at in ((a, 2), (a, 18), (2, a), (18, a)):
        d.box(at[0], 1, at[1], at[0], 4, at[1], WHITE)
d.walls(2, 1, 2, 18, 1, 18, LIME)
d.walls(2, 1, 2, 18, 1, 18, lambda x, y, z: WHITE if (x + z) % 4 else LIME)
for z in (5, 10, 15):                                                 # The frames of the house pass through
    for x in (11, 12):
        d.box(x, 1, z, x, 4, z, WHITE if z == 10 else BARS)
d.box(15, 1, 15, 18, 4, 18, lambda x, y, z: "glass" if (x == 15 or z == 15) else d.get(x, y, z))  # The lock
d.set(15, 1, 15, WHITE)
for y in range(1, 5):
    d.set(15, y, 15, WHITE)
d.door(18, 1, 16, "west", "birch")
d.set(18, 3, 16, LIME)
d.door(16, 1, 15, "north", "birch", open=True)
d.set(16, 3, 15, LIME)
d.set(17, 1, 17, "water_cauldron[level=3]")
d.set(16, 1, 17, "barrel[facing=up]")
d.set(16, 2, 17, "white_carpet")
d.set(16, 4, 16, LAMP)
# Benches with what they worked with
def counter(x1, z1, x2, z2, top=()):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            d.set(x, 1, z, "smooth_quartz" if (x + z) % 3 else "quartz_pillar[axis=y]")
    cells = [(x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)]
    for (x, z), what in zip(cells, top):
        d.set(x, 2, z, what)


SCOPE = "lightning_rod[facing=up]"
counter(3, 3, 9, 3, ("brewing_stand", None, "potted_fern", "potted_fern", "potted_dead_bush", None, "brewing_stand"))
counter(3, 4, 3, 9, ("flower_pot", "brewing_stand", "grindstone[face=floor,facing=east]", None, "potted_azalea_bush", "potted_azalea_bush"))
counter(6, 7, 9, 8, (SCOPE, "white_candle[candles=3]", None, "potted_oak_sapling", "glass_pane", SCOPE, "potted_oak_sapling", None))
counter(14, 3, 17, 3, ("potted_crimson_fungus", "potted_warped_fungus", "potted_brown_mushroom", "brewing_stand"))
for x, z, f in ((7, 9, "south"), (8, 6, "north"), (4, 6, "east"), (15, 4, "south")):
    d.set(x, 1, z, stairs("birch", f))
for z in (4, 5, 6, 7):                                                # Cold cabinets along the east side
    d.box(17, 1, z, 17, 2, z, "white_concrete" if z % 2 else "packed_ice")
    d.set(17, 3, z, slab("smooth_quartz"))
    d.set(16, 1, z, "iron_trapdoor[facing=west,half=bottom,open=true]" if z != 6 else None)
d.box(14, 1, 8, 14, 1, 13, "smooth_quartz")                           # A long tray of light: the same plant, seven times
for z in range(8, 14):
    d.set(14, 2, z, ("flower_pot", "potted_oak_sapling", "potted_oak_sapling", "potted_fern", "potted_azalea_bush", "potted_flowering_azalea_bush")[z - 8])
    d.set(14, 4, z, LAMP)
d.set(16, 1, 9, "lectern[facing=west]")
for z in range(12, 18):                                               # Shelves of samples
    if z < 17:
        d.set(3, 1, z, "chiseled_bookshelf[facing=east]" if z % 2 else "bookshelf")
        d.set(3, 2, z, "bookshelf")
d.box(5, 1, 14, 7, 1, 14, slab("birch", top=True))                    # The desk of whoever led this
d.set(5, 2, 14, "flower_pot")
d.set(7, 2, 14, "heavy_weighted_pressure_plate")
d.set(6, 1, 15, stairs("birch", "south"))
d.loot(4, 1, 17, "medical", "north")
d.loot(8, 1, 14, "books", "south")
d.box(8, 1, 17, 10, 3, 17, "green_terracotta")                        # A board to draw on
for x in (5, 9, 14):
    for z in (6, 12):
        d.set(x, 4, z, LAMP) if d.get(x, 4, z) is None else None
for y in range(1, 6):                                                 # Up onto its roof, where the air comes from and where one could sit
    d.set(18, y, 12, WHITE)
    d.set(19, y, 12, "ladder[facing=east]")
d.set(17, 6, 14, stairs("birch", "south"))
d.set(16, 6, 14, "barrel[facing=up]")
d.set(16, 7, 14, "flower_pot")
d.loot(14, 6, 17, "home", "north")
d.box(4, 6, 4, 16, 6, 4, "andesite_wall")                             # Air ducts on its roof
d.box(16, 6, 4, 16, 6, 12, "andesite_wall")
d.box(5, 6, 12, 8, 7, 14, lambda x, y, z: PALE if y == 6 or x not in (5, 8) else BARS)

# ---- Seedlings: tables in rows, every tray at another stage
STAGES = (("lime_carpet", "moss_carpet"), ("moss_carpet", "potted_fern"), ("potted_oak_sapling", "potted_birch_sapling"), ("potted_azalea_bush", "potted_fern"), ("flower_pot", "potted_acacia_sapling"))
for n, (u, v1, v2) in enumerate(((3, 3, 9), (3, 12, 19), (7, 3, 19), (14, 3, 9), (14, 12, 19), (18, 3, 19))):
    bench(ne, u, u + 2, v1, v2, lambda a, y, v, n=n: None if chance(a, y, v, 80) < 0.1 else STAGES[(n + v // 5) % 5][int(chance(a, y, v, 81) < 0.3)])
track(ne, 6, 3, 19)
trolley(ne, 6, 11, lambda n: "potted_birch_sapling" if n else LIME)
track(ne, 17, 3, 19)
for u in (4, 8, 15, 19):
    sprinklers(ne, u, 2, 19, step=3)
ne.loot(10, 1, 3, "warehouse", "south")

# ---- Cuttings under tents, the potting bench
def tent(u, v1, v2):
    for v in range(v1, v2 + 1):
        for a in range(u, u + 4):
            sw.set(a, 1, v, "smooth_quartz" if v in (v1, v2) or a in (u, u + 3) else SOIL if (v + a) % 4 else "moss_block")
        for a in (u + 1, u + 2):
            if v not in (v1, v2):
                sw.set(a, 2, v, ("fern", "short_grass", "azure_bluet", "allium", "torchflower_crop[age=1]")[int(chance(a, 2, v, 82) * 4)] if sw.get(a, 1, v) != SOIL else f"carrots[age={int(chance(a, 3, v, 82) * 7)}]")
                sw.set(a, 3, v, None)
        for a in (u, u + 3):
            sw.set(a, 2, v, "glass_pane" if v not in (v1, v2) else WHITE)
            sw.set(a, 3, v, "white_stained_glass_pane" if v not in (v1, v2) else WHITE)
        for a in (u + 1, u + 2):
            sw.set(a, 4, v, "glass" if v % 4 else slab("smooth_quartz"))
            if v in (v1, v2):
                sw.box(a, 2, v, a, 3, v, "lime_stained_glass_pane")
        for a in (u, u + 3):
            sw.set(a, 4, v, slab("smooth_quartz"))


tent(3, 4, 11)
tent(14, 4, 11)
tent(14, 13, 19)
sw.box(3, 1, 14, 3, 1, 19, slab("birch", top=True))                   # Potting: soil, stacks of pots, a tool rack
for v in (14, 19):
    sw.set(3, 1, v, "birch_planks")
for v, what in ((14, "flower_pot"), (15, "flower_pot"), (17, "decorated_pot[facing=west]"), (18, "flower_pot"), (19, "flower_pot")):
    sw.set(3, 2, v, what)
sw.box(6, 1, 16, 7, 1, 18, "coarse_dirt")
sw.set(6, 2, 17, "rooted_dirt")
sw.set(7, 2, 17, "iron_trapdoor[facing=north,half=bottom,open=false]")
sw.set(8, 1, 19, "composter[level=6]")
sw.set(9, 1, 19, "composter")
sw.set(5, 1, 17, stairs("birch", "east"))
sw.loot(9, 1, 14, "tools", "south")
track(sw, 10, 2, 19)
trolley(sw, 10, 6, lambda n: "flower_pot" if n else WHITE)

# ---- The experiment: eight sides of purple glass up to the roof, and what has grown in there
cx, cz, R, bx = 38, 36, 7, 40
for x in range(cx - R, cx + R + 1):
    for z in range(cz - R, cz + R + 1):
        a, b = abs(x - cx), abs(z - cz)
        n = max(a, b, (a + b) * 0.72)
        if n > R + 0.4:
            continue
        edge = max(a, b) == R or (a + b + 1) * 0.72 > R + 0.4
        d.set(x, 0, z, "smooth_quartz" if edge else "purple_terracotta" if n > 5 else "podzol" if chance(x, 0, z, 83) < 0.4 else "moss_block")
        if edge:
            post = (a, b) in ((R, 3), (3, R))
            d.box(x, 1, z, x, 6, z, lambda x, y, z: WHITE if post or y == 1 else "purple_stained_glass" if y % 3 else "magenta_stained_glass")
for z in (31, 36, 41):                                                # Carry the gutter past the plant
    for x in (34, 35):
        d.clear(x, 1, z, x, 6, z)
for x in range(cx - R, cx + R + 1):                                   # The roof over it is purple too
    for z in range(cz - R, cz + R + 1):
        a, b = abs(x - cx), abs(z - cz)
        if max(a, b, (a + b) * 0.72) > R + 0.4:
            continue
        for y in range(7, 13):
            if "glass" in (d.get(x, y, z) or ""):
                d.set(x, y, z, "purple_stained_glass" if (x + y) % 3 else "magenta_stained_glass")
d.box(34, 6, 29, 35, 6, 43, WHITE)
for z in (29, 43):
    d.box(34, 1, z, 35, 5, z, WHITE)
for x in range(bx - 4, bx + 5):                                       # The bed, with a walk around it
    for z in range(cz - 4, cz + 5):
        a, b = abs(x - bx), abs(z - cz)
        n = max(a, b, (a + b) * 0.75)
        if n <= 4.2:
            edge = max(a, b) == 4 or (a + b + 1) * 0.75 > 4.2
            d.set(x, 1, z, "smooth_quartz" if edge else "rooted_dirt" if n < 2 else "moss_block")
            if not edge and n > 1.5 and chance(x, 2, z, 84) < 0.3:
                d.set(x, 2, z, "fern")
# It is a seedling with two leaves. It is only very large, and it has found the roof
STEM, LEAF, VEIN = "lime_terracotta", "lime_wool", "lime_concrete"
d.box(bx, 1, cz, bx + 1, 6, cz, STEM)
d.box(bx, 1, cz + 1, bx + 1, 4, cz + 1, STEM)
for s in (-1, 1):
    for out, y, wide in ((0, 7, 0), (1, 8, 1), (2, 9, 1), (2, 10, 2), (3, 11, 2), (4, 12, 2), (5, 13, 1), (6, 13, 0), (6, 14, 0), (1, 7, 0), (3, 10, 1), (4, 11, 1), (5, 12, 1)):
        for x in range(bx - wide, bx + 2 + wide):
            d.set(x, y + (1 if x in (bx - 2, bx + 3) else 0), cz + s * out, VEIN if x in (bx, bx + 1) else LEAF)
for x, y, z in ((37, 2, 33), (44, 2, 34), (37, 2, 39), (44, 2, 38)):  # Instruments on the rim of the bed
    if d.get(x, 1, z) is None:
        d.set(x, 1, z, "smooth_quartz")
    d.set(x, 2, z, BARS)
    d.set(x, 3, z, "daylight_detector")
# The way in, from the crossing, and what stood around it
d.box(31, 1, 36, 31, 3, 36, "air")
d.door(31, 1, 36, "east", "birch")
d.set(31, 3, 36, WHITE)
for x, z, b in ((29, 32, "smooth_quartz"), (29, 33, "smooth_quartz"), (29, 34, "smooth_quartz")):   # The observers' desk, with its back to the aisle
    d.set(x, 1, z, b)
d.set(29, 2, 32, "daylight_detector")
d.set(29, 2, 33, "flower_pot")
d.set(29, 2, 34, "white_candle[candles=2]")
d.set(28, 1, 33, stairs("birch", "west"))
d.set(33, 1, 34, stairs("birch", "west"))                              # A chair inside, and one that was knocked over
d.set(33, 1, 38, "birch_stairs[facing=east,half=top]")
for x, z in ((44, 43), (45, 43), (44, 44)):
    d.set(x, 1, z, GREY)
    d.set(x, 2, z, "observer[facing=west]" if x == 44 else GREY)
d.loot(36, 1, 41, "medical", "north")
d.loot(28, 1, 44, "office", "north")
d.set(29, 1, 44, LIME)
d.set(30, 1, 44, WHITE)
d.set(29, 2, 44, WHITE)
sliding_doors(d)
d.save()
