"""It holds a smaller island in place.

  Street    two towers with a wheel between them, and a front door that is one link of the chain
  Ground    the hall: the drum, two gears, a brake, a treadle wheel with handles out of our reach, spare links on hooks
  Above     a terrace below the wheel, a gallery at the height of the axle, and the watch room over it
  Below     the keeper's rooms, with a way around the chain; the store; and the shaft of the counterweight, with something at its foot
"""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../.."), HERE]
from kit import Design, SIDES, log, opposite, slab, stairs
from rimwork import *

S, C = 21, 10
d = Design("winch_house", "Winch house", type="rim", size=S, world="end")
DARK, IRON = "polished_deepslate", "iron_chain[axis=y]"
WY, WZ = 15, 8                                  # The hub of the wheel
CZ1, CZ2 = 2, 14                                # Where the chain comes down behind the house, and where it goes up from the drum

# ---------------------------------------------------------------------------- The street
d.box(0, 0, 11, 20, 0, 20, "grass")
d.box(7, 0, 19, 13, 0, 20, "paving")
d.box(2, 0, 19, 18, 0, 19, "paving_2")

# ---------------------------------------------------------------------------- The hall
d.box(2, -1, 5, 18, 0, 18, "foundation")
d.box(3, 0, 6, 17, 0, 17, lambda x, y, z: "paving" if (x + z) % 4 else "paving_2")
d.walls(2, 1, 5, 18, 6, 18, "wall")
for x in (2, 6, 14, 18):                        # Piers, one block forward, with feet
    d.box(x, 1, 19, x, 5, 19, "trim")
    d.set(x, 6, 19, stairs("trim", "north", top=True))
for z in (13, 17):
    for x, side in ((1, "west"), (19, "east")):
        d.box(x, 0, z, x, 5, z, "trim")
        d.set(x, 6, z, stairs("trim", opposite(side), top=True))
d.box(3, 1, 18, 17, 1, 18, "foundation")
for x in (4, 16):
    round_window(d, x, 3, 18, "south", 1, deep=0)
round_window(d, 2, 3, 15, "west", 1, deep=0)
for z in (14, 16):
    d.set(18, 5, z, "magenta_stained_glass")
# The terrace on top, and its eaves
d.box(1, 7, 12, 19, 7, 19, "trim")
d.box(2, 7, 12, 18, 7, 18, "flat_roof")
d.box(8, 7, 5, 12, 7, 11, "flat_roof")
for x, z, side in ring_of(0, 11, 20, 20):
    if z >= 12 and (z == 20 or x in (0, 20)):
        d.set(x, 7, z, stairs("roof", opposite(side)))
for x, u in ((0, "west"), (20, "east")):
    d.set(x, 7, 20, "roof")
    d.set(x, 8, 20, "roof")
    d.set(x, 9, 20, "end_rod[facing=up]")
    d.set(x, 8, 19, stairs("roof", "south"))
    d.set(x + (1 if x == 0 else -1), 8, 20, stairs("roof", u))
for x, z, side in ring_of(1, 12, 19, 19):
    if z > 12 and (z == 19 or x in (1, 19)):
        d.set(x, 8, z, "trim_wall")
for x, z in ((1, 19), (19, 19), (6, 19), (14, 19)):
    d.set(x, 8, z, "trim")
    d.set(x, 9, z, "lamp" if x in (6, 14) else slab("trim"))
    if x in (6, 14):
        d.set(x, 10, z, slab("roof"))

# ---------------------------------------------------------------------------- The two towers, from the void to the sky
for x1, x2, low, high, out in ((2, 7, -15, 25, "west"), (13, 18, -18, 16, "east")):
    d.box(x1, low, 5, x2, high, 11, "wall")
    for x, z in ((x1, 5), (x2, 5), (x1, 11), (x2, 11)):
        d.box(x, low, z, x, high, z, "trim")
    for y in (-14, -7, 0, 7, 14):                # Bands where the floors are
        for x, z, side in ring_of(x1, 5, x2, 11):
            d.set(x, y, z, "trim")
        for x, z, side in ring_of(x1 - 1, 4, x2 + 1, 12):
            if (side == "north" or side == out) and 4 <= z <= 11 and x not in (8, 12) and y != 14:
                d.set(x, y, z, stairs("trim", opposite(side), top=True))
