"""They fished in the void, for whatever came by.

  Street   a narrow house under a roof like a hull turned over, and nets drying in its open ends
  Ground   a warm kitchen with one long table
  Above    the loft: racks, a hammock that was once a net, and the beam of the hoist
  -6       the sorting floor, with one thing on each tray, and a balcony all along the void
  -12      a store in the foot of the house, beside the net
  Outside  a net on four long arms, wider than the house
"""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../.."), HERE]
from kit import Design, SIDES, log, opposite, slab, stairs
from rimwork import *

S, C = 17, 8
d = Design("net_loft", "Net loft", type="rim", size=S, world="end")
NET, PANE = "cobweb", "white_stained_glass_pane"
CHAIN, CHAIN_X, CHAIN_Z = (f"iron_chain[axis={a}]" for a in "yxz")

d.box(0, 0, 8, 16, 0, 16, "grass")
d.box(6, 0, 15, 10, 0, 16, "paving")
d.box(2, 0, 15, 14, 0, 15, "paving_2")

# ---------------------------------------------------------------------------- The foot of the house, in and out of the rock
d.box(2, -6, 3, 14, 0, 14, "wall")
d.box(3, -5, 4, 13, -1, 13, "air")
d.box(3, -6, 4, 13, -6, 13, lambda x, y, z: "paving_2" if x % 4 == 2 or z % 5 == 3 else "paving")
d.box(4, -12, 7, 12, -7, 14, "foundation")
d.box(5, -11, 8, 11, -7, 13, "air")
d.box(5, -12, 8, 11, -12, 13, "paving")
belly(d, 4, 7, 12, 14, -13, 4, "trim", fill="foundation")
belly(d, 3, 4, 13, 13, -7, 1, "trim", fill="trim")
for x in range(3, 14):
    for z in range(4, 14):
        if 5 <= x <= 11 and 8 <= z <= 13:
            d.set(x, -7, z, "trim")
for i in range(3):                              # Corbels between the two
    d.box(4 + 0, -8 - i, 4 + i, 12, -8 - i, 7, lambda x, y, z: ("trim" if z > 4 + i else stairs("trim", "south", top=True)) if x in (4, 8, 12) else None)
d.box(5, -11, 8, 11, -8, 13, "air")
for x in (2, 14):
    for z in (3, 8, 14):
        d.box(x, -6, z, x, 0, z, "trim")
for x in (2, 6, 10, 14):
    d.box(x, -6, 3, x, 0, 3, "trim")
for x, z, side in ring_of(1, 2, 15, 15):
    if z <= 14:
        d.set(x, 0, z, stairs("trim", opposite(side), top=True) if z <= 8 else d.get(x, 0, z))
for y1, y2 in ((-4, -2),):                      # Windows of the sorting floor
    for x in (4, 5, 11, 12):
        d.box(x, y1, 3, x, y2, 3, "magenta_stained_glass_pane")
    for x, side in ((2, "west"), (14, "east")):
        for z in (5, 6):
            d.box(x, y1, z, x, y2, z, "magenta_stained_glass_pane")
        d.box(x + SIDES[side][0], -1, 4, x + SIDES[side][0], -1, 7, stairs("roof", opposite(side)))
        d.box(x + SIDES[side][0], -5, 4, x + SIDES[side][0], -5, 7, stairs("trim", opposite(side), top=True))

# ---- A balcony along the void
d.box(1, -6, 0, 15, -6, 2, "trim")
d.box(2, -6, 1, 14, -6, 2, "floor")
for x in range(1, 16):
    for z in (0, 1, 2):
        if x % 4 == 0 or x in (1, 15):
            d.set(x, -7, z, stairs("trim", "south", top=True) if z == 0 else "trim")
    d.set(x, -5, 0, "trim_wall")
for z in (1, 2):
    for x in (1, 15):
        d.set(x, -5, z, "trim_wall")
for x in (4, 8, 12):
    d.box(x, -8, 1, x, -8, 3, "trim")
    d.set(x, -8, 1, stairs("trim", "south", top=True))
for x in (4, 6, 10, 12):
    d.set(x, -5, 0, "trim")
    d.set(x, -4, 0, "lamp" if x in (4, 12) else "trim_wall")
    d.set(x, -3, 0, slab("roof") if x in (4, 12) else "trim_wall")
d.box(6, -2, 0, 10, -2, 2, slab("roof"))
for x in (6, 10):
    d.set(x, -2, 0, "roof")
    d.set(x, -1, 0, "end_rod[facing=up]")
