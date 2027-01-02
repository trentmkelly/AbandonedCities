"""The powerhouse at the foot of the dam: a hall as tall as a church for four machines, and a way down through the one that stands open.

  North   sunken lane under the four penstocks, right at the foot of the dam
          valve bay, where the pipes dive through the floor, open to the hall through an arcade
  Middle  machine hall, units 1 to 4 from west to east, travelling crane above, gallery and stair in the east
  South   tower with the grand door: lobby, control room with its bow into the hall, offices, mess | terrace over the tail race | transformers

  Down    unit 1: ladder past the rotor -> turbine pit -> spiral casing -> past the runner -> draft tube -> changing rooms under the tower
          or from the spiral casing up inside the penstock to its manhole in the valve bay
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dam_kit import *
from kit import Design, log

d = Design("dam_powerhouse", "Dam powerhouse", size=61, world="site", entrance=13)

UNITS, CZ = [13, 24, 35, 46], 28
PIPES = [u - 5 for u in UNITS]
LINING, MARBLE = PALE, "smooth_quartz"
ROOF = 22

# ------------------------------------------------------------------------------------------------ Grounds

d.box(0, 0, 0, 60, 0, 60, "paving")
d.box(0, 0, 41, 5, 0, 60, "grass")
d.box(0, 0, 9, 1, 0, 40, "cobbles")
d.box(59, 0, 9, 60, 0, 40, "cobbles")
d.box(52, 0, 41, 60, 0, 60, "cobbles")
d.box(6, 0, 54, 19, 0, 60, lambda x, y, z: "paving_2" if x in (9, 17) or z == 57 and 9 < x < 17 else "paving")

# ------------------------------------------------------------------------------------------------ Everything below the ground. Hollows first, then one lining round them all

hollow = {}


def hole(x1, y1, z1, x2, y2, z2, fill="air"):
    for x in range(x1, x2 + 1):
        for y in range(y1, y2 + 1):
            for z in range(z1, z2 + 1):
                hollow[x, y, z] = fill


hole(4, -6, 10, 56, -1, 21)                                       # Lower gallery
hole(51, -6, 22, 56, -1, 38)                                      # Foot of the east stair
hole(4, -6, 22, 6, -1, 40)                                        # Passage to the changing rooms
hole(4, -6, 41, 19, -1, 52)
hole(34, -6, 0, 36, -4, 9)                                        # Service gallery in the dam
for u in UNITS:                                                   # Turbine pits
    for x in range(u - 4, u + 5):
        for z in range(CZ - 4, CZ + 5):
            if math.hypot(x - u, z - CZ) <= 4.05:
                hole(x, -6, z, x, -1, z)
    hole(u - 1, -6, 22, u + 1, -4, 24)


def spiral(u):
    """The snail shell round the runner. The water comes in on the west side and the tube narrows as it goes round."""
    for x in range(u - 9, u + 10):
        for z in range(CZ - 9, CZ + 10):
            r = math.hypot(x - u, z - CZ)
            turn = (math.atan2(z - CZ, u - x) / math.tau) % 1     # 0 in the west, then south, east, north
            tube = 2.05 - 0.8 * turn
            for y in range(-11, -7):
                if math.hypot(r - 5, y + 9.5) <= tube:
                    hollow[x, y, z] = "air"
            if r <= 3.5:
                hole(x, -10, z, x, -9, z)
            if r <= 2.5:
                hole(x, -14, z, x, -9, z)


spiral(13)
for y in range(-11, -7):                                          # The penstock of unit 1 below the floor
    for x in range(7, 10):
        hole(x, y, 12, x, y, 28)
hole(7, -7, 12, 9, 0, 14)
hole(11, -14, 28, 15, -12, 43)                                    # Draft tube
hole(13, -11, 43, 13, -7, 43)
for u in UNITS[1:]:                                               # The other three run full
    hole(u - 3, -9, 34, u + 3, -3, 40, "water")
    hole(u - 3, -2, 34, u + 3, -2, 40)

for (x, y, z), fill in list(hollow.items()):
    d.set(x, y, z, fill)
for x, y, z in list(hollow):
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                at = x + a, y + b, z + c
                if at not in hollow and at[1] < 0 and 0 <= at[0] < 61 and 0 <= at[2] < 61:
                    deep = at[1] <= -8 and at[2] < 41 and at[0] < 22 and not (at[1] <= -12 and at[2] > 31)
                    d.set(*at, ("cyan_terracotta" if (at[0] + at[2]) % 4 else STEEL) if deep else "foundation" if at[2] >= 34 or at[1] < -7 else LINING)
d.box(4, -7, 10, 56, -7, 21, lambda x, y, z: "smooth_stone" if (x + z) % 2 or z < 16 else "polished_andesite")
d.box(51, -7, 22, 56, -7, 38, "smooth_stone")
d.box(4, -7, 22, 6, -7, 40, "smooth_stone")
d.box(4, -7, 41, 19, -7, 52, lambda x, y, z: "smooth_quartz" if (x + z) % 2 else "dark_prismarine")
for y, block in ((-4, BLUE),):                                    # A painted line to follow in the dark
    for x in range(3, 58):
        for z in (9, 22):
            if d.get(x, y, z) == LINING:
                d.set(x, y, z, block)

# The tail race
for z in range(41, 61):
    d.box(21, -9, z, 50, -3, z, "water")
    d.box(21, -2, z, 50, 0, z, "air")
    d.box(21, -10, z, 50, -10, z, "foundation" if z % 4 else "gravel")
    for x in (20, 51):
        d.box(x, -10, z, x, 0, z, "foundation")
for z in (50, 54):                                                # Blocks that break the current
    for x in range(23 + z % 4, 50, 4):
        d.box(x, -9, z, x + 1, -7, z, "foundation")

# The lane under the penstocks
d.box(0, -3, 0, 60, 0, 7, "foundation")
d.box(4, -2, 2, 56, 0, 6, "air")
d.box(4, -3, 2, 56, -3, 6, lambda x, y, z: "cobbles" if z in (2, 6) else "paving")
for i in range(3):
    for x, side in ((3 - i, "west"), (57 + i, "east")):
        d.box(x, -2 + i, 3, x, 0, 5, "air")
        d.box(x, -2 + i, 3, x, -2 + i, 5, stairs("trim", side))
        if i:
            d.box(x, -3, 3, x, -3 + i, 5, "foundation")
for x in range(4, 57):
    for z in (1, 7):
        d.set(x, 1, z, "trim_wall" if x % 6 else "trim")
for x in (14, 25, 36, 47):
    d.set(x, -1, 7, LAMP)

# ------------------------------------------------------------------------------------------------ Machine hall, the shell

d.box(2, 0, 8, 58, 0, 40, "foundation")
d.box(4, 0, 10, 56, 0, 38, lambda x, y, z: "polished_andesite" if (x // 2 + z // 2) % 2 else "smooth_stone")


def skin(x, y, z):
    return "polished_andesite" if y < 5 else "dark_prismarine" if y == 5 else MARBLE


d.walls(3, 1, 17, 57, ROOF - 1, 39, skin)
d.walls(2, 1, 16, 58, ROOF, 40, "wall")
d.walls(2, 1, 16, 58, 4, 40, "foundation")
d.walls(2, 5, 16, 58, 5, 40, "accent")
d.box(4, ROOF - 1, 18, 56, ROOF - 1, 38, MARBLE)
d.box(3, ROOF, 17, 57, ROOF, 39, "flat_roof")
d.walls(2, ROOF + 1, 16, 58, ROOF + 2, 40, lambda x, y, z: "wall" if y == ROOF + 1 else slab("trim"))

SOUTH = [(18, 19), (29, 30), (40, 41), (51, 52)]                  # Piers, in pairs
NORTH = [(13, 14), (24, 25), (35, 36), (46, 47)]

# South: giant pilasters that break through the parapet, windows as tall as they can be
south = face(d, "south", 40)
for a, b in SOUTH[1:]:
    for x in (a - 1, a, b, b + 1):
        for y in range(8, ROOF + 2):
            south(x, y, 1, "accent" if x in (a, b) else "trim" if y in (8, ROOF + 1) else "wall")
    for x in (a, b):
        for y in range(8, ROOF + 4):
            south(x, y, 2, "trim" if y in (8, 9, ROOF + 3) else "accent")
        for y in range(ROOF + 1, ROOF + 4):
            south(x, y, 1, "trim")
        south(x, ROOF + 4, 1, slab("trim"))
    for x in (a - 1, b + 1):
        south(x, ROOF + 2, 1, slab("trim"))
for u in UNITS[1:]:
    window(d, "south", 40, u - 3, u + 3, 8, 19, sill=False)
    cornice(d, "south", 40, u - 3, u + 3, ROOF)
    for x in (u - 4, u + 4):
        d.box(x, 8, 40, x, 19, 40, "trim")
    d.box(u, 8, 39, u, 9, 39, "air")
    d.door(u, 8, 39, "north", open=True)
    for x in (u - 1, u + 1):
        d.box(x, 8, 39, x, 10, 39, "trim")
    d.set(u, 10, 39, "trim")
for a in (57, 58):
    for y in range(1, ROOF + 2):
        south(a, y, 1, "foundation" if y < 4 else "trim" if y == ROOF + 1 else "accent")
    south(a, ROOF + 2, 1, slab("trim"))
cornice(d, "south", 40, 54, 56, ROOF)
for x in (54, 55):
    d.box(x, 9, 40, x, 18, 40, "air")
    d.box(x, 9, 39, x, 18, 39, "glass_pane")
d.box(53, 8, 41, 56, 8, 41, slab("trim", top=True))

# The plinth over the tail race, with a terrace on top
d.box(21, -10, 41, 50, 7, 43, "foundation")
d.box(21, 7, 41, 50, 7, 43, "paving")
for u in UNITS[1:]:
    for x in range(u - 3, u + 4):
        crown = round(0.6 + math.sqrt(max(0, 3.6 ** 2 - (x - u) ** 2)))
        d.box(x, -9, 41, x, -3, 43, "water")
        d.box(x, -2, 41, x, crown, 43, "air")
        if x == u:
            d.box(x, crown + 1, 44, x, crown + 2, 44, "trim")
        for y in range(crown + 1, crown + 2):
            d.set(x, y, 43, "trim")
    for x in (u - 3, u + 3):
        d.box(x, -2, 43, x, 1, 43, "trim_wall")
    # The gate of each draft tube, drawn up into its arch
    d.box(u - 3, 1, 42, u + 3, 2, 42, lambda x, y, z: BLUE if (x - u) % 2 else WHITE)
    d.box(u - 2, 3, 42, u + 2, 3, 42, BLUE)
    # What the water has turned, far back in the dark
    d.box(u - 3, -9, 34, u + 3, -3, 34, lambda x, y, z: "waxed_weathered_cut_copper" if (x - u + y) % 3 == 0 else STEEL)
for x in list(range(28, 32)) + list(range(39, 43)):
    d.box(x, -10, 44, x, -1, 44, "foundation")
    d.set(x, 0, 44, stairs("trim", "north"))
for x in (29, 30, 40, 41):
    d.box(x, 0, 44, x, 6, 44, "accent")
cornice(d, "south", 43, 21, 50, 7)
for x in range(21, 51):
    d.set(x, 8, 43, "trim" if x in (21, 29, 30, 40, 41, 50) else "trim_wall")
d.box(50, 8, 41, 50, 8, 43, "trim")
d.box(50, 1, 41, 51, 6, 43, "foundation")
for x in (29, 41):
    d.set(x + (x > 30), 9, 43, LAMP)

# North: the wall above the valve bay
for a, b in NORTH:
    for x in (a, b):
        d.box(x, 14, 15, x, ROOF + 1, 15, "accent")
        d.set(x, ROOF + 2, 15, slab("trim"))
for p in PIPES + [52]:
    window(d, "north", 16, p - 3, p + 3, 15, 20, arch=False, bars=3)
    cornice(d, "north", 16, p - 3, p + 3, ROOF)

# The ends: one great window that steps up in the middle
for side, plane in (("west", 2), ("east", 58)):
    put = face(d, side, plane)
    for a in (17, 18, 21, 35, 38, 39):
        for y in range(1, ROOF + 2):
            put(a, y, 1, "foundation" if y < 4 else "trim" if y == ROOF + 1 else "accent")
        put(a, ROOF + 2, 1, slab("trim"))
    for a1, a2, top in ((23, 24, 15), (26, 30, 19), (32, 33, 15)):
        window(d, side, plane, a1, a2, 7, top, arch=False)
    for a in (22, 25, 31, 34):
        for y in range(6, ROOF + 4 if a in (25, 31) else ROOF):
            put(a, y, 1, "trim" if y in (6, ROOF + 3) else "accent")
    for a in range(25, 32):
        for y in (ROOF + 1, ROOF + 2, ROOF + 3):
            put(a, y, 0, "wall" if y < ROOF + 3 else "trim")
        put(a, ROOF + 4, 0, slab("trim"))
    cornice(d, side, plane, 26, 30, ROOF)
    for a in range(26, 31):                                      # The machine doors, and light over them
        for y in range(1, 5):
            put(a, y, 0, "air")
            put(a, y, -1, BLUE if a in (26, 30) else "air")
        put(a, 5, 1, slab("trim", top=True))
    put(28, 6, 0, LAMP)

# The valve bay
d.walls(2, 1, 8, 58, 13, 17, lambda x, y, z: None if z > 15 else "foundation" if y < 4 else "wall")
d.walls(3, 1, 9, 57, 12, 17, lambda x, y, z: None if z > 15 else "polished_andesite" if y < 5 else "dark_prismarine" if y == 5 else MARBLE)
d.box(4, 13, 10, 56, 13, 15, MARBLE)
d.box(3, 14, 9, 57, 14, 14, "flat_roof")
d.box(3, 14, 15, 57, 14, 15, lambda x, y, z: d.get(x, y, z) or "flat_roof")
d.walls(2, 14, 8, 58, 14, 15, lambda x, y, z: "trim" if z < 15 or x in (2, 58) else None)
d.walls(2, 15, 8, 58, 15, 15, lambda x, y, z: slab("trim") if z < 15 or x in (2, 58) else None)
for a, b in NORTH + [(2, 3), (57, 58)]:
    for x in (a, b):
        d.box(x, 1, 7, x, 13, 7, "accent")
        d.set(x, 14, 7, slab("trim"))
d.box(3, 1, 16, 57, 13, 16, skin)
for i, p in enumerate(PIPES + [52]):                              # The arcade, and lights above each pipe
    for x in range(p - 4, p + 5):
        if 4 <= x <= 56:
            crown = round(6.5 + math.sqrt(max(0, 4.5 ** 2 - (x - p) ** 2)))
            d.box(x, 1, 16, x, crown, 17, "air")
            d.set(x, crown + 1, 17, BRASS if x == p else "dark_prismarine")
    window(d, "north", 8, p - 3, p - 2, 8, 11, arch=False, bars=0)
    window(d, "north", 8, p + 2, p + 3, 8, 11, arch=False, bars=0)
    window(d, "north", 8, p, p, 8, 11, arch=False, bars=0)
    d.set(p, 13, 12, LAMP)

# ------------------------------------------------------------------------------------------------ Penstocks


def steel(x, y, z):
    return WHITE if z in (1, 9, 10) else STEEL if z % 4 == 3 else PALE


for n, p in enumerate(PIPES):
    for z in range(0, 16):
        for x in range(p - 3, p + 4):
            for y in range(1, 8):
                r = math.hypot(x - p, y - 4)
                past = math.hypot(r, max(0, z - 13))
                if past <= 2.6 or z in (9, 10) and r <= 3.05:
                    empty = n == 0 and z <= 14 and r <= 1.6
                    d.set(x, y, z, ("air" if z != 8 else STEEL) if empty else steel(x, y, z))
    for y in range(-7, 5):                                        # Down through the floor
        for x in range(p - 3, p + 4):
            for z in range(10, 17):
                r = math.hypot(x - p, z - 13)
                if r <= 2.6 and (y < 3 or r > 1.6 or n) and not (n == 0 and r <= 1.6):
                    d.set(x, y, z, WHITE if y in (1, -1, -6) else PALE if y > -7 or n == 0 else STEEL)
                elif r <= 1.6 and n == 0:
                    d.set(x, y, z, "air")
    for z in (2, 6):                                              # Saddles on either side of the lane
        d.box(p - 2, 1, z - (z == 2), p + 2, 1, z + (z == 6), "foundation")
        for x in (p - 3, p + 3):
            d.box(x, 1, z - (z == 2), x, 2, z + (z == 6), "foundation")
d.box(7, 3, 13, 9, 5, 14, "air")
d.box(7, 2, 12, 9, 2, 14, GRATING)
for y in range(-11, 4):
    d.set(8, y, 12, ladder("south"))
d.box(8, -11, 11, 8, -8, 11, STEEL)
d.box(10, 3, 11, 10, 4, 11, "air")                                # The manhole, its cover beside it
d.set(11, 2, 11, "smooth_stone")
d.set(11, 1, 11, "smooth_stone")
d.set(12, 2, 11, stairs("polished_andesite", "west"))
d.set(12, 1, 11, "polished_andesite")
d.set(13, 1, 11, stairs("polished_andesite", "west"))
d.set(11, 1, 10, "heavy_weighted_pressure_plate")

# ------------------------------------------------------------------------------------------------ The tower with the grand door

W1, W2, TOP = 6, 20, 30
for level in (0, 7, 14, 21):
    d.box(W1, level, 41, W2, level, 53, "foundation" if level == 0 else "floor")
d.walls(W1, 1, 40, W2, TOP - 1, 53, lambda x, y, z: None if z == 40 and y <= ROOF else "foundation" if y < 4 else "wall")
d.box(W1, 28, 41, W2, 28, 53, "flat_roof")
d.box(W1 + 1, 27, 41, W2 - 1, 27, 52, MARBLE)
d.box(3, ROOF, 39, 57, ROOF, 39, "flat_roof")
d.walls(W1, TOP - 1, 40, W2, TOP - 1, 53, "trim")
d.walls(W1, TOP, 40, W2, TOP, 53, slab("trim"))
for side, plane, a1, a2 in (("west", W1, 40, 53), ("east", W2, 41, 53), ("south", 53, W1, W2)):
    put = face(d, side, plane)
    for a in range(a1, a2 + 1):
        corner = a in (6, 7, 19, 20) if side == "south" else a >= 52 or side == "west" and a <= 41
        if corner or (a % 4 == 1 if side != "south" else a in (11, 15)):
            for y in range(-9 if side == "east" else 1, TOP + 1 if corner else TOP - 2):
                put(a, y, 1, "foundation" if y < 5 else "trim" if y in (5, TOP - 1, TOP) else "accent")
            put(a, TOP + 1 if corner else TOP - 2, 1, slab("trim") if corner else stairs("trim", opposite(side), top=True))
        else:
            put(a, TOP - 2, 1, stairs("trim", opposite(side), top=True))
# The windows of the stair, the lobby and the rooms: three bars, each higher than the one before. At the dam this is the company's sign
for x1, x2, top in ((8, 10, 15), (12, 14, 20), (16, 18, 25)):
    window(d, "south", 53, x1, x2, 9, top, arch=False, deep=0, bars=0)
    for x in (x1 - 1, x2 + 1):
        for y in range(8, top + 1):
            d.set(x, y, 54, BLUE)
    d.box(x1 - 1, top + 1, 54, x2 + 1, top + 1, 54, BLUE)
    d.box(x1 - 1, top + 2, 54, x2 + 1, top + 2, 54, slab("trim"))
    d.box(x1, 8, 54, x2, 8, 54, "trim")
    for y in range(9, top + 1):
        for x in range(x1, x2 + 1):
            d.set(x, y, 53, "trim" if y in (14, 21) else "glass_pane")
for side, plane in (("west", W1), ("east", W2)):
    for a in (43, 47, 51):
        for y1, y2 in ((3, 5), (9, 12), (16, 19), (23, 25)):
            if side == "east" and a == 47 and y1 == 3:
                continue
            window(d, side, plane, a, a + (1 if a < 51 else 0), y1, y2, arch=False, deep=0, bars=0)
for x in (8, 12, 17):
    window(d, "north", 40, x, x + 1, 24, 26, arch=False, deep=0, bars=0)

# The grand door: a stepped frame, three high
for i, (x1, top) in enumerate(((8, 7), (9, 6))):
    d.box(x1, 1, 54 - i, 26 - x1, top, 54 - i, "trim" if i == 0 else "foundation")
d.box(8, 7, 55, 18, 7, 55, stairs("trim", "north", top=True))
d.box(7, 7, 54, 19, 7, 54, "trim")
d.box(10, 1, 53, 16, 5, 54, "air")
d.box(10, 1, 53, 16, 5, 53, lambda x, y, z: BRASS if x in (10, 16) or y == 5 else "air")
for x in (11, 12, 14, 15):
    d.door(x, 1, 53, "north", hinge="left" if x in (11, 14) else "right", open=True)
    d.box(x, 3, 53, x, 4, 53, "glass_pane")
d.box(13, 1, 53, 13, 4, 53, BRASS)
d.set(13, 6, 55, LAMP)
d.set(13, 7, 55, "trim")
for x in (7, 19):
    d.box(x, 1, 55, x, 3, 55, "trim")
    d.set(x, 4, 55, LAMP)
    d.set(x, 5, 55, slab("trim"))

# Arches from the lobby into the hall, and from the control room into its bow
d.box(9, 1, 39, 17, 6, 40, MARBLE)
d.box(10, 1, 39, 16, 5, 40, "air")
for x, side in ((10, "west"), (16, "east")):
    d.box(x, 5, 39, x, 5, 40, f"quartz_stairs[facing={side},half=top]")
d.box(7, 8, 39, 19, 13, 40, "air")
d.box(6, 7, 38, 20, 7, 40, "trim")
d.box(7, 7, 39, 19, 7, 40, "floor")
for x in (7, 19):
    d.box(x, 8, 39, x, 13, 40, MARBLE)
d.box(13, 15, 39, 13, 16, 40, "air")
d.door(13, 15, 40, "north", open=True)


def rise(x, y, z, facing, n, width, material, under):
    """A flight that also keeps its stairwell open below the ground."""
    dx, dz = SIDES[facing]
    sx, sz = -dz, dx
    d.flight(x, y, z, facing, n, width=width, material=material, under=under)
    for i in range(n):
        for w in range(width):
            for up in range(1, 5):
                at = x + dx * i + sx * w, y + i + up, z + dz * i + sz * w
                if at[1] <= 0 and at not in d.blocks:
                    d.set(*at, "air")


STEP = "polished_andesite"
rise(19, -6, 44, "south", 7, 2, STEP, STEP)
rise(16, 1, 50, "north", 7, 2, STEP, STEP)
rise(19, 8, 44, "south", 7, 2, STEP, STEP)
rise(16, 15, 50, "north", 7, 2, STEP, STEP)
rise(19, 22, 44, "south", 7, 2, STEP, STEP)
for level in (14, 21):
    d.box(15, level + 1, 44, 15, level + 6, 50, "white_terracotta")
    for y in (level + 1, level + 2, level + 3):
        d.box(15, y, 44, 15, y, 50, "spruce_planks")
for z in range(44, 51):
    d.set(15, 8, z, BARS)
for x in (18, 19):
    for level in (0, 14):
        d.set(x, level + 1, 43, BARS)
    d.set(x, 29, 43, "trim_wall")
for x in (16, 17):
    d.set(x, 22, 51, BARS)
    d.set(x, 8, 51, BARS)
for z in range(43, 51):
    d.set(17, 29, z, "trim_wall")

# ------------------------------------------------------------------------------------------------ The bow of the control room


def depth(x):
    return 5.4 * math.sqrt(max(0, 1 - ((x - 13) / 6.6) ** 2))


bow = {(x, z) for x in range(7, 20) for z in range(33, 39) if z >= 39 - depth(x)}
for x, z in bow:
    rim = any((x + a, z + c) not in bow and z + c < 39 for a, c in SIDES.values())
    d.set(x, 7, z, "trim" if rim else "floor")
    d.set(x, 14, z, "trim" if rim else "paving")
    if rim:
        d.set(x, 8, z, "waxed_cut_copper")
        pillar = (x - 13) % 3 == 0 and abs(x - 13) < 6
        for y in range(9, 13):
            d.set(x, y, z, BRASS if pillar else "light_blue_stained_glass")
        d.set(x, 13, z, BRASS)
        d.set(x, 15, z, BARS)
        if d.get(x, 6, z) is None:
            d.set(x, 6, z, slab("trim", top=True))
for x in (8, 18):                                                 # What carries it
    d.box(x, 1, 37, x, 6, 38, MARBLE)
    d.set(x, 6, 36, "quartz_stairs[facing=south,half=top]")
d.set(19, 8, 38, "air")
d.door(19, 8, 38, "east", open=True)

# ------------------------------------------------------------------------------------------------ Galleries, the east stair, and the rails of the crane

for x in range(20, 57):
    for z in (36, 37, 38):
        d.set(x, 7, z, GRATING if z < 38 else "smooth_stone")
    d.set(x, 6, 38, slab("smooth_stone", top=True))
    if not 51 <= x <= 52:
        d.set(x, 8, 36, BARS)
d.set(20, 8, 36, BARS)
d.box(51, 7, 20, 56, 7, 23, GRATING)
d.box(51, 7, 24, 52, 7, 35, GRATING)
d.box(51, 7, 36, 56, 7, 36, GRATING)
rise(56, -6, 24, "south", 7, 2, STEP, STEP)
rise(53, 1, 30, "north", 7, 2, STEP, STEP)
for z in range(20, 36):
    d.set(51, 8, z, BARS)
d.box(51, 8, 20, 56, 8, 20, BARS)
d.box(53, 8, 31, 53, 8, 35, BARS)
d.box(53, 8, 24, 53, 8, 30, BARS)
d.box(55, 8, 23, 56, 8, 23, BARS)
d.box(54, 8, 36, 55, 8, 36, BARS)
d.box(53, 8, 36, 56, 8, 36, BARS)
d.box(55, 1, 23, 56, 1, 23, BARS)
for x, z in ((51, 21), (51, 30)):
    d.box(x, 1, z, x, 6, z, STEEL)

for pair in SOUTH:
    for x in pair:
        if x > 20:
            d.box(x, 1, 38, x, 16, 38, lambda x, y, z: d.get(x, y, z) if 6 <= y <= 9 else MARBLE if y > 4 else STEP)
            d.set(x, 16, 37, "quartz_stairs[facing=south,half=top]")
for pair in NORTH:
    for x in pair:
        d.box(x, 1, 18, x, 16, 18, lambda x, y, z: MARBLE if y > 4 else STEP)
        d.set(x, 16, 19, "quartz_stairs[facing=north,half=top]")
d.box(4, 17, 18, 56, 17, 19, STEEL)
d.box(4, 17, 37, 56, 17, 38, STEEL)
d.box(4, 17, 20, 4, 17, 36, STEEL)
d.box(56, 17, 20, 56, 17, 36, STEEL)
for z in (19, 37):
    d.box(5, 18, z, 55, 18, z, BARS)
for x in (5, 55):
    d.box(x, 18, 19, x, 18, 37, BARS)
for y in range(8, ROOF + 1):                                      # From the gallery to the rails, and on to the roof
    d.set(56, y, 38, ladder("west"))
d.set(56, 7, 38, "smooth_stone")
d.set(55, ROOF + 1, 39, BARS)

# ------------------------------------------------------------------------------------------------ Machines


def generator(u):
    ring(d, u, CZ, 0, 0, 4.5, 6.3, "dark_prismarine")
    ring(d, u, CZ, 1, 1, -1, 4.55, STEEL)
    ring(d, u, CZ, 2, 4, -1, 4.55, BLUE)
    ring(d, u, CZ, 5, 5, -1, 4.55, WHITE)
    for side, (a, c) in SIDES.items():                            # Louvres, where it breathed
        for b in (-1, 0, 1):
            for y in (2, 3, 4):
                d.set(u + 4 * a + b * abs(c), y, CZ + 4 * c + b * abs(a), stairs("polished_deepslate", opposite(side), top=True))
    ring(d, u, CZ, 6, 6, 3.0, 4.1, BARS)
    ring(d, u, CZ, 6, 6, -1, 2.3, BLUE)
    ring(d, u, CZ, 7, 7, -1, 2.3, slab("smooth_quartz"))
    ring(d, u, CZ, 7, 7, -1, 1.1, BRASS)
    d.set(u, 8, CZ, "lightning_rod[facing=up]")


def shaft(u):
    """Between generator and turbine: the turning shaft, and the ring that opens and shuts the vanes."""
    ring(d, u, CZ, -6, -1, -1, 1.05, TUBE + "[axis=y]")
    ring(d, u, CZ, -3, -3, -1, 1.5, BRASS)
    for a, c, side in ((2, -2, "east"), (-2, 2, "west")):
        d.set(u + a, -6, CZ + c, f"piston[facing={side}]")
    for k in range(8):
        a = math.tau * (k + 0.5) / 8
        d.set(round(u + 2.6 * math.cos(a)), -7, round(CZ + 2.6 * math.sin(a)), BRASS)
    d.set(u + 3, -2, CZ - 2, LAMP)
    d.set(u - 3, -2, CZ + 2, LAMP)


for u in UNITS:
    shaft(u)
for u in UNITS[1:]:
    generator(u)

# Unit 1, open
ring(d, 13, CZ, 0, 0, 4.5, 6.3, "dark_prismarine")
ring(d, 13, CZ, -1, 2, 4.05, 5.45, lambda x, y, z: BLUE if y > 0 else STEEL)
ring(d, 13, CZ, 3, 3, 4.05, 5.45, WHITE)
ring(d, 13, CZ, 0, 3, -1, 4.05, "air")
for k in range(24):                                               # Windings on the inside of the stator
    a = math.tau * k / 24
    x, z = round(13 + 4.5 * math.cos(a)), round(CZ + 4.5 * math.sin(a))
    if math.hypot(x - 13, z - CZ) > 4.05:
        d.box(x, 0, z, x, 2, z, "waxed_copper_block" if k % 2 else "waxed_cut_copper")
ring(d, 13, CZ, 0, 1, 2.2, 3.2, lambda x, y, z: "waxed_copper_block" if (x + z) % 2 else STEEL)
ring(d, 13, CZ, 2, 2, 2.2, 3.2, slab("smooth_stone"))
for i in range(-2, 3):
    d.set(13 + i, 0, CZ, STEEL)
    d.set(13, 0, CZ + i, STEEL)
ring(d, 13, CZ, 0, 2, -1, 1.05, TUBE + "[axis=y]")
d.set(13, 3, CZ, BRASS)
d.set(13, 0, 30, STEEL)
for y in range(-6, 4):                                            # The way down, on the side of the door
    d.set(13, y, 32, ladder("north"))
    d.set(13, y, 33, "iron_block" if y == 3 else d.get(12, y, 33) if y > -2 else LINING)
for x in range(7, 20):
    for z in range(22, 35):
        r = math.hypot(x - 13, z - CZ)
        if 4.6 < r <= 5.45 and abs(x - 13) > 1:
            d.set(x, 4, z, BARS)
d.set(12, 4, 23, BARS)
d.set(13, 4, 23, BARS)
d.set(14, 4, 23, BARS)
for i, z in enumerate((36, 35, 34)):
    for x in (12, 13, 14):
        d.set(x, i + 1, z, stairs(STEP, "north"))
        for y in range(1, i + 1):
            d.set(x, y, z, STEP)
for x in (11, 15):
    d.box(x, 1, 34, x, 3, 34, STEEL)
    d.set(x, 4, 34, BARS)

# The pit under it: a hatch beside the shaft, down into the casing
for y in range(-11, -6):
    d.set(17, y, 28, ladder("west"))
d.box(18, -11, 28, 18, -7, 28, STEEL)
d.box(16, -10, 28, 16, -8, 28, "air")
# Guide vanes, half of them open, and the runner behind
for x in range(9, 18):
    for z in range(24, 33):
        r = math.hypot(x - 13, z - CZ)
        if 2.5 < r <= 3.5:
            spoke = (x + z) % 2 == 0
            d.box(x, -10, z, x, -9, z, "waxed_weathered_cut_copper" if spoke else "air")
            d.set(x, -11, z, STEEL)
            d.set(x, -8, z, STEEL)
        elif r <= 2.5:
            d.set(x, -8, z, STEEL)
            d.set(x, -11, z, "waxed_cut_copper" if r > 1.05 else BRASS)
            d.box(x, -10, z, x, -9, z, BRASS if r <= 1.05 else "air")
for a, c, side in ((2, 0, "north"), (-2, 0, "south"), (0, -2, "west"), (1, -1, "north"), (-1, -1, "west"), (-1, 1, "south")):
    d.set(13 + a, -10, CZ + c, f"waxed_cut_copper_stairs[facing={side},half=bottom]")
    d.set(13 + a, -9, CZ + c, f"waxed_cut_copper_stairs[facing={opposite(side)},half=top]")
ring(d, 13, CZ, -12, -12, -1, 1.05, BRASS)
ring(d, 13, CZ, -13, -13, -1, 0.5, BRASS)
for y in range(-14, -8):                                          # Between two blades
    d.set(13, y, 30, ladder("north"))
    d.set(13, y, 31, STEEL if y > -12 else "foundation")
d.box(14, -14, 31, 15, -12, 31, "air")
d.box(11, -14, 31, 12, -12, 31, "air")
d.box(13, -14, 32, 13, -12, 43, "air")
# Out at the other end
d.box(11, -14, 44, 15, -12, 44, lambda x, y, z: BLUE if y % 2 else "spruce_planks")
for y in range(-14, -6):
    d.set(13, y, 43, ladder("north"))
    d.set(13, y, 44, BLUE if y < -11 else "foundation")
for z in (35, 39):
    d.set(13, -11, z, LAMP)
    d.box(12, -15, z, 14, -15, z, "gravel")

# ------------------------------------------------------------------------------------------------ The crane, with the lid of unit 1 on its hook

for x in (10, 16):
    d.box(x, 18, 18, x, 18, 38, "yellow_concrete")
    d.box(x, 19, 19, x, 19, 37, BARS)
d.box(11, 18, 18, 15, 18, 38, GRATING)
for x in (10, 11, 15, 16):
    for z in (18, 38):
        d.set(x, 18, z, "yellow_concrete")
d.box(12, 18, 26, 14, 18, 30, STEEL)
d.box(12, 19, 27, 14, 19, 29, "yellow_concrete")
d.box(13, 20, 27, 13, 20, 29, slab("smooth_stone"))
d.box(12, 17, 27, 14, 17, 29, STEEL)
d.box(13, 12, 28, 13, 16, 28, chain())
d.set(13, 11, 28, "yellow_concrete")
ring(d, 13, CZ, 9, 9, -1, 3.5, WHITE)
ring(d, 13, CZ, 10, 10, -1, 1.5, BRASS)
ring(d, 13, CZ, 8, 8, -1, 2.3, BLUE)
for a, c in ((2, 0), (-2, 0), (0, 2), (0, -2)):
    d.set(13 + a, 10, CZ + c, chain("x" if a else "z"))
d.box(11, 14, 20, 15, 14, 23, STEEL)                              # The driver's cab under it
d.walls(11, 15, 20, 15, 17, 23, lambda x, y, z: "glass_pane" if y == 16 else "yellow_concrete")
d.box(12, 15, 21, 14, 17, 22, "air")
for y in range(15, 19):
    d.set(12, y, 21, ladder("east"))
d.box(11, 15, 21, 11, 17, 21, "yellow_concrete")
seat(d, 14, 15, 21, "south")
d.set(13, 15, 22, "lever[face=floor,facing=north]")
d.set(14, 15, 22, "flower_pot")

# ------------------------------------------------------------------------------------------------ Roof: the lantern, and the gantry where the lines leave

L1, L2 = 8, 52
d.box(L1 + 1, ROOF - 1, 24, L2 - 1, ROOF, 32, "air")
d.clear(L1 + 1, ROOF - 1, 24, L2 - 1, ROOF, 32)
half = 5.5
for z in range(23, 34):
    high = ROOF + round(5 * math.sqrt(max(0, 1 - ((z - 28) / 5.8) ** 2)))
    nxt = ROOF + (round(5 * math.sqrt(max(0, 1 - ((abs(z - 28) + 1) / 5.8) ** 2))) if abs(z - 28) < 5 else 0)
    for x in range(L1, L2 + 1):
        rib = (x - L1) % 11 in (0, 1, 10) or x == L2
        for y in range(min(high, nxt + 1), high + 1):
            d.set(x, y, z, "roof" if rib or y == ROOF else "trim" if z == 28 else "glass")
        if x in (L1, L2):
            for y in range(ROOF + 1, high):
                d.set(x, y, z, "roof" if z == 28 else "glass_pane")
for x in range(L1 + 5, L2, 11):
    d.box(x, ROOF - 1, 24, x, ROOF - 1, 32, MARBLE)
    for z in (26, 30):
        d.set(x, ROOF - 2, z, chain())
        d.set(x, ROOF - 3, z, LAMP)
for x in range(6, 56, 6):
    for z in (21, 35):
        if not 10 <= x <= 16:
            d.set(x, ROOF - 1, z, LAMP)

WIRES = [26, 30, 34, 38, 42, 46]
for x in (24, 36, 48):                                            # Three trestles
    for z in (35, 38):
        d.box(x, ROOF + 1, z, x, ROOF + 1, z, "foundation")
        d.box(x, ROOF + 2, z, x, 29, z, STEEL)
    for y in (ROOF + 3, ROOF + 5):
        d.box(x, y, 36, x, y, 37, BARS)
d.box(24, 29, 35, 48, 29, 35, STEEL)
d.box(24, 29, 38, 48, 29, 38, STEEL)
d.box(25, 29, 36, 47, 29, 37, lambda x, y, z: GRATING if x % 4 != 2 else STEEL)
d.clear(36, ROOF + 2, 37, 36, ROOF + 5, 37)
for y in range(ROOF + 1, 30):
    d.set(36, y, 37, ladder("north"))
d.box(35, 30, 35, 48, 30, 35, BARS)
d.box(24, 30, 35, 35, 30, 35, BARS)
for x in WIRES:
    d.set(x, 29, 39, STEEL)
    d.box(x, 27, 39, x, 28, 39, "diorite_wall")
    d.set(x, 26, 39, "lightning_rod[facing=down]")
    d.mark(x, 26, 39, "wire", "south", WIRES.index(x))
for x in (24, 48):
    d.set(x, 30, 38, LAMP)
d.box(20, ROOF + 1, 17, 22, ROOF + 2, 19, "accent")               # Fans on the roof
d.box(20, ROOF + 3, 17, 22, ROOF + 3, 19, slab("trim"))
d.box(36, ROOF + 1, 17, 38, ROOF + 2, 19, "accent")
d.box(36, ROOF + 3, 17, 38, ROOF + 3, 19, slab("trim"))
for x in (20, 22, 36, 38):
    d.set(x, ROOF + 2, 20, shutter("south", "iron"))

# ------------------------------------------------------------------------------------------------ Lobby: the valley on a table

d.box(7, 0, 41, 19, 0, 52, lambda x, y, z: "polished_diorite" if (x + z) % 2 else "dark_prismarine" if abs(x - 13) in (3,) or z in (41, 52) else "polished_andesite")
d.box(18, 0, 44, 19, 0, 50, "air")
for z in range(44, 51):
    d.set(19, z - 50, z, stairs(STEP, "south"))
    d.set(18, z - 50, z, stairs(STEP, "south"))
d.box(7, 1, 41, 7, 4, 52, lambda x, y, z: "spruce_planks" if z % 4 else "stripped_spruce_log[axis=y]")
d.box(8, 1, 43, 11, 1, 49, "stripped_spruce_log[axis=x]")         # Eight little houses, a church, and a wall that closes the valley
d.box(8, 2, 43, 11, 2, 49, "moss_carpet")
d.box(8, 2, 43, 8, 2, 49, "stone")
d.box(8, 3, 43, 8, 3, 46, slab("stone"))
d.box(8, 2, 47, 11, 2, 47, WHITE)
d.box(8, 3, 47, 11, 3, 47, slab("smooth_quartz"))
for x, z in ((9, 44), (10, 43), (9, 46)):
    d.set(x, 2, z, "flower_pot")
d.set(10, 2, 45, "lightning_rod[facing=up]")
d.set(10, 2, 48, "light_blue_carpet")
d.set(9, 2, 48, "light_blue_carpet")
d.box(8, 2, 48, 8, 2, 49, "stone")
for x in (9, 13, 17):
    d.set(x, 6, 46, LAMP)
d.box(7, 6, 41, 15, 6, 52, lambda x, y, z: d.get(x, y, z) or (MARBLE if (x - 7) % 3 == 0 or (z - 41) % 4 == 0 else None))
seat(d, 7 + 1, 1, 51, "north")
seat(d, 9, 1, 51, "north")
d.set(15, 1, 42, "potted_fern")
# A cleaner's bucket, where the floor is still half done
d.set(15, 1, 51, "cauldron")

# ------------------------------------------------------------------------------------------------ Control room

d.box(7, 7, 39, 19, 7, 43, lambda x, y, z: "polished_diorite" if (x + z) % 2 else "polished_andesite")
d.box(7, 7, 44, 14, 7, 52, lambda x, y, z: "polished_diorite" if (x + z) % 2 else "polished_andesite")
for x, z in bow:
    if d.get(x, 7, z) == "floor":
        d.set(x, 7, z, "dark_prismarine" if math.hypot(x - 13, z - 37) < 2.3 else "polished_diorite")
# The boards along the west and south walls: marble, brass and glass
for z in range(41, 53):
    d.box(7, 8, z, 7, 12, z, lambda x, y, z: BRASS if y in (8, 12) else "polished_diorite")
    if z % 3 == 2:
        d.set(7, 9, z, BRASS)
        d.set(7, 10, z, BRASS)
    else:
        d.set(7, 11, z, LAMP if z % 3 == 0 else "polished_diorite")
        d.set(8, 10, z, "lever[face=wall,facing=east]")
        d.set(7, 9, z, "observer[facing=east]" if z % 3 == 0 else "waxed_chiseled_copper")
# The main board stands free in the middle of the room
d.box(9, 8, 47, 13, 11, 47, "polished_diorite")
d.box(9, 11, 47, 13, 11, 47, BRASS)
for x in (9, 11, 13):
    d.set(x, 10, 47, "waxed_chiseled_copper")
    d.set(x, 8, 47, BRASS)
for x in (10, 12):
    d.set(x, 10, 47, LAMP)
    d.set(x, 9, 47, "observer[facing=north]")
d.box(9, 8, 46, 13, 8, 46, f"smooth_quartz_stairs[facing=south,half=top]")
for x in (9, 10, 12, 13):
    d.set(x, 9, 46, "lever[face=floor,facing=north]")
d.set(11, 8, 46, "waxed_copper_block")
d.set(11, 9, 46, "lever[face=floor,facing=north]")
d.mark(11, 9, 46, "switch", "north", 2)
# The desk in the bow, where somebody always sat
for x in range(11, 16):
    d.set(x, 8, 36, "spruce_slab[type=top]" if x not in (11, 15) else "spruce_planks")
seat(d, 13, 8, 37, "north", "spruce")
d.set(12, 9, 36, "flower_pot")
d.set(15, 9, 36, "lectern[facing=south]")
d.set(11, 9, 36, "lever[face=floor,facing=south]")
d.set(9, 8, 50, "spruce_planks")
d.set(10, 8, 50, "spruce_slab[type=top]")
d.set(10, 9, 50, "brewing_stand")
seat(d, 11, 8, 50, "west", "spruce")
d.loot(9, 8, 52, "office", "north")
d.box(10, 8, 52, 12, 10, 52, lambda x, y, z: "bookshelf" if y < 10 else slab("spruce"))
for x, z in ((10, 44), (10, 50), (13, 41), (17, 42), (13, 37)):
    d.set(x, 13, z, LAMP)

# ------------------------------------------------------------------------------------------------ Offices on the third floor: the engineer who measured the lake

d.box(7, 15, 45, 14, 20, 45, lambda x, y, z: "spruce_planks" if y < 18 else "white_terracotta")
d.box(10, 15, 45, 11, 16, 45, "air")
d.door(10, 15, 45, "south", "spruce")
d.set(11, 15, 45, "spruce_planks")
d.set(11, 16, 45, "glass_pane")
d.door(15, 15, 51, "west", "spruce", open=True)
d.box(15, 15, 52, 15, 20, 52, "white_terracotta")
d.box(15, 17, 51, 15, 20, 51, "white_terracotta")
d.box(8, 14, 47, 13, 14, 51, lambda x, y, z: "blue_wool" if x in (8, 13) or z in (47, 51) else "light_blue_wool")
for x in (9, 10, 11):
    d.set(x, 15, 49, "dark_oak_slab[type=top]" if x == 10 else "dark_oak_planks")
seat(d, 10, 15, 50, "north", "dark_oak")
seat(d, 9, 15, 47, "south", "dark_oak")
d.set(9, 16, 49, "lectern[facing=north]")
d.set(11, 16, 49, "decorated_pot")
d.box(7, 15, 46, 7, 17, 48, "bookshelf")
d.loot(7, 15, 52, "books", "north")
# Glasses of water on the sill, one for every month, and a boat
for x in (8, 9, 10):
    d.set(x, 15, 52, "cauldron" if x == 9 else "barrel[facing=up]")
d.set(14, 15, 52, "cartography_table")
d.box(8, 15, 41, 10, 15, 41, "spruce_slab[type=top]")             # Drawing office
d.set(8, 16, 41, "lectern[facing=south]")
d.set(10, 16, 41, "lectern[facing=south]")
seat(d, 8, 15, 42, "north", "spruce")
seat(d, 10, 15, 42, "north", "spruce")
d.box(16, 15, 41, 19, 17, 41, "chiseled_bookshelf[facing=south]")
d.set(7, 15, 43, "barrel[facing=east]")
d.set(7, 16, 43, "barrel[facing=east]")
for x, z in ((10, 43), (10, 49), (17, 42)):
    d.set(x, 20, z, LAMP)
seat(d, 9, 15, 37, "north", "spruce")                             # On the balcony, two chairs that look at the machines
seat(d, 17, 15, 37, "north", "spruce")

# ------------------------------------------------------------------------------------------------ The mess, with the best view of all

d.box(7, 21, 41, 14, 21, 52, lambda x, y, z: d.get(x, y, z) if d.get(x, y, z) == LAMP else "white_terracotta" if (x + z) % 2 else "polished_andesite")
d.door(15, 22, 42, "west", "spruce", open=True)
d.box(15, 22, 41, 15, 27, 41, "white_terracotta")
d.box(15, 24, 42, 15, 27, 42, "white_terracotta")
d.box(15, 22, 43, 15, 27, 43, "white_terracotta")
d.box(15, 22, 43, 15, 24, 43, "spruce_planks")
d.box(10, 22, 40, 10, 25, 40, "wall")
d.box(14, 23, 40, 14, 24, 40, "air")
d.door(14, 23, 40, "north", open=True)
d.set(14, 22, 41, stairs(STEP, "north"))
d.set(14, 22, 40, STEP)
d.box(9, 22, 48, 12, 22, 48, "spruce_slab[type=top]")
for x in (9, 11, 12):
    seat(d, x, 22, 49, "north", "spruce")
for x in (9, 10, 12):
    seat(d, x, 22, 47, "south", "spruce")
d.set(10, 23, 48, "flower_pot")
d.set(12, 23, 48, "cake[bites=3]")                                # It was somebody's birthday
d.box(7, 22, 42, 7, 22, 46, "smooth_quartz")
d.set(7, 22, 43, "smoker[facing=east]")
d.set(7, 22, 45, "water_cauldron[level=2]")
d.box(7, 24, 42, 7, 24, 46, lambda x, y, z: "barrel[facing=east]" if z != 44 else None)
d.loot(7, 22, 47, "kitchen", "east")
d.set(15, 24, 47, "target")
d.set(7, 22, 51, "spruce_planks")
d.set(7, 22, 52, "jukebox")
seat(d, 13, 22, 51, "south", "spruce")                            # One chair, turned to the window and the river
for x, z in ((10, 43), (10, 48), (17, 51)):
    d.set(x, 27, z, LAMP)
# On the roof, the light that showed the gorge to aeroplanes, in a house of its own
d.box(10, 29, 45, 14, 29, 49, "accent")
d.walls(10, 30, 45, 14, 31, 49, lambda x, y, z: "trim" if x in (10, 14) and z in (45, 49) else BARS)
d.box(12, 30, 47, 12, 31, 47, LAMP)
d.box(11, 30, 46, 13, 30, 48, lambda x, y, z: d.get(x, y, z) or BRASS)
d.hip_roof(9, 44, 15, 50, 32, height=2)
d.box(12, 34, 47, 12, 35, 47, "lightning_rod[facing=up]")

# ------------------------------------------------------------------------------------------------ Changing rooms, and where the draft tube comes up

d.box(4, 0, 41, 5, 0, 52, "grass")
d.box(7, -6, 44, 15, -1, 44, lambda x, y, z: "smooth_quartz" if y > -4 else "prismarine_bricks")
d.box(9, -6, 44, 10, -5, 44, "air")
d.box(4, -6, 52, 15, -6, 52, lambda x, y, z: "spruce_slab[type=top]" if x % 4 else "spruce_planks")
for x in range(4, 16):
    d.set(x, -4, 52, shutter("north", "iron") if x % 2 else None)
for x in range(4, 9):
    for y in (-6, -5):
        d.set(x, y, 48, "barrel[facing=north]" if x % 2 else "dark_prismarine")
for x in (11, 13, 15):                                            # Showers
    d.box(x, -6, 45, x, -4, 46, "prismarine_bricks")
for x in (12, 14):
    d.set(x, -3, 45, "lightning_rod[facing=down]")
    d.set(x, -6, 45, "heavy_weighted_pressure_plate")
d.box(4, -6, 41, 4, -5, 41, "dark_prismarine")
d.loot(15, -6, 50, "home", "west")
d.set(15, -6, 42, "water_cauldron[level=1]")
d.set(14, -6, 42, "spruce_trapdoor[facing=west,half=bottom,open=true]")
d.set(12, -6, 42, BARS)
d.set(14, -6, 43, BARS)
d.set(12, -6, 43, BARS)
for x, z in ((8, 42), (10, 50), (5, 46), (5, 34), (5, 27)):
    d.set(x, -1, z, LAMP)

# ------------------------------------------------------------------------------------------------ The lower gallery

for x in range(4, 50):                                            # Water and oil pipes along the wall, cables overhead
    if d.get(x, -2, 21) == "air":
        d.set(x, -2, 21, "waxed_cut_copper" if x % 9 == 4 else "waxed_copper_block" if x % 9 in (3, 5) else "lightning_rod[facing=east]")
    if x % 11 == 2:
        d.box(x, -1, 16, x, -1, 21, STEEL)
    if x % 11 == 7:
        d.set(x, -1, 19, LAMP)
for n, p in enumerate(PIPES):                                     # Between the pipes: drains, oil, air, spare parts
    x = p + 4
    if n == 0:
        for z in (11, 13):
            d.box(x, -6, z, x + 1, -5, z, "cauldron" if z == 11 else "barrel[facing=up]")
        d.box(x + 3, -6, 10, x + 3, -4, 10, "gray_concrete")
        d.loot(x + 2, -6, 10, "tools", "south")
    elif n == 1:                                                  # Oil tanks
        for z in (11, 13):
            ring(d, x + 1, z, -6, -4, -1, 1.1, "waxed_exposed_copper")
        d.set(x + 1, -3, 11, slab("waxed_cut_copper"))
        d.set(x + 1, -3, 13, slab("waxed_cut_copper"))
    elif n == 2:
        continue                                                  # The service gallery opens here
    else:
        d.box(x, -6, 11, x + 3, -6, 11, "spruce_slab[type=top]")
        d.set(x, -5, 11, "grindstone[face=floor,facing=south]")
        d.set(x + 3, -6, 13, "smithing_table")
        d.set(x + 2, -6, 13, "anvil[facing=east]")
        d.box(x, -4, 10, x + 3, -4, 10, shutter("south", "spruce"))
d.box(33, -6, 9, 37, -3, 9, "foundation")
d.box(34, -6, 9, 36, -4, 9, "air")
for z in range(1, 9, 3):
    d.set(35, -3, z, LAMP)
d.mark(35, -6, 0, "tunnel", "north")

# The battery room, with the dynamo that one person can turn
d.box(50, -6, 10, 50, -1, 17, LINING)
d.box(50, -6, 17, 56, -1, 17, LINING)
d.box(53, -6, 17, 54, -5, 17, "air")
d.door(53, -6, 17, "north", "spruce", open=True)
d.set(54, -6, 17, LINING)
d.set(54, -5, 17, "glass_pane")
for x in (51, 53, 55, 56):
    for y in (-6, -4):
        for z in (10, 11, 12) if x != 53 else (10, 11):
            d.set(x, y, z, "waxed_copper_block" if (z + y) % 2 == 0 else "polished_diorite")
    for z in (10, 11, 12) if x != 53 else (10, 11):
        d.set(x, -5, z, "smooth_stone_slab[type=bottom]")
        d.set(x, -3, z, "lightning_rod[facing=up]")
d.set(55, -6, 15, STEEL)
d.set(56, -6, 15, TUBE + "[axis=x]")
d.set(56, -6, 14, "waxed_copper_block")
d.set(54, -6, 15, "grindstone[face=wall,facing=west]")
d.set(55, -5, 15, "lever[face=floor,facing=west]")
d.mark(55, -5, 15, "switch", "west", 0)
d.set(51, -6, 15, "barrel[facing=up]")
d.set(51, -5, 15, "flower_pot")
d.set(53, -1, 14, LAMP)
d.set(53, -1, 34, LAMP)
d.box(51, -6, 36, 56, -6, 38, lambda x, y, z: "barrel[facing=up]" if (x * 3 + z) % 4 == 0 else None)
d.loot(56, -6, 36, "warehouse", "west")

# ------------------------------------------------------------------------------------------------ The valve bay, and what stands about in the hall


def governor(x, z):
    """Brass and glass on a round table: it listens how fast the machine turns."""
    d.set(x, 1, z, "waxed_cut_copper")
    d.set(x, 2, z, "waxed_chiseled_copper")
    d.set(x, 3, z, "lightning_rod[facing=up]")


for n, p in enumerate(PIPES):
    for x in (p - 2, p + 2):                                      # The valve: two rams and a wheel on each side of its collar
        d.box(x, 7, 10, x, 8, 10, "lightning_rod[facing=up]")
    d.set(p, 7, 10, STEEL)
    d.set(p, 8, 10, "grindstone[face=floor,facing=north]")
x = PIPES[2] + 5                                                  # One stands on its own pedestal, and it is the one that matters
d.box(x, 1, 12, x + 2, 1, 14, "smooth_stone")
d.set(x + 1, 2, 13, BRASS)
d.set(x + 1, 3, 13, "grindstone[face=floor,facing=east]")
d.box(x + 1, 2, 12, x + 1, 2, 12, BRASS)
d.mark(x + 1, 3, 13, "switch", "south", 1)
d.box(x - 1, 4, 13, x, 4, 13, "lightning_rod[facing=west]")
d.set(x + 1, 4, 13, BRASS)
for z in (12, 13, 14):
    d.set(x + 2, 1, z, stairs(STEP, "west"))
x = PIPES[1] + 4                                                  # A spare runner, waiting against the wall
for y in range(1, 6):
    for xx in range(x, x + 5):
        r = math.hypot(xx - x - 2, y - 3)
        if r <= 2.4:
            d.set(xx, y, 11, BRASS if r < 1.1 else "waxed_weathered_cut_copper" if (xx + y) % 2 else "waxed_cut_copper")
d.box(x, 1, 12, x + 4, 1, 12, lambda x, y, z: log("spruce_log", "x") if x % 2 else None)
x = PIPES[3] + 4                                                  # The fitters' corner
d.box(x, 1, 10, x + 3, 1, 10, "spruce_slab[type=top]")
d.set(x, 2, 10, "grindstone[face=floor,facing=south]")
d.set(x + 2, 2, 10, "flower_pot")
d.box(x, 4, 10, x + 3, 4, 10, shutter("south", "spruce"))
d.loot(x + 4, 1, 10, "tools", "south")
d.set(x + 4, 1, 14, "smithing_table")
seat(d, x + 1, 1, 12, "north", "spruce")
for x in (51, 53, 55):                                            # The cubicles of the house supply
    d.box(x, 1, 10, x + 1, 4, 11, PALE if x != 53 else BLUE)
    d.set(x, 3, 12, "lever[face=wall,facing=south]")
    d.set(x, 4, 11, LAMP)
for u in UNITS:
    governor(u + 5, 22)
    d.set(u + 6, 1, 22, "waxed_copper_block")
    d.set(u + 6, 2, 22, "lever[face=floor,facing=south]")
for u in UNITS[1:3]:                                              # Ladders to the top of two of them
    d.box(u, 1, 33, u, 5, 33, STEEL)
    for y in range(1, 6):
        d.set(u, y, 34, ladder("south"))
    d.clear(u, 6, 32, u, 6, 32)
# Bolts of the lid, laid out in a row on planks, and the big spanner. Somebody meant to come back after lunch
for x in range(5, 9):
    d.set(x, 1, 35, "spruce_slab[type=bottom]")
d.box(5, 1, 20, 7, 1, 22, "spruce_planks")
d.set(5, 2, 20, "barrel[facing=up]")
d.set(6, 2, 21, "barrel[facing=up]")
d.set(5, 1, 37, "barrel[facing=up]")
d.set(5, 2, 37, "flower_pot")
seat(d, 6, 1, 37, "west", "spruce")
d.loot(5, 1, 32, "warehouse", "east")
for u in UNITS[1:]:                                               # Each machine has its own panel in the south wall
    d.box(u - 2, 1, 39, u + 2, 4, 39, lambda x, y, z: BRASS if y in (1, 4) or abs(x - u) == 2 else "polished_diorite")
    d.box(u - 1, 3, 39, u + 1, 3, 39, lambda x, y, z: LAMP if x == u else "waxed_chiseled_copper")
    for x in (u - 1, u, u + 1):
        d.set(x, 2, 38, "lever[face=wall,facing=north]")
for x in (31, 42):                                                # Benches along the south wall, under the gallery
    d.box(x, 1, 38, x + 2, 1, 38, stairs("spruce", "south"))
d.door(54, 1, 39, "north", open=True)
d.door(55, 1, 39, "north", hinge="right", open=True)
d.box(54, 1, 40, 55, 2, 40, "air")
d.box(53, 3, 41, 56, 3, 41, slab("trim", top=True))
d.set(54, 4, 40, LAMP)

# ------------------------------------------------------------------------------------------------ On the terrace

for x, z in ((26, 42), (43, 42)):
    table(d, x, 8, z)
    seat(d, x - 1, 8, z, "east")
    seat(d, x + 1, 8, z, "west")
d.set(33, 8, 42, "composter")

# ------------------------------------------------------------------------------------------------ Transformers on the east bank


def transformer(z):
    d.box(54, 0, z - 1, 59, 0, z + 2, "gravel")
    d.box(55, 1, z, 58, 3, z + 1, BLUE)
    for x in range(55, 59):
        for zz in (z - 1, z + 2):
            d.box(x, 1, zz, x, 3, zz, "iron_bars") if x % 2 else d.box(x, 1, zz, x, 3, zz, "andesite_wall")
    d.box(55, 4, z, 58, 4, z + 1, slab("smooth_stone"))
    for x in (55, 57):
        d.box(x, 4, z, x, 4, z, "smooth_stone")
        d.box(x, 5, z, x, 6, z, "diorite_wall")
        d.set(x, 7, z, "lightning_rod[facing=up]")
    d.box(58, 4, z, 58, 5, z + 1, WHITE)


for z in (44, 49, 54):
    transformer(z)
for z in (47, 52):                                                # Walls in case one burns
    d.box(54, 1, z, 60, 5, z, "wall")
    d.box(54, 6, z, 60, 6, z, slab("trim"))
for z in range(41, 61):
    d.set(60, 1, z, "foundation" if z % 4 == 0 else BARS) if z not in (47, 52) else None
    if z % 4 == 0 and z != 52:
        d.set(60, 2, z, slab("trim"))
for x in range(56, 60):
    d.set(x, 1, 60, BARS)

# ------------------------------------------------------------------------------------------------ Banks, footbridge, forecourt

for z in range(44, 61):
    if z > 53:
        d.set(20, 1, z, "trim" if z % 3 == 0 else "trim_wall")
    d.set(51, 1, z, "trim" if z % 4 == 0 else "trim_wall")
for z in (57, 58):
    d.box(21, 0, z, 50, 0, z, "paving")
    for x in (20, 51):
        d.clear(x, 1, z, x, 1, z)
for z in (56, 59):
    d.box(21, 0, z, 50, 0, z, slab("trim", top=True))
    for x in range(21, 51):
        d.set(x, 1, z, "trim" if x in (21, 35, 36, 50) else BARS)
for x in (35, 36):
    d.box(x, -9, 57, x, -1, 58, "foundation")
    for z, side in ((56, "south"), (59, "north")):
        d.box(x, -9, z, x, -3, z, "foundation")
        d.box(x, -2, z, x, -2, z, stairs("trim", side))
        d.set(x, 2, z, LAMP)
for x, side in ((21, "east"), (50, "west")):                      # Out of the water again
    for y in range(-6, 1):
        d.set(x, y, 55, f"ladder[facing={side},waterlogged={str(y <= -3).lower()}]")
    d.clear(20 if x == 21 else 51, 1, 55, 20 if x == 21 else 51, 1, 55)
# The stop logs of unit 1, seen from the water
d.box(21, -9, 46, 21, 1, 52, lambda x, y, z: "foundation" if z in (46, 52) else None)
d.box(20, -9, 47, 20, 0, 51, lambda x, y, z: BLUE if y % 3 else WHITE)
d.box(21, 1, 46, 21, 1, 52, "trim")
d.box(21, 2, 46, 21, 2, 52, slab("trim"))

d.tree(3, 1, 45, height=6, radius=2.6)
d.tree(2, 1, 53, height=5, radius=2.4)
d.box(5, 0, 54, 5, 0, 60, "paving_2")
for z in range(55, 61):
    d.set(5, 1, z, "wood_leaves[persistent=true]")
for z in (56, 58):
    d.set(8, 1, z, stairs("trim", "west"))
    d.set(18, 1, z, stairs("trim", "east"))
for x in (8, 18):
    d.box(x, 1, 60, x, 1, 60, "trim")
    d.box(x, 2, 60, x, 4, 60, "trim_wall")
    d.set(x, 5, 60, LAMP)
    d.set(x, 6, 60, slab("trim"))
for z in (20, 36):
    d.set(0, 1, z, "trim_wall")
for p, n in zip(PIPES, range(4)):
    d.mark(p, 4, 0, "pipe", "north", n)

d.save()
