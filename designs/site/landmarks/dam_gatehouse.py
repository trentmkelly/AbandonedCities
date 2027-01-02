"""The gatehouse in the middle of the crest. The road runs through it; the winches of the three sluice gates stand over the arch.

  Layer 0    the road, a guard's closet in the north pier, stair and lift in the south pier, two balconies over the drop
  Layer 8    winch hall, reaching out over the lake
  Layer 14   clock room, with a dial on each side
  Layer 22   the beacon
  Down       stair and lift shaft inside the buttress on the valley side, to the service gallery
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dam_kit import *
from kit import Design, log

d = Design("dam_gatehouse", "Dam gatehouse", size=21, world="site")
STEP = "polished_andesite"
LOW = -21

# ------------------------------------------------------------------------------------------------ The crest and the piers

d.box(0, 0, 7, 20, 0, 13, lambda x, y, z: "paving" if z in (7, 13) else "road")
for x in range(1, 20, 4):
    d.box(x, 0, 10, x + 1, 0, 10, WHITE)
for y in range(-18, 8):                                           # North pier, which leans back into the wall under water
    back = max(0, (-y - 8) // 3)
    if 3 + back <= 6:
        d.box(4, y, 3 + back, 16, y, 6, "foundation" if y < 3 else "wall")
d.box(4, LOW - 1, 14, 16, 7, 18, lambda x, y, z: "foundation" if y < 3 else "wall")
for x in (4, 16):                                                 # Ribs of the buttress, seen from the valley
    for y in range(LOW - 1, 8):
        for xx in (x, 5 if x == 4 else 15):
            d.set(xx, y, 19, "trim" if y in (0, 7) else "foundation" if y < 3 else "accent")
for x in (9, 12):
    d.box(x, LOW - 1, 19, x, -1, 19, "foundation")
    d.set(x, 0, 19, stairs("trim", "north"))
d.box(4, -6, 19, 16, -6, 19, "trim")
d.box(4, -13, 19, 16, -13, 19, "trim")
for side, x in (("west", 3), ("east", 17)):                       # Stepped piers beside the arch
    for z1, z2 in ((3, 4), (17, 18), (5, 6), (14, 15)):
        outer = z1 in (3, 17)
        for z in range(z1, z2 + 1):
            d.box(x, 0, z, x, 7 if outer else 6, z, lambda x, y, z: "foundation" if y < 3 else "trim" if y >= 6 else "accent")

# The arch
d.box(4, 7, 3, 16, 7, 18, "trim")
d.box(4, 6, 7, 16, 6, 13, "trim")
for x in range(3, 18):
    d.set(x, 5, 7, stairs("trim", "north", top=True))
    d.set(x, 5, 13, stairs("trim", "south", top=True))
for x in (3, 17):
    for z in range(7, 14):
        d.set(x, 6, z, "trim")
    d.box(x, 7, 9, x, 7, 11, "trim")
    d.set(x, 7, 10, BLUE)
    d.set(x - 1 if x == 3 else x + 1, 6, 10, LAMP)
for x in (6, 10, 14):
    d.set(x, 6, 10, LAMP)

# ------------------------------------------------------------------------------------------------ Winch hall, on brackets over the lake

X1, X2, Z1, Z2 = 4, 16, 1, 18
d.box(X1, 8, Z1, X2, 8, Z2, "trim")
d.box(X1 + 1, 8, Z1 + 1, X2 - 1, 8, Z2 - 1, "floor")
d.walls(X1, 9, Z1, X2, 13, Z2, "wall")
d.box(X1, 14, Z1, X2, 14, Z2, "trim")
d.box(X1 + 1, 14, Z1 + 1, X2 - 1, 14, Z2 - 1, "flat_roof")
for x in (4, 8, 12, 16):
    d.box(x, 7, 1, x, 7, 2, "trim")
    d.set(x, 6, 2, stairs("trim", "south", top=True))
for side, plane, a1, a2 in (("west", X1, Z1, Z2), ("east", X2, Z1, Z2), ("north", Z1, X1, X2), ("south", Z2, X1, X2)):
    put = face(d, side, plane)
    if side == "north":                                           # No room for relief here: the piers are in the wall itself
        for a in (4, 8, 12, 16):
            for y in range(9, 14):
                put(a, y, 0, "accent")
    else:
        for a in ((1, 2, 17, 18) if side != "south" else (4, 5, 15, 16)):
            for y in range(8, 15):
                put(a, y, 1, "trim" if y in (8, 14) else "accent")
            put(a, 15, 1, slab("trim"))
        for a in ((3, 7, 12, 16) if side != "south" else (6, 14)):
            put(a, 13, 1, stairs("trim", opposite(side), top=True))
            put(a, 14, 1, slab("trim"))
        for a in range(3, 17) if side != "south" else range(6, 15):
            put(a, 14, 1, slab("trim"))
            put(a, 8, 1, slab("trim", top=True))
for a1, a2 in ((4, 6), (8, 11), (13, 15)):
    for side, plane in (("west", X1), ("east", X2)):
        window(d, side, plane, a1, a2, 10, 12, arch=False, deep=0, bars=0, frame="trim")
for a1, a2 in ((5, 7), (9, 11), (13, 15)):
    window(d, "north", Z1, a1, a2, 10, 12, arch=False, deep=0, bars=0, sill=False)
window(d, "south", Z2, 8, 12, 10, 12, arch=False, deep=0, bars=0)
for x in range(X1, X2 + 1):
    for z in range(Z1, Z2 + 1):
        if x in (X1, X2) or z in (Z1, Z2):
            d.set(x, 15, z, "trim" if x in (X1, X2) and z in (Z1, Z2) else "trim_wall")

# ------------------------------------------------------------------------------------------------ Clock storey and roof

A1, A2, B1, B2 = 5, 15, 5, 15
d.box(A1, 14, B1, A2, 14, B2, "floor")
d.walls(A1, 15, B1, A2, 21, B2, "wall")
d.box(A1, 22, B1, A2, 22, B2, "flat_roof")
HOURS = {(0, 3): 0, (3, 0): 3, (0, -3): 6, (-3, 0): 9}
for side, plane in (("north", B1), ("east", A2), ("south", B2), ("west", A1)):
    put = face(d, side, plane)
    for a in (5, 6, 14, 15):
        for y in range(15, 23):
            put(a, y, 1, "foundation" if y == 15 else "trim" if y == 22 else "accent")
        put(a, 23, 1, slab("trim"))
    for a in range(5, 16):
        put(a, 22, 1, "trim")
        put(a, 23, 1, slab("trim"))
    for a in range(6, 15):
        for y in range(14, 23):
            r = math.hypot(a - 10, y - 18)
            hour = HOURS.get((a - 10, y - 18))
            if r <= 3.3:
                put(a, y, 0, "smooth_quartz" if hour is None else STEEL)
                put(a, y, 1, "air")
            elif r <= 4.4 and y <= 21:
                put(a, y, 1, "trim")
    put(10, 18, 0, LAMP)                                          # Lit from within, when there was something to light
d.box(7, 15, B2, 7, 16, B2 + 1, "air")                            # Out to the walk above the winches
d.door(7, 15, B2, "north", open=True)
for x, z in ((13, B2), (7, B1), (13, B1)):
    d.box(x, 15, z, x, 16, z, "glass_pane")
    d.box(x, 15, z + (1 if z == B2 else -1), x, 16, z + (1 if z == B2 else -1), "air")

# The beacon in its own little house
for x in range(7, 14):
    for z in range(7, 14):
        edge = x in (7, 13) or z in (7, 13)
        d.set(x, 22, z, "trim" if edge else "paving")
for x in (8, 12):
    for z in (8, 12):
        d.box(x, 23, z, x, 25, z, "trim")
        d.set(x + (1 if x == 8 else -1), 25, z, stairs("trim", "west" if x == 8 else "east", top=True))
        d.set(x, 25, z + (1 if z == 8 else -1), stairs("trim", "north" if z == 8 else "south", top=True))
d.box(10, 23, 10, 10, 24, 10, LAMP)
d.set(10, 25, 10, BRASS)
for x, z in ((9, 10), (11, 10), (10, 9)):
    d.set(x, 23, z, "waxed_cut_copper_stairs[facing=" + {(9, 10): "east", (11, 10): "west", (10, 9): "south"}[x, z] + ",half=bottom]")
d.hip_roof(7, 7, 13, 13, 26)
d.box(10, 29, 10, 10, 29, 10, "roof")
d.set(10, 30, 10, "lightning_rod[facing=up]")

# ------------------------------------------------------------------------------------------------ Stair and lift in the south pier

d.box(5, LOW, 15, 15, LOW, 17, "smooth_stone")
d.box(5, LOW + 1, 15, 11, 7, 17, "air")
d.box(13, LOW + 1, 15, 15, 13, 17, "air")
d.box(5, 0, 15, 11, 0, 17, "smooth_stone")


def climb(x, y, z, facing, n):
    """One flight of the winding stair, its floors already drawn. It keeps three blocks clear above every step."""
    dx = SIDES[facing][0]
    for i in range(n):
        d.box(x + dx * i, y + i + 1, z, x + dx * i, y + i + 3, z, "air")
    for i in range(n):
        d.set(x + dx * i, y + i, z, stairs(STEP, facing))
        d.set(x + dx * i, y + i - 1, z, stairs(STEP, opposite(facing), top=True))


for x, y in ((5, -15), (11, -10), (5, -5)):
    d.box(x, y, 15, x, y, 17, "smooth_stone")
d.box(5, 4, 15, 6, 4, 17, "smooth_stone")
climb(11, LOW + 1, 17, "west", 6)
climb(6, -14, 15, "east", 5)
climb(10, -9, 17, "west", 5)
climb(6, -4, 15, "east", 5)
climb(10, 1, 17, "west", 4)
d.box(7, 8, 15, 10, 8, 15, "air")
climb(7, 5, 15, "east", 4)
for y in range(LOW + 1, 8):                                       # The spine between the flights, open enough to see down
    for x in range(6, 11):
        if d.get(x, y, 16) in ("air", None):
            d.set(x, y, 16, BARS if (x, y % 5) != (8, 0) else STEEL)
d.box(7, 1, 16, 11, 3, 16, "air")
d.box(6, 1, 15, 6, 3, 16, "air")
d.box(5, 1, 15, 11, 3, 15, lambda x, y, z: "air" if d.get(x, y, z) == BARS else None)
for x in range(7, 11):
    d.set(x, 9, 16, "wood_fence")
d.set(6, 9, 15, "wood_fence")
d.set(6, 9, 16, "wood_fence")
for y, x in ((-17, 8), (-12, 8), (-7, 8), (-2, 8), (3, 8)):       # Slits towards the valley, and lamps across from them
    if y > -13:
        d.box(x, y, 18, x, y + 2, 18, "glass_pane")
        d.box(x, y, 19, x, y + 2, 20, "air")
    d.set(x, y + 2, 14, LAMP)
d.clear(8, 1, 19, 8, 5, 20)
d.set(8, 2, 19, slab("trim", top=True))
# Ways in: from under the arch, to the stair and to the lift
d.box(11, 1, 14, 11, 2, 14, "air")
d.door(11, 1, 14, "south", open=True)
for y in (LOW + 1, 1, 9):
    d.box(12, y, 16, 12, y + 1, 16, "air")
    if y > LOW + 1:
        d.box(13, y - 1, 16, 13, y - 1, 17, GRATING)
d.box(12, LOW + 1, 17, 12, LOW + 3, 17, "air")
d.box(12, LOW + 1, 16, 12, LOW + 3, 16, "air")
d.walls(12, 9, 14, 16, 13, 18, lambda x, y, z: BARS if x == 12 or z == 14 else None)
d.box(12, 9, 16, 12, 10, 16, "air")
d.box(12, 9, 15, 12, 13, 15, STEEL)
for y in range(LOW + 1, 10):
    d.set(13, y, 15, ladder("east"))
    if d.get(12, y, 15) in (None, "air"):
        d.set(12, y, 15, "foundation")
# The cabin, where it stopped. The ladder goes through it
CAB = -9
for x in range(13, 16):
    for z in range(15, 18):
        if (x, z) != (13, 15):
            d.set(x, CAB, z, "waxed_copper_block" if (x + z) % 2 else "waxed_cut_copper")
            d.set(x, CAB + 4, z, "waxed_cut_copper")
            if x == 15 or z == 17:
                for y in range(1, 4):
                    d.set(x, CAB + y, z, "spruce_planks" if y != 2 else "glass_pane" if x != 15 or z != 17 else "spruce_planks")
d.set(15, CAB + 4, 16, LAMP)
d.set(14, CAB + 1, 15, "barrel[facing=up]")                       # Whoever was in it had time for the whole flask
d.set(14, CAB + 2, 15, "flower_pot")
d.box(14, CAB + 5, 16, 14, 11, 16, chain())
d.box(13, 12, 16, 15, 12, 16, TUBE + "[axis=x]")
d.box(14, 12, 15, 14, 13, 17, STEEL)
# The way out at the bottom
d.box(13, LOW, 18, 15, LOW, 20, "smooth_stone")
d.box(12, LOW + 1, 18, 12, LOW + 4, 20, "foundation")
d.box(16, LOW + 1, 18, 16, LOW + 4, 20, "foundation")
d.box(12, LOW + 4, 18, 16, LOW + 4, 20, "foundation")
d.box(13, LOW + 1, 18, 15, LOW + 3, 20, "air")
d.set(14, LOW + 4, 18, LAMP)
d.mark(14, LOW + 1, 20, "tunnel", "south")

# ------------------------------------------------------------------------------------------------ The guard's closet in the north pier

d.box(6, 1, 4, 14, 4, 5, "air")
d.box(6, 0, 4, 14, 0, 5, "floor")
d.box(6, 5, 4, 14, 5, 5, "trim")
d.box(10, 1, 6, 10, 2, 6, "air")
d.door(10, 1, 6, "north", open=True)
for x in (7, 13):
    d.box(x, 2, 6, x + (x == 7), 3, 6, "glass_pane")
    d.set(x, 2, 3, "glass_pane")
    d.set(x, 3, 3, "glass_pane")
d.set(6, 1, 5, "wood_slab[type=top]")
d.set(6, 2, 5, "flower_pot")
seat(d, 7, 1, 5, "west")
d.set(6, 1, 4, "barrel[facing=east]")
d.set(14, 1, 4, "furnace[facing=west]")
d.box(14, 2, 4, 14, 4, 4, "andesite_wall")
d.bed(12, 1, 4, "east", "light_blue")
d.set(10, 4, 5, LAMP)
d.loot(8, 1, 4, "home", "south")

# ------------------------------------------------------------------------------------------------ The gates and what lifts them

LEAVES = ((6, 1, 5), (10, -8, -3), (14, -10, -5))
for x, low, high in LEAVES:
    d.box(x - 1, low, 2, x + 1, high, 2, lambda xx, y, z: WHITE if y == high else STEEL if y == low else BLUE)
    for y in range(high + 1, 11):
        d.set(x, y, 2, chain())
    for a in (-1, 1):
        for z in (3, 5):                                          # Trestle, drum and wheel
            d.box(x + a, 9, z, x + a, 9, z, STEEL)
        d.box(x + a, 10, 3, x + a, 10, 5, "polished_andesite")
    d.set(x, 11, 2, "grindstone[face=ceiling,facing=east]")
    d.set(x, 12, 2, STEEL)
    d.box(x - 1, 11, 4, x + 1, 11, 4, TUBE + "[axis=x]")
    d.set(x, 11, 3, slab("waxed_cut_copper", top=True))
    d.set(x, 11, 4, "waxed_copper_block")
    d.set(x, 10, 4, "waxed_cut_copper_stairs[facing=north,half=top]")
    d.set(x, 12, 4, slab("waxed_cut_copper"))
    d.set(x, 10, 3, chain("z"))
    d.set(x, 9, 6, STEEL)
    d.set(x, 10, 6, "grindstone[face=floor,facing=north]")
for x in (4, 8, 12, 16):                                          # The grooves they run in
    d.box(x, -12, 2, x, 5, 2, STEEL)
for x in range(5, 16):
    if d.get(x, 8, 2) != chain():
        d.set(x, 8, 2, GRATING)

# ------------------------------------------------------------------------------------------------ Winch hall: bench, spare chain, and the stair up

d.flight(6, 9, 13, "north", 6, material="wood", under=None)
for z in range(8, 14):
    d.set(7, 15, z, "wood_fence")
d.set(6, 15, 14, "wood_fence")
d.set(5, 9, 17, "barrel[facing=up]")
d.set(5, 9, 16, "barrel[facing=up]")
d.set(5, 10, 17, "barrel[facing=north]")
d.box(8, 9, 17, 10, 9, 17, "wood_slab[type=top]")
d.set(9, 10, 17, "lectern[facing=north]")
d.loot(15, 9, 13, "tools", "west")
d.set(15, 9, 11, "anvil[facing=north]")
d.set(15, 9, 9, "smithing_table")
d.set(15, 9, 12, "stonecutter")
for z in (8, 12):
    d.box(7, 13, z, 15, 13, z, log("wood_beam", "x"))
    d.set(10, 12, z, chain())
    d.set(10, 11, z, LAMP)

# ------------------------------------------------------------------------------------------------ Clock room: the works in the middle, the hands on the bench

d.box(10, 15, 10, 10, 21, 10, STEEL)
d.box(9, 15, 9, 11, 15, 11, "polished_diorite")
d.box(10, 18, 7, 10, 18, 13, lambda x, y, z: d.get(x, y, z) or "lightning_rod[facing=north]")
d.box(7, 18, 10, 13, 18, 10, lambda x, y, z: d.get(x, y, z) or "lightning_rod[facing=east]")
for x, z in ((9, 9), (11, 9), (9, 11), (11, 11)):
    d.set(x, 16, z, "waxed_cut_copper" if x == z else "waxed_copper_block")
d.set(9, 17, 9, "grindstone[face=floor,facing=north]")
d.set(11, 17, 11, "grindstone[face=floor,facing=east]")
d.set(10, 22, 10, STEEL)
for y in range(15, 23):
    d.set(10, y, 11, ladder("south"))
d.set(10, 15, 10, STEEL)
d.box(12, 15, 14, 14, 15, 14, "wood_slab[type=top]")
d.box(12, 16, 14, 14, 16, 14, "lightning_rod[facing=west]")       # One long hand, one short
d.box(14, 15, 11, 14, 15, 12, "wood_slab[type=top]")
d.box(14, 16, 11, 14, 16, 12, "lightning_rod[facing=north]")
d.set(14, 15, 13, "crafting_table")
d.set(14, 15, 7, "wood_slab[type=top]")
d.set(14, 16, 7, "flower_pot")
seat(d, 13, 15, 7, "east")
d.loot(6, 15, 6, "books", "south")
d.set(7, 15, 6, "bookshelf")
d.set(8, 15, 6, "bookshelf")
for x in (7, 13):
    d.set(x, 21, 10, LAMP)

# ------------------------------------------------------------------------------------------------ Balconies over the drop

for x1, x2 in ((0, 2), (18, 20)):
    d.box(x1, 0, 14, x2, 0, 16, "paving")
    d.box(x1, -1, 14, x2, -1, 15, "trim")
    d.box(x1, -1, 16, x2, -1, 16, stairs("trim", "north", top=True))
    d.box(x1, -2, 14, x2, -2, 14, "trim")
    d.box(x1, -2, 15, x2, -2, 15, stairs("trim", "north", top=True))
    d.box(x1, -3, 14, x2, -3, 14, stairs("trim", "north", top=True))
    for x in range(x1, x2 + 1):
        d.set(x, 1, 16, "trim" if x in (x1, x2) else "trim_wall")
    for z in (14, 15):
        d.set(x1 if x1 == 0 else x2, 1, z, "trim_wall")
    d.set(x1 if x1 == 0 else x2, 2, 16, LAMP)
d.set(2, 1, 15, stairs("trim", "east"))
d.set(18, 1, 15, stairs("trim", "west"))

d.arrival(0, 1, 10)
d.mark(0, 1, 10, "road", "west")
d.mark(20, 1, 10, "road", "east")
d.save()