d.box(7, -5, 3, 9, -3, 3, "air")
for x, s in ((7, "west"), (9, "east")):
    d.set(x, -2, 3, stairs("trim", s, top=True))
d.set(8, -2, 3, "trim")

# ---------------------------------------------------------------------------- The house
d.box(3, 0, 5, 13, 0, 14, "floor")
d.walls(3, 1, 4, 13, 6, 14, "wall")
d.box(3, 6, 4, 13, 6, 14, "trim")
d.box(4, 6, 5, 12, 6, 13, "floor")
for x, z in ((3, 4), (13, 4), (3, 14), (13, 14), (3, 9), (13, 9)):
    d.box(x, 1, z, x, 6, z, "trim")
for x, side in ((3, "west"), (13, "east")):
    ox = x + SIDES[side][0]
    for z in (4, 9, 14):                        # Buttresses that carry the eaves
        d.box(ox, 0, z, ox, 4, z, "trim_wall" if z == 9 else "trim")
        d.set(ox, 5, z, stairs("trim", opposite(side), top=True))
        d.set(ox, 6, z, "trim")
    for z in (6, 7, 11, 12):
        d.box(x, 3, z, x, 4, z, "magenta_stained_glass_pane")
        d.set(ox, 2, z, stairs("trim", opposite(side), top=True))
        d.set(ox, 5, z, stairs("roof", opposite(side)))
# Its face towards the void: a round window over a bay
round_window(d, 8, 3, 4, "north", 1, deep=0)
d.box(6, 1, 3, 10, 1, 3, "trim_wall")
for x in (5, 11):
    d.box(x, 1, 3, x, 5, 3, "trim_wall")
    d.set(x, 0, 3, "trim")
    d.set(x, 6, 3, "trim")
d.box(3, 6, 3, 13, 6, 3, lambda x, y, z: d.get(x, y, z) or stairs("trim", "south", top=True))

# ---------------------------------------------------------------------------- A roof like a hull, keel up
def hull(z1, z2):
    for z in range(z1, z2 + 1):
        lift = 1 if z in (z1, z2) else 0
        for i in range(0, 8):
            y = 6 + [0, 1, 3, 5, 8, 11, 14, 16][i]
            tall = [1, 2, 2, 3, 3, 3, 2, 1][i]
            for x, s in ((1 + i, "east"), (15 - i, "west")):
                if i == 7:
                    d.set(8, y, z, "roof")
                    continue
                for up in range(tall):
                    last = up == tall - 1
                    d.set(x, y + up, z, stairs("roof", s) if last else "roof")
        for x in (1, 15):
            d.set(x, 6, z, "roof" if lift else stairs("roof", "east" if x == 1 else "west"))
            if lift:
                d.set(x, 7, z, "roof")
                d.set(x, 8, z, "end_rod[facing=up]")
        d.set(8, 23, z, slab("trim") if not lift else "trim")


hull(3, 15)
for z, side, more in ((3, "north", (2, 1)), (15, "south", (16,))):   # The keel runs out at both ends and turns up
    for n, zz in enumerate(more):
        d.set(8, 23 + n, zz, "trim")
        d.set(8, 22 + n, zz, stairs("trim", opposite(side), top=True))
    zz = more[-1]
    d.set(8, 23 + len(more), zz, "trim_wall")
    d.set(8, 24 + len(more), zz, "end_rod[facing=up]")


def inside(x, y):
    """Room under the roof at this height."""
    i = min(x, 16 - x) - 1
    return 0 < i <= 7 and y < 6 + [0, 1, 3, 5, 8, 11, 14, 16][i]


# An eye in each flank of the hull
for m, side in ((1, "east"), (-1, "west")):
    X = lambda x: C + m * x
    d.box(X(3), 9, 8, X(6), 13, 10, "wall")
    d.box(X(6), 9, 8, X(6), 13, 8, "trim")
    d.box(X(6), 9, 10, X(6), 13, 10, "trim")
    d.box(X(1), 9, 9, X(5), 12, 9, "air")
    d.clear(X(2), 9, 9, X(5), 12, 9)
    d.set(X(6), 10, 9, "magenta_stained_glass")
    d.set(X(6), 11, 9, "magenta_stained_glass")
    d.set(X(6), 9, 9, "trim")
    d.set(X(6), 12, 9, "trim")
    for x in range(2, 8):
        d.set(X(x), 13, 7, stairs("roof", "south"))
        d.set(X(x), 13, 11, stairs("roof", "north"))
        d.set(X(x), 14, 8, stairs("roof", "south"))
        d.set(X(x), 14, 10, stairs("roof", "north"))
        d.set(X(x), 14, 9, "roof")
        d.set(X(x), 15, 9, slab("roof"))
    d.set(X(7), 15, 9, "roof")
    d.set(X(7), 16, 9, "end_rod[facing=up]")
    for z in (8, 9, 10):
        d.set(X(7), 8, z, stairs("trim", opposite(side), top=True))

