"""Where everybody eats: a stove like a bottle kiln with its flue open to the sky, a counter towards the boardwalk under a
striped awning, and a hoist that brings up water and fish through a hole in the floor. The cooks sleep on the roof, in a caravan
that will not travel any more. Its sign is a fried egg.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("hut_kitchen", "The kitchen on the bridge", type="villager_hut", size=11, world="outpost")
BEAM, LOG = "wood_beam", "wood_log"
CREAM, BAND = "white_concrete", "cyan_concrete"


def trap(kind, facing, half="bottom", open=False):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def strut(x, y, z, n):
    """A brace that leaves the bridge at layer y and climbs away from it, n blocks to the north and up."""
    d.box(x, y, z, x, -1, z, log(LOG))
    for i in range(n):
        d.set(x, y + i, z - i, stairs("wood", "north"))
        d.set(x, y + i, z - i - 1, stairs("wood", "south", top=True))


# ---------------------------------------------------------------- what holds it up

for x in (1, 7):
    d.box(x, -1, 0, x, -1, 10, log(BEAM, "z"))
    strut(x, -6, 10, 5)
for x in (3, 5):                                                             # the stove is heavy
    d.box(x, -1, 0, x, -1, 10, log(LOG, "z"))
    d.box(x, -2, 1, x, -2, 6, log(LOG, "z")), strut(x, -6, 9, 4)
    d.box(x, -6, 10, x, -1, 10, log(LOG))

# ---------------------------------------------------------------- floors

d.box(0, 0, 4, 10, 0, 10, lambda x, y, z: log(BEAM, "z") if x % 5 == 0 else "wood")
d.box(3, 0, 5, 9, 0, 7, lambda x, y, z: "polished_andesite" if (x + z) % 2 else "white_concrete")
d.box(7, 0, 0, 10, 0, 3, "wood")

# ---------------------------------------------------------------- the stove, round as a bottle, its flue open all the way

CX, CZ = 4, 2


def ring(y1, y2, radius, inner, block):
    d.cylinder(CX, y1, CZ, radius, y2, block, inner=inner)


ring(-1, -1, 1.5, -1, "foundation")
ring(0, 0, 2.3, -1, "foundation")
ring(1, 3, 2.3, 1.5, "wall"), ring(4, 4, 2.3, 1, "accent")
for x in range(2, 7):                                                        # shoulders
    for z in range(0, 5):
        r = math.hypot(x - CX, z - CZ)
        if 1.5 < r <= 2.3:
            side = "south" if z == 0 else "north" if z == 4 else "east" if x == 2 else "west"
            d.set(x, 5, z, stairs("trim", side))
ring(5, 7, 1.5, 0.5, "wall")
for x, z in ((3, 1), (5, 1), (3, 3), (5, 3)):
    d.set(x, 8, z, slab("trim"))
ring(8, 12, 1, 0.5, "wall"), ring(10, 10, 1, 0.5, "accent")
ring(13, 13, 1, 0.5, "waxed_copper_block")
for x, z, side in ((4, 1, "south"), (4, 3, "north"), (3, 2, "east"), (5, 2, "west")):
    d.set(x, 14, z, stairs("waxed_cut_copper", side))
d.set(4, 0, 2, "hay_block[axis=y]"), d.set(4, 1, 2, "campfire[lit=true,facing=south,signal_fire=true]")
d.clear(3, 1, 4, 5, 3, 4)
d.set(3, 3, 4, stairs("trim", "west", top=True)), d.set(5, 3, 4, stairs("trim", "east", top=True)), d.set(4, 3, 4, slab("trim", True))
d.set(3, 1, 3, "water_cauldron[level=3]"), d.set(4, 1, 3, "iron_bars"), d.set(5, 1, 3, "cauldron")
for x, z in ((3, 1), (4, 1), (5, 1), (3, 2), (5, 2)):
    d.box(x, 1, z, x, 4, z, lambda x, y, z: "foundation" if y < 3 else "wall")
d.box(3, 3, 3, 5, 3, 3, slab("trim", True))
for x in (3, 4, 5):                                                          # nobody should walk round the chimney
    d.set(x, 6, 4, "wood_fence")
d.set(2, 5, 4, "wood_fence")

# ---------------------------------------------------------------- walls of the kitchen, and the counter

d.box(2, 1, 5, 2, 3, 8, "wood"), d.box(10, 1, 4, 10, 3, 8, "wall"), d.box(7, 1, 4, 9, 3, 4, "accent")
d.box(10, 1, 5, 10, 1, 7, "accent"), d.box(10, 2, 5, 10, 2, 7, "glass_pane"), d.set(10, 2, 6, "yellow_stained_glass_pane")
d.clear(8, 1, 4, 8, 2, 4), d.set(8, 3, 4, log(LOG, "x")), d.set(7, 2, 4, "glass_pane")
for x in (2, 10):
    d.box(x, 1, 8, x, 3, 8, log(LOG))
d.box(3, 1, 8, 7, 1, 8, lambda x, y, z: ("orange_concrete", "wood", "wood", "light_blue_concrete", "barrel[facing=south]")[x - 3])
d.box(3, 3, 8, 9, 3, 8, trap("wood", "north", "top"))
for x, thing in ((3, "decorated_pot[facing=south]"), (4, "cake[bites=3]"), (6, "candle[candles=2,lit=true]"), (7, "potted_oxeye_daisy")):
    d.set(x, 2, 8, thing)
d.set(3, 1, 5, "chiseled_bookshelf[facing=east]"), d.set(3, 1, 7, "iron_block"), d.set(3, 2, 7, "iron_block")   # what used to be a fridge
d.set(3, 2, 5, "potted_fern")
d.loot(3, 1, 6, "kitchen", "east")
d.set(9, 1, 5, "smoker[facing=west,lit=true]"), d.set(9, 1, 6, "barrel[facing=up]"), d.set(9, 2, 6, "potted_red_mushroom"), d.set(9, 1, 7, "crafting_table"), d.set(9, 2, 7, "melon")
d.set(7, 1, 5, slab("wood", True)), d.set(7, 2, 5, "pink_candle[candles=3,lit=true]"), d.set(7, 3, 5, "wood_shelf[facing=south]")
for x, z, thing in ((3, 7, "hanging_roots[waterlogged=false]"), (5, 5, "lantern[hanging=true]"), (6, 7, "lantern[hanging=true]"), (5, 7, "hanging_roots[waterlogged=false]"), (8, 6, "hanging_roots[waterlogged=false]")):
    d.set(x, 3, z, thing)

# ---------------------------------------------------------------- the roof, its stairs, and the awning

d.box(2, 4, 5, 10, 4, 8, "wood"), d.box(2, 4, 8, 10, 4, 8, log(BEAM, "x")), d.box(7, 4, 4, 10, 4, 4, log(BEAM, "x"))
d.box(6, 4, 3, 10, 4, 4, "wood"), d.set(2, 4, 4, "wood"), d.set(6, 4, 4, "wood")
d.flight(1, 1, 8, "north", 4)
for z, top in ((8, 1), (7, 2), (6, 3), (5, 4), (4, 4)):
    d.box(0, 1, z, 0, top, z, "wall" if z % 3 else "accent"), d.set(0, top + 1, z, "wood_fence")
d.box(1, 1, 4, 1, 4, 4, "wall"), d.set(1, 5, 4, "wood_fence")
d.box(0, 1, 10, 0, 1, 10, "wood_fence"), d.set(0, 1, 9, "wood_fence")
for z in (6, 7, 8):
    d.set(2, 5, z, "wood_fence")
d.box(3, 5, 8, 5, 5, 8, "wood_fence")
for x in range(2, 11):
    colour = "red" if x % 2 else "white"
    d.set(x, 4, 9, colour + "_wool"), d.set(x, 4, 10, colour + "_carpet"), d.set(x, 3, 10, trap("wood", "north", "top"))
for x in (2, 10):
    d.box(x, 1, 10, x, 2, 10, "wood_fence")
d.set(10, 1, 9, "barrel[facing=up]"), d.set(10, 2, 9, "lantern")
for x, seat in ((3, "waxed_cut_copper"), (4, "wood"), (6, "smooth_stone"), (7, "wood")):
    d.set(x, 1, 9, slab(seat))
d.set(5, 3, 9, "lantern[hanging=true]"), d.set(8, 3, 9, "lantern[hanging=true]")
# herbs, a table and a rain barrel up here
d.set(3, 5, 7, "water_cauldron[level=3]"), d.set(5, 5, 7, "barrel[facing=up]"), d.set(5, 6, 7, "potted_azalea_bush"), d.set(4, 5, 7, stairs("wood", "south"))
d.set(2, 6, 8, "lantern")

# ---------------------------------------------------------------- the caravan

d.clear(6, 5, 4, 10, 7, 8)
d.walls(6, 5, 4, 10, 5, 8, BAND), d.walls(6, 6, 4, 10, 6, 8, CREAM), d.walls(6, 7, 4, 10, 7, 8, CREAM)
d.box(7, 8, 5, 9, 8, 7, slab("smooth_stone"))
for x in range(6, 11):
    d.set(x, 7, 8, stairs("quartz", "north")), d.set(x, 7, 4, stairs("quartz", "south"))
for z in range(5, 8):
    d.set(6, 7, z, stairs("quartz", "east")), d.set(10, 7, z, stairs("quartz", "west"))
d.box(7, 7, 5, 9, 7, 7, slab("smooth_stone", True))
d.door(6, 5, 6, "east")
d.box(7, 6, 8, 9, 6, 8, "light_blue_stained_glass_pane"), d.box(10, 6, 5, 10, 6, 7, "light_blue_stained_glass_pane"), d.set(8, 6, 4, "light_blue_stained_glass_pane")
d.set(7, 5, 8, "black_concrete"), d.set(9, 5, 8, "black_concrete"), d.set(7, 5, 4, "black_concrete"), d.set(9, 5, 4, "black_concrete")
d.box(7, 5, 5, 9, 5, 7, "red_carpet")
d.bed(8, 5, 5, "east", "lime"), d.bed(8, 5, 7, "east", "magenta")
d.set(9, 5, 6, "barrel[facing=up]"), d.set(9, 6, 6, "white_candle[candles=2,lit=true]"), d.set(7, 5, 5, "bookshelf")

# ---------------------------------------------------------------- the sign

PX, PY = 8, 10
for x in range(6, 11):
    for y in range(8, 13):
        r = math.hypot(x - PX, y - PY)
        if r < 2.6:
            d.set(x, y, 6, "yellow_concrete" if r == 0 else "white_wool" if r < 1.5 and (x, y) != (9, 9) else "black_concrete")
for i in range(1, 4):
    d.set(PX - 1 - i, PY + 1 + min(i, 2) + (i > 2), 6, log(LOG, "x"))

# ---------------------------------------------------------------- the hoist

for x in range(7, 11):
    d.set(x, 1, 0, "wood_fence")
for z in range(0, 4):
    d.set(10, 1, z, "wood_fence")
d.blocks.pop((9, 0, 1)), d.set(8, 1, 1, "wood_fence"), d.set(9, 1, 2, "wood_fence"), d.set(8, 1, 2, "wood_fence")
d.box(10, 1, 0, 10, 4, 0, log(LOG)), d.box(7, 4, 0, 7, 4, 3, log(BEAM, "z")), d.box(7, 1, 0, 7, 3, 0, log(LOG))
d.box(7, 4, 0, 10, 4, 0, log(BEAM, "x")), d.box(10, 4, 1, 10, 4, 3, log(BEAM, "z")), d.box(8, 4, 1, 9, 4, 1, log(LOG, "x"))
d.box(9, -4, 1, 9, 3, 1, "iron_chain[axis=y]"), d.set(9, -5, 1, "water_cauldron[level=2]")
d.set(10, 1, 3, "barrel[facing=up]"), d.set(10, 2, 3, "barrel[facing=west]")
d.set(7, 1, 3, "composter[level=3]")
d.set(8, 4, 2, slab("wood")), d.set(8, 4, 3, slab("wood")), d.set(9, 4, 2, slab("wood")), d.set(9, 4, 3, slab("wood"))
# below
d.box(0, -3, 6, 0, -1, 6, "iron_chain[axis=y]"), d.set(0, -4, 6, "lantern[hanging=true]")
d.box(10, -1, 8, 10, -1, 8, "wood_leaves[persistent=true]"), d.set(10, -2, 8, "wood_leaves[persistent=true]")
d.life(6, 1, 6, "villager", "butcher"), d.life(8, 1, 7, "villager")
d.save()