d.box(3, -13, 6, 6, 20, 10, "air")
d.box(14, -17, 6, 17, 16, 10, "air")
# Fins on their outer sides, wider towards the top
for x, side in ((1, "west"), (19, "east")):
    for z in (6, 10):
        d.box(x, -13, z, x, 13, z, "accent")
        d.set(x, -14, z, stairs("trim", opposite(side), top=True))
        d.set(x, 14, z, stairs("trim", opposite(side)))
        d.set(x, 7, z, "trim")
        d.set(x, 0, z, "trim")
        d.set(x, -7, z, "trim")
        d.set(x + (1 if side == "east" else -1), 6, z, stairs("trim", opposite(side), top=True))
        d.box(x + (1 if side == "east" else -1), 7, z, x + (1 if side == "east" else -1), 11, z, "trim_wall")
        d.set(x + (1 if side == "east" else -1), 12, z, stairs("trim", opposite(side)))
# A balcony at the height of the axle, towards the street
for x1, x2 in ((2, 7),):
    d.box(x1, 14, 12, x2, 14, 13, "trim")
    for x in range(x1, x2 + 1):
        d.set(x, 13, 13, stairs("trim", "north", top=True) if x % 2 else slab("trim", top=True))
        d.set(x, 13, 12, "trim")
        d.set(x, 12, 12, stairs("trim", "north", top=True))
    for x, z, side in ring_of(x1, 12, x2, 13):
        if side != "north" or x in (x1, x2):
            d.set(x, 15, z, "trim_wall")
    for x in (x1, x2):
        d.set(x, 15, 13, "trim")
        d.set(x, 16, 13, "lamp")
        d.set(x, 17, 13, slab("roof"))

# ---- West: the watch room, wider than its tower
belly(d, 1, 4, 8, 12, 20, 1, "trim")
d.box(2, 20, 5, 7, 20, 11, "wall")
d.box(1, 21, 4, 8, 21, 12, "trim")
d.box(2, 21, 5, 7, 21, 11, "floor")
d.walls(1, 22, 4, 8, 24, 12, "wall")
d.box(2, 22, 5, 7, 25, 11, "air")
for x in (1, 8):
    for z in (4, 12):
        d.box(x, 22, z, x, 24, z, "trim")
for x, side in ((1, "west"), (8, "east")):
    round_window(d, x, 23, 8, side, 1, deep=0)
for z, side in ((4, "north"), (12, "south")):
    d.box(3, 22, z, 6, 24, z, "magenta_stained_glass_pane")
    d.box(3, 22, z, 6, 22, z, "trim_wall")
d.box(1, 25, 4, 8, 25, 12, "trim")
d.box(2, 25, 5, 7, 25, 11, "air")
d.box(0, 24, 3, 9, 24, 13, lambda x, y, z: None if 1 <= x <= 8 and 4 <= z <= 12 else slab("roof", top=True))
hat(d, 0, 3, 9, 13, 25, height=4)

# ---- East: only the pulley lives here, under a low hat, so that the wheel stands over it
d.box(12, 17, 4, 19, 17, 12, lambda x, y, z: slab("roof", top=True))
d.box(14, 17, 6, 17, 17, 10, "air")
hat(d, 12, 4, 19, 12, 18, height=3)
round_window(d, 16, 14, 11, "south", 1, deep=0)

# ---------------------------------------------------------------------------- Below: the keeper's floor, between the towers and into the rock
d.box(8, -8, 5, 12, -1, 11, "wall")
d.box(2, -8, 12, 18, -1, 16, "foundation")
d.box(8, -7, 6, 12, -7, 11, "floor")
d.box(3, -7, 12, 17, -7, 15, "floor")
d.box(8, -6, 6, 12, -2, 11, "air")
d.box(3, -6, 12, 17, -2, 15, "air")
d.box(8, -2, 6, 12, -2, 11, lambda x, y, z: log("wood_beam", "x") if z % 3 == 0 else None)
d.box(3, -2, 12, 17, -2, 15, lambda x, y, z: log("wood_beam", "z") if x % 4 == 1 else None)
# Out to the chain, and around it
d.clear(9, -6, 5, 11, -3, 5)
d.box(9, -6, 5, 11, -3, 5, "air")
for x in (9, 11):
    d.set(x, -3, 5, stairs("trim", "west" if x == 9 else "east", top=True))
    d.box(x + (x - 10), -6, 5, x + (x - 10), -3, 5, "trim")