# Its open ends, with a frame, and nets that hang there to dry
for z, zz in ((4, 5), (14, 13)):
    for x in range(2, 15):
        for y in range(7, 22):
            if not inside(x, y):
                continue
            edge = not inside(x - 1, y) or not inside(x + 1, y) or not inside(x, y + 1)
            if edge:
                d.set(x, y, z, "accent")
            elif x in (5, 11) or y == 13:
                d.set(x, y, z, "trim" if y == 13 else "trim_wall")
    d.box(6, 7, z, 10, 7, z, "trim_wall")
for y in range(9, 13):
    for x in range(6, 11):
        if y > 9 + abs(x - 8) // 2 or x in (7, 9):
            d.set(x, y, 14, NET)
for x in (7, 8, 9):
    for y in range(14, 17):
        d.set(x, y, 14, NET if (x + y) % 2 else PANE)
        d.set(x, y, 4, "magenta_stained_glass_pane")
# The hoist: a beam out of the north end, and a bag of net on its chain
d.box(8, 12, 0, 8, 12, 13, log("wood_beam", "z"))
d.set(8, 11, 0, stairs("trim", "south", top=True))
d.set(8, 13, 0, slab("roof"))
d.box(8, 11, 1, 8, 12, 3, lambda x, y, z: log("wood_beam", "z") if y == 12 else (stairs("wood", "south", top=True) if z == 3 else None))
d.box(8, 6, 1, 8, 11, 1, CHAIN)
for x, z in ((8, 0), (8, 2), (7, 1), (9, 1)):
    d.box(x, 3, z, x, 4, z, NET)
d.box(7, 5, 1, 9, 5, 1, CHAIN_X)
d.set(8, 5, 1, "wood")
d.box(8, 2, 1, 8, 2, 1, NET)
d.set(8, 3, 1, "sand")
d.set(8, 4, 1, "dead_brain_coral_block")

# ---------------------------------------------------------------------------- The great net on its four arms
def arm(points, block):
    for a, b in zip(points, points[1:]):
        d.line(*a, *b, block)


for m in (1, -1):
    X = lambda x: C + m * x
    # From the foot of the house, out, and up at the tip
    # Two booms like fishing rods lean out from the balcony
    arm([(X(6), -10, 5), (X(6), -8, 2), (X(6), -4, 1), (X(7), -3, 1), (X(7), 1, 0), (X(8), 2, 0), (X(8), 4, 0)], "accent")
    for y in (-5, -1):
        d.set(X(6 if y < -3 else 7), y, 1 if y < -3 else 0, "trim")
    for y in range(5, 8):
        d.set(X(8), y, 0, "trim_wall")
    d.set(X(8), 8, 0, "end_rod[facing=up]")
    d.box(X(8), 1, 0, X(8), -11, 0, CHAIN)
    d.set(X(8), 2, 0, stairs("trim", "west" if m > 0 else "east", top=True))
    arm([(X(5), -12, 8), (X(6), -11, 8), (X(8), -10, 7)], "trim")
RIM = -12
for x in range(0, 17):
    for z in range(0, 8):
        u, v = abs(x - 8) / 8, abs(z - 3.5) / 3.5 if z < 4 else abs(z - 3.5) / 4.5
        far = max(u, v)
        y = RIM - round(6.4 * (1 - far ** 2.2))
        out = max([RIM - round(6.4 * (1 - max(abs(a - 8) / 8, abs(b - 3.5) / (3.5 if b < 4 else 4.5)) ** 2.2))
                   for a, b in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)) if 0 <= a <= 16 and 0 <= b <= 7] + [y])
        for h in range(y, max(y, out - 1) + 1):
            if d.get(x, h, z) is None:
                d.set(x, h, z, NET if (x + z) % 4 else PANE if h > y else NET)
for x in range(0, 17):                          # Its edge: a rope with floats
    d.set(x, RIM + 1, 0, "white_wool" if x % 4 == 0 else CHAIN_X)
for z in range(1, 8):
    for x in (0, 16):
        d.set(x, RIM + 1, z, "white_wool" if z == 4 else CHAIN_Z) if d.get(x, RIM + 1, z) in (None, NET, CHAIN) else None
