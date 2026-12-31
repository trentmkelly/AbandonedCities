"""The crooked house: a kitchen below, a loft shifted sideways on top of it, a saltbox roof and a chimney that leans in to
listen. The washing hangs from a spar on the balcony, a kite flies from the roof, and under the house hangs a net, because
of the child's ball.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("hut_family", "The crooked house", type="villager_hut", size=9, world="outpost")
BEAM, LOG = "wood_beam", "wood_log"


def trap(kind, facing, half="bottom", open=False):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def strut(x, y, z, n, foot=True):
    """A brace that leaves the bridge at layer y and climbs away from it, n blocks to the north and up."""
    if foot:
        d.box(x, y, z, x, -1, z, log(LOG))
    for i in range(n):
        d.set(x, y + i, z - i, stairs("wood", "north"))
        d.set(x, y + i, z - i - 1, stairs("wood", "south", top=True))


# ---------------------------------------------------------------- what holds it up

for x in (1, 7):
    d.box(x, -1, 0, x, -1, 8, log(BEAM, "z"))
    strut(x, -6, 8, 5)
for z in (1, 5):
    d.box(0, -1, z, 8, -1, z, log(LOG, "x"))

# ---------------------------------------------------------------- the ground floor

d.box(1, 0, 0, 7, 0, 6, "floor")
d.box(0, 0, 7, 8, 0, 8, lambda x, y, z: log(BEAM, "z") if x % 3 == 0 else "wood")
d.box(1, 1, 0, 7, 3, 0, "wood")
d.box(1, 1, 6, 7, 3, 6, "wall")
d.box(1, 1, 1, 1, 3, 5, "accent")
d.box(7, 1, 1, 7, 3, 5, lambda x, y, z: "waxed_weathered_cut_copper" if z in (3, 4) else "wood")
for x, z in ((1, 0), (7, 0), (1, 6), (7, 6)):
    d.box(x, 1, z, x, 3, z, log(LOG))
d.door(4, 1, 6, "north")
d.set(4, 3, 6, log(LOG, "x"))
d.box(2, 2, 6, 2, 2, 6, "yellow_stained_glass_pane"), d.set(6, 2, 6, "glass_pane")
d.box(2, 1, 6, 2, 1, 6, "red_concrete"), d.set(3, 1, 6, "red_concrete"), d.set(3, 2, 6, "red_concrete")   # half a car
d.box(1, 2, 2, 1, 2, 3, "glass_pane"), d.set(7, 2, 4, "light_blue_stained_glass_pane")
d.set(3, 2, 0, "glass_pane"), d.set(5, 2, 0, "orange_stained_glass_pane")

# ---------------------------------------------------------------- the loft, one block to the west and one to the front

d.box(0, 4, 0, 6, 4, 7, "floor")
d.box(7, 4, 0, 8, 4, 7, "wood")
for x in (0, 6):
    d.box(x, 4, 0, x, 4, 7, log(BEAM, "z"))
d.box(0, 4, 7, 8, 4, 7, log(BEAM, "x"))
d.box(0, 4, 0, 8, 4, 0, log(BEAM, "x"))
for x, side in ((0, "west"), (6, "east")):
    d.box(x, 5, 0, x, 6, 7, "wood" if x else "wall")
EAST = {2: 11, 3: 10, 4: 9, 5: 8, 6: 7}                                     # Where the roof lies above each x
WEST = {0: 8, 1: 10}
for z, stuff in ((0, "accent"), (7, "wall")):
    for x in range(7):
        top = EAST.get(x, WEST.get(x)) - (1 if x >= 2 else 2)
        d.box(x, 5, z, x, top, z, stuff if x not in (0, 6) else log(LOG))
for z in range(0, 9):
    metal = z in (2, 3, 4)
    d.set(0, 7, z, "roof"), d.set(0, 8, z, stairs("roof", "east"))
    d.set(1, 9, z, "roof"), d.set(1, 10, z, stairs("roof", "east"))
    d.set(2, 11, z, slab("roof"))
    for x in (3, 4, 5, 6):
        d.set(x, EAST[x], z, stairs("waxed_weathered_cut_copper" if metal and x < 6 or z == 7 and x == 6 else "roof", "west"))
d.set(2, 10, 8, log(LOG, "z")), d.set(2, 10, 0, log(LOG, "z"))
# windows from four different houses
d.box(2, 6, 7, 3, 7, 7, "glass_pane"), d.set(2, 8, 7, "light_blue_stained_glass_pane"), d.set(3, 8, 7, "glass_pane")
d.set(2, 5, 7, log(BEAM, "x")), d.set(3, 5, 7, log(BEAM, "x"))
d.set(5, 5, 7, "magenta_stained_glass_pane")                                # low, for somebody small
d.box(0, 6, 3, 0, 6, 4, "glass_pane"), d.set(0, 5, 3, "yellow_concrete"), d.set(0, 5, 4, "yellow_concrete")
d.box(3, 6, 0, 3, 7, 0, "orange_stained_glass_pane"), d.set(2, 7, 0, "glass_pane")
for z in (0, 3, 6):                                                         # knees under the overhang
    d.set(0, 3, z, stairs("wood", "east", top=True))
d.set(1, 3, 7, stairs("wood", "north", top=True)), d.set(7, 3, 7, stairs("wood", "north", top=True))

# ---------------------------------------------------------------- the stairs

d.flight(5, 1, 1, "west", 4)
for x in (3, 4, 5):
    d.set(x, 5, 2, "wood_fence")

# ---------------------------------------------------------------- the balcony, the chimney, the washing

d.door(6, 5, 4, "west", open=True)
d.box(8, 1, 7, 8, 3, 7, "wood_fence")
d.box(8, 5, 3, 8, 5, 7, "wood_fence"), d.set(7, 5, 7, "wood_fence")
d.box(7, 5, 0, 8, 5, 0, "wood_fence")
d.box(8, 0, 2, 8, 6, 2, "wall"), d.box(8, 0, 1, 8, 4, 1, "wall"), d.set(8, -1, 2, stairs("trim", "west", top=True))
d.set(8, 5, 1, stairs("trim", "south"))
d.set(8, 7, 2, "accent"), d.set(7, 7, 2, stairs("trim", "east", top=True)), d.set(8, 8, 2, stairs("trim", "west"))
d.box(7, 8, 2, 7, 10, 2, "wall"), d.set(6, 10, 2, stairs("trim", "east", top=True)), d.set(7, 11, 2, stairs("trim", "west"))
d.box(6, 11, 2, 6, 12, 2, "accent"), d.set(6, 13, 2, "campfire[lit=true,facing=south,signal_fire=false]")
for x, z, side in ((5, 2, "west"), (7, 2, "east"), (6, 1, "north"), (6, 3, "south")):
    d.set(x, 13, z, trap("waxed_copper", side, open=True))
d.box(7, 5, 7, 7, 7, 7, log(BEAM))
d.box(7, 7, 3, 7, 7, 6, log(BEAM, "z"))
for z, colour in ((3, "white"), (4, "red"), (5, "light_blue"), (6, "yellow"), (7, "lime")):
    d.set(8, 7, z, f"{colour}_wall_banner[facing=east]")

# ---------------------------------------------------------------- the kite

for x in range(3, 8):
    for y in range(12, 17):
        if abs(x - 5) + abs(y - 14) <= 2:
            d.set(x, y, 5, (("red" if x < 5 else "yellow") if y >= 14 else "light_blue" if x < 5 else "red") + "_wool")
d.box(5, 9, 5, 5, 11, 5, "wood_fence")
for x, y, z, colour in ((5, 9, 6, "light_blue"), (4, 10, 6, "white"), (4, 10, 7, "light_blue"), (3, 11, 7, "red")):   # its tail lies on the roof
    d.set(x, y, z, colour + "_carpet")

# ---------------------------------------------------------------- shutters, window boxes and patches on the sides nobody visits

d.set(2, 2, 0, "wood"), d.set(4, 3, 0, log(LOG, "x")), d.set(4, 1, 0, "accent"), d.set(4, 2, 0, "accent")
d.box(5, 6, 0, 5, 6, 0, "light_blue_concrete"), d.set(4, 5, 0, "light_blue_concrete"), d.set(5, 5, 0, "light_blue_concrete")
d.set(0, 2, 4, trap("warped", "west", open=True)), d.set(0, 2, 1, trap("warped", "west", open=True))
d.box(0, 1, 2, 0, 1, 3, trap("wood", "west", "top"))
for z, flower in ((2, "potted_red_tulip"), (3, "potted_fern")):
    d.set(0, 2, z, flower)
d.set(8, 1, 4, trap("wood", "east", "top")), d.set(8, 2, 4, "potted_allium")

# ---------------------------------------------------------------- the porch

for x, z in ((0, 7), (0, 8), (8, 8), (1, 8), (7, 8)):
    d.set(x, 1, z, "wood_fence")
d.set(2, 1, 8, "barrel[facing=up]"), d.set(2, 2, 8, "potted_poppy"), d.set(2, 1, 7, "wood_log[axis=x]")
d.set(6, 1, 8, "barrel[facing=south]"), d.set(6, 2, 8, "potted_orange_tulip")
d.set(1, 1, 7, slab("wood", True)), d.set(1, 2, 7, "potted_blue_orchid")
d.set(7, 1, 7, stairs("wood", "east"))
d.set(5, 3, 7, "lantern[hanging=true]")
d.set(1, 2, 8, "lantern")

# ---------------------------------------------------------------- the kitchen

d.box(3, 1, 2, 5, 1, 4, "orange_carpet"), d.set(4, 1, 3, "red_carpet")
d.set(6, 1, 2, "furnace[facing=west,lit=true]"), d.set(6, 2, 2, "decorated_pot[facing=west]"), d.set(6, 3, 2, "iron_bars")
d.set(6, 1, 1, "barrel[facing=up]"), d.set(6, 2, 1, "cake[bites=2]")
d.set(6, 1, 3, "water_cauldron[level=2]")
d.set(6, 1, 5, "loom[facing=north]")
d.set(5, 1, 5, "white_wool"), d.set(5, 2, 5, "pink_carpet"), d.set(6, 2, 5, "cyan_wool")
d.set(2, 1, 4, "wood_fence"), d.set(2, 2, 4, "wood_pressure_plate"), d.set(2, 1, 3, stairs("wood", "north")), d.set(2, 1, 5, stairs("wood", "south"))
d.loot(2, 1, 1, "home", "south")
d.set(3, 1, 1, "bookshelf")
d.set(4, 3, 4, "lantern[hanging=true]")
d.set(2, 3, 5, "wood_shelf[facing=east]")
d.life(4, 1, 4, "villager", "shepherd")

# ---------------------------------------------------------------- the loft: a double bed under the high side, the cradle under the low one

d.bed(1, 5, 5, "south", "light_blue"), d.bed(2, 5, 5, "south", "orange")
d.box(1, 5, 2, 3, 5, 4, "white_carpet"), d.box(2, 5, 3, 3, 5, 3, "lime_carpet")
d.set(1, 5, 4, "barrel[facing=up]"), d.set(1, 6, 4, "candle[candles=3,lit=true]")
d.set(5, 5, 6, "pink_wool"), d.set(4, 5, 6, trap("wood", "west", open=True)), d.set(5, 5, 5, trap("wood", "north", open=True))
d.set(5, 6, 6, "white_carpet")
d.set(3, 5, 6, "yellow_wool"), d.set(3, 6, 6, "red_candle[candles=1,lit=true]")
d.box(4, 5, 5, 4, 5, 5, "light_blue_carpet"), d.set(5, 5, 4, "note_block"), d.set(5, 5, 3, "yellow_carpet")
d.life(3, 5, 4, "cat")
d.set(2, 10, 4, log(BEAM, "z")), d.box(2, 9, 4, 2, 9, 4, "iron_chain[axis=y]"), d.set(2, 8, 4, "lantern[hanging=true]")
d.life(4, 5, 4, "villager")

# ---------------------------------------------------------------- below: the net, and what fell into it

for x in range(2, 7):
    for z in range(1, 5):
        d.set(x, -4 if 2 < x < 6 and 1 < z < 4 else -3, z, trap("waxed_oxidized_copper", "north", "bottom" if 2 < x < 6 and 1 < z < 4 else "bottom"))
for x, z in ((2, 1), (6, 1), (2, 4), (6, 4)):
    d.box(x, -2, z, x, -1, z, "iron_chain[axis=y]")
d.set(4, -3, 3, "red_wool")
d.box(0, -3, 1, 0, -2, 1, "iron_chain[axis=y]"), d.set(0, -4, 1, "lantern[hanging=true]")
d.set(8, -2, 5, "wood_leaves[persistent=true]"), d.set(8, -3, 5, "wood_leaves[persistent=true]")
d.save()
