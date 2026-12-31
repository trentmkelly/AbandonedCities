"""The goat keeper's: a goat, a hen, a feed store, and a bed up under the roof where the hay is warm.

The stairs to the loft divide the pen from the yard. Under the balcony the animals have their shelter, and on the ridge stands a big painted
rooster that somebody carried home from a city roof.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("hut_goats", "Goat pen", type="villager_hut", size=9, world="outpost")
E = d.size - 1
LEAVES = "wood_leaves[persistent=true]"


def trap(kind, facing, half="bottom", open=False):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


# ---------------------------------------------------------------- what holds it up: two frames that lean on the bridge

for x in (1, 6):
    d.box(x, -1, 0, x, -1, E, log("wood_beam", "z")), d.box(x, -5, E, x, -2, E, "wood_log[axis=y]")
    for z in range(2, E):                                           # one half block down for every block
        half = -4 - (z - 2)
        if half % 2 == 0:
            d.set(x, half // 2, z, "wood")
        else:
            d.set(x, half // 2, z, slab("wood", True)), d.set(x, half // 2 + 1, z, slab("wood"))
d.box(0, -1, 1, 8, -1, 1, log("wood_beam", "x")), d.box(0, -1, 5, 8, -1, 5, log("wood_beam", "x"))
d.box(2, -4, 7, 5, -4, 7, "wood_fence")
# hay in a net, a bucket, and whatever took root in the gutter
for x in (3, 4):
    for z in (2, 3):
        d.set(x, -3, z, "hay_block[axis=x]"), d.set(x, -4, z, trap("iron", "north", "top"))
d.box(3, -2, 3, 3, -1, 3, "iron_chain[axis=y]"), d.box(4, -2, 2, 4, -1, 2, "iron_chain[axis=y]")
d.box(8, -3, 3, 8, -1, 3, "iron_chain[axis=y]"), d.set(8, -4, 3, "cauldron")
d.set(0, -1, 3, LEAVES), d.set(0, -2, 3, LEAVES), d.set(0, -1, 4, LEAVES)

# ---------------------------------------------------------------- the floor: boards, and turf where the animals are

for x in range(9):
    for z in range(9):
        pen = 1 <= x <= 7 and 1 <= z <= 2 or 5 <= x <= 7 and 1 <= z <= 4
        d.set(x, 0, z, ("moss_block", "coarse_dirt", "moss_block", "podzol")[(x * 3 + z * 5) % 4] if pen else "floor" if x < 4 and z < 8 else "wood" if (x + z // 3) % 4 else "floor")

# ---------------------------------------------------------------- the feed store

d.box(0, 1, 3, 0, 3, 7, "wall"), d.box(0, 1, 3, 3, 3, 3, "accent"), d.box(1, 1, 7, 3, 3, 7, "wood")
d.box(0, 1, 5, 0, 2, 5, "yellow_concrete")
for x, z in ((0, 3), (0, 7), (3, 7)):
    d.box(x, 1, z, x, 3, z, "wood_log[axis=y]")
d.set(0, 2, 4, "glass_pane"), d.set(0, 2, 6, "light_blue_stained_glass_pane")
d.clear(1, 1, 7, 2, 3, 7), d.set(1, 3, 7, stairs("wood", "west", True)), d.set(2, 3, 7, stairs("wood", "east", True))
d.set(1, 1, 7, "wood_fence_gate[facing=south,open=false]")

d.box(0, 4, 1, 4, 4, 2, "wood"), d.box(0, 4, 3, 3, 4, 7, "floor")

# ---------------------------------------------------------------- the stairs up, with a railing towards the pen

d.flight(4, 1, 6, "north", 4)
for i, z in enumerate((6, 5, 4, 3)):
    d.set(5, 1 + i, z, slab("wood", True)), d.set(5, 2 + i, z, "wood_fence")
d.box(5, 1, 2, 5, 5, 2, "wood_log[axis=y]"), d.set(5, 6, 2, "lantern[hanging=false]")
d.box(4, 1, 3, 4, 2, 3, "wood"), d.set(4, 1, 4, "wood")
d.box(5, 1, 6, 5, 1, 6, "wood_log[axis=y]")
d.set(5, 1, 5, "light_gray_concrete"), d.set(5, 1, 4, "wood_fence")

# ---------------------------------------------------------------- balcony over the water

d.box(0, 5, 1, 4, 5, 1, "wood_fence"), d.set(0, 5, 2, "wood_fence")
for x, plant in ((1, "azalea"), (3, "oxeye_daisy")):                        # window boxes on the outside of the railing
    d.set(x, 5, 0, "rooted_dirt"), d.set(x, 6, 0, plant)
d.set(5, 4, 1, "wood"), d.set(5, 5, 1, "wood_fence")
d.box(0, 1, 1, 0, 3, 1, "wood_log[axis=y]")

# ---------------------------------------------------------------- the loft

d.walls(0, 5, 3, 3, 6, 7, "wall"), d.box(0, 5, 3, 3, 6, 3, "wood"), d.box(1, 7, 3, 2, 7, 3, "wood"), d.box(1, 7, 7, 2, 7, 7, "accent")
d.box(3, 5, 5, 3, 6, 5, "red_terracotta"), d.box(0, 5, 4, 0, 5, 4, "accent")
for z in range(2, 9):
    d.set(0, 7, z, stairs("roof", "east")), d.set(3, 7, z, stairs("roof", "west"))
    d.set(1, 8, z, stairs("roof", "east")), d.set(2, 8, z, stairs("roof", "west"))
d.set(3, 7, 4, stairs("waxed_weathered_cut_copper", "west")), d.set(3, 7, 5, stairs("waxed_weathered_cut_copper", "west"))
d.door(2, 5, 3, "south")
d.set(0, 6, 5, "orange_stained_glass_pane"), d.box(1, 6, 7, 2, 6, 7, "glass_pane"), d.set(3, 6, 6, "glass_pane")
d.set(1, 5, 8, "rooted_dirt"), d.set(2, 5, 8, "rooted_dirt"), d.set(1, 6, 8, "poppy"), d.set(2, 6, 8, "dandelion")
d.set(1, 4, 8, stairs("wood", "north", True)), d.set(2, 4, 8, stairs("wood", "north", True)), d.set(0, 5, 8, trap("wood", "west", open=True)), d.set(3, 5, 8, trap("wood", "east", open=True))
d.bed(1, 5, 5, "south", "lime"), d.set(2, 5, 6, "hay_block[axis=x]"), d.set(2, 6, 6, "white_candle[candles=1,lit=true]")
d.set(2, 5, 5, "green_carpet"), d.set(2, 5, 4, "green_carpet"), d.set(1, 5, 4, "note_block"), d.set(1, 6, 4, "lantern[hanging=false]")

# ---------------------------------------------------------------- inside the store

d.set(1, 1, 4, "hay_block[axis=y]"), d.set(1, 2, 4, "hay_block[axis=x]"), d.set(1, 1, 5, "hay_block[axis=z]"), d.set(2, 1, 4, "note_block"), d.set(2, 2, 4, "note_block")
d.set(3, 1, 4, "water_cauldron[level=3]"), d.loot(1, 1, 6, "kitchen", "east"), d.set(3, 1, 5, "brown_carpet"), d.set(2, 3, 5, "lantern[hanging=true]")
d.set(3, 1, 6, "hay_block[axis=y]"), d.set(3, 2, 4, "wood_shelf[facing=south]")
d.life(2, 1, 6, "villager", "leatherworker")

# ---------------------------------------------------------------- the pen: a fence of headboards, bars and one good car roof to stand on

for x in range(9):
    d.set(x, 1, 0, "wood_fence")
for z in range(0, 9):
    d.set(8, 1, z, "wood_fence")
d.box(5, 1, 5, 7, 1, 5, "wood_fence"), d.set(7, 1, 5, "wood_fence_gate[facing=south,open=false]")
d.box(0, 1, 2, 0, 1, 2, "light_blue_concrete"), d.set(0, 2, 2, "wood_fence"), d.set(0, 1, 0, "wood_log[axis=y]"), d.set(0, 2, 0, "wood_fence")
for x, z, board in ((2, 0, "wood"), (3, 0, "wood"), (6, 0, "white_concrete"), (8, 2, "red_concrete"), (8, 3, "red_concrete"), (8, 4, "wood")):
    d.set(x, 1, z, board), d.set(x, 2, z, slab("wood") if board == "wood" else "gray_stained_glass_pane" if board[0] == "r" else "iron_bars")
d.box(8, 1, 0, 8, 3, 0, "wood_log[axis=y]"), d.set(8, 4, 0, "lantern[hanging=false]")
d.box(8, 1, 5, 8, 2, 5, "wood_log[axis=y]")
d.set(6, 1, 2, "cobbles"), d.set(6, 1, 3, "cobbles_slab"), d.set(6, 2, 2, "cobbles_slab")
d.set(6, 1, 4, "water_cauldron[level=2]"), d.set(1, 1, 1, "hay_block[axis=x]"), d.set(1, 1, 2, "yellow_carpet"), d.set(2, 1, 1, "yellow_carpet")
d.life(5, 1, 3, "goat"), d.life(3, 1, 2, "chicken")

# ---------------------------------------------------------------- the yard

d.set(7, 1, 7, "hay_block[axis=y]"), d.set(7, 2, 7, "hay_block[axis=x]"), d.set(7, 1, 8, "note_block"), d.set(7, 2, 8, "potted_red_tulip")
d.box(8, 2, 8, 8, 3, 8, "wood_fence"), d.set(8, 4, 8, "lantern[hanging=false]")
d.set(0, 1, 8, "wood_log[axis=y]"), d.set(0, 2, 8, LEAVES), d.set(1, 1, 8, "note_block"), d.set(1, 2, 8, "white_wool")

# ---------------------------------------------------------------- the rooster

ROOSTER = ["...RR.", "...WWO", "B.WWWr", "BBWWW.", "..Y..."]
PAINT = {"R": "red_concrete", "W": "white_concrete", "O": "orange_concrete", "r": "red_wool", "B": "blue_concrete", "Y": "wood_fence"}
for row, line in enumerate(ROOSTER):
    for x, c in enumerate(line):
        if c != ".":
            d.set(x, 13 - row, 5, PAINT[c])
for z in (4, 6):
    d.set(3, 10, z, "orange_terracotta"), d.set(2, 10, z, "orange_terracotta"), d.set(4, 12, z, f"polished_blackstone_button[face=wall,facing={'north' if z < 5 else 'south'}]")

d.save()