for x, y, z, block in ((8, -17, 3, "oak_planks"), (7, -17, 3, "oak_stairs[facing=east,half=bottom]"), (10, -17, 4, "sponge"), (5, -16, 3, "end_stone"), (9, -17, 2, "purpur_block")):
    d.set(x, y, z, block)
for x in (4, 12):                               # It is pulled in over the balcony
    d.box(x, -11, 0, x, -7, 0, CHAIN)

# ---------------------------------------------------------------------------- Doors and stairs
d.box(7, 1, 14, 9, 3, 14, "air")
d.clear(7, 1, 14, 9, 3, 14)
for x in (6, 10):
    d.box(x, 1, 15, x, 4, 15, "trim")
    d.set(x, 5, 15, "lamp")
    d.set(x, 1, 14, "trim")
d.box(6, 4, 15, 10, 4, 15, stairs("trim", "north", top=True))
d.box(7, 5, 15, 9, 5, 15, stairs("roof", "north"))
d.set(8, 4, 14, "magenta_stained_glass")
for x in (5, 11):
    d.box(x, 3, 14, x, 4, 14, "magenta_stained_glass_pane")
    d.set(x, 2, 15, stairs("trim", "north", top=True))


def way(x, y, z, facing, rise, material="wood"):
    before = set(d.blocks)
    d.flight(x, y, z, facing, rise, 1, material, material)
    for x, y, z in before - set(d.blocks):
        if y <= 0:
            d.set(x, y, z, "air")


way(4, 1, 12, "north", 6)                       # Up to the loft, along the west wall
way(12, -5, 7, "south", 6)                      # Down to the sorting floor, on the east
d.box(11, 1, 9, 11, 1, 12, "wood_fence")
d.box(5, 7, 8, 5, 7, 12, "wood_fence")
d.box(11, -6, 13, 11, -6, 13, "air")            # And a ladder to the store
d.box(11, -11, 13, 11, -6, 13, "ladder[facing=north]")

# ---------------------------------------------------------------------------- The kitchen
d.box(6, 1, 5, 7, 1, 5, "polished_blackstone_bricks")
d.set(6, 1, 5, "smoker[facing=south,lit=false]")
d.set(7, 1, 5, "blackstone")
d.set(7, 2, 5, "decorated_pot")
d.box(9, 1, 5, 10, 1, 5, "barrel[facing=south]")
d.set(9, 2, 5, "cake[bites=2]")
d.set(10, 2, 5, "potted_red_mushroom")
d.set(12, 1, 5, "cauldron")
d.set(12, 2, 5, "wood_trapdoor[facing=west,half=bottom,open=false]")
d.set(5, 1, 5, "polished_blackstone_bricks")
d.box(5, 2, 5, 5, 5, 5, "polished_blackstone_bricks")
d.box(11, 4, 5, 12, 4, 5, slab("wood", top=True))
d.set(12, 5, 5, "decorated_pot")
d.set(11, 5, 5, "white_candle[candles=2,lit=false]")
high_table(d, 7, 1, 9, 9, 10, "trim")
d.set(7, 3, 10, "decorated_pot")
d.set(8, 3, 9, "candle[candles=3,lit=false]")
d.set(9, 3, 9, "flower_pot")
for x, z, s in ((6, 9, "east"), (6, 10, "east"), (10, 10, "west"), (8, 11, "north"), (7, 8, "south")):
    stool(d, x, 1, z, "roof")
d.box(6, 1, 12, 10, 1, 13, "magenta_carpet")
d.box(7, 1, 7, 9, 1, 7, "pink_carpet")
d.loot(11, 1, 13, "home", "north")
d.set(5, 3, 13, "tripwire_hook[facing=north]")
d.set(6, 4, 13, "carved_pumpkin[facing=north]")
d.set(6, 3, 13, slab("wood", top=True))
for x, z in ((6, 7), (10, 7), (8, 12)):
    d.set(x, 5, z, "lamp")
for z in (6, 11):
    d.box(4, 5, z, 12, 5, z, lambda x, y, z: log("wood_beam", "x") if d.get(x, 4, z) is None and x > 4 else None)

# ---------------------------------------------------------------------------- The loft
for z in (6, 9, 12):                            # Racks
    d.box(9, 7, z, 9, 9, z, "wood_fence") if z != 9 else None
    d.box(12, 7, z, 12, 9, z, "wood_fence") if z != 9 else None
    if z != 9:
        d.box(9, 10, z, 12, 10, z, slab("wood"))
