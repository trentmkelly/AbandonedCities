"""A bus parked across the road for good. Its windows are boarded up, spikes and tyres stand before it, and the one gap is closed
with the door of the car that lies beside it, which is missing exactly that door.

Two pillagers live in it: one at the slit beside the stove, one on the roof between other people's suitcases, under a parasol.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("roadblock_2", "Bus across the road", type="roadblock", size=17, world="outpost")
TYRE = "black_concrete"
HUB = "polished_blackstone_pressure_plate"


def trap(kind, facing, half="bottom", open=True):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def tyres(x, z, height=1):
    d.box(x, 1, z, x, height, z, TYRE)
    d.set(x, height + 1, z, HUB)


def spikes(x1, x2, z, tall):
    """A beam that bristles with stakes."""
    d.box(x1, 1, z, x2, 1, z, log("wood_beam", "x"))
    for x in range(x1, x2 + 1):
        d.set(x, 2, z, "wood_fence")
        if (x - x1) % 3 == tall:
            d.set(x, 3, z, "wood_fence")


# ---------------------------------------------------------------- the bus, x 1-11, z 7-10, nose to the east
def side(x, y, z):
    if y == 1:
        return "gray_concrete"
    if y == 2:
        return "brown_terracotta" if (x, z) in ((4, 10), (8, 7), (2, 7)) else "yellow_terracotta" if (x + z) % 4 else "yellow_concrete"
    return "white_concrete" if x % 3 == 1 and z in (7, 10) else "black_stained_glass"


d.walls(1, 1, 7, 11, 4, 10, side)
d.box(2, 1, 8, 10, 1, 9, "light_gray_concrete")
d.box(1, 5, 7, 11, 5, 10, lambda x, y, z: "white_concrete" if (x * 5 + z) % 9 else "brown_terracotta")
for z in (7, 10):                                              # rounded shoulders
    for x in (1, 11):
        d.set(x, 5, z, stairs("smooth_quartz", "east" if x == 1 else "west"))
for z in (8, 9):
    d.set(1, 5, z, stairs("smooth_quartz", "east"))
    d.set(11, 5, z, stairs("smooth_quartz", "west"))
for x in (3, 9):                                               # wheels, two of them flat
    for z in (7, 10):
        d.set(x, 1, z, TYRE)
d.set(3, 1, 10, "polished_blackstone")
d.box(11, 3, 8, 11, 4, 9, "black_stained_glass")                # the nose
for z in (7, 10):
    d.box(11, 3, z, 11, 4, z, "white_concrete")
d.set(7, 4, 10, "white_terracotta")
d.clear(9, 4, 10, 9, 4, 10)                                    # one pane is gone
d.set(9, 4, 10, "iron_bars")
d.set(11, 2, 7, "chiseled_quartz_block")
d.set(11, 2, 10, "chiseled_quartz_block")
d.box(11, 1, 7, 11, 1, 10, "light_gray_concrete")
d.box(11, 2, 8, 11, 2, 9, "iron_bars")
d.set(12, 3, 8, trap("wood", "east"))
d.set(12, 4, 9, trap("dark_oak", "east"))
d.set(1, 3, 8, "wood")
d.set(0, 3, 8, trap("dark_oak", "west"))

# Boards over the windows, whatever was at hand
d.set(2, 3, 10, "wood")
d.set(2, 3, 11, trap("wood", "south"))
d.set(3, 3, 11, trap("wood", "south"))
d.set(4, 3, 11, trap("dark_oak", "south"))
d.set(5, 3, 11, trap("dark_oak", "south"))
d.set(6, 3, 10, None)
d.clear(6, 3, 10, 6, 3, 10)
d.set(6, 3, 10, trap("wood", "south", "top", False))           # the slit
d.set(8, 3, 10, "wood_beam[axis=x]")
d.set(9, 3, 10, "wood_beam[axis=x]")
d.set(10, 3, 10, "iron_bars")
d.set(10, 3, 11, trap("iron", "south"))
d.set(2, 3, 7, "wood_beam[axis=x]")
d.set(3, 3, 7, "wood_beam[axis=x]")
d.set(6, 3, 7, "glass_pane")
d.set(6, 3, 6, trap("wood", "north"))

# Door on the north side
d.clear(8, 2, 7, 8, 3, 7)
d.set(8, 1, 6, slab("wood"))
d.set(9, 2, 6, trap("iron", "north"))
d.set(9, 3, 6, trap("iron", "north"))

# Inside: bunk and chest at the back, the last seats, a stove where the driver's bag used to lie
d.bed(3, 2, 9, "west", "brown")
d.loot(2, 2, 8, "armory", "east")
d.set(2, 4, 9, "wood_slab[type=top]")
d.set(3, 4, 9, "wood_slab[type=top]")
d.set(4, 2, 9, stairs("crimson", "west"))
d.set(5, 2, 9, stairs("crimson", "west"))
d.set(10, 4, 9, None)
d.set(7, 2, 9, "smoker[facing=north,lit=true]")
d.box(7, 3, 9, 7, 4, 9, "cobblestone_wall")
d.set(7, 5, 9, "cobblestone")
d.box(7, 6, 9, 7, 7, 9, "cobblestone_wall")
d.set(10, 2, 8, stairs("crimson", "west"))
d.set(9, 2, 9, "cartography_table")
d.set(10, 2, 9, "barrel[facing=up]")
d.set(10, 3, 9, "candle[candles=3,lit=true]")
d.set(6, 4, 8, "lantern[hanging=true]")
d.box(4, 2, 8, 4, 5, 8, "ladder[facing=south]")
d.box(4, 3, 7, 4, 4, 7, "white_concrete")
d.life(6, 2, 9, "pillager")

# ---------------------------------------------------------------- the roof: luggage for a parapet
CASES = ["brown_wool", "barrel[facing=south]", "light_blue_terracotta", "red_terracotta", "wood", "barrel[facing=up]", "green_terracotta", "brown_terracotta"]
for i, x in enumerate((2, 3, 4, 5, 7, 8, 9, 10)):
    d.set(x, 6, 10, CASES[i])
d.set(6, 6, 10, "iron_bars")
d.set(3, 7, 10, "barrel[facing=east]")
d.set(8, 7, 10, "light_blue_terracotta")
d.set(9, 7, 10, "loom[facing=south]")
d.clear(9, 7, 10, 9, 7, 10)
for x in range(2, 11):
    d.set(x, 6, 7, "iron_bars" if x not in (3, 9) else "wood" if x == 3 else "barrel[facing=north]")
for z in (8, 9):
    d.set(2, 6, z, "iron_bars")
    d.set(10, 6, z, "iron_bars")
d.set(8, 6, 9, stairs("crimson", "north"))
d.box(9, 6, 9, 9, 8, 9, "wood_fence")
for x in range(8, 11):
    for z in range(8, 11):
        d.set(x, 9, z, "red_wool" if (x + z) % 2 else "white_wool")
d.life(6, 6, 9, "pillager")

# ---------------------------------------------------------------- the car on its side, x 14-15, z 5-10, wheels to the east
for z in range(5, 11):
    d.box(15, 1, z, 15, 2, z, "gray_concrete")
    d.box(14, 1, z, 14, 2, z, "cyan_concrete" if z != 5 else "light_gray_concrete")
for z in (6, 9):
    d.set(15, 1, z, TYRE)
    d.set(15, 2, z, TYRE)
d.set(14, 1, 9, "brown_wool")
d.set(14, 1, 8, "gray_stained_glass")
d.clear(14, 2, 9, 14, 2, 9)                                    # no door here
d.set(15, 2, 8, "cyan_terracotta")
d.set(14, 2, 5, "chiseled_quartz_block")
for z in (6, 7, 8, 10):
    d.set(14, 3, z, "wood_fence")
d.set(15, 3, 9, "wood_fence")
d.set(15, 3, 5, "wood_fence")

# ---------------------------------------------------------------- because the door is here
d.box(12, 1, 7, 12, 3, 7, "wood_log")
d.door(13, 1, 7, "north", "warped", hinge="right")
d.box(12, 4, 7, 14, 4, 7, log("wood_beam", "x"))
d.set(13, 3, 7, "iron_bars")
d.set(14, 4, 7, "wood_fence")
d.set(12, 5, 7, "lantern")
d.set(12, 1, 8, TYRE)
d.set(12, 2, 8, HUB)

# ---------------------------------------------------------------- in front: spikes and tyres
spikes(3, 6, 13, 0)
spikes(8, 10, 12, 1)
spikes(8, 9, 15, 1)
tyres(2, 12, 2)
tyres(2, 11)
tyres(7, 13)
tyres(6, 14, 1)
tyres(12, 14)
tyres(13, 14)
tyres(13, 13, 1)
tyres(14, 12)
d.box(14, 1, 11, 14, 2, 11, "wood_fence")
tyres(5, 15)
for x, z in ((4, 14), (11, 15), (10, 14)):
    d.set(x, 1, z, "wood_fence")
d.set(4, 2, 14, "wood_fence")

# ---------------------------------------------------------------- behind: the yard, fenced the same way towards the north
spikes(4, 7, 2, 1)
spikes(11, 13, 3, 0)
tyres(3, 3, 2)
tyres(2, 4)
tyres(8, 2, 1)
tyres(9, 1)
tyres(14, 4, 1)
tyres(1, 6, 2)
d.set(1, 1, 5, "wood_fence")
d.set(5, 1, 4, "campfire[lit=true,facing=west]")
d.set(3, 1, 5, "wood_log[axis=z]")
d.set(3, 1, 4, "wood_log[axis=z]")
d.set(6, 1, 3, stairs("crimson", "north"))
for x, z, thing in ((4, 6, "barrel[facing=up]"), (5, 6, "red_terracotta"), (12, 6, "target"), (12, 5, "hay_block"), (11, 6, "decorated_pot")):
    d.set(x, 1, z, thing)
d.set(4, 2, 6, "light_blue_terracotta")
for x, z in ((8, 11), (7, 12), (11, 11), (6, 5), (7, 5)):
    d.set(x, 0, z, "black_concrete")

d.save()
