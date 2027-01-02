"""The crusher at the rim of the pit: trucks tip at the top, and everything falls.

  Top      forecourt, a truck with its tray in the air | tipping hall over the pocket | changing room and canteen
  Middle   control cabin over the pit | the jaws, with a gangway between them | flywheels | stair tower
  Bottom   screen, heap of waste between the legs, belt to the bucket elevator, which lifts the ore back up to the belt south
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, SIDES, log, opposite, slab, stairs
from mine_crusher_kit import *

d = Design("mine_crusher", "Ore crusher", size=41, world="site", cliff=(20, 20))
t = Tools(d)
P = -20                                    # The floor of the pit

# ------------------------------------------------------------------------------------------------ Ground

d.box(0, P, 0, 40, P, 19, rock)
d.box(0, P - 1, 0, 40, P - 1, 19, "stone")
d.box(28, P, 0, 40, P, 5, lambda x, y, z: "packed_mud" if x in (31, 32, 37, 38) else "gravel" if chance(x, 0, z) < 0.5 else "coarse_dirt")
d.box(0, 0, 20, 40, 0, 40, "paving")
d.box(9, 0, 21, 29, 0, 40, "road")
d.box(9, 0, 36, 40, 0, 40, "road")
for x in (11, 21, 29):
    d.box(x, 0, 21, x, 0, 34, lambda x, y, z: ORANGE if z % 4 < 3 else None)


def face_rock(x, y, z):
    """The cliff, held by a wall with ribs and anchor plates."""
    if y in (-1, -10, -19) or x % 5 == 0:
        return "foundation"
    if x % 5 in (2, 3) and y % 9 in (3, 4):
        return IRON
    return "cobbles" if chance(x, y, z) < 0.6 else "stone"


d.box(0, P, 20, 40, -1, 21, face_rock)
d.box(0, 0, 20, 40, 0, 20, "trim")

# ------------------------------------------------------------------------------------------------ Crusher house: legs and shell

for x1, x2 in ((10, 13), (27, 30)):
    for z1, z2 in ((5, 7), (16, 19)):
        d.box(x1, P, z1, x2, -13, z2, "foundation")
    for i, y in enumerate(range(-19, -12)):                          # Feet that lean outwards over the pit
        out = (7 - i) // 2
        for z in range(5 - out, 5):
            d.box(x1, y, z, x2, y, z, "foundation")
d.box(10, -13, 5, 30, -12, 19, "foundation")
d.clear(14, -13, 7, 26, -13, 16)
d.box(14, -14, 5, 26, -14, 5, stairs("trim", "south", top=True))
for x in (14, 18, 22, 26):
    d.set(x, -14, 4, LAMP)
    d.set(x, -13, 4, slab("trim"))

# Engine level: a steel frame around the jaws, open to the pit
d.walls(10, -11, 5, 30, -1, 19, "accent")
d.walls(11, -11, 6, 29, -1, 19, "accent")
d.clear(12, -11, 5, 28, -1, 6)
d.box(10, -11, 5, 11, -1, 6, STEEL)
d.box(29, -11, 5, 30, -1, 6, STEEL)
d.box(10, -1, 4, 30, 0, 6, hazard)

# Above the rim
d.walls(10, 1, 5, 30, 21, 20, "wall")
d.walls(11, 1, 6, 29, 21, 19, "wall")
d.walls(10, 1, 5, 30, 2, 20, "foundation")
d.clear(12, 1, 7, 28, 21, 18)
d.clear(12, 1, 19, 28, 14, 20)
for x in range(12, 29):                                              # The head of the mouth, with its corners cut
    i = min(x - 12, 28 - x)
    for y in range(12 + min(i, 2), 15):
        d.box(x, y, 19, x, y, 20, hazard if y < 15 else "wall")
d.box(12, 13, 19, 28, 14, 20, hazard)
for x, s in ((12, "west"), (28, "east")):
    d.box(x, 12, 19, x, 12, 20, stairs("trim", s, top=True))

# Roof, ridge towards the pit
for x in range(8, 33):
    i = min(x - 8, 32 - x)
    h = 21 + i // 2
    d.box(x, h, 3, x, h, 23, "roof" if i % 2 else slab("roof"))
    if i % 2 == 0 and 10 <= x <= 30:
        d.box(x, h - 1, 4, x, h - 1, 22, "roof")
    for z in (5, 20):
        if 10 <= x <= 30:
            d.box(x, 21, z, x, h - 1, z, "wall")
d.box(19, 27, 3, 21, 27, 23, slab("roof"))
for z in (7, 12, 17):                                                # Ventilators
    d.box(19, 27, z, 21, 28, z + 2, lambda x, y, z: STEEL)
    d.box(18, 29, z - 1, 22, 29, z + 3, slab("roof"))
for z in (3, 23):
    for x in range(8, 33):
        d.set(x, 21 + min(x - 8, 32 - x) // 2, z, "trim" if min(x - 8, 32 - x) % 2 else slab("trim"))

# Piers and windows
for side, plane, marks in (("west", 10, (5, 10, 15, 19)), ("east", 30, (5, 10, 15, 19))):
    for i, m in enumerate(marks):
        t.pier(side, plane, m, m + 1, 1 if side == "west" or m < 6 else 17, 19)
        for y in (20,):
            t.face(side, plane)(m, y, 1, stairs("trim", opposite(side), top=True))
            t.face(side, plane)(m + 1, y, 1, stairs("trim", opposite(side), top=True))
    for m in (7, 12, 17):
        last = m + 2 if m < 17 else m + 1
        put = t.face(side, plane)
        for a in range(m, last + 1):
            for y in range(13, 19):
                put(a, y, 0, "air")
                put(a, y, -1, BARS if y == 15 else GLASS)
            put(a, 12, 1, slab("trim", top=True))
            put(a, 19, 0, "trim")
            if side == "west" and m < 17:
                for y in range(4, 9):
                    put(a, y, 0, "air")
                    put(a, y, -1, BARS if y == 6 else GLASS)
                put(a, 3, 1, slab("trim", top=True))
                put(a, 9, 0, "trim")
for x1 in (10, 29):
    for side, plane in (("north", 5), ("south", 20)):
        t.pier(side, plane, x1, x1 + 1, 1, 19)
t.diamond("south", 20, 20, 21, 4)
north = t.face("north", 5)
for a1, a2 in ((13, 15), (17, 18), (22, 23), (25, 27)):
    for a in range(a1, a2 + 1):
        for y in range(2, 8):
            north(a, y, 0, "air")
            north(a, y, -1, BARS if y == 4 else GLASS)
        north(a, 1, 1, slab("trim", top=True))
t.diamond("north", 5, 20, 22, 3)
for a in (13, 14, 15, 25, 26, 27):
    for y in (16, 17, 18, 19):
        north(a, y, 0, stairs("roof", "south", top=True))

# A canopy over the tipping bays
d.box(11, 15, 21, 29, 15, 23, "roof")
d.box(11, 15, 24, 29, 15, 24, hazard)
for x in (12, 20, 28):
    d.set(x, 14, 23, LAMP)
    d.set(x, 16, 21, "trim")

# ------------------------------------------------------------------------------------------------ The pocket and the jaws


def jaw(y):
    """How far the west jaw reaches on this layer; the east one is its mirror image."""
    return 14 + round((-2 - y) * 0.4)


d.box(12, -12, 7, 28, 0, 19, None)
d.clear(12, -11, 7, 28, 0, 18)
d.clear(19, -13, 9, 21, -12, 16)
for y in range(-12, 0):
    for z in range(9, 17):
        for mirrored in (False, True):
            m = (lambda x: 40 - x) if mirrored else (lambda x: x)
            edge = 12 if y == -1 else jaw(y)
            for x in range(12, edge + 1):
                d.set(m(x), y, z, "polished_blackstone" if x >= edge and y < -1 else IRON if y == -1 else ORANGE if z in (9, 16) else STEEL)
            if y < -1 and (z + mirrored) % 2 == 0:                   # The teeth of one jaw meet the gaps of the other
                side = "west" if not mirrored else "east"
                d.set(m(edge + 1), y, z, stairs("polished_diorite", side, top=y % 2 == 0))
# Sloping sides of the pocket, lined with worn plates
d.box(12, -4, 17, 28, -3, 19, STEEL)
for z, y in ((17, -2), (18, -1), (19, 0)):
    d.box(13, -3, z, 27, y - 1, z, STEEL)
    d.box(13, y, z, 27, y, z, stairs(IRON, "south") if z < 19 else IRON)
d.box(12, -3, 7, 28, -2, 8, STEEL)
d.box(13, -2, 8, 27, -2, 8, stairs(IRON, "north"))
d.box(13, -1, 7, 27, -1, 7, stairs(IRON, "north"))
for x, s in ((12, "west"), (28, "east")):
    d.box(x, -2, 7, x, -1, 19, STEEL)
    d.box(x, 0, 7, x, 0, 20, "smooth_stone")
    d.box(x + (1 if x < 20 else -1), -1, 9, x + (1 if x < 20 else -1), -1, 16, stairs(IRON, s))
d.box(12, 0, 7, 28, 0, 7, "smooth_stone")
d.box(13, 1, 20, 27, 1, 20, hazard)                                  # The kerb that stops the wheels
t.rail(13, 1, 7, 27, 7)
t.rail(13, 1, 8, 13, 18)
t.rail(27, 1, 8, 27, 18)
d.clear(13, 1, 17, 14, 1, 18)

# A boulder that nobody got through
for x in range(16, 25):
    for y in range(-6, 0):
        for z in range(9, 17):
            if ((x - 20) / 3.2) ** 2 + ((y + 3) / 2.0) ** 2 + ((z - 13) / 2.6) ** 2 < 1 + 0.25 * chance(x, y, z) and (d.get(x, y, z) is None or "stairs" in d.get(x, y, z)):
                d.set(x, y, z, ore)
# What the truck has tipped so far
for x in range(13, 20):
    for z in range(15, 20):
        h = round(2 * (2.4 - abs(x - 16) * 0.55 - abs(z - 18) * 0.5))
        y = {19: 1, 18: 0, 17: -1, 16: -1, 15: -1}[z]
        if h > 0 and x < 19:
            d.box(x, y, z, x, y + h // 2 - 1, z, ore) if h > 1 else None
            if h % 2:
                d.set(x, y + h // 2, z, ore_slab)
for x, y, z in ((14, -1, 14), (14, -1, 12), (26, -1, 15), (15, -2, 15)):
    d.set(x, y, z, ore)

# Flywheels, one for each jaw
for cx in (11, 29):
    for z in (3, 4):
        t.wheel(cx, -6, z, 4, spokes=4, turn=0 if z == 3 else math.pi / 4)
    d.set(cx, -6, 2, IRON)
    d.box(cx, -6, 5, cx, -6, 9, log("polished_basalt", "z"))
    d.box(cx - 1, -11, 5, cx + 1, -8, 5, STEEL)

# The gangway: from the passage behind the jaws, between them, to the balcony over the pit
F = -9
d.box(12, -12, 17, 28, F - 1, 19, STEEL)
d.box(12, F, 17, 28, F, 19, "smooth_stone")
d.clear(12, F + 1, 17, 28, -5, 19)
d.box(20, F, 7, 20, F, 16, "spruce_planks")
d.box(19, F, 10, 19, F, 10, "spruce_planks")
d.box(21, F, 14, 21, F, 15, "spruce_planks")
d.box(12, F, 4, 28, F, 8, GRATE)
d.box(12, F, 4, 28, F, 4, STEEL)
d.box(20, F, 7, 20, F, 8, "spruce_planks")
d.box(16, F + 1, 4, 24, F + 1, 4, BARS)
d.clear(12, F + 1, 7, 28, -4, 7)
for x in range(12, 29):
    for y in range(F + 1, -3):
        if 16 <= x <= 24:
            d.clear(x, y, 8, x, y, 8)
for x in (14, 20, 26):
    d.set(x, -4, 7, LAMP)
    d.set(x, -5, 18, LAMP)
t.rail(12, F + 1, 4, 28, 4)
t.rail(13, F + 1, 17, 18, 17)
t.rail(22, F + 1, 17, 27, 17)
# Tools along the back wall of the passage
d.set(13, F + 1, 19, "anvil[facing=north]")
d.set(14, F + 1, 19, "smithing_table")
d.set(15, F + 1, 19, "barrel[facing=up]")
d.loot(16, F + 1, 19, "tools", "north")
d.box(12, F + 1, 18, 12, F + 2, 19, "red_concrete")
d.set(24, F + 1, 19, "cauldron")
d.set(25, F + 1, 19, IRON)                                           # Spare teeth, in a row
d.set(25, F + 2, 19, stairs(IRON, "south"))
d.set(26, F + 1, 19, stairs(IRON, "south"))

# ------------------------------------------------------------------------------------------------ Under the jaws: the screen

for x in (18, 22):
    d.box(x, -14, 9, x, -13, 16, STEEL)
SCREEN = {z: -14.0 - (17 - z) * 0.18 for z in range(4, 18)}
for z, h in SCREEN.items():
    y = math.floor(h)
    top = h - y >= 0.5
    for x in range(17, 24):
        side = x in (17, 23)
        d.set(x, y, z, ORANGE if side else GRATE if top and (x + z) % 2 else slab(IRON if (x + z) % 2 else "smooth_stone", top=top))
        if side:
            d.set(x, y + 1, z, slab(STEEL) if z % 4 else BLACK)
for z, x in ((6, 17), (6, 23), (11, 17), (11, 23), (16, 17), (16, 23)):
    y = math.floor(SCREEN[z])
    d.box(x, P + 1, z, x, y - 1, z, STEEL)
    d.set(x, y - 1, z, "polished_blackstone_wall" if z == 11 else STEEL)
for x, y, z in ((19, -14, 14), (21, -14, 12), (20, -15, 8), (19, -15, 6), (21, -15, 5)):
    d.set(x, y + 1, z, ore_slab) if d.get(x, y + 1, z) is None else None
# The heap that runs out between the legs
t.heap(20, 4, P + 1, 3.4, 0.55, inside=lambda x, z: 13 < x < 27 and z < 11)
# Funnel and belt
d.box(18, -17, 11, 22, -17, 11, stairs("waxed_cut_copper", "north", top=True))
d.box(18, -17, 13, 22, -17, 13, stairs("waxed_cut_copper", "south", top=True))
for x in range(6, 24):
    for z in (11, 12, 13):
        d.set(x, P + 1, z, slab(STEEL) if x % 4 else STEEL) if z != 12 else None
        d.set(x, P + 2, z, BELT if z == 12 or x % 3 else BELT)
    if x < 23 and chance(x, 9, 9) < 0.7:
        d.set(x, P + 2, 12, ore_slab)
d.box(24, P + 1, 11, 24, P + 2, 13, ORANGE)                          # Its motor
d.set(24, P + 3, 12, "smooth_stone_slab")

# A platform beside the screen, with steps up to the balcony and down to the ground
S = -16
d.box(24, S, 6, 26, S, 17, GRATE)
d.box(24, S, 6, 26, S, 6, STEEL)
d.box(27, S, 8, 30, S, 15, "smooth_stone")
d.clear(24, S + 1, 7, 26, -13, 16)
d.flight(26, P + 1, 12, "north", 4, material=IRON, under=None)
t.rail(25, S + 1, 9, 25, 14)
t.rail(24, S + 1, 6, 26, 6)
t.rail(26, S + 1, 13, 26, 13)
d.clear(27, S + 1, 8, 28, -14, 15)
d.clear(24, -13, 7, 28, -10, 8)                                      # Steps from the balcony
d.box(24, F, 5, 28, F, 8, None)
d.flight(28, S + 1, 7, "west", 7, width=1, material=IRON, under=None)
d.box(27, S, 7, 29, S, 8, "smooth_stone")
d.clear(28, S + 1, 8, 28, -10, 8)
d.clear(22, F + 1, 7, 28, -5, 7)
for x in range(23, 29):
    d.set(x, F, 7, None)
t.rail(22, F + 1, 6, 28, 6)
t.rail(23, F + 1, 8, 28, 8)
d.box(29, S + 1, 8, 30, S + 2, 9, "air")

# ------------------------------------------------------------------------------------------------ Stair tower in the east

d.walls(30, P, 6, 36, 15, 20, "wall")
d.walls(30, P, 6, 36, -13, 20, "foundation")
d.box(31, P, 7, 35, P, 19, "paving_2")
d.clear(31, P + 1, 7, 35, 14, 19)
d.box(33, P + 1, 10, 33, 13, 14, "accent")
LEVELS = [(P, "s"), (-16, "n"), (-9, "s"), (-5, "n"), (0, "s"), (5, "n"), (10, "s")]
for level, end in LEVELS:
    d.box(31, level, 7 if end == "n" else 15, 35, level, 9 if end == "n" else 19, "polished_andesite")
d.box(31, 15, 7, 35, 15, 19, "flat_roof")
FL = dict(material="polished_andesite", under="polished_andesite")
d.flight(31, P + 1, 13, "north", 4, 2, **FL)
d.flight(35, -15, 10, "south", 7, 2, **FL)
d.box(31, -9, 14, 32, -9, 14, "polished_andesite")
d.flight(31, -8, 13, "north", 4, 2, **FL)
d.flight(35, -4, 10, "south", 5, 2, **FL)
d.flight(31, 1, 14, "north", 5, 2, **FL)
d.flight(35, 6, 10, "south", 5, 2, **FL)
d.flight(31, 11, 14, "north", 5, 2, **FL)
for level, end in LEVELS:
    d.set(33, level + 3, 7 if end == "n" else 19, LAMP)
# The way out onto its roof, and somebody's favourite place
d.walls(30, 16, 9, 33, 18, 15, "wall")
d.clear(31, 16, 10, 32, 18, 14)
d.box(30, 19, 8, 34, 19, 16, slab("roof"))
d.clear(31, 16, 9, 32, 17, 9)
d.box(31, 15, 7, 32, 15, 9, "flat_roof")
for x in range(30, 37):
    for z in range(6, 21):
        if (x in (30, 36) or z in (6, 20)) and d.get(x, 16, z) is None:
            d.set(x, 16, z, "trim_wall")
d.set(35, 16, 8, stairs("spruce", "south"))
d.set(34, 16, 7, "barrel[facing=up]")
d.set(34, 17, 7, "flower_pot")
d.set(35, 16, 7, None)
# Its faces
for side, plane, marks in (("north", 6, (30, 35)), ("east", 36, (6, 12, 13, 19))):
    for a in marks:
        put = t.face(side, plane)
        for a2 in ((a, a + 1) if side == "north" or a in (6, 19) else (a,)):
            for y in range(P + 1, 15):
                put(a2, y, 1, "foundation" if y < -12 else "accent")
            put(a2, 15, 1, slab("trim"))
for y in (-6, 3, 9):
    for z1 in (8, 15):
        t.window("east", 36, z1, z1 + 2, y, y + 2)
for y1, y2 in ((-12, -7), (-3, 2), (6, 12)):
    t.window("north", 6, 32, 34, y1, y2, mullion=3)
for y in (-12, 0):
    for a in range(30, 37):
        north = t.face("north", 6)
        north(a, y, 1, "trim")
    for a in range(6, 21):
        t.face("east", 36)(a, y, 1, "trim")
# Doors: to the pit, under the jaws, to the passage, to the tipping hall, to the gallery
d.box(36, P + 1, 16, 37, P + 2, 17, "air")
d.box(38, P + 4, 15, 37, P + 4, 18, slab("trim"))
d.set(37, P + 3, 15, LAMP)
d.box(27, P + 1, 14, 30, P + 2, 15, "air")
d.box(30, S + 1, 8, 30, S + 2, 9, "air")
d.box(29, F + 1, 18, 30, F + 2, 19, "air")
d.box(29, F + 1, 17, 30, F + 3, 17, STEEL)
d.box(29, 1, 17, 30, 2, 18, "air")
d.box(29, 11, 17, 30, 12, 18, "air")
d.box(32, 1, 20, 34, 3, 20, "air")
for x, y in ((29, F), (29, 0), (29, 10), (30, F), (30, 0), (30, 10)):
    d.box(x, y, 17, x, y, 19, "smooth_stone")

# ------------------------------------------------------------------------------------------------ Gallery around the pocket, cabin, crane

G = 10
for x1, x2 in ((12, 13), (27, 28)):
    d.box(x1, G, 7, x2, G, 18, GRATE)
    d.box(x1, G, 7, x1, G, 18, STEEL) if x1 == 27 else d.box(x2, G, 7, x2, G, 18, STEEL)
    d.box(13 if x1 == 12 else 27, G + 1, 9, 13 if x1 == 12 else 27, G + 1, 18, BARS)
    d.box(x1, G + 1, 19, x2, G + 1, 19, BARS)
    d.box(x1, G, 19, x2, G, 19, STEEL)
d.clear(12, G + 1, 7, 12, G + 3, 18)
d.clear(28, G + 1, 7, 28, G + 3, 18)
d.clear(13, G + 1, 7, 27, G + 3, 7)
d.box(12, G, 7, 28, G, 8, GRATE)
d.box(14, G, 8, 26, G, 8, STEEL)
d.box(14, G + 1, 8, 26, G + 1, 8, BARS)
for x in (12, 28):
    for z in (9, 13, 17):
        d.set(x, G - 1, z, LAMP)
# Crane: two rails, a girder, a hook with a new plate of teeth
for x in (12, 28):
    d.box(x, 17, 7, x, 17, 18, STEEL)
d.clear(13, 17, 7, 27, 20, 18)
for z in (12, 14):
    d.box(12, 18, z, 28, 18, z, lambda x, y, z: BLACK if x % 6 == 2 else ORANGE)
d.box(22, 19, 12, 24, 20, 14, STEEL)
d.set(23, 18, 13, IRON)
d.box(23, 13, 13, 23, 17, 13, CHAIN)
d.box(22, 12, 13, 24, 12, 13, IRON)
d.box(22, 9, 13, 24, 11, 13, IRON)
for y in (9, 10, 11):
    for x in (22, 24):
        d.set(x, y, 14, stairs(IRON, "north", top=y % 2 == 0))
for x in range(15, 26, 5):
    for z in (9, 17):
        d.set(x, 20, z, LAMP)
        d.box(x, 21, z, x, 19 + (min(x - 8, 32 - x) // 2), z, CHAIN)
# The breaker: an arm with a chisel for boulders
d.box(26, 0, 9, 28, 0, 11, IRON)
d.box(27, 1, 9, 28, 1, 11, None)
d.cylinder(26, 0, 10, 1.1, 1, STEEL)
d.box(26, 1, 10, 26, 3, 10, ORANGE)
d.line(26, 4, 10, 23, 7, 11, ORANGE)
d.line(22, 6, 11, 20, 3, 12, ORANGE)
d.set(23, 6, 11, BLACK)
d.box(20, 0, 12, 20, 2, 12, IRON)
d.set(20, -1, 12, "pointed_dripstone[vertical_direction=down]") if d.get(20, -1, 12) is None else None

# The control cabin hangs over the pit
d.box(13, G, 1, 27, G, 6, "smooth_stone")
d.box(13, G, 1, 27, G, 1, hazard)
d.walls(13, G + 1, 1, 27, G + 4, 6, PALE)
d.clear(13, G + 1, 1, 27, G + 4, 1)
d.clear(14, G + 1, 2, 26, G + 4, 5)
d.box(13, G + 1, 2, 27, G + 1, 2, ORANGE)
d.box(13, G + 2, 1, 27, G + 4, 1, lambda x, y, z: BLACK if x in (13, 27) else GLASS)
d.box(13, G + 1, 1, 27, G + 1, 1, stairs("trim", "south", top=True))
d.box(12, G + 5, 0, 28, G + 5, 6, "roof")
d.box(12, G + 5, 0, 28, G + 5, 0, slab("trim", top=True))
for x in (13, 27):
    d.box(x, G + 2, 3, x, G + 3, 4, GLASS)
for x in (14, 17, 20, 23, 26):                                       # Brackets
    for i in range(4):
        d.set(x, G - 1 - i, 1 + i, stairs(IRON, "south", top=True))
        d.box(x, G - 1 - i, 2 + i, x, G - 1 - i, 4, STEEL)
d.box(14, G + 1, 6, 26, G + 4, 6, lambda x, y, z: GLASS if y > G + 1 and x % 4 else PALE)
d.box(19, G + 1, 6, 21, G + 3, 6, "air")
d.set(19, G + 1, 6, PALE)
d.set(21, G + 1, 6, PALE)
d.box(19, G + 2, 6, 19, G + 3, 6, GLASS)
d.box(21, G + 2, 6, 21, G + 3, 6, GLASS)
d.door(20, G + 1, 6, "north", "spruce", open=True)
d.box(13, G + 5, 6, 27, G + 5, 6, "roof")
# Inside: desks along the glass, a chair, and a half-finished game
for x in range(14, 27):
    d.set(x, G + 1, 2, "polished_blackstone" if x in (15, 16, 17, 23, 24, 25) else "smooth_stone")
for x, b in ((15, "lever[face=floor,facing=north]"), (16, "polished_blackstone_button[face=floor,facing=north]"), (17, "lever[face=floor,facing=north]"),
             (23, "stone_button[face=floor,facing=north]"), (24, "lever[face=floor,facing=north]"), (25, "stone_button[face=floor,facing=north]")):
    d.set(x, G + 2, 2, b)
d.set(16, G + 1, 3, stairs("dark_oak", "south"))
d.set(24, G + 1, 3, stairs("dark_oak", "south"))
d.set(19, G + 2, 2, "flower_pot")
d.set(21, G + 2, 2, "potted_cactus")
for x in (14, 15, 16):
    d.set(x, G + 1, 5, "chiseled_bookshelf[facing=north]" if x == 14 else "polished_blackstone")
d.set(15, G + 2, 5, "redstone_lamp")
d.set(16, G + 2, 5, "redstone_lamp")
d.loot(26, G + 1, 5, "office", "west")
d.set(25, G + 1, 5, "spruce_fence")
d.set(25, G + 2, 5, "white_carpet")
d.set(24, G + 1, 5, stairs("spruce", "west"))
for x in (16, 24):
    d.set(x, G + 4, 4, LAMP)

# ------------------------------------------------------------------------------------------------ Bucket elevator in the west

B = [P + 5 * i for i in range(10)]                                   # Landings: even ones south, odd ones north
HEAD = B[9]
for x in (0, 8):
    for z in (6, 18):
        d.box(x, P, z, x, 31, z, STEEL)
    for z in (12,):
        d.box(x, P, z, x, 9, z, STEEL) if x == 0 else d.box(x, P + 5, z, x, 9, z, STEEL)
d.box(0, P, 6, 8, P, 18, "foundation")
for i, level in enumerate(B):
    for x in (0, 8):
        d.box(x, level, 6, x, level, 18, ORANGE if level in (0,) else STEEL)
    for z in (6, 18):
        d.box(0, level, z, 8, level, z, ORANGE if level in (0,) else STEEL)
    z1, z2 = (15, 17) if i % 2 == 0 else (7, 9)
    if i:
        d.box(1, level, z1, 7, level, z2, GRATE)
        t.rail(0, level + 1, z1, 0, z2)
        t.rail(8, level + 1, z1, 8, z2)
        t.rail(0, level + 1, 18 if i % 2 == 0 else 6, 8, 18 if i % 2 == 0 else 6)
        inner = 15 if i % 2 == 0 else 9
        t.rail(2, level + 1, inner, 6, inner)
    d.set(4, level + 4, 18 if i % 2 == 0 else 6, LAMP) if i < 9 else None
# Upper half in cladding
for y in range(11, HEAD):
    for x in (0, 8):
        for z in range(7, 18):
            if y not in B:
                d.set(x, y, z, GLASS if z in (9, 12, 15) and y % 5 not in (1,) else "wall")
    for z in (6, 18):
        for x in range(1, 8):
            if y not in B:
                d.set(x, y, z, GLASS if x in (3, 4, 5) and y % 5 != 1 and z == 6 else "wall")
for i in range(9):
    level = B[i]
    north_up = i % 2 == 0
    x = 1 if north_up else 7
    d.flight(x, level + 1, 14 if north_up else 10, "north" if north_up else "south", 5, material=IRON, under=None)
    for k in range(5):
        z = 14 - k if north_up else 10 + k
        for side in (-1, 1):
            for y in (level + 1 + k, level + 2 + k):
                if d.get(x + side, y, z) is None:
                    d.set(x + side, y, z, BARS)
# The chain with its buckets: full ones go up on the pit side
TOP, LOW = HEAD + 3, P + 3
for y in range(LOW, TOP + 1):
    for x in (3, 5):
        d.set(x, y, 11, CHAIN)
        d.set(x, y, 13, CHAIN)
    if (y - LOW) % 4 == 1 and LOW < y < TOP - 2:
        d.box(3, y, 10, 5, y, 10, stairs("waxed_cut_copper", "south", top=True))
        d.box(3, y, 11, 5, y, 11, BLACK)
        d.box(3, y + 1, 10, 5, y + 1, 10, ore_slab)
    if (y - LOW) % 4 == 3 and LOW + 1 < y < TOP - 2:
        d.box(3, y, 14, 5, y, 14, stairs("waxed_cut_copper", "north"))
        d.box(3, y, 13, 5, y, 13, BLACK)
for x in (3, 5):
    t.wheel(12, TOP, x, 2, axis="x", rim=STEEL, spokes=4, turn=0)
    t.wheel(12, LOW, x, 2, axis="x", rim=STEEL, spokes=4, turn=0)
d.box(1, TOP, 12, 7, TOP, 12, log("polished_basalt", "x"))
d.box(0, TOP - 1, 12, 0, TOP, 12, STEEL)
d.box(2, LOW, 12, 6, LOW, 12, log("polished_basalt", "x"))
for x in (2, 6):                                                     # The boot
    d.box(x, P + 1, 10, x, P + 2, 14, ORANGE)
d.box(6, P + 2, 11, 6, P + 2, 13, BELT)
d.box(3, P + 1, 9, 5, P + 1, 9, ORANGE)
# Head house
H = HEAD
d.box(0, H, 6, 8, H, 18, None)
for x in range(1, 8):
    for z in range(7, 18):
        if d.get(x, H, z) is None and not (x == 1 and 10 <= z <= 14) and not (3 <= x <= 5 and 10 <= z <= 14):
            d.set(x, H, z, GRATE)
d.box(6, H, 10, 7, H, 14, GRATE)
d.box(2, H, 10, 2, H, 14, STEEL)
d.walls(0, H + 1, 5, 8, H + 6, 19, "wall")
d.box(0, H, 5, 8, H, 5, hazard)
d.box(0, H, 19, 8, H, 19, hazard)
d.box(0, H + 1, 6, 0, H + 6, 18, "wall")
for side, plane, a1, a2 in (("north", 5, 2, 6), ("west", 0, 7, 10), ("west", 0, 14, 17), ("east", 8, 7, 10), ("east", 8, 14, 17)):
    for a in range(a1, a2 + 1):
        for y in range(H + 2, H + 5):
            t.face(side, plane)(a, y, 0, GLASS)
        t.face(side, plane)(a, H + 5, 0, "trim")
t.rail(6, H + 1, 10, 6, 14)
t.rail(2, H + 1, 10, 2, 14)
t.rail(3, H + 1, 9, 5, 9)
t.rail(3, H + 1, 15, 5, 15)
for z in range(4, 21):
    d.box(0, H + 7, z, 8, H + 7, z, "roof")
    d.box(1, H + 8, z, 7, H + 8, z, "roof" if z not in (4, 20) else slab("trim"))
    d.box(2, H + 9, z, 6, H + 9, z, slab("roof"))
d.box(0, H + 7, 4, 8, H + 7, 4, stairs("trim", "south", top=True))
d.box(0, H + 7, 20, 8, H + 7, 20, stairs("trim", "north", top=True))
t.diamond("south", 19, 4, H + 4, 3, out=0)
d.box(4, H + 10, 8, 4, H + 11, 8, "polished_blackstone_wall")
d.set(4, H + 12, 8, "lightning_rod")
d.set(3, H + 6, 8, LAMP)
d.set(3, H + 6, 16, LAMP)
d.set(1, H + 1, 16, stairs("spruce", "north"))                       # A chair by the window, and what was read there
d.loot(1, H + 1, 17, "treasure", "east")
d.set(2, H + 1, 17, "chiseled_bookshelf[facing=north]")
# Spout, down to the belt that leaves for the railway
for i, z in enumerate(range(15, 19)):
    y = H + 1 - i
    d.box(2, y, z, 6, y, z, STEEL)
    d.box(3, y + 1, z, 5, y + 1, z, ore_slab)
    for x in (2, 6):
        d.set(x, y + 1, z, ORANGE)
d.clear(3, H + 1, 15, 5, H + 1, 15)
d.box(3, H + 1, 15, 5, H + 1, 15, stairs(IRON, "north"))
d.box(2, 15, 19, 6, H - 1, 21, STEEL)
d.box(2, H - 1, 19, 6, H - 1, 21, ORANGE)
for y in (16, 20):
    d.walls(1, y, 18, 7, y, 22, lambda x, y, z: ORANGE if z > 18 else None)
d.box(0, 0, 19, 8, 0, 19, "trim")                                    # From the landing onto the rim
for x in (3, 4, 5):
    d.clear(x, 1, 18, x, 2, 18)
d.box(0, 1, 19, 0, 1, 19, BARS)
d.set(8, 1, 19, BARS)
d.clear(8, G + 1, 16, 8, G + 2, 17)                                  # Bridge to the crusher house
d.box(8, G, 15, 9, G, 18, STEEL)
d.box(9, G + 1, 15, 9, G + 1, 15, BARS)
d.box(9, G + 1, 18, 9, G + 1, 18, BARS)
d.box(8, G + 3, 15, 9, G + 3, 18, slab("roof"))
d.box(10, G + 1, 16, 11, G + 2, 17, "air")
d.box(9, G + 1, 16, 9, G + 2, 17, "air")

# ------------------------------------------------------------------------------------------------ Belt gallery to the south

for z in range(19, 41):
    rib = z % 7 == 5
    d.box(1, G, z, 7, G, z, STEEL)
    d.box(2, G, z, 6, G, z, "smooth_stone")
    for x in (1, 7):
        d.set(x, G + 1, z, "wall")
        d.set(x, G + 2, z, "accent" if rib else GLASS)
        d.set(x, G + 3, z, "accent" if rib else GLASS)
        d.set(x, G + 4, z, "wall")
    d.box(1, G + 5, z, 7, G + 5, z, "roof")
    d.set(0, G + 5, z, slab("roof"))
    d.set(8, G + 5, z, slab("roof"))
    d.box(2, G + 6, z, 6, G + 6, z, slab("roof"))
    d.set(2, G + 1, z, STEEL if z % 3 == 0 else slab(STEEL, top=True))
    d.set(3, G + 1, z, BELT)
    d.set(4, G + 1, z, BELT)
    if chance(0, 1, z) < 0.75 and z > 21:
        d.set(3, G + 1, z, ore_slab)
    if chance(0, 2, z) < 0.5 and z > 21:
        d.set(4, G + 1, z, ore_slab)
    if rib:
        d.set(6, G + 4, z, LAMP)
d.clear(2, G + 2, 19, 6, G + 4, 21)
d.box(2, G + 4, 20, 4, G + 4, 21, stairs("waxed_cut_copper", "north", top=True))
d.box(1, G + 1, 18, 7, G + 4, 18, "wall")
d.box(5, G + 1, 18, 6, G + 2, 18, "air")
for z in (26, 37):                                                   # Trestles
    for i in range(1, G):
        k = (G - 1 - i) // 5
        for x in (1 - min(k, 1), 7 + min(k, 1)):
            d.set(x, i, z, STEEL)
            d.set(x, i, z + 1, STEEL)
    d.line(1, 8, z, 7, 2, z, STEEL)
    d.line(7, 8, z + 1, 1, 2, z + 1, STEEL)
    d.box(-0, 1, z, 0, 1, z + 1, "foundation")
    d.box(8, 1, z, 8, 1, z + 1, "foundation")

# ------------------------------------------------------------------------------------------------ The truck

TX, TZ = 16, 21


def truck(cx, z0):
    """A haul truck with its back to the pit and its tray up. Twelve blocks tall on wheels taller than a man."""
    def put(x, y, z, b):
        d.set(cx + x, y, z0 + z, b)

    def fill(x1, y1, z1, x2, y2, z2, b):
        d.box(cx + x1, y1, z0 + z1, cx + x2, y2, z0 + z2, b)
    for zc, xs in ((4, (2, 3, 4)), (12, (3, 4))):
        for s in (-1, 1):
            for x in xs:
                for a in range(-2, 3):
                    for y in range(-2, 3):
                        n = math.hypot(a, y)
                        if n < 2.7:
                            put(s * x, 3 + y, zc + a, RUBBER)
            for a, y in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                put(s * 4, 3 + y, zc + a, IRON if (a, y) == (0, 0) else ORANGE)
    fill(-1, 3, 2, 1, 4, 13, STEEL)
    fill(-1, 3, 3, 1, 3, 5, BLACK)
    fill(-4, 6, 9, 4, 6, 15, ORANGE)                                  # Deck
    fill(-2, 3, 10, 2, 5, 14, ORANGE)
    fill(-4, 2, 15, 4, 2, 15, BLACK)                                 # Bumper and grille
    fill(-4, 3, 15, 4, 5, 15, ORANGE)
    fill(-1, 3, 15, 1, 5, 15, "polished_blackstone_bricks")
    for x in (-3, 3):
        put(x, 4, 15, LAMP)
    fill(1, 7, 11, 4, 9, 14, ORANGE)                                 # Cab, on the left of the driver
    fill(1, 8, 11, 4, 8, 14, GLASS)
    fill(1, 8, 11, 1, 8, 11, ORANGE)
    fill(2, 7, 12, 3, 9, 13, "air")
    d.clear(cx + 2, 7, z0 + 12, cx + 3, 9, z0 + 13)
    fill(1, 10, 11, 4, 10, 14, slab(STEEL))
    put(3, 7, 13, stairs("dark_oak", "north"))
    put(2, 7, 13, "barrel[facing=up]")
    d.clear(cx + 1, 7, z0 + 12, cx + 1, 8, z0 + 12)
    fill(-3, 7, 10, -2, 8, 10, STEEL)                                # Air filters
    for x in range(-4, 1):
        put(x, 7, 15, BARS)
    for z in range(10, 15):
        put(-4, 7, z, BARS)
    d.clear(cx - 2, 7, z0 + 15, cx - 2, 7, z0 + 15)
    for y in range(1, 7):
        put(-2, y, 16, "ladder[facing=south]")
    fill(-2, 2, 15, -2, 5, 15, ORANGE)
    # The tray
    c, s = math.cos(math.radians(46)), math.sin(math.radians(46))
    for z in range(-3, 16):
        for y in range(3, 22):
            a, b = z - 1.2, y - 5.6
            u, v = a * c + b * s, -a * s + b * c
            if not (-1.0 <= u <= 13):
                continue
            for x in range(-4, 5):
                if -0.5 <= v < 0.55:
                    put(x, y, z, ORANGE if abs(x) % 3 or abs(x) == 4 else BLACK)
                elif 0.5 <= v <= 3.4 - (1.2 if u < 2 else 0) and abs(x) == 4:
                    put(x, y, z, BLACK if u % 3.2 < 0.9 else ORANGE)
                elif u > 11.9 and 0.5 <= v <= 3.9:
                    put(x, y, z, ORANGE)
                elif 0.5 <= v < 1.5 + 0.5 * chance(x, y, z) and u < 8.5 and abs(x) < 4:
                    put(x, y, z, ore)
    for x in (-1, 1):                                                # Rams
        d.line(cx + x, 5, z0 + 6, cx + x, 10, z0 + 7, "polished_diorite")


d.clear(12, 2, 20, 20, 9, 20)
truck(TX, TZ)
d.box(13, 1, 20, 19, 1, 20, hazard)

# ------------------------------------------------------------------------------------------------ Where the shift begins: changing room, canteen

d.box(31, 0, 21, 39, 0, 32, "smooth_stone")
d.walls(30, 1, 21, 39, 6, 32, "wall")
d.walls(30, 1, 21, 39, 1, 32, "foundation")
d.box(30, 6, 21, 39, 6, 32, "flat_roof")
d.walls(30, 7, 21, 39, 7, 32, "wall")
d.walls(30, 8, 21, 39, 8, 32, slab("trim"))
d.clear(31, 1, 21, 35, 5, 21)
d.box(31, 1, 21, 35, 5, 21, None)
for side, plane, marks in (("south", 32, (30, 33, 36, 39)), ("east", 39, (21, 25, 29, 32)), ("west", 30, (25, 29, 32))):
    for a in marks:
        for y in range(1, 7):
            t.face(side, plane)(a, y, 1, "foundation" if y < 2 else "accent")
        t.face(side, plane)(a, 7, 1, slab("trim"))
t.window("south", 32, 37, 38, 2, 4)
t.window("south", 32, 31, 32, 2, 4)
t.window("east", 39, 26, 28, 2, 4)
t.window("east", 39, 22, 24, 3, 4)
t.window("west", 30, 30, 31, 2, 4)
t.window("west", 30, 26, 28, 2, 4)
d.door(34, 1, 32, "north", "spruce", "left", True)
d.door(35, 1, 32, "north", "spruce", "right", True)
d.box(33, 4, 33, 36, 4, 34, "roof")
d.box(33, 4, 35, 36, 4, 35, hazard)
d.set(34, 3, 33, LAMP)
d.box(33, 1, 34, 33, 3, 34, STEEL)
d.box(36, 1, 34, 36, 3, 34, STEEL)
d.box(31, 1, 31, 38, 5, 31, None)
# Lobby in the middle, lockers west, canteen east
d.box(36, 1, 21, 36, 5, 27, WHITE)
d.box(36, 1, 24, 36, 3, 25, "air")
d.box(31, 0, 21, 38, 0, 31, lambda x, y, z: ("light_gray_terracotta" if (x + z) % 2 else "smooth_stone"))
for z in range(22, 28):                                              # Lockers, two of them open
    d.set(31, 1, z, PALE)
    d.set(31, 2, z, ORANGE if z % 2 else PALE)
    d.set(31, 3, z, slab("smooth_stone"))
    d.set(32, 2, z, f"iron_trapdoor[facing=east,half=bottom,open=true]") if z not in (24, 26) else None
d.set(31, 2, 24, "air")
d.set(31, 1, 24, "air")
d.set(31, 1, 24, "orange_carpet")
d.loot(31, 1, 26, "home", "east")
d.set(31, 2, 26, "air")
d.box(34, 1, 23, 34, 1, 26, slab("spruce"))
d.box(37, 1, 22, 38, 1, 22, "smooth_stone")                          # Canteen: sink, stove, table
d.set(37, 1, 22, "cauldron")
d.set(38, 1, 22, "furnace[facing=south]")
d.set(38, 2, 22, "flower_pot")
d.box(37, 1, 26, 37, 1, 26, "air")
for z in (28, 29, 30):
    d.set(37, 1, z, "spruce_fence")
    d.set(37, 2, z, "orange_carpet" if z != 29 else "white_carpet")
    d.set(38, 1, z, stairs("spruce", "east"))
    d.set(36, 1, z, stairs("spruce", "west")) if z != 29 else None
d.set(37, 2, 29, "cake[bites=2]")
d.set(36, 3, 27, "target")
d.set(31, 1, 30, "crafting_table")
d.set(31, 1, 29, "barrel[facing=up]")
d.loot(37, 1, 23, "kitchen", "south")
for x, z in ((33, 24), (33, 29), (37, 25)):
    d.set(x, 5, z, LAMP)
d.box(36, 7, 23, 37, 8, 25, STEEL)                                   # On its roof
d.set(36, 9, 24, slab("roof"))
d.box(32, 7, 27, 32, 9, 27, "polished_blackstone_wall")

# ------------------------------------------------------------------------------------------------ Forecourt

for x, z, n in ((3, 31, 4), (6, 33, 2)):
    t.tyre(x, 1, z, 2.4, n)
t.tyre(6, 1, 23, 2.3, 2)
d.set(3, 1, 22, "barrel[facing=up]")
d.set(3, 2, 22, "barrel[facing=up]")
d.set(2, 1, 22, "barrel[facing=up]")
t.mast(10, 1, 33, 9, "north")
t.mast(28, 1, 27, 9, "west")
for x in range(23, 30, 3):
    d.set(x, 1, 35, "polished_blackstone_wall") if x == 29 else None
for z in (34, 36, 38, 40):
    d.set(9, 1, z, "trim_wall")
d.box(31, 0, 34, 38, 0, 35, "paving")
d.set(38, 1, 34, stairs("spruce", "north"))
d.set(37, 1, 34, stairs("spruce", "north"))
d.set(31, 1, 34, "composter")

# ------------------------------------------------------------------------------------------------ On the floor of the pit

t.mast(38, P + 1, 7, 9, "west")
for x in (29, 32, 35):
    t.tyre(x, P + 1, 8, 1.6, 1) if x < 30 else None
t.tyre(39, P + 1, 12, 1.5, 2)
for y in range(3):                                                   # Worn plates of teeth, leaning on the wall
    for x in (38, 39):
        d.set(x, P + 1 + y, 19, IRON)
        d.set(x, P + 1 + y, 18, stairs(IRON, "south", top=y % 2 == 1)) if x == 38 else None
d.loot(12, P + 1, 15, "warehouse", "east")
d.set(12, P + 1, 14, "barrel[facing=up]")
d.set(12, P + 2, 15, None)

t.rail(37, 1, 20, 40, 20)
d.mark(34, P + 1, 0, "road", "north")
d.mark(4, G + 1, 40, "belt", "south")
d.save()