d.box(7, -7, 0, 13, -7, 4, "trim")
d.box(9, -7, 1, 11, -7, 3, "air")
for x, z, side in ring_of(7, 0, 13, 4):
    if z < 4:
        d.set(x, -6, z, "trim_wall")
for x, z in ((7, 0), (13, 0)):
    d.set(x, -6, z, "trim")
    d.set(x, -5, z, "lamp")
    d.set(x, -4, z, slab("roof"))
for x in (7, 13):                                # Brackets under the balcony, back to the towers
    for z in range(0, 4):
        d.set(x, -8, z, stairs("trim", "south", top=True) if z == 0 else "trim")
        if z > 0:
            d.set(x, -8 - z + (1 if z > 2 else 0), z, stairs("trim", "south", top=True))
    d.box(x, -9, 2, x, -9, 4, "trim")
    d.set(x, -9, 1, stairs("trim", "south", top=True))
    d.box(x, -10, 3, x, -10, 4, "trim")
    d.set(x, -10, 2, stairs("trim", "south", top=True))
    d.set(x, -11, 4, "trim")
    d.set(x, -11, 3, stairs("trim", "south", top=True))
    d.set(x, -12, 4, stairs("trim", "south", top=True))

# ---- And the store below that
d.box(8, -15, 6, 12, -9, 14, "wall")
d.box(8, -14, 7, 12, -14, 13, "paving")
d.box(8, -13, 7, 12, -9, 13, "air")
round_window(d, 10, -11, 6, "north", 1, deep=0)
belly(d, 7, 6, 13, 13, -15, 4, "trim", fill="foundation")

# ---- The undersides of the towers
low_w = belly(d, 2, 5, 7, 11, -16, 3, "trim", fill="wall")
d.box(4, -19, 8, 5, -19, 8, "trim")
belly(d, 13, 5, 18, 11, -19, 2, "trim", fill="wall")
d.set(4, -20, 8, "end_rod[facing=down]")
d.set(5, -20, 8, "end_rod[facing=down]")

# Slits of light that follow the stairs, and bay windows
for y in (-12, -5, 2, 9):
    slit(d, 4 + (y % 2), y, 5, "north")
for y in (-10, -3, 4, 11, 17):
    slit(d, 2, y, 8, "west", 3)
for y in (-11, -4, 3, 9):
    d.box(15, y, 5, 16, y + 2, 5, "purple_stained_glass")
    for x in (14, 17):
        d.box(x, y, 4, x, y + 2, 4, "trim_wall")
    d.box(14, y - 1, 4, 17, y - 1, 4, stairs("trim", "south", top=True))
    d.box(14, y + 3, 4, 17, y + 3, 4, stairs("roof", "south"))
for y in (-10, -3, 4, 11):
    slit(d, 18, y, 8, "east", 3)

# ---------------------------------------------------------------------------- The wheel
for x in (8, 12):
    round_x(d, x, x, WY, WZ, 5.55, 7.3, "trim")
    round_x(d, x, x, WY, WZ, 0, 1.5, "accent")
    for k in range(8):
        a = math.pi / 4 * k
        for r in range(2, 6):
            d.set(x, WY + round(math.sin(a) * r * 1.0), WZ + round(math.cos(a) * r), "trim")
round_x(d, 9, 11, WY, WZ, 3.6, 4.7, "roof")
d.box(7, WY, WZ, 13, WY, WZ, DARK)
d.box(9, WY - 1, WZ - 1, 11, WY + 1, WZ + 1, DARK)
for x in (7, 13):                               # Bearings in the towers
    for y in range(-2, 3):
        for z in range(-2, 3):
            if math.hypot(y, z) < 2.6:
                d.set(x, WY + y, WZ + z, "trim" if math.hypot(y, z) > 1.5 else DARK)
# The chain: up from the drum, over the top, and down
for y in range(WY, WY + 9):
    for z in range(0, 17):
        r = math.hypot(y - WY, z - WZ)
        if y < WY + .5 or not 4.7 < r < 7.4:
            continue
        s = math.atan2(y - WY, z - WZ) * 6 / 3.14
        k, part = int(s), s % 1
        if k % 2 == 0 and 5.5 <= r <= 6.5:
            for x in (9, 10, 11):
                if x != 10 or part < .28 or part > .78:
                    d.set(x, y, z, LINK)
        elif k % 2 == 1:
            if not (5.5 <= r <= 6.5 and .25 < part < .8):
                d.set(10, y, z, LINK)
