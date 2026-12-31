"""A furniture van that jack-knifed across the road: armchairs, wardrobes and a bath lie all over the asphalt.

From afar it is roadblock 1 again, lookout post and all. Behind it lies the same sort of camp, but nobody is there. The mats are rolled
up, the kettle stands on cold ashes, dust sheets cover what is left of the load. Only the table is laid, and on the cake a candle is burning.

Drawn with the cab in the east and turned round at the end, so everything below is the other way about.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log, mirrored

d = Design("roadblock_3", "Furniture van", type="roadblock", size=17, world="outpost")
TYRE = "black_concrete"


def trap(kind, facing, half="bottom", open=True):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def rows(y, z, plan, key):
    """Draws one layer from text: a line for each z, a letter for each x."""
    for i, line in enumerate(plan):
        for x, letter in enumerate(line):
            if letter in key:
                d.set(x, y, z + i, key[letter])


# ---------------------------------------------------------------- stains
for x, z in ((13, 15), (12, 15), (12, 16), (10, 15), (9, 15), (9, 14), (8, 14), (10, 11), (9, 11), (9, 12)):
    if math.hypot(x - 8, z - 8) <= 8:
        d.set(x, 0, z, "black_concrete")

# ---------------------------------------------------------------- the trailer, x 2-13, z 7-10
RUST = {(3, 3), (4, 3), (4, 4), (8, 5), (9, 5), (12, 3), (12, 4)}


def skin(x, y, z):
    if (x, y) in RUST and (x + z) % 4:
        return "brown_terracotta" if (x + y) % 2 else "orange_terracotta"
    if y == 4:
        return "green_terracotta" if (x + z) % 2 else "green_concrete"
    return "white_concrete" if (x + z) % 2 else "light_gray_wool"


d.box(2, 2, 7, 13, 2, 10, "gray_concrete")
d.walls(2, 3, 7, 13, 5, 10, skin)
d.box(2, 6, 7, 13, 6, 10, lambda x, y, z: "light_gray_concrete" if (x * 3 + z * 5) % 13 else "brown_terracotta")
for z in (7, 10):
    for x in (2, 13):
        d.box(x, 3, z, x, 5, z, "light_gray_concrete")
    for x in (3, 4, 6):
        d.set(x, 1, z, TYRE)
    d.set(9, 1, z, "iron_bars")
d.box(3, 1, 8, 3, 1, 9, "gray_concrete")
d.box(6, 1, 8, 6, 1, 9, "gray_concrete")
d.clear(3, 1, 10, 3, 1, 10)
d.clear(2, 3, 8, 2, 5, 9)                                      # rear doors: one flung back, one gone
for y in (3, 4, 5):
    d.set(2, y, 11, trap("iron", "south"))
    d.set(3, y, 11, trap("iron", "south"))
d.set(2, 2, 7, "red_concrete")
d.set(2, 2, 10, "red_concrete")
d.box(3, 2, 8, 12, 2, 9, "wood")
d.clear(6, 3, 10, 7, 4, 10)                                    # torn side
d.set(6, 4, 10, "iron_bars")
d.set(8, 5, 10, "iron_bars")
d.set(8, 3, 11, trap("iron", "south"))
d.clear(5, 6, 9, 5, 6, 9)                                      # and a hole in the roof that lets the rain in
d.set(5, 6, 9, "iron_bars")

# ---------------------------------------------------------------- the tractor, x 10-13, folded round to face south
PAINT = "green_concrete"
d.box(11, 1, 8, 12, 1, 11, "gray_concrete")
d.box(10, 2, 11, 13, 2, 11, "gray_concrete")
for x in (10, 13):
    for z in (8, 9):
        d.set(x, 1, z, TYRE)
    d.set(x, 1, 13, TYRE)
    d.set(x, 1, 12, "light_gray_concrete")
d.box(10, 2, 12, 13, 5, 14, PAINT)
d.clear(11, 3, 12, 12, 4, 13)
d.box(11, 3, 12, 12, 4, 12, "brown_wool")
d.box(10, 1, 14, 13, 1, 14, "light_gray_concrete")
d.set(10, 2, 14, "chiseled_quartz_block")
d.set(13, 2, 14, "chiseled_quartz_block")
d.box(11, 2, 14, 12, 2, 14, "polished_blackstone")
d.box(10, 3, 14, 13, 4, 14, "black_stained_glass")
d.clear(12, 3, 14, 13, 3, 14)
d.set(12, 3, 14, "black_stained_glass_pane")
for x in (10, 13):
    d.set(x, 3, 13, "black_stained_glass")
    d.set(x, 4, 13, "black_stained_glass")
for x in (11, 12):
    d.set(x, 3, 13, stairs("polished_blackstone", "north"))
for x in range(10, 14):
    d.set(x, 6, 12, "smooth_quartz")
    d.set(x, 6, 13, stairs("smooth_quartz", "north"))
d.set(11, 6, 12, "green_terracotta")
d.set(10, 7, 12, "lightning_rod[facing=up]")

# ---------------------------------------------------------------- the load
LOAD = {"n": stairs("wood", "north"), "e": stairs("wood", "east"), "s": stairs("wood", "south"), "u": stairs("wood", "west", top=True),   # chairs, some on their heads
        "m": "white_wool", "k": "bookshelf", "w": "wood", "b": "wood_beam[axis=y]", "c": "barrel[facing=north]", "C": "barrel[facing=south]",
        "t": "wood_fence", "q": stairs("smooth_quartz", "west"), "Q": stairs("smooth_quartz", "east"), "p": "decorated_pot", "j": "jukebox",
        "h": "smoker[facing=south,lit=false]", "o": "crafting_table", "l": "lime_wool", "y": "orange_wool", "_": slab("wood"), "v": "loom[facing=south]"}
rows(1, 0, ["........c........",
            ".....e..p.my.....",
            "...wctybkhc..j...",
            "..kl..........o..",
            "..b...........m..",
            ".mw..............",
            ".l...............",
            ".cm..............",
            "vbw..............",
            ".y...............",
            ".k...............",
            "..o......w....bw.",
            "..yy..........b..",
            "....s.........C..",
            ".......u........."], LOAD)
rows(2, 1, ["..........._.....",
            "...w._ybks...n...",
            "..p...........u..",
            "..b..............",
            ".m...............",
            ".u...............",
            ".l...............",
            ".b...............",
            ".y...............",
            ".................",
            "..............bp.",
            "..............b..",
            "..............m.."], LOAD)
rows(3, 2, [".......b.........",
            ".................",
            "..b..............",
            ".................",
            ".................",
            "..m..............",
            "..bk.............",
            "..mm............."], LOAD)
d.set(3, 4, 9, "bookshelf")
d.set(4, 1, 14, "smooth_quartz_stairs[facing=west]")            # the bath
d.set(5, 1, 14, "smooth_quartz_stairs[facing=east]")
for x, z in ((6, 12), (7, 12), (6, 13), (7, 13)):              # a good rug, the right way up
    d.set(x, 1, z, "orange_carpet" if (x + z) % 2 else "brown_carpet")
d.set(7, 1, 11, "barrel[facing=south]")
d.bed(7, 1, 14, "east", "cyan")

# ---------------------------------------------------------------- the camp behind it, tidy and cold
for x in range(4, 9):
    cloth = "light_gray_wool" if x == 5 else "gray_wool"
    d.set(x, 5, 6, cloth)
    d.set(x, 5, 5, cloth)
    d.set(x, 4, 4, cloth)
for x in (4, 8):
    d.box(x, 1, 4, x, 3, 4, "wood_fence")
ROLL = "stripped_bamboo_block[axis=z]"                         # three mats, rolled and stacked, with the blankets folded on top
d.set(4, 1, 6, ROLL)
d.set(5, 1, 6, ROLL)
d.set(4, 2, 6, ROLL)
d.set(5, 2, 6, "green_carpet")
d.set(6, 1, 4, "wood_slab[type=top]")                          # the table
d.set(7, 1, 4, "wood_slab[type=top]")
d.set(6, 2, 4, "candle_cake[lit=true]")
d.set(7, 2, 4, "potted_oxeye_daisy")
d.set(5, 1, 4, stairs("wood", "west"))
d.set(6, 1, 3, stairs("wood", "north"))
d.set(7, 1, 3, stairs("wood", "north"))
d.set(6, 1, 5, stairs("wood", "south"))
d.set(10, 1, 4, "campfire[lit=false,facing=north]")
d.set(10, 0, 5, "light_gray_concrete_powder")                  # ashes
d.set(10, 0, 4, "light_gray_concrete_powder")
d.set(11, 0, 4, "light_gray_concrete_powder")
d.set(10, 2, 4, "cauldron")
for x in (9, 11):
    d.box(x, 1, 4, x, 2, 4, "wood_fence")
d.box(9, 3, 4, 11, 3, 4, log("wood_beam", "x"))
d.set(9, 1, 6, "wood_log[axis=x]")                             # firewood, more than they needed
d.set(8, 1, 6, "wood_log[axis=x]")
d.set(8, 2, 6, "wood_log[axis=x]")
d.set(11, 1, 6, "wood")                                        # up into the trailer
d.clear(11, 3, 7, 11, 4, 7)
d.set(12, 1, 7, TYRE)
d.box(12, 1, 6, 12, 6, 6, "ladder[facing=north]")              # and onto its roof

# ---------------------------------------------------------------- inside: dust sheets, and the good chest behind them
d.loot(4, 3, 8, "treasure", "east")
d.set(5, 3, 9, "white_wool")
d.set(5, 4, 9, "white_carpet")
d.set(4, 3, 9, "white_wool")
d.set(4, 4, 9, "white_wool")
d.set(8, 3, 9, "white_wool")
d.set(9, 3, 9, "white_wool")
d.set(9, 4, 9, "white_carpet")
d.set(8, 4, 9, "cobweb")
d.set(12, 3, 9, "bookshelf")
d.set(12, 4, 9, "white_carpet")
d.set(12, 5, 9, "cobweb")
d.set(12, 3, 8, stairs("wood", "east"))

# ---------------------------------------------------------------- the lookout on the roof: a chair, turned to the road
for x in range(5, 14):
    d.set(x, 7, 10, TYRE if x in (6, 7) else "wood" if x in (9, 12) else "wood_fence")
    d.set(x, 7, 7, "wood_fence_gate[facing=north,open=true]" if x == 12 else "wood" if x in (7, 10) else "wood_fence")
d.clear(11, 7, 10, 11, 7, 10)
for z in (8, 9):
    d.set(5, 7, z, "orange_wool" if z == 9 else "wood")
    d.set(13, 7, z, "wood_fence")
for x, z in ((5, 7), (8, 7), (5, 10), (8, 10)):
    d.set(x, 7, z, "wood_fence")
    d.set(x, 8, z, "wood_fence")
d.box(5, 9, 7, 8, 9, 10, lambda x, y, z: "light_gray_wool" if (x, z) in ((7, 7), (7, 8)) else "gray_wool")
d.clear(8, 9, 9, 8, 9, 9)
d.set(7, 7, 9, stairs("wood", "north"))
d.set(6, 7, 8, "barrel[facing=up]")
d.set(6, 8, 8, "cobweb")

d.blocks = {(d.size - 1 - x, y, z): mirrored(block, "x") for (x, y, z), block in d.blocks.items()}
d.save()
