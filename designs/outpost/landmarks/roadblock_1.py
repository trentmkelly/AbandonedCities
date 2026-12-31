"""A lorry that jack-knifed across the road and burst open: bales of cloth, barrels, a whole bolt unrolled over the asphalt.

It is an ambush. The camp lies north of the trailer, behind a bank of bales that looks as if it had fallen that way. The way through
is over the coupling, between the cab and the trailer, then along the east side and out between the bales.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("roadblock_1", "Jack-knifed lorry", type="roadblock", size=17, world="outpost")
TYRE = "black_concrete"


def trap(kind, facing, half="bottom", open=True):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def rows(y, z, plan, key):
    """Draws one layer from text: a line for each z, a letter for each x."""
    for i, line in enumerate(plan):
        for x, letter in enumerate(line):
            if letter in key:
                d.set(x, y, z + i, key[letter])


# ---------------------------------------------------------------- stains: where it skidded, and what ran out of it
for x, z in ((12, 16), (11, 15), (11, 14), (8, 15), (9, 14), (9, 13), (10, 15), (7, 16)):
    if math.hypot(x - 8, z - 8) <= 8:
        d.set(x, 0, z, "black_concrete")
for x, z in ((8, 11), (9, 12), (8, 12), (7, 12), (8, 13)):
    d.set(x, 0, z, "polished_blackstone")

# ---------------------------------------------------------------- the trailer, x 2-13, z 7-10, its rear to the west
RUST = {(4, 3), (5, 3), (5, 4), (9, 3), (10, 5), (11, 5), (11, 4)}


def skin(x, y, z):
    """Corrugated sheets with a red band, and rust."""
    if (x, y) in RUST and (x + z) % 4:
        return "brown_terracotta" if (x + y) % 2 else "orange_terracotta"
    if y == 4:
        return "red_terracotta" if (x + z) % 2 else "red_concrete"
    return "white_concrete" if (x + z) % 2 else "light_gray_wool"


d.box(2, 2, 7, 13, 2, 10, "gray_concrete")
d.walls(2, 3, 7, 13, 5, 10, skin)
d.box(2, 6, 7, 13, 6, 10, lambda x, y, z: "light_gray_concrete" if (x * 3 + z * 5) % 11 else "orange_terracotta")
for z in (7, 10):
    for x in (2, 13):
        d.box(x, 3, z, x, 5, z, "light_gray_concrete")
    for x in (3, 4, 6):
        d.set(x, 1, z, TYRE)
    d.set(9, 1, z, "iron_bars")
d.box(3, 1, 8, 3, 1, 9, "gray_concrete")
d.box(6, 1, 8, 6, 1, 9, "gray_concrete")
d.clear(4, 1, 10, 4, 1, 10)                                    # a wheel came off
d.clear(2, 3, 8, 2, 5, 9)                                      # rear doors, flung back along the sides
for y in (3, 4, 5):
    d.set(2, y, 11, trap("iron", "south"))
    d.set(3, y, 11, trap("iron", "south"))
    d.set(2, y, 6, trap("iron", "north"))
d.set(2, 2, 7, "red_concrete")
d.set(2, 2, 10, "red_concrete")
d.set(5, 4, 10, "iron_bars")                                   # torn side
d.set(6, 4, 10, "iron_bars")
d.set(6, 3, 10, "iron_bars")
d.clear(7, 3, 10, 7, 4, 10)                                    # ... wide enough to climb through
d.set(7, 1, 11, "barrel[facing=up]")
d.set(8, 4, 11, trap("iron", "south"))
d.box(3, 2, 8, 12, 2, 9, "wood")

# ---------------------------------------------------------------- the tractor, x 10-13, folded round to face south
PAINT = "red_concrete"
d.box(11, 1, 8, 12, 1, 11, "gray_concrete")
d.box(10, 2, 11, 13, 2, 11, "gray_concrete")
for x in (10, 13):
    for z in (8, 9):
        d.set(x, 1, z, TYRE)
    d.set(x, 1, 13, TYRE)
    d.set(x, 1, 12, "light_gray_concrete")
d.box(10, 2, 12, 13, 5, 14, PAINT)
d.clear(11, 3, 12, 12, 4, 13)
d.box(11, 3, 12, 12, 4, 12, "gray_wool")
d.box(10, 1, 14, 13, 1, 14, "light_gray_concrete")
d.set(10, 1, 14, trap("iron", "north", "top", False))          # bumper hanging off
d.set(13, 2, 14, "chiseled_quartz_block")
d.set(10, 2, 14, "polished_blackstone")                        # blind in one eye
d.box(11, 2, 14, 12, 2, 14, "iron_bars")
d.box(10, 3, 14, 13, 4, 14, "black_stained_glass")
d.clear(11, 3, 14, 11, 4, 14)
d.set(11, 3, 14, "black_stained_glass_pane")
for x in (10, 13):
    d.set(x, 3, 13, "black_stained_glass")
    d.set(x, 4, 13, "black_stained_glass")
d.clear(10, 3, 13, 10, 4, 13)                                  # the driver's door stands open
d.set(9, 2, 13, trap("iron", "north"))
d.set(9, 3, 13, trap("iron", "north"))
for x in (11, 12):
    d.set(x, 3, 13, stairs("polished_blackstone", "north"))
for x in range(10, 14):
    d.set(x, 6, 12, "smooth_quartz")
    d.set(x, 6, 13, stairs("smooth_quartz", "north"))
d.box(13, 7, 12, 13, 8, 12, "lightning_rod[facing=up]")

# ---------------------------------------------------------------- the load
LOAD = {"b": "barrel[facing=up]", "s": "barrel[facing=south]", "e": "barrel[facing=east]", "r": "red_wool", "y": "yellow_wool", "w": "white_wool",
        "l": "light_blue_wool", "g": "green_wool", "c": "wood", "t": slab("wood")}
rows(1, 0, ["........s........",
            ".....sr..wcy.....",
            "...wbyrwrlc..l...",
            "..bl..........b..",
            "..r...........g..",
            ".by..............",
            ".l...............",
            ".gr..............",
            "bwy..............",
            ".r...............",
            ".b...............",
            "..e......c....cw.",
            "..yb..........l..",
            "....s.........b..",
            "......b.........."], LOAD)
rows(2, 1, [".........y.t.....",
            "...t.lb.rwb..y...",
            "..w...........l..",
            "..b..............",
            ".r...............",
            ".b...............",
            ".w...............",
            ".g...............",
            ".l...............",
            ".................",
            "...............b.",
            "..g...........w..",
            "..............c.."], LOAD)
rows(3, 2, [".....y...b.......",
            ".................",
            ".................",
            "..w..............",
            ".................",
            ".................",
            "..rb.............",
            "..wl............."], LOAD)
d.set(3, 4, 9, "yellow_wool")
for x, z in ((5, 12), (5, 11), (6, 12), (6, 13), (7, 13), (7, 14), (7, 15), (8, 15), (8, 16)):          # a bolt of cloth, unrolled down the road
    d.set(x, 1, z, "red_carpet")
d.set(5, 1, 11, "red_wool")
d.set(9, 1, 6, "yellow_carpet")
for x, z in ((4, 1), (3, 1), (7, 1), (7, 0)):
    if math.hypot(x - 8, z - 8) <= 8:
        d.set(x, 1, z, "light_blue_carpet")

# ---------------------------------------------------------------- the camp behind it
for x in range(4, 9):                                          # tarpaulin off the trailer's own roof
    cloth = "brown_wool" if x == 7 else "gray_wool"
    d.set(x, 5, 6, cloth)
    d.set(x, 5, 5, cloth)
    if x != 6:
        d.set(x, 4, 4, cloth)
    d.set(x, 4, 5, None)
d.set(6, 4, 4, "gray_wool")
for x in (4, 8):
    d.box(x, 1, 4, x, 3, 4, "wood_fence")
d.set(6, 4, 6, "lantern[hanging=true]")
for x, colour in ((4, "green"), (6, "brown")):                 # bedrolls, heads against the wheels
    d.set(x, 1, 6, "white_carpet")
    d.set(x, 1, 5, colour + "_carpet")
    if x != 4:
        d.set(x, 1, 4, colour + "_carpet")
d.set(5, 1, 6, "barrel[facing=up]")
d.set(5, 2, 6, "candle[candles=2,lit=true]")
d.bed(8, 1, 5, "south", "gray")
d.set(10, 1, 4, "campfire[lit=true,facing=north]")
d.set(10, 2, 4, "cauldron")
for x in (9, 11):
    d.box(x, 1, 4, x, 2, 4, "wood_fence")
d.box(9, 3, 4, 11, 3, 4, log("wood_beam", "x"))
d.set(9, 1, 3, "wood_log[axis=x]")
d.set(8, 1, 3, "wood_log[axis=x]")
d.set(12, 1, 3, slab("wood"))
d.set(11, 1, 6, "wood")                                        # up into the trailer
d.clear(11, 3, 7, 11, 4, 7)
d.set(12, 1, 7, TYRE)
d.box(12, 1, 6, 12, 6, 6, "ladder[facing=north]")              # and onto its roof
d.life(6, 1, 3, "pillager")
d.life(12, 1, 5, "pillager")

# ---------------------------------------------------------------- inside: what other travellers were carrying
d.loot(5, 3, 9, "warehouse", "north")
d.set(4, 3, 8, "barrel[facing=east]")
d.set(4, 4, 8, "decorated_pot")
d.set(5, 3, 8, "gray_carpet")
d.set(8, 3, 9, "target")
d.set(9, 3, 9, "hay_block")
d.set(12, 3, 9, "fletching_table")
d.set(12, 3, 8, "wood_fence")
d.set(12, 4, 8, "lantern")
d.set(8, 5, 8, "lantern[hanging=true]")

# ---------------------------------------------------------------- the lookout on the roof
for x in range(5, 14):
    d.set(x, 7, 10, TYRE if x in (6, 9) else "wood" if x in (7, 8, 12) else trap("wood", "south") if x == 11 else "wood_fence")
    d.set(x, 7, 7, "wood_fence_gate[facing=north]" if x == 12 else "wood" if x in (6, 10) else "wood_fence")
for z in (8, 9):
    d.set(5, 7, z, "light_blue_wool" if z == 8 else "wood")
    d.set(13, 7, z, "wood_fence")
for x, z in ((5, 7), (8, 7), (5, 10), (8, 10)):
    d.set(x, 7, z, "wood_fence")
    d.set(x, 8, z, "wood_fence")
d.box(5, 9, 7, 8, 9, 10, lambda x, y, z: "brown_wool" if (x, z) in ((5, 9), (6, 9), (6, 10)) else "gray_wool")
d.set(6, 7, 9, "barrel[facing=up]")
d.set(6, 8, 9, "candle[candles=1,lit=false]")
d.set(6, 7, 8, stairs("wood", "west"))
d.life(8, 7, 9, "pillager")

d.save()
