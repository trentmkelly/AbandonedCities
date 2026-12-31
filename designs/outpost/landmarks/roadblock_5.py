"""A toll gate, hammered together from beams, chains and oil drums, with a guard hut that grew a second storey.

It wants to be seen: lamps under a double crossbeam, a smoking beacon, grey cloth on every edge. The boom is chained down; whoever is
on foot goes through the wicket beside it. One pillager sits at the window with the box, the other walks the gantry.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("roadblock_5", "Toll gate", type="roadblock", size=17, world="outpost")
LID = "heavy_weighted_pressure_plate"
DRUMS = ["blue_concrete", "red_terracotta", "waxed_weathered_cut_copper", "yellow_terracotta", "waxed_oxidized_cut_copper", "gray_concrete"]


def trap(kind, facing, half="bottom", open=True):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def drums(x, z, height=1, lid=LID):
    for y in range(1, height + 1):
        d.set(x, y, z, DRUMS[(x * 5 + z * 3 + y * 2) % len(DRUMS)])
    d.set(x, height + 1, z, lid)


FIRE = "campfire[lit=true,facing=north]"
LAMP = "lantern"

# ---------------------------------------------------------------- the hut, x 1-5, z 6-10
def patch(x, y, z):
    if (x, z) in ((1, 6), (1, 10), (5, 6), (5, 10)):
        return "wood_log"
    if z == 10:
        return "accent" if y == 1 else "wood_beam[axis=x]"
    if x == 1:
        return "wall" if z < 8 else "light_gray_concrete" if (z + y) % 2 else "light_gray_wool"
    if z == 6:
        return "wood" if y != 2 else "wall"
    return "wood_beam[axis=z]" if y == 3 else "wall"


d.walls(1, 1, 6, 5, 3, 10, patch)
d.box(1, 4, 6, 5, 4, 10, "wood")
d.door(4, 1, 6, "south", "dark_oak")
d.set(3, 2, 10, "iron_bars")                                   # a slit to the south, and a car door nailed on beside it
d.set(2, 1, 11, trap("dark_oak", "south"))
d.set(2, 2, 11, trap("dark_oak", "south"))
d.set(4, 1, 11, trap("iron", "south"))
d.set(1, 2, 8, "iron_bars")
d.clear(5, 2, 9, 5, 2, 9)                                      # the window where one pays
d.set(5, 2, 9, "candle[candles=3,lit=true]")
d.set(5, 1, 9, "wood")
d.set(6, 3, 9, None)
d.bed(2, 1, 7, "east", "gray")
d.loot(3, 1, 9, "armory", "north")
d.set(3, 1, 8, "gray_carpet")
d.set(4, 1, 9, stairs("dark_oak", "west"))
d.box(2, 1, 9, 2, 4, 9, "ladder[facing=east]")
d.set(3, 3, 7, "lantern[hanging=true]")
d.life(4, 1, 8, "pillager")

# Upstairs: a parapet of doors and sheets, a crooked roof
for x in range(1, 6):
    for z in (6, 10):
        d.set(x, 5, z, "dark_oak_planks" if x in (2, 4) else "wall" if x == 3 else "wood_log")
for z in (7, 8, 9):
    d.set(1, 5, z, "light_gray_concrete" if z != 8 else "red_terracotta")
d.set(5, 5, 7, "wood_fence")
d.set(5, 5, 9, "wood_fence")
for x in (1, 5):
    for z in (6, 10):
        d.box(x, 6, z, x, 7, z, "wood_log" if x == 1 else "wood_fence")
for x in range(1, 6):
    for z in range(6, 11):
        d.set(x, 8, z, "waxed_weathered_cut_copper_slab[type=bottom]" if (x + z) % 4 == 0 else "waxed_oxidized_cut_copper_slab[type=bottom]" if x % 2 else slab("wood"))
d.set(3, 7, 8, "lantern[hanging=true]")
d.set(3, 8, 8, "wood")
d.set(2, 5, 7, "target")
d.set(3, 5, 7, "barrel[facing=up]")

# ---------------------------------------------------------------- the gantry, x 6-14, z 7-9
d.box(6, 4, 7, 14, 4, 9, lambda x, y, z: "wood" if z == 8 else log("wood_beam", "x"))
for x in (6, 13):
    for z in (7, 9):
        d.box(x, 1, z, x, 7, z, "wood_log")
for z in (7, 9):
    d.box(4, 8, z, 14, 8, z, log("dark_oak_log", "x"))
    for x in (7, 11, 12, 14):
        d.set(x, 5, z, "wood_fence")
    d.set(12, 5, z, "iron_bars")
    d.box(8, 5, z, 10, 6, z, "blue_concrete" if z == 9 else "green_concrete")       # road signs, taken from somewhere else
for x, y, z in ((8, 6, 9), (9, 6, 9), (9, 5, 7), (10, 5, 7), (10, 6, 7)):
    d.set(x, y, z, "white_concrete")
d.set(14, 5, 8, "wood_fence")
for x in (6, 9, 13):
    d.set(x, 8, 8, log("dark_oak_log", "z"))
for x in (8, 10, 11):                                                               # spikes, and flags on the posts
    for z in (7, 9):
        d.set(x, 9, z, "dark_oak_fence")
for x in (6, 13):
    d.set(x, 9, 9, "gray_banner[rotation=0]")
    d.set(x, 9, 7, "gray_banner[rotation=8]")
for x in (8, 10, 11):
    for z in (7, 9):
        d.set(x, 7, z, "lantern[hanging=true]")
d.set(9, 7, 8, "lantern[hanging=true]")
d.life(9, 5, 8, "pillager")

# Cloth on every edge
for x, colour in ((7, "gray"), (9, "black"), (11, "gray")):
    d.set(x, 4, 10, f"{colour}_wall_banner[facing=south]")
    d.set(x, 4, 6, f"{colour}_wall_banner[facing=north]")
for z, side in ((10, "south"), (6, "north")):
    d.set(14, 8, z, f"gray_wall_banner[facing={side}]")
    d.set(3, 5, z + (1 if z == 10 else -1), f"gray_wall_banner[facing={side}]")

# The east foot: drums under the gantry, and the beacon on top
for x, z, high in ((13, 8, 3), (14, 7, 3), (14, 8, 3), (14, 9, 3)):
    for y in range(1, high + 1):
        d.set(x, y, z, DRUMS[(x + z * 3 + y * 2) % len(DRUMS)])
d.set(14, 5, 7, "hay_block")
d.set(14, 6, 7, "campfire[lit=true,facing=north,signal_fire=true]")

# ---------------------------------------------------------------- the boom, chained down, and the wicket
d.set(6, 1, 8, "gray_concrete")
d.set(6, 2, 8, "gray_concrete")
d.set(6, 3, 8, "polished_blackstone")
for x in range(7, 12):
    d.set(x, 2, 8, "red_concrete" if x % 2 else "white_concrete")
    d.set(x, 1, 8, "iron_chain[axis=x]" if x < 11 else DRUMS[0])
for x in (8, 10):
    d.set(x, 3, 8, "iron_chain[axis=y]")
d.set(12, 1, 8, "dark_oak_fence_gate[facing=south]")
d.set(11, 3, 8, "wood_fence")

# ---------------------------------------------------------------- the lanes: drums, chains and fires
drums(3, 13, 1, FIRE)
drums(2, 12, 2)
drums(5, 13, 2)
drums(9, 13, 2)
for x in (6, 7, 8):
    d.set(x, 2, 13, "iron_chain[axis=x]")
drums(13, 13, 1, FIRE)
drums(14, 12, 2)
drums(14, 11)
drums(12, 14)
drums(8, 15, 1, LAMP)
d.set(11, 1, 11, "wood_log[axis=x]")
d.set(10, 1, 11, "wood_log[axis=x]")

drums(13, 3, 1, FIRE)
drums(14, 4, 2)
drums(11, 3, 2)
drums(7, 3, 2)
for x in (8, 9, 10):
    d.set(x, 2, 3, "iron_chain[axis=x]")
drums(3, 3, 1, FIRE)
drums(2, 4, 2)
drums(4, 2)
drums(8, 1, 1, LAMP)
d.set(6, 1, 5, "decorated_pot")                                # what people pay with, when they have nothing else
d.set(7, 1, 5, "barrel[facing=up]")
d.set(7, 2, 5, "decorated_pot")
d.set(8, 1, 5, "light_blue_wool")
d.set(6, 1, 11, "wood_fence")
d.set(6, 2, 11, LAMP)

for x, z in ((9, 11), (8, 10), (9, 10), (7, 6), (12, 5)):
    d.set(x, 0, z, "black_concrete")

d.save()