d.clear(9, 1, 13, 11, 14, 15)
chain(d, 10, CZ2, WY, 1, "x")
low = chain(d, 10, CZ1, WY + 1, -20, "x")
for x, z, side in ring_of(8, 12, 12, 16):       # A collar around the hole in the terrace
    d.set(x, 7, z, "trim")
    d.set(x, 8, z, stairs("trim", opposite(side)) if side != "north" or x in (8, 12) else "trim")

# ---------------------------------------------------------------------------- The drum
DY = 3
d.clear(8, 1, 6, 12, 6, 12)
round_x(d, 9, 11, DY + .5, 11, 0, 2.4, "wood")
round_x(d, 9, 11, DY + .5, 11, 2.4, 3.2, lambda x, y, z: LINK if (x + (z + y) // 2) % 2 else "deepslate_tiles")
for x in (8, 12):
    round_x(d, x, x, DY + .5, 11, 0, 3.6, lambda x, y, z: "accent" if math.hypot(y - 3.5, z - 11) < 1.2 else "waxed_cut_copper" if math.hypot(y - 3.5, z - 11) > 2.6 else "waxed_copper_block")
    for k in range(12):                         # Teeth
        a = math.pi / 6 * k
        y, z = round(DY + .5 + math.sin(a) * 4.2), round(11 + math.cos(a) * 4.2)
        if 1 <= y <= 6 and z >= 12:
            d.set(x, y, z, "waxed_cut_copper_slab[type=" + ("top" if y > 3 else "bottom") + "]")

# ---- Doors
d.clear(9, 1, 18, 11, 5, 18)
for x in range(7, 14):                          # The front door is a link of the chain
    for y in range(0, 9):
        edge = x in (7, 13) or y in (0, 8)
        if (x in (7, 13) and y in (0, 8)):
            continue
        ring = x in (7, 8, 12, 13) or y in (0, 7, 8)
        if x in (8, 12) and 1 <= y <= 6:
            ring = True
        if ring:
            d.box(x, y, 19, x, y, 19, LINK)
for x, s in ((9, "west"), (11, "east")):
    d.set(x, 6, 19, stairs(LINK, s, top=True))
for x, s in ((7, "east"), (13, "west")):
    d.set(x, 8, 19, stairs(LINK, s))
    d.set(x, 1, 19, LINK)
d.set(8, 8, 19, LINK)
d.set(10, 6, 18, "wall")
d.box(9, 0, 18, 11, 0, 20, "paving")
d.set(10, 6, 19, "lamp")
for x in (9, 11):
    d.set(x, 5, 18, stairs("trim", "west" if x == 9 else "east", top=True))

turret_stairs(d, 3, 6, -14, 5, core=None)
d.box(4, -13, 7, 5, 21, 9, "air")
d.box(4, -14, 7, 5, 20, 9, lambda x, y, z: "lamp" if (y + 14) % 7 == 4 and (x + z) % 2 else "accent" if (x, z) in ((4, 7), (5, 9)) or (y + 14) % 7 in (0, 4) else "trim_wall")
d.box(4, 21, 7, 5, 21, 9, "floor")
for y in (-14, -7, 0, 7, 14):                   # From the landings to the rooms
    if y in (-14, -7, 0):
        d.box(7, y + 1, 7, 7, y + 3, 8, "air")
        if y == -14:
            d.box(7, y + 1, 7, 7, y + 3, 8, "air")
    if y in (-7, 0, 7):
        d.box(6, y + 1, 11, 6, y + 3, 11, "air")
    if y == 14:
        d.box(6, y + 1, 11, 6, y + 3, 11, "air")

# ---- The shaft of the counterweight, with a ledge on every floor
for y in (-14, -7, 0, 7, 14):
    d.box(14, y, 9, 17, y, 10, "trim")
    d.box(14, y, 8, 17, y, 8, stairs("trim", "south", top=True))
    d.box(14, y + 1, 8, 17, y + 1, 8, "trim_wall")
    if y in (-7, 0, 7):
        d.box(15, y + 1, 11, 16, y + 3, 11, "air")
d.box(13, -13, 9, 13, -11, 10, "air")
d.box(17, 7, 10, 17, 14, 10, "ladder[facing=north]")
d.box(14, -18, 6, 17, -18, 10, "foundation")
d.box(14, -17, 10, 14, -14, 10, "ladder[facing=east]")
d.box(15, -6, 6, 16, -1, 7, "obsidian")            # The weight
d.box(15, -3, 6, 16, -3, 7, "crying_obsidian")
d.box(15, 0, 6, 16, 0, 7, "purpur_block")
d.box(15, 1, 7, 16, 14, 7, IRON)
d.box(14, 15, 7, 17, 15, 7, log("purpur_pillar", "x"))
d.box(15, 14, 7, 16, 16, 7, DARK)
d.box(13, 15, 7, 13, 15, 7, DARK)
d.loot(17, -17, 7, "vault", "west")
d.set(17, -17, 6, "purple_shulker_box")
d.set(14, -17, 6, "lamp")
d.life(15, -17, 9, "shulker")
d.set(14, 16, 9, "lamp")
for y in (-10, -3, 4, 11):
    d.set(17, y, 9, "lamp") if y != 11 else d.set(14, y, 9, "lamp")

# ---------------------------------------------------------------------------- What stands in the hall
# A wheel for people to walk in, with its handles where only they could reach them
d.box(4, 1, 15, 4, 6, 15, "accent")
for x, z, side in ((3, 15, "west"), (5, 15, "east"), (4, 14, "north"), (4, 16, "south"), (6, 15, "east"), (4, 13, "north"), (4, 17, "south")):
    d.set(x, 3, z, log("wood_beam", "x" if side in ("east", "west") else "z"))
for x in range(3, 6):
    for z in range(14, 17):
        if (x, z) != (4, 15):
            d.set(x, 5, z, "waxed_cut_copper_slab[type=bottom]" if x != 4 and z != 15 else "waxed_cut_copper")
d.box(6, 5, 15, 8, 5, 15, log("purpur_pillar", "x"))
d.set(8, 5, 14, "waxed_cut_copper")
# The brake, and its lever
d.box(12, 2, 15, 12, 5, 15, "black_wool")
d.box(12, 2, 16, 12, 5, 16, "wood")
d.set(12, 1, 16, stairs("wood", "north", top=True))
d.box(13, 5, 16, 16, 5, 16, log("wood_beam", "x"))
d.box(16, 3, 16, 16, 4, 16, IRON)
d.set(16, 2, 16, "obsidian")
# Spare links on hooks
for z in (13, 16):
    link(d, 17, 1, z, "z", tall=5)
    d.set(17, 6, z, IRON)
# A bench as high as our chins
high_table(d, 14, 1, 17, 16, 17)
d.set(15, 1, 17, "barrel[facing=up]")
d.set(14, 3, 17, "grindstone[face=floor,facing=north]")
d.set(16, 3, 17, "waxed_copper_chain[axis=x]")
d.set(15, 3, 17, "stonecutter[facing=north]")
d.loot(8, 1, 6, "workshop", "east")
d.set(7, 1, 17, "smithing_table")
d.set(6, 1, 17, "barrel[facing=up]")
for x in (7, 13):
    d.set(x, 6, 16, "lamp")
d.set(10, 6, 7, "lamp")
# Behind the drum: a seat before the round window with the chain in it
round_window(d, 10, 4, 5, "north", 1, deep=0, glass="purple_stained_glass")
d.set(12, 1, 6, "barrel[facing=up]")
d.set(12, 2, 6, "honey_block")
stool(d, 10, 1, 6)
# For guests
d.set(16, 3, 19, slab("trim", top=True))
d.set(16, 4, 19, "carved_pumpkin[facing=south]")
d.set(4, 0, 20, "end_stone")

# ---------------------------------------------------------------------------- The keeper's rooms
F = -6
# Stove, a covered vessel, and shelves that begin above our heads
d.box(17, F, 13, 17, F, 15, "polished_blackstone_bricks")
d.set(17, F, 14, "smoker[facing=west,lit=false]")
d.set(17, F + 1, 14, "polished_blackstone_slab[type=bottom]")
d.set(17, F + 1, 13, "decorated_pot")
d.box(17, F + 1, 15, 17, F + 3, 15, "polished_blackstone_bricks")
d.set(17, F + 2, 14, "polished_blackstone_bricks")
d.set(17, F + 3, 14, "polished_blackstone_bricks")
d.set(16, F, 15, "cauldron")
d.set(16, F + 1, 15, "wood_trapdoor[facing=north,half=bottom,open=false]")
for x in (13, 14, 15):
    d.set(x, F + 2, 15, slab("wood", top=True))
d.set(13, F + 3, 15, "decorated_pot")
d.set(14, F + 3, 15, "pink_candle[candles=3,lit=false]")
d.set(15, F + 3, 15, "decorated_pot")
d.loot(13, F, 15, "home", "north")
d.set(14, F, 15, "barrel[facing=north]")
# The table
high_table(d, 9, F, 14, 11, 14)
d.set(10, F + 2, 14, "magenta_candle[candles=2,lit=false]")
d.set(9, F + 2, 14, "flower_pot")
stool(d, 8, F, 14)
stool(d, 12, F, 14)
# The bed, four long, behind its curtain
d.box(3, F, 15, 6, F, 15, slab("wood", top=True))
d.box(4, F, 15, 6, F, 15, "purple_wool")
d.set(3, F, 15, "white_wool")
d.set(3, F + 1, 15, "white_carpet")
d.box(4, F + 1, 15, 5, F + 1, 15, "magenta_carpet")
d.box(7, F, 15, 7, F + 3, 15, "wood")
d.set(7, F + 3, 14, "purple_wool")
d.box(3, F + 3, 14, 6, F + 3, 14, "purple_wool")
d.set(3, F, 12, "magenta_shulker_box")
d.set(3, F, 13, "chiseled_bookshelf[facing=east,slot_0_occupied=true,slot_2_occupied=true]")
d.set(3, F + 1, 13, "chiseled_bookshelf[facing=east,slot_1_occupied=true,slot_4_occupied=true,slot_5_occupied=true]")
d.box(8, F, 12, 12, F, 13, "purple_carpet")
d.box(9, F, 8, 11, F, 10, "magenta_carpet")
d.box(8, F, 11, 8, F + 3, 11, "trim")
d.box(12, F, 11, 12, F + 3, 11, "trim")
for up in range(3):
    d.set(9, F + up, 11, "stone_button[face=wall,facing=east]")
stool(d, 12, F, 7)
d.set(12, F, 9, "loom[facing=west]")
d.set(12, F, 10, "barrel[facing=up]")
d.set(12, F + 1, 10, "black_candle[candles=3,lit=false]")
for at in ((10, -2, 13), (4, -2, 13), (15, -2, 13), (10, -2, 8)):
    d.set(*at, "lamp")

# ---------------------------------------------------------------------------- The store
F = -13
for z in (11,):
    link(d, 8, F, z, "z")
    d.set(8, F, z, LINK)
d.set(8, -9, 11, LINK)
link(d, 10, F, 13, "x")
d.loot(12, F, 13, "cargo", "north")
d.box(8, F, 13, 8, F + 1, 13, "barrel[facing=up]")
d.set(12, F, 12, "black_shulker_box")
d.set(12, F, 7, "barrel[facing=up]")
d.set(12, F + 1, 7, "barrel[facing=north]")
d.box(9, -9, 9, 11, -9, 9, log("wood_beam", "x"))
d.set(10, -9, 9, "lamp")
d.life(11, F, 12, "shulker")

# ---------------------------------------------------------------------------- The watch room
F = 22
d.set(4, F, 8, "trim_wall")                    # A tube that points at what they hold, far down
d.set(4, F + 1, 8, "waxed_copper_block")
d.set(3, F + 1, 8, "lightning_rod[facing=west]")
d.set(5, F, 8, slab("wood"))
d.box(7, F, 5, 7, F, 6, "wood")
d.set(7, F + 1, 5, "grass_block")
d.set(7, F + 2, 5, "glass")
d.set(7, F + 1, 6, "white_candle[candles=2,lit=false]")
d.loot(7, F, 11, "records", "west")
d.set(7, F, 10, "chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_3_occupied=true]")
d.set(7, F + 2, 10, slab("wood", top=True))
d.set(7, F + 3, 10, "chiseled_bookshelf[facing=west,slot_1_occupied=true,slot_2_occupied=true]")
d.box(1, 25, 8, 8, 25, 8, log("wood_beam", "x"))
d.set(3, 24, 8, "lamp")
d.set(6, 24, 8, "lamp")

# ---- The terrace
chorus(d, 3, 7, 17, (("east", 2),), 3)
d.box(3, 7, 17, 3, 7, 17, "end_stone")
chorus(d, 17, 7, 16, (("west", 1), ("north", 3)), 4)
stool(d, 13, 8, 17)
for x in (3, 6):                                # Struts back to the rock
    strut(d, x, -19, 14, "north", 4, "trim")
for x in (14, 17):
    strut(d, x, -19, 13, "north", 3, "trim")
d.save()
