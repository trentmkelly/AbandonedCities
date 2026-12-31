"""The fisherman lives under his old boat, turned over and set on posts, rudder and all. Behind it, stairs go down to a
landing stage with a ladder to the water. The boat he uses now hangs in chains beside it, whether the river is high or low.
A cloth carp swims in the wind at the top of the mast, and stockfish dries under the eaves.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("hut_fisher", "The upturned boat", type="villager_hut", size=9, world="outpost")
BEAM, LOG = "wood_beam", "wood_log"
NET = "waxed_oxidized_copper_bars"
RED = "mangrove"


def trap(kind, facing, half="bottom", open=False):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def strut(x, y, z, n):
    """A brace that leaves the bridge at layer y and climbs away from it, n blocks to the north and up."""
    d.box(x, y, z, x, -1, z, log(LOG))
    for i in range(n):
        d.set(x, y + i, z - i, stairs("wood", "north"))
        d.set(x, y + i, z - i - 1, stairs("wood", "south", top=True))


# ---------------------------------------------------------------- posts, braces and the deck

for x, z in ((3, 2), (7, 2), (0, 5), (0, 8), (2, 0)):
    d.box(x, -6, z, x, -1 if x else 0, z, log(LOG))
d.clear(2, -4, 0, 2, -1, 0)
strut(3, -5, 8, 4), strut(7, -5, 8, 4)
for x in (3, 7):
    d.box(x, -1, 1, x, -1, 8, log(BEAM, "z"))
d.box(0, -1, 7, 8, -1, 7, log(BEAM, "x")), d.box(2, -1, 2, 8, -1, 2, log(BEAM, "x"))
d.box(3, 0, 2, 7, 0, 7, "floor"), d.box(0, 0, 6, 2, 0, 8, "wood"), d.box(3, 0, 8, 8, 0, 8, "wood"), d.box(8, 0, 6, 8, 0, 8, "wood")
d.box(2, 0, 1, 2, 0, 5, log(BEAM, "z")), d.box(8, 0, 2, 8, 0, 5, log(BEAM, "z")), d.box(3, 0, 1, 7, 0, 1, log(BEAM, "x"))

# ---------------------------------------------------------------- the hut: 3 by 4 inside

d.walls(3, 1, 2, 7, 3, 7, "wood")
d.box(3, 1, 7, 7, 3, 7, "wall"), d.box(7, 1, 3, 7, 3, 6, "accent")
for x, z in ((3, 2), (7, 2), (3, 7), (7, 7)):
    d.box(x, 1, z, x, 3, z, log(LOG))
d.door(5, 1, 7, "north"), d.set(5, 3, 7, log(LOG, "x"))
d.set(4, 2, 7, "light_blue_stained_glass_pane"), d.set(6, 2, 7, "glass_pane"), d.set(6, 1, 7, "yellow_concrete"), d.set(4, 1, 7, "accent")
d.set(7, 2, 4, "glass_pane"), d.set(7, 2, 5, "glass_pane"), d.set(3, 2, 5, "lime_stained_glass_pane"), d.set(5, 2, 2, "glass_pane"), d.set(3, 1, 5, "light_blue_concrete"), d.set(3, 1, 4, "light_blue_concrete")

# ---------------------------------------------------------------- the old boat: planks, a blue stripe, a red bottom. Its bow points out over the water

KEEL = 5
HALF = {0: 0, 1: 1, 2: 2, 3: 3, 4: 3, 5: 3, 6: 3, 7: 3, 8: 3}                # Half its width for each z
for z, w in HALF.items():
    if w == 0:
        d.box(KEEL, 4, z, KEEL, 6, z, log(LOG)), d.set(KEEL, 7, z, slab("wood"))
        continue
    for off in {-w, w}:
        d.set(KEEL + off, 4, z, log(BEAM, "z")), d.set(KEEL + off, 5, z, "light_blue_concrete")
    for sign, side in ((-1, "east"), (1, "west")):
        d.set(KEEL + sign * w, 6, z, stairs(RED, side))
        if w == 3:
            d.set(KEEL + sign * 2, 6, z, RED + "_planks"), d.set(KEEL + sign * 2, 7, z, stairs(RED, side))
        if w > 1:
            d.set(KEEL + sign, 7 if w == 3 else 6, z, RED + "_planks")
    d.set(KEEL, 7 if w == 3 else 6, z, RED + "_planks")
    d.set(KEEL, 8 if w == 3 else 7, z, log(LOG, "z"))
d.box(3, 4, 2, 7, 5, 2, "wood"), d.box(3, 4, 7, 7, 4, 7, "wood"), d.box(4, 6, 2, 6, 6, 2, RED + "_planks")
# the stern faces the road, with its portholes, screw and rudder
d.box(3, 4, 8, 7, 4, 8, log(BEAM, "x")), d.box(3, 5, 8, 7, 5, 8, "light_blue_concrete"), d.box(3, 6, 8, 7, 6, 8, "white_concrete")
d.set(3, 5, 8, "yellow_stained_glass"), d.set(7, 5, 8, "yellow_stained_glass")
d.set(KEEL, 6, 8, "waxed_copper_grate"), d.set(4, 6, 8, trap("waxed_copper", "south", open=True)), d.set(6, 6, 8, trap("waxed_copper", "south", open=True))
d.set(KEEL, 8, 8, log(LOG)), d.box(KEEL, 9, 8, KEEL, 9, 7, "waxed_weathered_cut_copper"), d.set(KEEL, 10, 8, "waxed_weathered_cut_copper")

# ---------------------------------------------------------------- down to the landing stage

d.box(0, -5, 1, 3, -5, 4, "wood"), d.box(0, -5, 0, 2, -5, 0, log(BEAM, "x")), d.box(0, -5, 5, 2, -5, 5, log(BEAM, "x"))
d.flight(1, -4, 1, "south", 5, under=None)
for i in range(5):
    d.set(0, -4 + i, 1 + i, log(BEAM, "z")), d.set(0, -3 + i, 1 + i, "wood_fence")
    for y in range(-4, -4 + i):
        d.set(0, y, 1 + i, "wood_fence" if i % 2 else NET)
for x in (0, 1, 2):
    d.set(x, -4, 0, "wood_fence")
d.box(2, -4, 5, 2, -4, 5, "wood_fence"), d.set(1, -4, 5, "wood_fence")
d.set(2, -3, 0, "lantern")
d.box(3, -6, 0, 3, -5, 0, "ladder[facing=east]")
d.set(3, -4, 4, "barrel[facing=up]"), d.set(1, -3, 0, "wood_fence"), d.set(0, -3, 0, log(LOG))
d.set(3, -4, 0, "wood_fence_gate[facing=south,open=false]"), d.set(4, -5, 1, "wood"), d.set(4, -4, 1, "wood_fence")
d.box(2, 1, 1, 2, 1, 4, "wood_fence")
d.box(0, -6, 0, 0, 12, 0, log(LOG))
d.set(0, 1, 5, "wood_fence"), d.box(0, 1, 6, 0, 1, 8, "wood_fence"), d.set(2, 1, 5, "wood_fence")
d.set(8, 1, 6, "wood_fence"), d.set(8, 1, 7, "wood_fence"), d.set(8, 1, 8, "wood_fence")

# ---------------------------------------------------------------- the boat he uses

for z in range(1, 7):
    if z in (1, 6):
        d.set(5, -4, z, stairs("wood", "south" if z == 1 else "north", top=True)), d.set(5, -3, z, "orange_concrete" if z == 1 else "wood")
        d.set(4, -3, z, stairs("wood", "south" if z == 1 else "north", top=True) if z == 6 else None), d.set(6, -3, z, stairs("wood", "north", top=True) if z == 6 else None)
        continue
    d.set(4, -4, z, stairs("wood", "east", top=True)), d.set(6, -4, z, stairs("wood", "west", top=True)), d.set(5, -4, z, "wood")
    d.set(4, -3, z, "orange_concrete" if z != 3 else None), d.set(6, -3, z, "orange_concrete")
d.set(5, -3, 3, slab("wood")), d.set(5, -3, 5, slab("wood"))
d.set(5, -3, 4, "barrel[facing=up]")
for z in (1, 6):
    d.set(5, -2, z, "iron_chain[axis=y]"), d.set(5, -1, z, log(BEAM, "x") if z == 1 else "iron_chain[axis=y]")
d.box(3, -1, 1, 7, -1, 1, log(BEAM, "x"))

# ---------------------------------------------------------------- the catch, and the nets

d.box(8, 3, 2, 8, 3, 7, log(LOG, "z"))
for z in (2, 3, 5, 7):
    d.set(8, 2, z, "pointed_dripstone[vertical_direction=down,thickness=tip]")
d.set(8, 2, 4, "pointed_dripstone[vertical_direction=down,thickness=frustum]"), d.set(8, 1, 4, "pointed_dripstone[vertical_direction=down,thickness=tip]")
d.set(8, 2, 6, "lantern[hanging=true]")
d.box(4, 1, 1, 6, 3, 1, NET), d.box(3, 1, 1, 3, 2, 1, NET)
d.box(8, -2, 2, 8, -1, 5, NET), d.set(8, -3, 3, NET), d.set(8, -3, 4, NET), d.set(8, -3, 5, "orange_wool"), d.set(8, -3, 2, "white_wool"), d.set(8, -1, 2, log(BEAM, "x"))

# ---------------------------------------------------------------- the carp

for x, y, block in ((1, 12, "white"), (1, 11, "white"), (2, 12, "orange"), (2, 11, "white"), (3, 12, "red"), (3, 11, "orange"), (4, 12, "orange"), (4, 11, "white"), (5, 12, "red"),
                    (6, 13, "orange"), (6, 11, "orange")):
    d.set(x, y, 0, block + "_wool")
d.set(1, 12, 0, "black_wool"), d.set(3, 13, 0, "red_wool"), d.set(0, 13, 0, "wood_fence")

# ---------------------------------------------------------------- on the deck

d.set(1, 1, 8, "wood_fence"), d.set(0, 2, 8, "lantern")
d.set(8, 1, 7, "barrel[facing=up]"), d.set(8, 2, 7, "pointed_dripstone[vertical_direction=down,thickness=tip]")
d.set(3, 1, 8, "barrel[facing=south]"), d.set(3, 2, 8, "potted_blue_orchid"), d.set(7, 1, 8, stairs("wood", "east"))
d.set(6, 3, 8, "lantern[hanging=true]")

# ---------------------------------------------------------------- inside

d.bed(4, 1, 4, "north", "cyan"), d.loot(5, 1, 3, "warehouse", "south")
d.set(6, 1, 3, "furnace[facing=west,lit=true]"), d.box(6, 2, 3, 6, 10, 3, "cobblestone_wall")
d.set(6, 1, 5, "barrel[facing=up]"), d.set(6, 2, 5, "light_blue_candle[candles=3,lit=true]"), d.set(6, 1, 6, stairs("wood", "east"))
d.set(4, 1, 6, "water_cauldron[level=3]"), d.set(5, 1, 5, "light_blue_carpet"), d.set(5, 1, 4, "light_blue_carpet"), d.set(5, 1, 6, "blue_carpet"), d.set(4, 1, 5, "blue_carpet")
d.set(4, 3, 3, "wood_shelf[facing=east]"), d.box(5, 5, 4, 5, 6, 4, "iron_chain[axis=y]"), d.set(5, 4, 4, "lantern[hanging=true]")
d.box(4, 4, 5, 6, 4, 5, log(LOG, "x")), d.box(4, 4, 3, 6, 4, 3, log(LOG, "x")), d.set(6, 4, 3, "cobblestone_wall")
for x in (3, 7):                                          # The hull rests on a beam along the top of each wall
    d.box(x, 4, 3, x, 4, 6, log(BEAM, "z"))
d.life(5, 1, 5, "villager", "fisherman"), d.life(1, 1, 7, "cat")
d.save()
