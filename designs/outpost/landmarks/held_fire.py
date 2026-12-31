"""The fire: a smoke hood like a witch's hat over a hearth where something large turns on a spit. Here they cook, brew, shoot at the wall and boast,
and the loudest of them gets the throne, which has two seat belts. The hams hang in the smoke above it, and on the same shelf stands
the box they do not talk about.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("held_fire", "Fireside", type="pillager_hut", size=9, world="outpost")
R = d.random


def trap(kind, facing, half="bottom", open=False):
    """An open one stands against the side it does not face."""
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


# ---------------------------------------------------------------- what carries it: brackets, and a pier of rubble under the hearth

for x in (1, 7):
    d.box(x, -5, 8, x, -1, 8, log("wood_log"))
    d.box(x, -1, 0, x, -1, 7, log("wood_beam", "z"))
    for i in range(4):
        d.set(x, i - 5, 7 - i, stairs("wood", "north")), d.set(x, i - 5, 6 - i, stairs("wood", "south", top=True))
d.box(0, -1, 1, 8, -1, 1, log("wood_log", "x")), d.box(0, -1, 7, 8, -1, 7, log("wood_log", "x"))
d.box(3, -1, 3, 5, -1, 5, "foundation")
for y, z in ((-2, 5), (-2, 6), (-2, 7), (-3, 6), (-3, 7), (-3, 8), (-4, 7), (-4, 8), (-5, 8), (-2, 8)):
    d.box(3 if y == -2 else 4, y, z, 5 if y == -2 else 4, y, z, "foundation" if (y + z) % 2 else "accent")
d.set(5, -3, 3, "iron_chain[axis=y]"), d.set(5, -2, 3, "iron_chain[axis=y]"), d.set(5, -4, 3, "cauldron")

# ---------------------------------------------------------------- the deck and the hearth

d.box(0, 0, 0, 8, 0, 8, lambda x, y, z: "floor" if (x + z) % 4 else "wood")
d.box(3, 0, 3, 5, 0, 5, "foundation")
for z in (3, 4, 5):
    d.set(4, 1, z, "campfire[facing=east,lit=true,signal_fire=false]")
for x, side in ((3, "east"), (5, "west")):
    d.set(x, 1, 3, stairs("trim", side)), d.set(x, 1, 5, stairs("trim", side))
    d.box(x, 1, 4, x, 2, 4, "dark_oak_fence")
    d.set(x, 3, 4, "iron_chain[axis=x]")
d.set(4, 3, 4, "stripped_mangrove_log[axis=x]")                  # The roast
d.set(4, 3, 3, trap("mangrove", "north", open=True)), d.set(4, 3, 5, trap("mangrove", "south", open=True))

# ---------------------------------------------------------------- the hood: two layers to every step

COPPER = "waxed_weathered_cut_copper"
for i in range(3):
    a, b, y = i, 8 - i, 4 + 2 * i
    for n in range(a, b + 1):
        for x, z, side in ((n, a, "south"), (n, b, "north"), (a, n, "east"), (b, n, "west")):
            patch = (x, z) in ((5, 8), (6, 8), (5, 7), (6, 7), (0, 2), (0, 3), (1, 3)) and n not in (a, b)
            d.set(x, y, z, COPPER if patch else "roof")
            d.set(x, y + 1, z, stairs(COPPER if patch else "roof", side))
    for x, z, side in ((a, a, "south"), (b, a, "south"), (a, b, "north"), (b, b, "north")):
        d.set(x, y + 1, z, stairs("roof", side))
for x, y, z in ((2, 5, 8), (8, 5, 5)):                           # Boards over holes
    d.set(x, y, z, trap("dark_oak", "south" if z == 8 else "east", open=True)), d.set(x, y - 1, z, "wood")
# The chimney, which has slipped to the east halfway up
d.walls(3, 10, 3, 5, 11, 5, "wall")
d.walls(4, 12, 3, 6, 14, 5, lambda x, y, z: "wall" if y == 12 or (x + y + z) % 4 else "accent")
for z in (3, 4, 5):
    d.set(6, 11, z, stairs("trim", "west", top=True)), d.set(3, 12, z, stairs("trim", "east"))
for x in (4, 5, 6):
    d.set(x, 15, 3, stairs("trim", "south")), d.set(x, 15, 5, stairs("trim", "north"))
d.set(4, 15, 4, stairs("trim", "east")), d.set(6, 15, 4, stairs("trim", "west"))
d.set(5, 13, 4, "campfire[facing=east,lit=true,signal_fire=true]")    # So that the smoke shows
d.set(5, 13, 6, "black_wall_banner[facing=south]")
for x, y, z in ((3, 10, 6), (5, 10, 2), (2, 10, 4), (6, 10, 3), (4, 10, 6), (6, 10, 5)):    # A crown of stakes round its foot
    d.set(x, y, z, "dark_oak_fence")

# ---------------------------------------------------------------- posts and railings

for x, z in ((0, 0), (8, 0), (0, 8), (8, 8)):
    d.box(x, 1, z, x, 3, z, log("dark_oak_log"))
    d.set(x, 6, z, "dark_oak_fence")
for x, z in ((2, 8), (6, 8), (0, 5), (8, 4)):
    d.box(x, 1, z, x, 3, z, "wood_fence")
for x, z in ((1, 8), (7, 8), (0, 6), (0, 7), (8, 7), (8, 6), (1, 0), (6, 0)):
    d.set(x, 1, z, "wall" if z < 8 and x == 0 else "wood_fence")
d.set(7, 1, 0, None)                                             # Nobody has mended this one, and the ale is strong
for x, side in ((2, "west"), (6, "east")):
    d.set(x, 4, 8, "roof")
d.set(1, 3, 8, "lantern[hanging=true]"), d.set(7, 3, 8, "lantern[hanging=true]")

# ---------------------------------------------------------------- the throne

d.box(3, 1, 1, 5, 1, 1, "wood"), d.box(3, 1, 2, 5, 1, 2, stairs("wood", "north"))
d.box(2, 1, 0, 6, 3, 0, lambda x, y, z: "accent" if abs(x - 4) == 2 else "red_concrete")   # A bonnet stood on end
d.set(4, 2, 1, stairs("brown_wool", "north")), d.set(4, 3, 1, trap("mangrove", "south", open=True))
for x, side in ((3, "west"), (5, "east")):
    d.set(x, 2, 1, trap("iron", side, "top"))
    d.set(x, 3, 1, "lantern")
d.set(3, 2, 1, "red_concrete"), d.set(5, 2, 1, "red_concrete")

# ---------------------------------------------------------------- targets on the west side

d.box(0, 1, 1, 0, 3, 4, lambda x, y, z: "wood" if y == 1 or z in (1, 4) else "target")
for y, z in ((2, 2), (3, 3), (3, 1), (1, 4)):
    d.set(1, y, z, "tripwire_hook[facing=east]")
d.set(1, 1, 1, "hay_block")

# ---------------------------------------------------------------- the brewery on the east side

d.box(8, 1, 1, 8, 2, 3, "barrel[facing=west]"), d.set(8, 3, 2, "barrel[facing=west]"), d.set(8, 3, 1, None)
d.set(7, 1, 1, "water_cauldron[level=3]")
d.set(8, 1, 5, "wood"), d.set(8, 2, 5, "brewing_stand")
d.set(8, 1, 6, "stonecutter[facing=west]")
d.loot(7, 1, 7, "kitchen", "north")
d.set(1, 1, 7, stairs("red_wool", "west")), d.set(1, 1, 6, stairs("red_wool", "west"))    # The back seat of the same car
d.set(1, 1, 5, "barrel[facing=up]"), d.set(1, 2, 5, "candle[candles=3,lit=true]")
d.life(2, 1, 6, "pillager")
d.life(6, 1, 5, "pillager")

# ---------------------------------------------------------------- the shelf in the smoke

d.box(6, 1, 1, 6, 5, 1, log("wood_log"))
d.box(6, 1, 2, 6, 5, 2, "ladder[facing=south]")
d.box(2, 5, 2, 5, 5, 2, "wood")
d.loot(2, 6, 2, "treasure", "east")
for x in (2, 5):
    d.set(x, 4, 2, "iron_chain[axis=y]")
    d.set(x, 3, 2, "stripped_mangrove_log[axis=y]" if x == 2 else None)
d.save()
