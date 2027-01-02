"""One unit of the great glasshouse, in order: soil beds with wheat and roots, tall plants on strings, a picking line on rails.

  Quarters  north-west: raised beds of wheat | north-east: climbing plants on strings, and the picking lift
            south-west: roots and melons     | south-east: pots on steel tables, and the corner where the gardeners sat
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from glasshouse_kit import *

d = Design("glasshouse", "Glasshouse", size=47, world="site")
shell(d, 1)
nw, ne, sw, se = quarters(d)
for q in (nw, ne, sw, se):
    heating(q)

# Raised beds
for u, kind, ripe in ((3, "wheat", 0.95), (7, "wheat", 0.75), (14, "wheat", 0.95), (18, "beetroots", 0.9)):
    soil_bed(nw, u, 3, 19, crop(kind, ripe, u, 0.07))
for u in (6, 17):
    track(nw, u, 3, 19)
trolley(nw, 6, 8, lambda n: LIME if n else "hay_block[axis=x]")
for u in (4, 8, 15, 19):
    sprinklers(nw, u, 2, 19)
nw.box(2, 1, 2, 4, 1, 2, "hay_block[axis=x]")
nw.set(3, 2, 2, "hay_block[axis=x]")

# Climbing plants
for n, u in enumerate((3, 5, 7, 9, 14, 16, 18, 20)):
    trough(ne, u, 3, 18 if u < 16 else 13, seed=n * 7)
for u in (4, 8, 15):
    track(ne, u, 3, 19)
trolley(ne, 4, 12, LIME)
trolley(ne, 15, 6, WHITE)
# The picking lift: a platform on scissors, with steps up its back, high enough to look over the tops and out of a vent
ne.box(16, 1, 15, 19, 1, 17, lambda u, y, v: LIME if u in (16, 19) else GREY)
ne.set(16, 1, 16, "lime_concrete")
ne.box(17, 2, 15, 18, 4, 17, lambda u, y, v: "iron_bars" if v != 16 else None)
ne.box(16, 5, 15, 19, 5, 17, "iron_trapdoor[facing=north,half=top,open=false]")
ne.box(17, 2, 16, 17, 5, 16, "air")
for y in range(2, 6):
    ne.set(18, y, 16, STEEL if y < 5 else "iron_trapdoor[facing=north,half=top,open=false]")
    ne.set(17, y, 16, "ladder[facing=west]")
ne.set(16, 1, 16, stairs("polished_andesite", "east"))
ne.clear(16, 2, 16, 16, 4, 16)
ne.box(16, 6, 15, 16, 6, 17, BARS)
ne.box(19, 6, 15, 19, 6, 17, BARS)
ne.set(19, 6, 16, LIME)
ne.loot(19, 6, 17, "tools", "west")
ne.set(17, 1, 18, "lever[face=wall,facing=south]")

# Roots and melons
for u, kind, ripe in ((3, "carrots", 0.9), (7, "potatoes", 0.85), (14, "carrots", 0.6)):
    soil_bed(sw, u, 3, 19, crop(kind, ripe, u + 20, 0.1))
soil_bed(sw, 18, 3, 19, lambda u, y, v: "melon" if chance(u, y, v, 4) < 0.3 else "melon_stem[age=7]" if chance(u, y, v, 5) < 0.6 else None)
track(sw, 6, 3, 19)
track(sw, 17, 3, 19)
trolley(sw, 17, 10, lambda n: "melon" if n else LIME)
for u in (4, 8, 15, 19):
    sprinklers(sw, u, 2, 19)
# Full crates by the outer wall, waiting for a train that came no more
for u, y, v, c in ((2, 1, 2, "lime"), (3, 1, 2, "white"), (4, 1, 2, "lime"), (3, 2, 2, "lime"), (7, 1, 2, "white"), (8, 1, 2, "lime"), (8, 2, 2, "lime"), (14, 1, 1, "lime"), (15, 1, 1, "white"), (14, 2, 1, "white")):
    sw.set(u, y, v, LIME if c == "lime" else WHITE)
sw.loot(9, 1, 2, "kitchen", "south")

# Pots on tables
POTS = ("potted_fern", "potted_red_tulip", "potted_oxeye_daisy", "potted_allium", "potted_white_tulip", "potted_cornflower")
for n, u in enumerate((3, 7, 14, 18)):
    bench(se, u, u + 2, 9 if u > 10 else 3, 19, lambda a, y, v, n=n: POTS[(n + v // 6) % 6] if chance(a, y, v, 9) > 0.12 else None)
track(se, 6, 3, 19)
track(se, 17, 9, 19)
trolley(se, 6, 13, lambda n: POTS[n] if n else LIME)
for u in (4, 8, 15, 19):
    sprinklers(se, u, 2, 19, drop=u != 4)
# The gardeners' corner: lockers, boots, a table laid for three and a game that nobody finished
se.box(14, 0, 2, 19, 0, 7, lambda u, y, v: "birch_planks")
for u in range(14, 18):
    se.box(u, 1, 1, u, 2, 1, WHITE if u % 2 else LIME)
    se.set(u, 1, 2, "iron_trapdoor[facing=south,half=bottom,open=true]" if u != 15 else None)
se.set(18, 1, 1, "water_cauldron[level=2]")
se.set(18, 2, 1, "tripwire_hook[facing=south]")
se.set(19, 1, 1, "barrel[facing=up]")
se.set(19, 2, 1, "potted_lily_of_the_valley")
se.box(15, 1, 5, 17, 1, 5, slab("birch", top=True))
se.set(15, 2, 5, "white_candle[candles=1]")
se.set(16, 2, 5, "heavy_weighted_pressure_plate")
se.set(17, 2, 5, "flower_pot")
se.set(15, 1, 4, stairs("birch", "north"))
se.set(17, 1, 4, stairs("birch", "north"))
se.set(16, 1, 6, stairs("birch", "south"))
se.set(18, 1, 6, stairs("birch", "west"))
se.loot(14, 1, 7, "home", "east")
# A place in the sun: on the gutter by the ladder
d.set(12, 8, 17, stairs("birch", "south"))
d.set(11, 8, 17, "barrel[facing=up]")
d.set(11, 9, 17, "flower_pot")
d.loot(12, 8, 19, "home", "north")
sliding_doors(d)
d.save()
