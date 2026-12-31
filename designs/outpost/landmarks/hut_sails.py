"""The weaver's loft: a workshop under one huge patched sail, with long coloured cloths hung out to dry over the water.

Wool is dyed in vats on the roof, under the sail, and the wet cloths go over poles that reach far out behind the house.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("hut_sails", "Weaver's loft", type="villager_hut", size=9, world="outpost")
E = d.size - 1


def trap(kind, facing, half="bottom", open=False):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


# ---------------------------------------------------------------- what holds it up: a fan of beams from two posts

for x in (1, 7):
    d.box(x, -1, 2, x, -1, E, log("wood_beam", "z")), d.box(x, -5, E, x, -2, E, "wood_log[axis=y]")
    for z in range(3, E):                                           # one half block down for every block
        half = -4 - (z - 3)
        if half % 2 == 0:
            d.set(x, half // 2, z, "wood")
        else:
            d.set(x, half // 2, z, slab("wood", True)), d.set(x, half // 2 + 1, z, slab("wood"))
d.box(0, -1, 3, 8, -1, 3, log("wood_beam", "x")), d.box(2, -5, E, 6, -5, E, log("wood_beam", "x"))
d.box(3, -2, 3, 3, -1, 3, "wood_log[axis=y]")                            # the foot of the mast
for x, z, low, colour in ((2, 5, -3, "magenta"), (4, 4, -4, "yellow"), (5, 6, -3, "cyan"), (4, 7, -2, "orange")):
    d.box(x, low + 1, z, x, -1, z, "iron_chain[axis=y]"), d.set(x, low, z, f"{colour}_wool")

# ---------------------------------------------------------------- floors

for x in range(9):
    for z in range(2, 9):
        inside = 1 <= x <= 5 and 4 <= z <= 6
        d.set(x, 0, z, "floor" if inside else "wood" if (x // 2 + z) % 3 else "floor")

# ---------------------------------------------------------------- the workshop: every wall another

d.box(0, 1, 3, 0, 4, 7, lambda x, y, z: "wall" if y < 3 else "wood"), d.box(6, 1, 3, 6, 4, 7, "accent")
d.box(1, 1, 7, 5, 4, 7, "wall"), d.box(1, 1, 3, 5, 4, 3, "wood")
for x, z in ((0, 3), (6, 3), (0, 7), (6, 7)):
    d.box(x, 1, z, x, 4, z, "wood_log[axis=y]")
d.box(1, 1, 3, 5, 1, 3, "wall"), d.box(1, 2, 3, 2, 3, 3, "glass_pane"), d.set(4, 2, 3, "light_blue_stained_glass_pane"), d.set(5, 2, 3, "glass_pane"), d.set(4, 3, 3, "glass_pane"), d.set(5, 3, 3, "yellow_stained_glass_pane")
d.box(0, 2, 5, 0, 3, 5, "glass_pane"), d.box(0, 2, 4, 0, 3, 4, "pink_terracotta"), d.set(0, 1, 6, "cyan_terracotta"), d.set(0, 2, 6, "cyan_terracotta")
d.box(1, 2, 7, 2, 3, 7, "glass_pane"), d.set(1, 3, 7, "magenta_stained_glass_pane"), d.set(6, 2, 4, "glass_pane"), d.set(6, 2, 5, "orange_stained_glass_pane")
d.door(4, 1, 7, "north"), d.box(5, 1, 7, 5, 2, 7, "white_concrete")
d.box(0, 5, 3, 6, 5, 7, "wood")
d.box(0, 5, 8, 6, 5, 8, slab("roof")), d.box(4, 5, 8, 5, 5, 8, slab("waxed_weathered_cut_copper"))

# ---------------------------------------------------------------- the stairs to the roof

d.flight(7, 1, 7, "north", 5)
for i, z in enumerate((7, 6, 5, 4, 3)):
    d.set(8, 1 + i, z, slab("wood", True)), d.set(8, 2 + i, z, "wood_fence")
d.box(8, 1, 2, 8, 6, 2, "wood_log[axis=y]"), d.set(8, 7, 2, "lantern[hanging=false]")
d.box(8, 1, 3, 8, 4, 3, "wood_fence"), d.box(8, 1, 5, 8, 2, 5, "wood_fence"), d.set(8, 1, 6, "wood_fence"), d.set(8, 1, 4, "wood_fence")
d.set(7, 5, 2, "wood"), d.set(7, 6, 2, "wood_fence")
d.box(0, 1, 2, 7, 1, 2, "wood_fence"), d.set(3, 1, 2, "wood_log[axis=y]")
d.set(7, 1, 3, "white_wool"), d.set(7, 1, 4, "light_gray_wool"), d.set(7, 2, 3, "orange_wool"), d.set(7, 3, 3, "white_carpet")

# ---------------------------------------------------------------- inside: loom, bed, and shelves of yarn

d.set(5, 1, 4, "loom[facing=west]"), d.set(5, 1, 5, "wood"), d.set(5, 2, 5, "potted_blue_orchid")
d.box(2, 1, 5, 4, 1, 5, "red_carpet"), d.life(4, 1, 5, "villager", "shepherd"), d.box(2, 1, 4, 4, 1, 4, "orange_carpet")
d.bed(1, 1, 5, "north", "magenta"), d.loot(1, 1, 6, "home", "east"), d.set(3, 2, 6, "white_candle[candles=3,lit=true]")
d.set(2, 1, 6, "furnace[facing=north,lit=true]"), d.set(3, 1, 6, "note_block")
for x, colour in enumerate(("red", "yellow", "lime", "light_blue", "purple"), 1):
    d.set(x, 4, 4, f"{colour}_wool")
d.set(3, 4, 5, "lantern[hanging=true]"), d.set(5, 1, 6, "yellow_wool"), d.set(5, 2, 6, "pink_wool"), d.set(5, 3, 6, "cyan_wool")

# ---------------------------------------------------------------- the front: the day's yarn, a wheel to spin it, flowers

d.box(0, 1, 8, 0, 2, 8, "wood_fence"), d.set(1, 1, 8, "light_blue_wool"), d.set(2, 1, 8, "pink_wool")
d.set(1, 4, 8, "lantern[hanging=true]"), d.set(3, 1, 8, "rooted_dirt"), d.set(3, 2, 8, "allium")
d.box(8, 1, 8, 8, 2, 8, "wood_fence"), d.set(8, 3, 8, "lantern[hanging=false]")

# ---------------------------------------------------------------- the roof: vats of dye behind a railing

d.box(0, 6, 3, 6, 6, 3, "wood_fence"), d.box(0, 6, 3, 0, 6, 7, "wood_fence"), d.box(0, 6, 7, 6, 6, 7, "wood_fence"), d.box(6, 6, 4, 6, 6, 7, "wood_fence")
d.clear(6, 6, 3, 6, 6, 4), d.set(6, 6, 2, "wood_fence")
for x, colour in ((1, "red"), (2, "yellow"), (4, "blue"), (5, "lime")):
    d.set(x, 6, 6, log("wood_beam")), d.set(x, 7, 6, f"{colour}_carpet")
d.set(1, 6, 4, "campfire[facing=south,lit=true]")

# ---------------------------------------------------------------- the mast, the yard and the sail

d.box(3, 1, 3, 3, 11, 3, "wood_log[axis=y]"), d.box(3, 12, 3, 3, 13, 3, "wood_fence"), d.set(3, 14, 3, "lightning_rod[facing=up]")
TOP = [8, 9, 10, 10, 11, 12, 13, 14, 14]
PATCH = {(7, 12): "orange", (7, 11): "orange", (6, 11): "orange", (6, 12): "orange", (4, 9): "light_blue", (4, 8): "light_blue", (5, 9): "light_blue",
         (8, 9): "yellow", (8, 8): "yellow", (7, 8): "yellow", (2, 9): "pink", (2, 8): "pink", (8, 13): "red", (8, 12): "red"}
for x in range(9):
    d.set(x, TOP[x], 4, log("wood_beam", "x"))
    for y in range(8, TOP[x]):
        full = 3 <= x <= 7 and 8 < y < TOP[x] - 1 or 4 <= x <= 6 and y == 8       # the wind is in it
        d.set(x, y, 5 if full else 4, PATCH.get((x, y), "white") + "_wool")
d.box(8, 7, 4, 8, 7, 4, "iron_chain[axis=y]"), d.box(0, 7, 4, 0, 7, 4, "iron_chain[axis=y]")
d.set(2, 13, 3, "red_wool")

# ---------------------------------------------------------------- cloths out to dry, far over the edge

for x in (0, 3, 6):
    d.box(x, 5, 0, x, 5, 2, log("wood_beam", "z")), d.set(x, 4, 2, stairs("wood", "south", True))
d.box(0, 5, 0, 8, 5, 0, log("wood_beam", "x"))
CLOTHS = {1: "rrrrrrro", 2: "rroorrro", 4: "ywywy", 5: "ywywy", 7: "lllccccb", 8: "mpmp"}       # from the pole down, one letter a block
DYE = {"r": "red", "o": "orange", "y": "yellow", "w": "white", "l": "light_blue", "c": "cyan", "b": "blue", "m": "magenta", "p": "pink"}
for x, cloth in CLOTHS.items():
    for i, c in enumerate(cloth):
        d.set(x, 4 - i, 0, DYE[c] + "_wool")

d.save()
