"""The same mast, lived in twice: birds have built on its tip for years, and a climber slung a camp between its legs."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grid_kit import *
from kit import Design, log
from pylon_tall import mast

d = Design("pylon_tall_2", "Pylon with a nest", type="pylon_tall", size=15, world="site")
mast(d, peak=False)
C = 7

# ---------------------------------------------------------------- The nest, as wide as the mast is thick twice over
for x in range(C - 3, C + 4):
    for z in range(C - 3, C + 4):
        r = ((x - C) ** 2 + (z - C) ** 2) ** 0.5
        if r <= 1.5:
            d.set(x, 40, z, "hay_block[axis=y]")
        elif r <= 2.9:
            d.set(x, 40, z, "mangrove_roots" if (x + z) % 2 else log("stripped_spruce_wood", "xz"[(x * 3 + z) % 2]))
        if 1.9 < r <= 3.3:
            d.set(x, 41, z, "mangrove_roots" if (x * 2 + z) % 3 else log("spruce_wood", "zx"[(x + z * 3) % 2]))
        elif r <= 1.9:
            d.set(x, 41, z, "brown_carpet" if (x + 2 * z) % 3 else "moss_carpet")
for x, z, block in ((3, 6, "spruce_fence"), (11, 9, "spruce_fence"), (8, 3, "spruce_fence"), (5, 10, "dead_bush")):
    if d.get(x, 41, z) and block != "dead_bush":
        d.set(x, 42, z, block)
d.set(C - 1, 41, C - 1, "turtle_egg[eggs=3]")
d.set(C + 1, 41, C - 1, "light_weighted_pressure_plate")           # It likes what glitters
for y in range(37, 42):
    d.set(C, y, C, "ladder[facing=south]")
for y in (40, 41):
    d.set(C, y, C - 1, log("stripped_spruce_wood", "y"))
for x, y, z in ((3, 41, 5), (4, 40, 9), (10, 40, 4), (11, 41, 6), (6, 39, 10), (9, 42, 10), (4, 42, 7), (10, 42, 5), (7, 41, 3), (10, 39, 8)):
    if d.get(x, y, z) is None:                                     # Ends of branches that stick out
        d.set(x, y, z, "spruce_fence" if y != 40 else "mangrove_roots")

# ---------------------------------------------------------------- The camp: a raft of planks hung from the lattice on the south side
Y = 11
for x in range(C - 4, C + 5):
    for z in range(C + 4, C + 8):
        edge = x in (C - 4, C + 4) or z == C + 7
        d.set(x, Y, z, log("stripped_spruce_log", "x" if z in (C + 4, C + 7) else "z") if edge else slab("spruce", top=True))
d.clear(C - 1, Y + 1, C + 2, C + 1, Y + 3, C + 3)                 # The way out through the lattice
d.box(C - 2, Y, C + 3, C + 2, Y, C + 3, STEEL)
for x in (C - 4, C + 4):                                           # Posts and the sheet over it
    for z in (C + 4, C + 7):
        d.box(x, Y + 1, z, x, Y + 3, z, "spruce_fence")
for x in range(C - 4, C + 5):
    for z in range(C + 4, C + 8):
        d.set(x, Y + 4, z, "light_blue_wool" if (x - C) % 4 != 2 else "white_wool")
d.box(C - 4, Y + 3, C + 7, C - 4, Y + 3, C + 7, "light_blue_wool")
for x in range(C - 3, C + 4):
    if x not in (C - 1, C, C + 1):
        d.set(x, Y + 1, C + 7, "spruce_fence")
d.set(C - 1, Y + 1, C + 7, "spruce_trapdoor[facing=north,half=bottom,open=true]")
d.set(C, Y + 1, C + 7, "spruce_trapdoor[facing=north,half=bottom,open=true]")
d.set(C + 1, Y + 1, C + 7, "spruce_trapdoor[facing=north,half=bottom,open=true]")
# The hammock, slung along the west side
d.box(C - 3, Y + 2, C + 4, C - 3, Y + 3, C + 4, CHAIN)
d.box(C - 3, Y + 2, C + 6, C - 3, Y + 3, C + 6, CHAIN)
d.set(C - 3, Y + 1, C + 4, stairs("bamboo_mosaic", "north"))
d.set(C - 3, Y + 1, C + 5, slab("bamboo_mosaic"))
d.set(C - 3, Y + 1, C + 6, stairs("bamboo_mosaic", "south"))
# A kitchen in a corner, and everything else a climber owns
d.set(C + 3, Y + 1, C + 6, "campfire[lit=false,facing=west]")
d.loot(C + 3, Y + 1, C + 4, "tools", "west")
d.set(C + 3, Y + 1, C + 5, "barrel[facing=up]")
d.set(C + 3, Y + 2, C + 5, "flower_pot")
d.set(C + 2, Y + 3, C + 5, LAMP)
for x in (C - 4, C + 4):                                           # Struts under the raft
    for i in range(1, 4):
        d.set(x, Y - i, C + 7 - i, "spruce_fence")
    d.box(x, Y - 3, C + 4, x, Y - 1, C + 4, "spruce_fence")
d.save()
