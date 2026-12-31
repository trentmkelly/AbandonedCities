"""A home made from the front half of a bus, pushed out over the edge and shored up with beams.

The driver's seat is now the best chair of a small library, with a view of nothing but water. The stove stands outside under a lean-to, and on the
roof there are berries and a sunshade.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("hut_bus", "Bus over the edge", type="villager_hut", size=11, world="outpost")
E = d.size - 1
BODY, UPPER = "light_blue_concrete", "white_concrete"


def trap(kind, facing, half="bottom", open=False):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


# ---------------------------------------------------------------- what holds it up

for x in (4, 6):
    d.box(x, -1, 1, x, -1, E, log("wood_beam", "z")), d.box(x, -5, E, x, -2, E, "wood_log[axis=y]")
    for z in range(3, E):                                           # one half block down for every block
        half = -4 - (z - 3)
        if half % 2 == 0:
            d.set(x, half // 2, z, "wood")
        else:
            d.set(x, half // 2, z, slab("wood", True)), d.set(x, half // 2 + 1, z, slab("wood"))
d.box(0, -1, 8, 9, -1, 8, log("wood_beam", "x")), d.box(2, -1, 3, 8, -1, 3, log("wood_beam", "x"))
for x in (1, 9):                                                   # short props under the kitchen and the stairs
    d.box(x, -1, 5, x, -1, E, log("wood_beam", "z")), d.box(x, -4, E, x, -2, E, "wood_log[axis=y]")
    d.set(x, -2, 8, stairs("wood", "north", True)), d.set(x, -2, 9, "wood"), d.set(x, -3, 9, stairs("wood", "north", True))
d.box(0, -3, 6, 0, -1, 6, "iron_chain[axis=y]"), d.set(0, -4, 6, "decorated_pot[facing=south]"), d.box(8, -2, 3, 8, -2, 3, "iron_chain[axis=y]"), d.set(8, -3, 3, "lantern[hanging=true]")

# ---------------------------------------------------------------- floors: the bus and the porch

d.box(3, 0, 2, 7, 0, 8, BODY), d.box(4, 0, 3, 6, 0, 7, "floor")
for x in range(10):
    for z in range(6, 11):
        if z > 8 or x > 7 or x < 3:
            d.set(x, 0, z, "wood" if (x // 2 + z) % 3 else "floor")

# ---------------------------------------------------------------- the bus

d.box(3, 1, 2, 3, 1, 8, BODY), d.box(7, 1, 2, 7, 1, 8, BODY), d.box(3, 4, 2, 7, 4, 8, UPPER)
for x in (3, 7):
    for z in range(2, 9):
        d.box(x, 2, z, x, 3, z, UPPER if z in (2, 5, 8) else "glass_pane")
d.box(7, 1, 3, 7, 3, 3, "gray_stained_glass_pane"), d.set(3, 3, 4, "light_blue_stained_glass_pane"), d.set(3, 2, 7, "lime_stained_glass_pane")      # the folding door, shut for good
d.box(4, 1, 2, 6, 1, 2, BODY), d.box(4, 2, 2, 6, 3, 2, "glass_pane")
d.box(4, 0, 0, 6, 1, 1, BODY), d.set(5, 0, 0, "iron_bars"), d.set(5, 1, 0, "iron_bars"), d.box(4, 2, 1, 6, 2, 1, slab("smooth_quartz"))
d.set(4, 1, 0, "ochre_froglight[axis=z]"), d.set(6, 1, 0, "redstone_lamp")
for x, side, facing in ((3, 2, "west"), (7, 8, "east")):
    d.box(x, -1, 1, x, 0, 1, "black_concrete"), d.set(x, 1, 1, slab("smooth_quartz"))
    d.set(side, 0, 1, f"stone_button[face=wall,facing={facing}]"), d.set(side, 3, 2, f"lightning_rod[facing={facing}]"), d.set(x, 1, 2, "orange_concrete")

# where it was cut in two: a wall of whatever was there
d.box(4, 1, 8, 6, 3, 8, "wood"), d.set(4, 1, 8, "wall"), d.set(4, 2, 8, "orange_stained_glass_pane"), d.set(6, 1, 8, "accent"), d.set(6, 2, 8, "glass_pane"), d.set(5, 3, 8, "accent"), d.set(4, 3, 8, "wall")
d.door(5, 1, 8, "north")

# ---------------------------------------------------------------- the stove under its lean-to, and a pipe that has been straightened more than once

d.box(0, 1, 6, 2, 1, 6, "wall"), d.set(2, 2, 6, "accent"), d.set(2, 3, 6, "accent"), d.set(1, 2, 6, "yellow_stained_glass_pane"), d.box(0, 1, 6, 0, 2, 6, "wood_log[axis=y]")
d.box(0, 1, 9, 0, 2, 9, "wood_fence"), d.box(0, 1, 8, 0, 1, 8, "wall"), d.box(0, 1, 7, 0, 1, 7, "wood"), d.set(0, 2, 7, "iron_bars"), d.set(0, 2, 8, "lime_stained_glass_pane")
for z in range(5, 10):
    d.set(0, 3, z, slab("roof")), d.set(1, 3, z, slab("roof", True)), d.set(2, 4, z, slab("roof"))
d.set(1, 3, 8, slab("waxed_weathered_cut_copper", True)), d.set(0, 3, 8, slab("waxed_weathered_cut_copper"))
d.set(2, 1, 7, "furnace[facing=south,lit=true]"), d.set(2, 2, 7, "waxed_cut_copper"), d.box(2, 3, 7, 2, 5, 7, "waxed_copper_block"), d.box(1, 5, 7, 1, 7, 7, "waxed_copper_block"), d.box(1, 6, 7, 1, 7, 7, "trim_wall")
d.set(1, 8, 7, "campfire[facing=south,lit=true]")
d.set(1, 1, 7, "wood"), d.set(1, 2, 7, "decorated_pot[facing=south]"), d.set(2, 1, 8, "crafting_table"), d.set(2, 2, 8, "potted_fern")

# ---------------------------------------------------------------- inside: the driver reads

d.set(5, 1, 3, "lectern[facing=south]"), d.set(5, 1, 4, stairs("wood", "south"))
d.bed(4, 1, 4, "north", "red"), d.set(6, 1, 3, "bookshelf")
d.set(6, 2, 3, "potted_cornflower"), d.set(6, 1, 4, "bookshelf"), d.set(6, 2, 4, "white_candle[candles=2,lit=true]"), d.box(6, 1, 5, 6, 3, 5, "bookshelf")
d.set(6, 1, 6, "bookshelf"), d.loot(6, 2, 6, "books", "west"), d.set(6, 1, 7, "note_block"), d.set(6, 2, 7, "decorated_pot[facing=west]")
d.bed(4, 1, 6, "north", "orange"), d.set(4, 1, 7, "yellow_wool"), d.box(5, 1, 5, 5, 1, 7, "blue_carpet"), d.set(4, 3, 6, "lantern[hanging=true]"), d.set(5, 3, 4, "lantern[hanging=true]")
d.life(5, 1, 5, "villager", "librarian")

# ---------------------------------------------------------------- the stairs, and a railing for the porch

d.box(4, 4, 3, 6, 4, 7, "wood")
d.flight(8, 1, 10, "north", 4)
for i, z in enumerate((10, 9, 8, 7)):
    d.set(9, 1 + i, z, slab("wood", True)), d.set(9, 2 + i, z, "wood_fence")
d.set(8, 4, 6, "wood"), d.box(9, 1, 6, 9, 5, 6, "wood_fence"), d.set(9, 6, 6, "lantern[hanging=false]"), d.set(8, 5, 5, "wood_fence"), d.set(8, 4, 5, stairs("wood", "south", True))
d.box(8, 1, 6, 8, 1, 6, "note_block"), d.set(8, 1, 7, "note_block"), d.set(8, 2, 6, "potted_blue_orchid"), d.set(9, 1, 8, "wood_fence"), d.box(9, 1, 7, 9, 3, 7, "wood_fence"), d.set(9, 2, 8, "wood_fence")
d.set(0, 1, 9, "yellow_concrete"), d.set(0, 2, 9, "wood_fence"), d.box(0, 1, 10, 0, 2, 10, "wood_fence"), d.set(0, 3, 10, "lantern[hanging=false]")
d.set(1, 1, 10, "rooted_dirt"), d.set(1, 2, 10, "poppy"), d.set(2, 1, 10, "rooted_dirt"), d.set(2, 2, 10, "allium")
d.box(3, 4, 9, 7, 4, 9, "yellow_wool"), d.set(4, 4, 9, "white_wool"), d.set(6, 4, 9, "white_wool"), d.box(3, 1, 9, 3, 3, 9, "wood_fence"), d.box(7, 1, 9, 7, 3, 9, "wood_fence"), d.set(6, 3, 9, "lantern[hanging=true]")
d.set(4, 1, 9, "rooted_dirt"), d.set(4, 2, 9, "pink_tulip"), d.set(6, 1, 9, stairs("wood", "north"))

# ---------------------------------------------------------------- the roof: beans, two chairs and a sunshade

for x in range(3, 8):
    d.set(x, 5, 2, "wood_fence"), d.set(x, 5, 8, "wood_fence")
for z in range(2, 9):
    d.set(3, 5, z, "wood_fence"), d.set(7, 5, z, "wood_fence" if z != 6 else None)
d.blocks.pop((7, 5, 6), None)
d.box(4, 5, 3, 4, 5, 3, "rooted_dirt"), d.set(4, 6, 3, "sweet_berry_bush[age=3]"), d.set(5, 5, 3, "composter[level=8]"), d.set(6, 5, 3, "rooted_dirt"), d.set(6, 6, 3, "sweet_berry_bush[age=2]")
d.box(5, 5, 5, 5, 7, 5, "wood_fence")
for x in range(3, 8):
    for z in range(3, 8):
        far = max(abs(x - 5), abs(z - 5))
        if far == 2 and abs(x - 5) == abs(z - 5):
            continue
        cloth = "red" if x == 5 or z == 5 else "white"
        d.set(x, 9 if far == 0 else 8, z, f"{cloth}_wool") if far < 2 else d.set(x, 7, z, f"{cloth}_wool")
d.set(5, 8, 5, "wood_fence")
d.set(4, 5, 7, stairs("wood", "south")), d.set(5, 5, 7, slab("wood", True)), d.set(5, 6, 7, "potted_red_tulip"), d.set(4, 5, 5, "note_block")
d.life(6, 5, 5, "villager", "farmer")

d.save()