for z in (6, 12):
    for x, block in ((10, NET), (11, PANE if z == 6 else NET)):
        d.box(x, 8, z, x, 9, z, block)
d.set(10, 11, 6, "white_wool")
d.set(11, 11, 12, "dried_kelp_block")
d.box(6, 7, 6, 6, 8, 6, "wood_fence")           # The hammock
d.set(7, 7, 6, "wood_fence")
d.set(7, 8, 6, "wood_fence")
d.set(6, 8, 6, None)
d.clear(6, 7, 6, 6, 8, 6)
d.box(7, 7, 11, 7, 8, 11, "wood_fence")
d.box(7, 8, 7, 7, 8, 10, slab("birch", top=True))
d.set(7, 9, 7, "white_carpet")
d.box(7, 9, 8, 7, 9, 10, "purple_carpet")
d.set(12, 7, 8, "barrel[facing=up]")
d.set(12, 7, 9, "loom[facing=west]")
d.set(12, 7, 10, "white_wool")
d.set(12, 8, 10, "white_wool")
d.set(12, 8, 8, "white_candle[candles=1,lit=false]")
d.loot(4, 7, 5, "workshop", "south")
d.set(5, 7, 5, "purple_shulker_box")
d.set(8, 11, 8, "lamp")
d.set(8, 11, 12, "lamp")
d.box(8, 13, 8, 8, 13, 8, "waxed_copper_block")

# ---------------------------------------------------------------------------- The sorting floor: one thing on each tray
F = -5


def tray(x, z, *what):
    d.set(x, F, z, "wood_fence")
    d.set(x, F + 1, z, slab("trim", top=True))
    for up, block in enumerate(what):
        d.set(x, F + 2 + up, z, block)


tray(4, 5, "oak_trapdoor[facing=north,half=bottom,open=false]")
tray(4, 7, "sand")
tray(4, 9, "sponge")
tray(4, 11, "dead_brain_coral_block")
tray(6, 11, "quartz_stairs[facing=east,half=bottom]", "quartz_slab[type=bottom]")
tray(8, 11, "oak_stairs[facing=west,half=bottom]")
tray(10, 11, "bricks")
tray(6, 6, "sea_pickle[pickles=2,waterlogged=false]")
tray(8, 7, "turtle_egg[eggs=1]")
tray(6, 8, "gravel")
tray(8, 9, "waxed_copper_bulb[lit=false]")
tray(10, 9, "pumpkin")
tray(10, 6, "glass", )
d.box(3, F, 13, 8, F, 13, "barrel[facing=north]")
d.box(3, F + 1, 13, 5, F + 1, 13, "barrel[facing=north]")
d.set(4, F, 13, "white_shulker_box")
d.set(6, F, 13, "light_blue_shulker_box")
d.set(7, F + 1, 13, "black_shulker_box")
d.loot(8, F, 13, "cargo", "north")
d.loot(3, F, 4, "records", "south")
d.set(3, F + 2, 13, "barrel[facing=north]")
for x, z in ((5, 7), (9, 7), (7, 12)):
    d.set(x, -1, z, "lamp")
for x in (4, 8, 12):
    d.box(x, -1, 4, x, -1, 13, lambda x, y, z: log("wood_beam", "z") if x != 12 else None)
# A winch on the balcony, and a seat that looks down
d.set(3, F, 1, "trim_wall")
d.set(5, F, 1, "trim_wall")
d.box(3, F + 1, 1, 5, F + 1, 1, log("purpur_pillar", "x"))
d.set(4, F + 1, 1, "white_wool")
stool(d, 13, F, 1)
d.life(13, F, 11, "shulker")

# ---------------------------------------------------------------------------- The store in the foot
F = -11
round_window(d, 8, -9, 7, "north", 1, deep=0)
d.loot(5, F, 13, "vault", "east")
d.box(5, F, 8, 5, F + 1, 9, "barrel[facing=up]")
d.set(5, F + 2, 8, "clay")
d.set(5, F, 12, "magenta_shulker_box")
d.set(6, F, 13, "gray_shulker_box")
d.box(9, F, 8, 11, F, 8, "white_wool")
d.set(10, F + 1, 8, "white_wool")
d.set(11, F + 1, 8, NET)
d.set(11, F, 9, NET)
d.set(8, -8, 11, "lamp")
d.life(6, F, 11, "shulker")
# On the pavement: floats, and a pile of net
d.set(3, 1, 15, "white_wool")
d.set(2, 1, 15, NET)
d.set(4, 1, 15, None)
chorus(d, 14, 0, 15, (("west", 2),), 3)
d.save()
