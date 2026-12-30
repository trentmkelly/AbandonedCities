"""House of Correction: half reform school, half dungeon. The building is its own headmaster: a stern face with spectacles,
a moustache and a mortarboard looks down into the yard, the two wings are his sleeves, and one hand holds a cane.

  South    railings and the school yard: corners to stand in, a see-saw that cannot, swings that face a wall
  Centre   the headmaster: hall with the complaints desk | warden's office | records | canes | watch-room behind the spectacles
  Front    classroom | refectory; above them the staff room | dormitory and the room for good behaviour
  West     the boulder, the lines; a gallery with peepholes above; in the attic, everything ever confiscated
  East     the feast, the room of doors; a gallery above; in the attic, a jigsaw with one piece missing
  North    a yard to walk round in, and in its middle the staircase
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, SIDES, log, opposite, slab, stairs

d = Design("house_of_correction", "House of Correction", world="nether")

LAST = 47
WHITE, GREEN, TILE, BLACK = "white_concrete", "green_terracotta", "smooth_quartz", "black_concrete"
BARS, GOLD, LAMP = "iron_bars", "gold_block", "redstone_lamp"
CHAIN = "iron_chain[axis=y]"
F1, F2, F3, F4 = 6, 12, 18, 24                                      # Floors


# ------------------------------------------------------------------------------------------------ Tools

def face(side, plane):
    """A way to draw on a wall: along, up, out."""
    dx, dz = SIDES[side]
    if dx:
        return lambda a, y, out, block: d.set(plane + dx * out, y, a, block)
    return lambda a, y, out, block: d.set(a, y, plane + dz * out, block)


def ends(side):
    return ("north", "south") if SIDES[side][0] else ("west", "east")


def window(side, plane, a, y1, y2, width=1, glow=False):
    """Tall and narrow, with a hood like a raised eyebrow."""
    put = face(side, plane)
    low, high = ends(side)
    for b in range(a, a + width):
        for y in range(y1, y2 + 1):
            put(b, y, 0, "yellow_stained_glass" if glow else BARS)
        put(b, y1 - 1, 1, stairs("trim", opposite(side), top=True))
        put(b, y2 + 1, 1, "trim")
        put(b, y2 + 2, 1, slab("trim"))
    for b in (a - 1, a + width):
        for y in range(y1, y2 + 1):
            put(b, y, 1, "trim_wall")
        put(b, y2 + 1, 1, stairs("trim", high if b < a else low))


def pier(side, plane, a, y1, y2):
    put = face(side, plane)
    for y in range(y1, y2 + 1):
        put(a, y, 1, "foundation" if y <= 2 else "accent")
    put(a, y2 + 1, 1, stairs("trim", opposite(side)))


def crown(side, plane, first, last, y):
    put = face(side, plane)
    dx, dz = SIDES[side]
    for a in range(first, last + 1):
        at = (plane + dx, y, a) if dx else (a, y, plane + dz)
        if d.get(*at) is None:
            put(a, y, 1, stairs("trim", opposite(side), top=True))


def partition(x1, z1, x2, z2, floor, height=5):
    """Institutional: green to the shoulder, white above."""
    d.box(x1, floor + 1, z1, x2, floor + height, z2, lambda x, y, z: GREEN if y <= floor + 2 else WHITE)


def opening(x1, z1, x2, z2, floor, height=3):
    d.clear(x1, floor + 1, z1, x2, floor + height, z2)


def seat(x, y, z, facing, material="wood"):
    """A chair whose sitter looks towards `facing`."""
    d.set(x, y, z, stairs(material, opposite(facing)))


def lamp(x, y, z, block="soul_lantern", chain=0):
    """Hangs from the block above it."""
    for i in range(chain):
        d.set(x, y + 1 + i, z, CHAIN)
    d.set(x, y, z, block + "[hanging=true]")


def clerk(x, y, z, facing, pose="sitting"):
    d.set(x, y, z, f"waxed_oxidized_copper_golem_statue[copper_golem_pose={pose},facing={facing}]")


def candle(x, y, z, count=1):
    d.set(x, y, z, f"candle[candles={count},lit=true]")


def steep_roof(x1, z1, x2, z2, y, ridge):
    return d.gable_roof(x1, z1, x2, z2, y, ridge, "roof", "wall")


# ------------------------------------------------------------------------------------------------ Ground

d.box(0, 0, 0, LAST, 0, LAST, "grass")
d.box(0, 0, 44, LAST, 0, LAST, lambda x, y, z: "paving_2" if (x + 2 * z) % 7 == 0 else "paving")
d.box(1, 0, 35, 46, 0, 43, "cobbles")
d.box(21, 0, 38, 26, 0, 43, "paving")
d.box(16, 0, 1, 31, 0, 19, "cobbles")

# ------------------------------------------------------------------------------------------------ The front range

X1, X2, Z1, Z2 = 3, 44, 20, 34
EAVES = 12
d.walls(X1, 1, Z1, X2, EAVES, Z2, "wall")
d.walls(X1, 1, Z1, X2, 2, Z2, "foundation")
for y in (0, F1, F2):
    d.box(X1 + 1, y, Z1 + 1, X2 - 1, y, Z2 - 1, "floor" if y else "paving_2")
steep_roof(X1 - 1, Z1 - 1, X2 + 1, Z2 + 1, EAVES, "x")

# ---- The wings
WINGS = ((3, 15, 12, 14, 11, 4, 10), (32, 44, 33, 35, 36, 37, 43))
WN = 3
for a, b, ca, cb, wall, cell1, cell2 in WINGS:
    d.walls(a, 1, WN, b, EAVES, Z1, "wall")
    d.walls(a, 1, WN, b, 2, Z1, "foundation")
    d.box(a + 1, 0, WN + 1, b - 1, 0, Z1, "paving_2")
    d.box(a + 1, F2, WN + 1, b - 1, F2, Z1, "floor")
    d.box(ca, F1, WN + 1, cb, F1, Z1, "floor")
    # A roof like the front one, running into it
    half = (b - a + 2) // 2
    for i in range(half + 1):
        for z in range(WN - 1, Z1 + 9):
            for x, way in ((a - 1 + i, "east"), (b + 1 - i, "west")):
                y = EAVES + i
                front = d.get(x, y, z)
                covered = any(d.get(x, y + up, z) and d.get(x, y + up, z).startswith("roof") for up in range(0, 10)) and z >= Z1 - 1
                if not covered:
                    d.set(x, y, z, slab("roof") if a - 1 + i == b + 1 - i else stairs("roof", way))
        for x in range(a + i, b + 1 - i):
            if i and x > a - 1 + i:
                d.set(x, EAVES + i, WN, "wall")
    for z in range(Z1 - 1, Z1 + 7):                                 # Open the attics to each other
        for x in range(a + 2, b - 1):
            for y in range(F2 + 1, F2 + 5):
                if min(x - a, b - x) >= y - EAVES + 1:
                    d.clear(x, y, z, x, y, z)


# ---- Façades
for z in (4, 9, 14, 19):
    pier("west", X1, z, 1, EAVES - 2)
    pier("east", X2, z, 1, EAVES - 2)
for z in (27, 34):
    pier("west", X1, z, 1, EAVES - 2)
    pier("east", X2, z, 1, EAVES - 2)
for side, plane in (("west", X1), ("east", X2)):
    for z in (24, 30):
        window(side, plane, z, 8, 10)
        window(side, plane, z, 2, 4)
    crown(side, plane, WN, Z2, F1)
    crown(side, plane, WN, Z2, EAVES - 1)
    for z in (6, 11, 16):
        window(side, plane, z, 8, 9)
for x1, x2 in ((3, 16), (31, 44)):
    for x in (3, 7, 12, 16) if x1 == 3 else (31, 35, 40, 44):
        pier("south", Z2, x, 1, EAVES - 2)
    for x in (5, 9, 14) if x1 == 3 else (33, 37, 42):
        w = 2 if x in (9, 37) else 1
        window("south", Z2, x, 2, 4, w)
        window("south", Z2, x, 8, 10, w)
    crown("south", Z2, x1, x2, F1)
    crown("south", Z2, x1, x2, EAVES - 1)
for a, b in ((3, 15), (32, 44)):                                    # North gables
    for x in (a, a + 4, b - 4, b):
        pier("north", WN, x, 1, EAVES - 2)
    m = (a + b) // 2
    crown("north", WN, a, b, F1)
    crown("north", WN, a, b, EAVES - 1)
    window("north", WN, m, 8, 9)
    window("north", WN, m, 14, 16)
    d.set(m, 20, WN, "trim_wall")
    d.set(m, 21, WN, "trim_wall")
for x in range(2, 46, 2):                                           # Thorns along the ridges
    if not 16 <= x <= 31:
        d.set(x, 21, 27, "trim_wall")
for a, b in ((3, 15), (32, 44)):
    for z in range(WN - 1, 19, 2):
        if d.get((a + b) // 2, 19, z):
            d.set((a + b) // 2, 20, z, "trim_wall")


def dormer(x, y=14):
    """A sharp little window in the front roof."""
    z = Z2 - 1
    for a in (x - 1, x, x + 1):
        for up in range(y, y + 4):
            for back in range(z, z - 6, -1):
                d.set(a, up, back, "wall" if back == z or a != x else None)
    for up in range(y, y + 3):
        for back in range(z, z - 7, -1):
            d.clear(x, up, back, x, up, back)
        d.set(x, up, z, BARS)
    d.set(x, y - 1, z, "wall")
    for back in range(z + 1, z - 6, -1):
        d.set(x - 2, y + 2, back, stairs("roof", "east"))
        d.set(x + 2, y + 2, back, stairs("roof", "west"))
        d.set(x - 1, y + 3, back, stairs("roof", "east"))
        d.set(x + 1, y + 3, back, stairs("roof", "west"))
        d.set(x, y + 3, back, "roof")
        d.set(x, y + 4, back, slab("roof"))
    d.set(x, y + 5, z + 1, "trim_wall")


for x in (7, 13, 34, 40):
    dormer(x)

# ------------------------------------------------------------------------------------------------ The headmaster

T1, T2, TN, TS = 18, 29, 26, 37
HEAD = 32
d.clear(T1, 1, TN, T2, 40, TS)
d.box(T1, 0, TN, T2, 0, TS, "paving_2")
d.walls(T1, 1, TN, T2, HEAD, TS, "wall")
for y in (F1, F2, F3, F4):
    d.box(T1 + 1, y, TN + 1, T2 - 1, y, TS - 1, "floor")
d.box(T1, HEAD, TN, T2, HEAD, TS, "wood")
put = face("south", TS)
for x in range(T1 - 2, T2 + 3):                                     # The gown: folds that widen towards the ground, over the shoulders
    a = min(x - (T1 - 2), T2 + 2 - x)
    fold = x % 2 == 0 if x < 24 else x % 2 == 1
    top = 11 + min(4, a)
    for z in range(TS, TS + 2):
        if z == TS and T1 <= x <= T2:
            continue
        if z == TS + 1 and not fold:
            continue
        if 22 <= x <= 25:
            continue
        for y in range(1, top + 1):
            d.set(x, y, z, "foundation" if y <= 1 else "accent" if fold else "wall")
        d.set(x, top + 1, z, stairs("trim", "north") if z == TS + 1 else stairs("trim", "east" if x < 24 else "west"))
for x in (T1 - 2, T1 - 1, T2 + 1, T2 + 2):                          # Sides of the gown
    for z in range(Z2 + 1, TS):
        top = 11 + (x - T1 + 2 if x < T1 else T2 + 2 - x)
        for y in range(1, top + 1):
            d.set(x, y, z, "foundation" if y <= 1 else "accent" if z % 2 else "wall")
        d.set(x, top + 1, z, stairs("trim", "east" if x < 24 else "west"))
d.box(22, 1, TS, 25, 5, TS, "accent")                               # The door, in the hem
d.clear(23, 1, TS, 24, 3, TS)
for x, hinge in ((23, "left"), (24, "right")):
    d.door(x, 1, TS, "north", hinge=hinge)
    d.set(x, 3, TS, BARS)
    d.set(x, 4, TS, "chiseled_polished_blackstone")
for x in (22, 25):
    d.box(x, 1, TS + 1, x, 4, TS + 1, "trim")
    d.set(x, 5, TS + 1, stairs("trim", "east" if x == 22 else "west"))
d.box(23, 5, TS + 1, 24, 5, TS + 1, "trim")
d.box(23, 6, TS + 1, 24, 6, TS + 1, slab("trim"))
lamp(23, 4, TS + 1, "soul_lantern")
lamp(24, 4, TS + 1, "soul_lantern")
for x in (21, 26):
    d.box(x, 8, TS, x, 9, TS, BARS)
for x, y1 in ((22, 10), (25, 10)):                                  # The white bands at his throat
    d.box(x, y1, TS + 1, x, 15, TS + 1, TILE)
d.box(23, 13, TS + 1, 24, 15, TS + 1, TILE)
d.box(19, 16, TS + 1, 28, 16, TS + 1, "trim")
for x in range(19, 29):
    d.set(x, 15, TS + 1, d.get(x, 15, TS + 1) or stairs("trim", "north", top=True))
for side, plane in (("west", T1), ("east", T2), ("north", TN)):
    p = face(side, plane)
    for a in range(TN, TS + 1) if side != "north" else range(T1, T2 + 1):
        p(a, 22, 1, stairs("trim", opposite(side), top=True))       # The hairline, running round behind the ears
        for y in range(23, 31):
            if (a + y) % 4:
                p(a, y, 1, "accent" if side == "north" else None)
# The face: chin, mouth, moustache, nose, spectacles, brows
d.box(21, 17, TS + 1, 26, 17, TS + 1, "trim")
d.box(22, 18, TS, 25, 18, TS, BLACK)                                # The mouth, turned down
for x, way in ((21, "west"), (26, "east")):
    d.set(x, 18, TS + 1, stairs("trim", way, top=True))
MOUSTACHE = {21: (22, 23, 24, 25), 20: (20, 21, 22, 23, 24, 25, 26, 27), 19: (19, 20, 21, 26, 27, 28), 18: (19, 28), 17: (19, 28)}
for y, row in MOUSTACHE.items():
    for x in row:
        d.set(x, y, TS + 1, "polished_andesite")
        if y in (20, 19):
            d.set(x, y, TS + 2, stairs("polished_andesite", "north", top=y == 19))
d.box(23, 22, TS + 1, 24, 27, TS + 1, "trim")                       # The nose, long and sharp
d.box(23, 22, TS + 2, 24, 24, TS + 2, "trim")
d.box(23, 25, TS + 2, 24, 25, TS + 2, stairs("trim", "north"))
d.box(23, 22, TS + 3, 24, 22, TS + 3, "trim")
d.box(23, 23, TS + 3, 24, 23, TS + 3, stairs("trim", "north"))
d.box(23, 21, TS + 3, 24, 21, TS + 3, stairs("trim", "north", top=True))
d.box(23, 21, TS + 2, 24, 21, TS + 2, "trim")
for c in (20, 27):                                                  # The spectacles look down at the yard
    for x in range(c - 2, c + 3):
        for y in range(24, 29):
            u, v = abs(x - c), abs(y - 26)
            if u == 2 or v == 2:
                if u + v < 4:
                    if T1 <= x <= T2 or True:
                        d.set(x, y, TS + 1, GOLD)
            else:
                d.set(x, y, TS, "shroomlight")
    d.box(c, 25, TS, c, 26, TS, "tinted_glass")                     # Dark from the yard, clear from within
d.box(23, 27, TS + 2, 24, 27, TS + 2, GOLD)
d.set(22, 27, TS + 2, GOLD)
d.set(25, 27, TS + 2, GOLD)
for x, y in ((18, 31), (19, 31), (20, 30), (21, 30), (22, 29)):     # Brows
    for px in (x, 47 - x):
        d.set(px, y, TS + 1, "polished_andesite")
        d.set(px, y, TS + 2, stairs("polished_andesite", "north", top=True))
for x in (T1 - 1, T2 + 1):                                          # Ears
    d.box(x, 25, 32, x, 28, 33, "trim")
    d.set(x, 24, 32, stairs("trim", "east" if x < 24 else "west", top=True))
    d.set(x, 28, 33, "trim_slab[type=bottom]")
    o = -1 if x < 24 else 1
    d.set(x + o, 27, 32, "trim")
    d.set(x + o, 28, 32, stairs("trim", "east" if x < 24 else "west"))
    d.set(x + o, 26, 32, stairs("trim", "east" if x < 24 else "west", top=True))
    d.box(x, 27, 34, x, 27, TS + 1, GOLD)                           # The arms of his spectacles
for side, plane, places in (("west", T1, (28, 35)), ("east", T2, (28, 35)), ("north", TN, (21, 25))):
    for a in places:
        d_y = (26, 28)
        p = face(side, plane)
        for y in range(26, 29):
            p(a, y, 0, BARS)
            p(a, y, 1, None)
        if side == "north":
            d.clear(a, 26, TN - 1, a, 28, TN - 1)
        for y1 in (20,):
            p(a, y1, 0, BARS)
            p(a, y1 + 1, 0, BARS)
            if side == "north":
                p(a, 14, 0, None)
# The mortarboard
d.box(T1 - 1, 31, TN - 1, T2 + 1, 32, TS, lambda x, y, z: "roof" if x in (T1 - 1, T2 + 1) or z == TN - 1 else None)
d.box(T1, 32, TS + 1, T2, 32, TS + 1, "roof")
B1, B2, BN, BS = 14, 33, 22, 41
d.box(B1, 33, BN, B2, 33, BS, "roof")
for a in range(B1, B2 + 1):
    d.set(a, 33, BN, stairs("roof", "south", top=True))
    d.set(a, 33, BS, stairs("roof", "north", top=True))
for a in range(BN, BS + 1):
    d.set(B1, 33, a, stairs("roof", "east", top=True))
    d.set(B2, 33, a, stairs("roof", "west", top=True))
d.box(23, 34, 31, 24, 34, 32, GOLD)
for i in range(8):
    d.set(25 + i, 34, 32 + i, GOLD)
d.set(33, 34, 40, GOLD)
d.set(33, 33, 40, GOLD)
d.box(33, 27, 40, 33, 32, 40, CHAIN)
d.box(33, 24, 40, 33, 26, 40, GOLD)
d.set(33, 23, 40, "lightning_rod[facing=down]")

# ---- The cane, in a fist at the end of his sleeve
def shaft(x, y, z):
    return "bone_block[axis=y]" if y % 6 == 0 else "accent"


d.box(46, 1, 32, 46, 24, 32, shaft)
d.box(46, 1, 32, 46, 1, 32, "foundation")
for x, y in ((46, 25), (45, 26), (44, 27), (43, 27), (42, 26), (41, 25), (41, 24)):
    d.set(x, y, 32, "accent")
for x, y in ((46, 26), (45, 27), (42, 27), (41, 26)):
    d.set(x, y, 32, "accent")
d.set(41, 23, 32, "bone_block[axis=y]")
d.box(45, 11, 30, 45, 15, 34, TILE)                                 # The cuff
d.box(46, 12, 30, 46, 14, 31, "trim")
d.box(46, 12, 33, 46, 14, 33, "trim")
for y in (12, 13, 14):                                              # Fingers
    d.set(47, y, 32, stairs("trim", "west", top=y == 12))
    d.set(47, y, 31, "trim")
    d.set(47, y, 33, stairs("trim", "north"))
d.set(46, 15, 32, "accent")
d.set(46, 15, 31, stairs("trim", "south"))
# Chimneys on the other side
for x, z, h in ((6, 21, 26), (39, 21, 24)):
    d.box(x, 13, z, x + 1, h, z + 1, "wall")
    d.box(x - 1, h, z - 1, x + 2, h, z + 2, slab("trim", top=True))
    d.box(x, h + 1, z, x + 1, h + 2, z + 1, "accent")
    d.set(x, h + 3, z, "trim_wall")
    d.set(x + 1, h + 3, z + 1, "trim_wall")

# ------------------------------------------------------------------------------------------------ Inside: the plan

for floor in (0, F1):
    partition(4, 24, 17, 24, floor)
    partition(30, 24, 43, 24, floor)
    d.box(16, floor + 1, 25, 16, floor + 5, 33, WHITE)
    d.box(17, floor + 1, 25, 17, floor + 5, 33, "wall")
    d.box(31, floor + 1, 25, 31, floor + 5, 33, WHITE)
    d.box(30, floor + 1, 25, 30, floor + 5, 33, "wall")
    opening(14, 24, 15, 24, floor, 2)
    opening(32, 24, 33, 24, floor, 2)
    d.door(14, floor + 1, 24, "south", hinge="right")
    d.door(33, floor + 1, 24, "south", hinge="left")
    d.set(15, floor + 1, 24, GREEN)
    d.set(15, floor + 2, 24, GREEN)
    d.set(32, floor + 1, 24, GREEN)
    d.set(32, floor + 2, 24, GREEN)
    d.clear(21, floor + 1, 24, 26, floor + 4, 26)                   # The tower opens on to the corridor
    d.box(18, floor + 1, 24, 20, floor + 5, 24, WHITE)
    d.box(27, floor + 1, 24, 29, floor + 5, 24, WHITE)
    for a, b, ca, cb, wall, c1, c2 in WINGS:                        # and the corridor on to the wings
        d.clear(ca, floor + 1, Z1, cb, floor + 4, Z1)
        partition(wall, WN + 1, wall, Z1 - 1, floor)
d.box(4, F1 - 1, 24, 43, F1 - 1, 24, WHITE)
d.clear(21, F1 - 1, 24, 26, F1 - 1, 24)
d.clear(21, F2 + 1, TN, 26, F2 + 3, TN)                             # Attic level: through the back of his gown
for x in (6, 12, 18, 29, 35, 41):
    lamp(x, F1 - 1, 22, "soul_lantern")
    lamp(x, F2 - 1, 22, "soul_lantern")
# Corridor floor, with a line to walk along
d.box(4, 0, 21, 43, 0, 23, lambda x, y, z: "yellow_terracotta" if z == 22 else "light_gray_terracotta")
d.box(12, 0, 4, 14, 0, 20, lambda x, y, z: "yellow_terracotta" if x == 13 else "light_gray_terracotta")
d.box(33, 0, 4, 35, 0, 20, lambda x, y, z: "yellow_terracotta" if x == 34 else "light_gray_terracotta")
# To the north yard
for x in (23, 24):
    d.door(x, 1, Z1, "north", hinge="left" if x == 23 else "right")
    d.set(x, 3, Z1, BARS)
for x in (19, 28):
    window("north", Z1, x, 2, 4)
for x in (19, 23, 28):
    window("north", Z1, x, 8, 10, 2 if x == 23 else 1)
crown("north", Z1, 16, 31, F1)
crown("north", Z1, 16, 31, EAVES - 1)
for side, plane, places in (("east", 15, (6, 11, 16)), ("west", 32, (6, 11, 16))):
    for z in places:
        window(side, plane, z, 2, 4)
        window(side, plane, z, 8, 9)
    crown(side, plane, WN, 19, F1)
    crown(side, plane, WN, 19, EAVES - 1)

# ---- The tower stairs, one flight above the other
for level in (0, F1, F2, F3):
    d.flight(19, level + 1, 34, "north", 6, 2, "trim", "trim")
    if level:
        for z in range(29, 35):
            d.set(21, level + 1, z, "nether_brick_fence")
for z in range(30, 35):
    d.set(21, F4 + 1, z, "nether_brick_fence")
d.set(19, F4 + 1, 35, "nether_brick_fence")
d.set(20, F4 + 1, 35, "nether_brick_fence")

# ------------------------------------------------------------------------------------------------ The hall. The queue, and the complaints desk

d.box(21, 0, 27, 28, 0, 36, lambda x, y, z: "black_terracotta" if (x + z) % 2 else TILE)
d.box(25, 1, 28, 25, 5, 32, lambda x, y, z: GREEN if y <= 1 else WHITE)          # A booth, and nowhere a door
d.box(26, 1, 28, 28, 5, 28, WHITE)
d.box(26, 1, 32, 28, 5, 32, WHITE)
d.box(25, 1, 28, 25, 5, 28, "accent")
d.box(25, 1, 32, 25, 5, 32, "accent")
d.box(25, 2, 29, 25, 3, 31, BARS)
d.set(24, 4, 30, "crimson_wall_sign[facing=west]")
d.set(24, 1, 29, stairs("wood", "east", top=True))
d.set(24, 1, 30, stairs("wood", "east", top=True))
d.set(24, 1, 31, stairs("wood", "east", top=True))
d.box(26, 1, 29, 26, 1, 31, "wood_slab[type=top]")
clerk(27, 1, 30, "west")
d.set(27, 1, 29, "barrel[facing=up]")
d.set(27, 1, 31, "barrel[facing=up]")
d.set(26, 2, 30, "bell[attachment=floor,facing=west]")
candle(26, 2, 31, 3)
d.set(28, 1, 29, "hopper[facing=down]")                             # In-tray, out-tray
d.set(28, 1, 30, "furnace[facing=west,lit=true]")
d.set(28, 1, 31, "barrel[facing=up]")
d.set(28, 2, 31, "barrel[facing=up]")
d.set(28, 2, 30, "barrel[facing=up]")
lamp(27, 5, 30, "lantern")
for x in (26, 27, 28):
    seat(x, 1, 36, "north")
d.set(28, 2, 36, "skeleton_skull[rotation=8]")
d.set(28, 1, 33, "potted_dead_bush")
d.set(22, 1, 36, "polished_blackstone_brick_wall")                  # Take a number
d.set(22, 2, 36, "polished_blackstone_button[face=floor,facing=north]")
lamp(23, 5, 34, "soul_lantern")
lamp(24, 5, 34, "soul_lantern")

# ------------------------------------------------------------------------------------------------ The classroom

d.box(4, 0, 25, 15, 0, 33, "floor")
for y in (2, 3, 4):                                                 # The board: the same line again and again
    d.box(16, y, 27, 16, y, 31, BLACK)
for y in (2, 3, 4):
    for z in range(27, 32):
        d.set(15, y, z, "birch_button[face=wall,facing=west]" if not (y == 2 and z > 28) else None)
d.box(13, 1, 27, 13, 1, 30, "wood_slab[type=top]")
d.set(13, 2, 28, "skeleton_skull[rotation=4]")
candle(13, 2, 30, 2)
seat(14, 1, 29, "west", "polished_blackstone")
d.set(14, 1, 33, "wood")                                            # The stool in the corner
for x in (5, 7, 9, 11):
    for z in (26, 28, 30, 32):
        if (x, z) == (9, 28):
            continue                                                # Somebody was excused
        d.set(x, 1, z, "wood_slab[type=top]")
        seat(x - 1, 1, z, "east") if x > 5 else seat(4, 1, z, "east")
        if (x * z) % 5 == 0:
            d.set(x, 2, z, "candle[candles=1,lit=false]")
d.box(4, 2, 25, 11, 3, 25, lambda x, y, z: "crimson_shelf[facing=south]" if x % 3 else None)
for x in (6, 11):
    for z in (27, 31):
        d.set(x, 5, z, LAMP)

# ------------------------------------------------------------------------------------------------ The refectory: spoons far too long

d.box(32, 0, 25, 43, 0, 33, lambda x, y, z: TILE if (x + z) % 2 else "green_terracotta")
for z in (27, 31):
    d.box(35, 1, z, 40, 1, z, "wood_slab[type=top]")
    for x in range(35, 41, 1):
        if x != 38:
            seat(x, 1, z - 1, "south")
        if x != 36:
            seat(x, 1, z + 1, "north")
    for x in (36, 39):
        d.set(x, 2, z, "flower_pot")
        d.set(x + 1, 2, z, "lightning_rod[facing=east]")
        d.set(x - 1, 2, z, "lightning_rod[facing=west]")
d.box(42, 1, 26, 42, 1, 30, "wood")                                 # The hatch: one pot, one ladle, one flavour
d.set(43, 1, 28, "cauldron")
d.set(43, 1, 27, "smoker[facing=west]")
d.set(43, 1, 29, "furnace[facing=west]")
d.box(43, 1, 30, 43, 2, 30, "barrel[facing=west]")
d.set(42, 2, 28, "decorated_pot")
d.loot(43, 1, 26, "kitchen", "west")
lamp(37, 5, 29, "soul_lantern")
lamp(41, 5, 29, "soul_lantern")

# ------------------------------------------------------------------------------------------------ Cells: the boulder

for z in range(4, 14):                                              # Up the slope, down again
    level = min(7, max(0, 12 - z))
    for x in range(4, 11):
        if level:
            d.box(x, 1, z, x, level, z, "foundation")
            if z > 5:
                d.set(x, level, z, stairs("trim", "north") if x in (4, 10) else stairs("polished_blackstone", "north"))
d.box(4, 7, 4, 10, 7, 5, "paving_2")
BX, BY, BZ = 7, 4, 10
for x in range(4, 11):
    for y in range(1, 8):
        for z in range(7, 14):
            if math.dist((x, y, z), (BX, BY, BZ)) <= 2.3 and (d.get(x, y, z) is None or "stairs" in d.get(x, y, z)):
                d.set(x, y, z, "cobbled_deepslate" if (x + y * 2 + z) % 3 else "deepslate")
d.set(7, 8, 4, "nether_brick_fence")                                # The finish, with bunting
d.set(4, 8, 4, "nether_brick_fence")
d.set(10, 8, 4, "nether_brick_fence")
d.set(4, 9, 4, "red_banner[rotation=8]")
d.set(10, 9, 4, "red_banner[rotation=8]")
d.box(4, 1, 14, 10, 11, 14, lambda x, y, z: GREEN if y <= 2 else WHITE)
d.box(4, 0, 4, 10, 0, 13, "gravel")
d.box(4, -1, 4, 10, -1, 13, "foundation")
opening(11, 13, 11, 13, 0, 2)
d.door(11, 1, 13, "west")
lamp(5, 11, 8, "soul_lantern", 0)

# ---- The lines
d.box(4, 0, 15, 10, 0, 19, "light_gray_terracotta")
d.box(4, 1, 15, 4, 11, 19, WHITE)
d.box(4, 1, 19, 10, 11, 19, WHITE)
d.box(4, 1, 15, 10, 11, 15, WHITE)
for y in range(2, 11):                                              # I must not
    if y % 2 and y > 8:
        continue
    for z in (16, 17, 18):
        d.set(5, y, z, "polished_blackstone_button[face=wall,facing=east]")
    for x in range(6, 11):
        d.set(x, y, 16, "polished_blackstone_button[face=wall,facing=south]")
        if not (y < 5 and x > 7):                                   # Not finished yet
            d.set(x, y, 18, "polished_blackstone_button[face=wall,facing=north]")
d.set(5, 1, 16, "wood_fence")
candle(9, 1, 18, 2)
for y in range(7, 11):
    d.set(11, y, 17, WHITE)
opening(11, 17, 11, 17, 0, 2)
d.door(11, 1, 17, "west")
lamp(8, 11, 17, "soul_lantern", 1)

# ------------------------------------------------------------------------------------------------ Cells: the room of doors

d.box(37, 0, 4, 43, 0, 12, "red_terracotta")
d.box(37, 1, 13, 43, 11, 13, WHITE)
d.box(37, 5, 4, 43, 5, 12, WHITE)
for x in range(37, 44):
    for z in range(4, 13):
        if x in (37, 43) or z in (4, 12):
            d.box(x, 1, z, x, 4, z, "crimson_planks" if (x + z) % 2 else "crimson_hyphae[axis=y]")
DOORS = [(x, 4, "north") for x in (39, 41)] + [(x, 12, "south") for x in (39, 41)] + [(43, z, "east") for z in (6, 8, 10)] + [(37, z, "west") for z in (6, 8, 10)]
for x, z, way in DOORS:
    d.door(x, 1, z, way, "crimson")
    d.set(x, 3, z, "chiseled_polished_blackstone")
opening(36, 8, 36, 8, 0, 2)                                         # Only one of them is real
d.set(40, 5, 8, "shroomlight")
d.set(39, 4, 6, "crimson_trapdoor[facing=north,half=top,open=false]")
d.set(41, 4, 10, "crimson_trapdoor[facing=south,half=top,open=false]")
d.set(41, 1, 6, "crimson_trapdoor[facing=south,half=bottom,open=false]")
d.set(40, 1, 10, "flower_pot")
d.set(41, 1, 10, "wither_skeleton_skull[rotation=6]")
# Over it, at the level of the gallery, the store of unused keys
d.box(37, F1, 4, 43, F1, 12, "floor")
opening(36, 8, 36, 8, F1, 2)
d.door(36, F1 + 1, 8, "east")
for z in (4, 6, 10, 12):
    for x in (39, 40, 41):
        d.box(x, F1 + 1, z, x, F1 + 3, z, "crimson_shelf[facing=south]" if z < 8 else "crimson_shelf[facing=north]")
        if x == 40:
            d.set(x, F1 + 2, z, "barrel[facing=south]")
for z in (5, 7, 9, 11):
    d.set(43, F1 + 3, z, "tripwire_hook[attached=false,facing=west]")
    d.set(43, F1 + 2, z, "tripwire_hook[attached=false,facing=west]")
d.loot(43, F1 + 1, 12, "tools", "west")
lamp(38, F2 - 1, 8, "soul_lantern", 0)

# ---- The feast
d.box(37, 0, 14, 43, 0, 19, "black_terracotta")
d.box(39, 1, 14, 39, 11, 19, BARS)                                  # This side: a stool. That side: supper
d.box(36, 2, 15, 36, 4, 18, BARS)
opening(36, 19, 36, 19, 0, 2)
d.box(36, 1, 14, 36, 1, 18, GREEN)
d.clear(39, 1, 14, 39, 2, 14)                                       # Somebody got thin enough
seat(38, 1, 17, "east")
d.box(41, 1, 15, 41, 1, 18, "polished_blackstone_slab[type=top]")
d.set(41, 2, 15, "cake[bites=3]")
d.set(41, 2, 16, "candle[candles=4,lit=true]")
d.set(41, 2, 17, "honey_block")
d.set(41, 2, 18, "cake[bites=0]")
d.set(43, 1, 15, "melon")
d.set(43, 1, 16, "pumpkin")
d.set(43, 2, 15, "melon")
d.set(43, 1, 18, "red_mushroom_block")
d.set(43, 1, 19, "shroomlight")
d.set(43, 2, 18, "decorated_pot")
d.set(40, 1, 19, "barrel[facing=up]")
d.set(40, 2, 19, "cake[bites=0]")
d.set(38, 1, 18, "lightning_rod[facing=east]")                      # A fork, a hand too short
lamp(41, 9, 16, "lantern", 2)

# ------------------------------------------------------------------------------------------------ The galleries, with their peepholes

for wall, side, x, cells in ((11, "west", 12, (5, 8, 11, 17)), (36, "east", 35, (15, 17, 19))):
    for z in cells:
        d.set(wall, F1 + 2, z, "glass")                             # Bend down, look through
        d.set(wall, F1 + 3, z, "trim_slab[type=bottom]")
        if z != 19:
            d.set(x, F1 + 1, z, "wood_slab[type=bottom]")
d.box(13, F1, 4, 13, F1, 20, "red_terracotta")
d.box(34, F1, 4, 34, F1, 20, "red_terracotta")
for z in (6, 12, 18):
    lamp(13, F2 - 1, z, "soul_lantern")
    lamp(34, F2 - 1, z, "soul_lantern")
    lamp(13, F1 - 1, z, "soul_lantern")
    lamp(34, F1 - 1, z, "soul_lantern")
d.set(12, F1 + 1, 4, "lectern[facing=south]")                       # Notes were kept
d.set(35, F1 + 1, 4, "barrel[facing=up]")
d.loot(14, F1 + 1, 4, "books", "south")

# ------------------------------------------------------------------------------------------------ The warden's office

d.box(22, F1, 27, 28, F1, 36, lambda x, y, z: "black_terracotta" if x in (22, 28) or z in (27, 36) else "red_terracotta")
d.box(24, F1 + 1, 32, 27, F1 + 1, 32, "polished_blackstone_slab[type=top]")
d.set(24, F1 + 1, 33, "polished_blackstone_slab[type=top]")
seat(26, F1 + 1, 34, "north", "polished_blackstone")
candle(24, F1 + 2, 32, 3)
d.set(27, F1 + 2, 32, "decorated_pot")
d.set(25, F1 + 2, 32, "bell[attachment=floor,facing=north]")
d.set(25, F1 + 1, 29, "wood_slab[type=bottom]")                     # Visitors sit low
d.box(28, F1 + 1, 28, 28, F1 + 4, 31, lambda x, y, z: "crimson_shelf[facing=west]" if y % 2 else "barrel[facing=west]")
for z in (33, 34, 35):                                              # Speaking tubes, one to each cell
    d.box(28, F1 + 2, z, 28, F1 + 4, z, "copper_chain[axis=y]")
    d.set(28, F1 + 1, z, "hopper[facing=down]")
d.set(23, F1, 30, "glass")                                          # And a pane in the floor, over the queue
d.set(23, F1, 31, "glass")
d.loot(22, F1 + 1, 36, "office", "north")
lamp(25, F2 - 1, 31, "lantern", 0)
# The staff room: the coffee, the rota, the good chair
d.box(4, F1, 25, 15, F1, 33, "floor")
for x, way in ((6, "south"), (7, "south"), (6, "north"), (7, "north")):
    seat(x, F1 + 1, 28 if way == "south" else 31, way)
d.box(6, F1 + 1, 29, 7, F1 + 1, 30, "wood_slab[type=top]")
d.set(6, F1 + 2, 30, "decorated_pot")
d.box(11, F1 + 1, 33, 14, F1 + 1, 33, "wood")
d.set(11, F1 + 2, 33, "brewing_stand")
d.set(12, F1 + 1, 33, "cauldron")
for x in (13, 14):
    d.set(x, F1 + 2, 33, "flower_pot")
d.set(15, F1 + 1, 33, "barrel[facing=up]")
d.set(15, F1 + 2, 33, "barrel[facing=up]")
d.box(15, F1 + 2, 27, 15, F1 + 3, 30, "crimson_shelf[facing=west]")
d.box(4, F1 + 1, 25, 4, F1 + 3, 26, "barrel[facing=east]")
seat(4, F1 + 1, 33, "east", "polished_blackstone")
d.set(5, F1 + 1, 33, "wood_slab[type=bottom]")
clerk(11, F1 + 1, 32, "south", "standing")
lamp(7, F2 - 1, 29, "soul_lantern", 1)
lamp(12, F2 - 1, 30, "soul_lantern", 1)
# The dormitory: slabs one size too short. And past the rope, the room for good behaviour, never used
d.box(38, F1 + 1, 25, 38, F1 + 5, 33, WHITE)
d.clear(38, F1 + 1, 28, 38, F1 + 3, 30)
for x in (32, 36):
    for z in (27, 29, 31, 33):
        if x == 32 and z == 27:
            continue
        way = "west" if x == 32 else "east"
        d.set(x if x == 32 else 37, F1 + 1, z, "polished_blackstone_slab[type=bottom]")
        d.set(33 if x == 32 else 36, F1 + 1, z, "polished_blackstone_pressure_plate" if z % 4 == 1 else None)
        d.set(x if x == 32 else 37, F1 + 2, z, "skeleton_skull[rotation=4]" if (x, z) == (36, 31) else None)
d.set(38, F1 + 1, 28, "nether_brick_fence")
d.set(38, F1 + 1, 30, "nether_brick_fence")
d.box(39, F1, 25, 43, F1, 33, "pink_terracotta")
d.box(39, F1 + 1, 25, 43, F1 + 5, 25, "yellow_terracotta")
d.box(41, F1 + 1, 31, 42, F1 + 1, 33, "pink_concrete")              # Upholstery
d.box(41, F1 + 1, 33, 42, F1 + 2, 33, "white_concrete")
d.set(43, F1 + 1, 33, "wood")
candle(43, F1 + 2, 33, 1)
d.set(43, F1 + 1, 27, "potted_red_tulip")
seat(42, F1 + 1, 28, "west", "quartz")
d.set(41, F1 + 1, 28, "quartz_slab[type=top]")
d.set(41, F1 + 2, 28, "cake[bites=0]")
d.box(40, F1 + 1, 26, 42, F1 + 2, 26, "chiseled_bookshelf[facing=south]")
d.set(43, F1 + 1, 30, "jukebox")
d.loot(39, F1 + 1, 33, "home", "north")
lamp(41, F2 - 1, 29, "lantern", 1)
lamp(35, F2 - 1, 29, "soul_lantern", 1)

# ------------------------------------------------------------------------------------------------ Attics

# West: everything ever confiscated, in more colours than the rest of the house together
TOYS = (("slime_block", None), ("red_concrete", "yellow_concrete"), ("jukebox", None), ("note_block", "player_head[rotation=3]"), ("sponge", None), ("light_blue_glazed_terracotta", "cake[bites=0]"),
        ("magenta_glazed_terracotta", None), ("honey_block", None), ("orange_glazed_terracotta", "lime_concrete"), ("piston[facing=up]", None), ("lime_glazed_terracotta", "pink_candle[candles=3]"),
        ("pink_concrete", None), ("target", "bell[attachment=floor,facing=north]"), ("yellow_glazed_terracotta", None))
i = 0
for z in range(5, 19, 2):
    for x in (6, 12):
        low, high = TOYS[i % len(TOYS)]
        d.set(x, F2 + 1, z, low)
        if high:
            d.set(x, F2 + 2, z, high)
        i += 1
for x, y, z, block in ((9, F2 + 1, 4, "red_concrete"), (9, F2 + 2, 4, "white_concrete"), (8, F2 + 1, 4, "barrel[facing=south]"), (10, F2 + 1, 4, "barrel[facing=south]")):
    d.set(x, y, z, block)
for x, z, colour in ((8, 8, "red"), (10, 13, "light_blue"), (8, 15, "yellow")):   # Balloons, still up
    d.set(x, F2 + 5, z, colour + "_concrete")
    d.set(x, F2 + 4, z, CHAIN)
    d.set(x, F2 + 3, z, CHAIN)
d.loot(7, F2 + 1, 4, "treasure", "south")
d.set(9, F2, 10, "white_glazed_terracotta")
# East: the jigsaw. The last piece hangs above it, out of reach
PICTURE = ["BBBBBYYBB",
           "BBWBBYYBB",
           "BWWWBBBBB",
           "BBBBBBBBB",
           "GGBBBBGGG",
           "GGGGGGGRG",
           "GGGG.GRRR",
           "GLLGGGNNN",
           "GLLGGGNKN",
           "GGGGGGNKN"]
COLOURS = {"B": "light_blue_concrete", "Y": "yellow_concrete", "W": "white_concrete", "G": "lime_concrete", "R": "red_concrete", "L": "blue_concrete", "N": "orange_concrete", "K": "brown_concrete", ".": "black_concrete"}
for r, row in enumerate(PICTURE):
    for c, colour in enumerate(row):
        d.set(34 + c, F2, 6 + r, COLOURS[colour])
d.set(38, F2 + 5, 12, "lime_concrete")
d.set(38, F2 + 6, 12, CHAIN)
d.set(37, F2 + 1, 11, "wood_slab[type=bottom]")
d.set(38, F2 + 1, 17, "barrel[facing=up]")
d.set(40, F2 + 1, 17, "barrel[facing=up]")
lamp(38, F2 + 5, 7, "soul_lantern", 1)
lamp(9, F2 + 5, 11, "soul_lantern", 1)
# The front attic: card files on everyone
for x in (6, 8, 10, 12, 14, 33, 35, 37, 39, 41):
    d.box(x, F2 + 1, 29, x, F2 + 3, 30, lambda px, y, z: ("barrel[facing=west]", "crimson_shelf[facing=west]", "barrel[facing=east]")[(px + y + z) % 3])
lamp(10, F2 + 7, 27, "soul_lantern")
lamp(37, F2 + 7, 27, "soul_lantern")

# ------------------------------------------------------------------------------------------------ Up in the headmaster

# Second floor: records
for z in (28, 30, 32):
    d.box(24, F2 + 1, z, 26, F2 + 3, z, lambda x, y, z: "chiseled_bookshelf[facing=south]" if (x + y) % 2 else "barrel[facing=south]")
d.set(28, F2 + 1, 35, "lectern[facing=west]")
d.set(26, F2 + 1, 35, "wood_slab[type=top]")
candle(26, F2 + 2, 35, 2)
seat(25, F2 + 1, 35, "east")
lamp(27, F3 - 1, 34, "soul_lantern")
# Third floor: canes on racks, and the trophy for strictness, awarded to himself
for x in range(23, 29):
    d.set(x, F3 + 1, 36, "wood_slab[type=top]")
    d.box(x, F3 + 2, 36, x, F3 + 3, 36, "end_rod[facing=up]" if x % 2 else "lightning_rod[facing=up]")
d.set(27, F3 + 1, 30, "quartz_pillar[axis=y]")
d.set(27, F3 + 2, 30, GOLD)
d.set(27, F3 + 3, 30, "wither_skeleton_skull[rotation=12]")
d.set(24, F3 + 1, 28, "grindstone[face=floor,facing=south]")
d.set(26, F3 + 1, 28, "smithing_table")
d.loot(28, F3 + 1, 28, "books", "west")
lamp(25, F4 - 1, 32, "soul_lantern")
# Behind the spectacles
for x in (20, 27):
    d.set(x, F4 + 1, TS - 2, "wood_slab[type=bottom]") if x == 27 else None
seat(27, F4 + 1, 34, "south", "polished_blackstone")
d.set(24, F4 + 1, 35, "wood")
d.set(24, F4 + 2, 35, "bell[attachment=floor,facing=south]")
d.set(23, F4 + 1, 35, "barrel[facing=up]")
d.set(26, F4 + 1, 27, "wood_slab[type=top]")
candle(26, F4 + 2, 27, 4)
d.box(23, F4, 29, 27, F4, 33, lambda x, y, z: "black_terracotta" if x in (23, 27) or z in (29, 33) else "red_terracotta")
seat(25, F4 + 1, 31, "south", "polished_blackstone")                # The armchair, the music, the cocoa
d.set(26, F4 + 1, 31, "jukebox")
d.set(24, F4 + 1, 31, "wood_fence")
d.set(24, F4 + 2, 31, "flower_pot")
d.box(24, F4 + 1, 27, 25, F4 + 2, 27, "chiseled_bookshelf[facing=south]")
d.set(28, F4 + 1, 31, "lightning_rod[facing=up]")
d.set(28, F4 + 2, 31, "lightning_rod[facing=east]")
d.loot(28, F4 + 1, 27, "office", "west")
for y in range(F4 + 1, 34):                                         # Up through the hat
    d.set(23, y, 27, "ladder[facing=south]")
d.box(23, 26, TN, 23, 33, TN, "wall")
lamp(25, HEAD - 1, 31, "lantern", 1)

# ------------------------------------------------------------------------------------------------ The north yard: the staircase

S1, S2, SN, SS = 19, 28, 4, 13
TOP = 26
for x in range(16, 32):                                             # A path worn by walking round and round
    for z in range(1, 20):
        r = math.hypot((x - 23.5) / 1.0, (z - 8.5) / 1.12)
        if 6.0 <= r <= 7.6:
            d.set(x, 0, z, "soul_sand")
d.box(S1, 0, SN, S2, 0, SS, "foundation")
d.box(S1 + 1, 0, SN + 1, S2 - 1, 0, SS - 1, "paving_2")
for x in (S1, S2):
    for z in (SN, SS):
        d.box(x, 1, z, x, TOP + 5, z, "accent")
        d.box(x, 1, z, x, 2, z, "foundation")
        d.box(x, TOP + 6, z, x, TOP + 7, z, "trim_wall")
for y in range(1, TOP + 5):
    band = y in (1, 7, 13, 19, 25, TOP + 4)
    d.walls(S1 + 1, y, SN, S2 - 1, y, SN, "trim" if band else BARS)
    d.walls(S1 + 1, y, SS, S2 - 1, y, SS, "trim" if band else BARS)
    d.walls(S1, y, SN + 1, S1, y, SS - 1, "trim" if band else BARS)
    d.walls(S2, y, SN + 1, S2, y, SS - 1, "trim" if band else BARS)
for side, plane, a, b in (("north", SN, S1, S2), ("south", SS, S1, S2), ("west", S1, SN, SS), ("east", S2, SN, SS)):
    p = face(side, plane)
    for c in range(a, b + 1):
        p(c, TOP + 4, 1, stairs("trim", opposite(side), top=True))
        p(c, TOP + 5, 0, "trim")
        if c % 2:
            p(c, TOP + 6, 0, "trim_wall")
d.box(S1 + 1, TOP + 5, SN + 1, S2 - 1, TOP + 5, SS - 1, "flat_roof")
d.clear(23, 1, SS, 24, 3, SS)
d.box(22, 1, SS, 22, 4, SS, "trim")
d.box(25, 1, SS, 25, 4, SS, "trim")
d.box(23, 4, SS, 24, 4, SS, "trim")
# Four steps, a corner, four steps, a corner. It climbs clockwise
XA, XB, ZA, ZB = S1 + 1, S2 - 1, SN + 1, SS - 1
SIDE = [("north", lambda i, w: (XA + w, ZB - 2 - i)), ("east", lambda i, w: (XA + 2 + i, ZA + w)), ("south", lambda i, w: (XB - w, ZA + 2 + i)), ("west", lambda i, w: (XB - 2 - i, ZB - w))]
CORNER = [(XA, ZA), (XB - 1, ZA), (XB - 1, ZB - 1), (XA, ZB - 1)]


def climb(y, turns, upside=False):
    """The endless flight. Upside down, it goes on under the roof."""
    for n in range(turns):
        way, at = SIDE[n % 4]
        for i in range(4):
            for w in (0, 1):
                x, z = at(i, w)
                d.set(x, y + i, z, stairs("trim", way) if not upside else stairs("trim", opposite(way), top=True))
                if not upside and y + i > 1:
                    d.set(x, y + i - 1, z, stairs("trim", opposite(way), top=True))
        cx, cz = CORNER[n % 4]
        y += 3
        d.box(cx, y, cz, cx + 1, y, cz + 1, "paving_2")
        y += 1
    return y


end = climb(1, 6)
for n in range(5):                                                  # A lamp on each landing, in the outer corner
    cx, cz = CORNER[n % 4]
    d.set(cx + (1 if cx > 23 else 0), 5 + 4 * n, cz + (1 if cz > 8 else 0), "soul_lantern")
d.box(23, 1, 8, 24, 1, 9, "slime_block")                            # The quick way down
for x, z, y in ((22, 7, 24), (25, 10, 17), (22, 10, 9)):
    d.box(x, y + 1, z, x, TOP + 4, z, CHAIN)
    d.set(x, y, z, "soul_lantern[hanging=true]")
# The top: a corner, a door in its frame, and nothing behind it
cx, cz = CORNER[5 % 4]
d.door(cx, end, cz + 1, "south", "wood", hinge="left")
d.door(cx + 1, end, cz + 1, "south", "wood", hinge="right")
d.box(cx, end + 2, cz + 1, cx + 1, end + 2, cz + 1, "trim")
d.loot(cx + 1, end, cz, "treasure", "west")
for i in range(3):                                                  # The next flight has been hung the wrong way up
    for w in (0, 1):
        d.set(XB - w, 30 - i, ZA + 4 + i, stairs("trim", "south", top=True))
        for up in range(30 - i + 1, 31):
            d.set(XB - w, up, ZA + 4 + i, "trim")
# The yard wall between the wings
d.box(16, 1, WN, 31, 8, WN, "wall")
d.box(16, 1, WN, 31, 2, WN, "foundation")
for x in range(16, 32):
    d.set(x, 9, WN, "trim")
    if x % 2:
        d.set(x, 10, WN, "trim_wall")
for x in (18, 23, 24, 29):
    pier("north", WN, x, 1, 7)
for x in (17, 30):                                                  # Benches, facing the wall
    d.box(x, 1, 16, x, 1, 18, stairs("wood", "east" if x == 17 else "west"))

# ------------------------------------------------------------------------------------------------ The school yard

for z in range(1, 47):                                              # Railings all round
    for x in (0, LAST):
        if 1 <= z <= 44:
            d.set(x, 1, z, "foundation")
            d.box(x, 2, z, x, 3, z, BARS)
            if z % 5 == 0:
                d.box(x, 2, z, x, 3, z, "accent")
                d.set(x, 4, z, "trim_wall")
for x in range(0, 48):
    d.set(x, 1, 0, "foundation")
    d.box(x, 2, 0, x, 3, 0, BARS)
    if x % 5 == 0:
        d.box(x, 2, 0, x, 3, 0, "accent")
        d.set(x, 4, 0, "trim_wall")
for z in range(29, 36):                                             # Room for the hand
    d.set(47, 2, z, d.get(47, 2, z))
for x in range(0, 48):
    if 21 <= x <= 26:
        continue
    d.set(x, 1, 44, "wall")
    d.box(x, 2, 44, x, 3, 44, BARS)
    if x % 5 == 0 or x == 47:
        d.box(x, 1, 44, x, 4, 44, "accent")
        d.set(x, 5, 44, "trim_wall")
for x, o in ((20, -1), (27, 1)):                                    # The gate: a smile with teeth in it
    d.box(x, 1, 44, x, 6, 44, "accent")
    d.set(x, 7, 44, "trim")
    d.set(x, 8, 44, "trim_wall")
for x, y in ((21, 7), (22, 6), (23, 6), (24, 6), (25, 6), (26, 7)):
    d.set(x, y, 44, "trim")
    if x in (22, 25):
        d.set(x, 7, 44, "trim")
for x in (22, 23, 24, 25):
    d.set(x, 5, 44, "pointed_dripstone[thickness=tip,vertical_direction=down]")
for x in (21, 26):
    d.set(x, 6, 44, "bone_block[axis=y]")
    d.set(x, 5, 44, "pointed_dripstone[thickness=tip,vertical_direction=down]")
for x, way in ((21, "west"), (26, "east")):                         # Its leaves stand open
    for z in (45, 46):
        d.box(x, 1, z, x, 3, z, BARS)
# Corners to stand in: one wall, folded, with a stool in every fold
for x in range(4, 16):
    d.box(x, 1, 40, x, 3, 40, "wall")
    d.set(x, 4, 40, slab("trim"))
for x in (4, 8, 12):
    d.box(x, 1, 38, x, 3, 42, "wall")
    d.box(x, 4, 38, x, 4, 42, slab("trim"))
    d.set(x, 4, 40, "trim_wall")
for x in (5, 9, 13):
    for z in (39, 41):
        d.set(x, 1, z, "wood_slab[type=bottom]")
d.set(14, 1, 41, "skeleton_skull[rotation=6]")
# Hopscotch, into the wall
for i, x in enumerate((35, 36, 37, 38, 39, 40)):
    d.set(x, 0, 37, WHITE if i % 2 else "red_concrete")
    if i % 2:
        d.set(x, 0, 38, WHITE)
d.box(41, 1, 36, 41, 3, 39, "wall")
d.box(41, 4, 36, 41, 4, 39, slab("trim"))
# The see-saw
d.set(32, 1, 41, "wood_fence")
for x in range(29, 36):
    d.set(x, 1 if x < 31 else 2, 41, "wood_slab[type=bottom]" if x >= 31 else "wood_slab[type=top]")
d.set(29, 2, 41, "anvil[facing=north]")
# Swings, a nose from the wall
for x in (37, 41):
    d.box(x, 1, 42, x, 4, 42, "wood_fence")
d.box(37, 5, 42, 41, 5, 42, log("wood_beam", "x"))
for x in (38, 40):
    d.box(x, 3, 42, x, 4, 42, CHAIN)
    d.set(x, 2, 42, "wood_slab[type=bottom]")
for x, z in ((2, 37), (2, 42), (44, 42), (44, 37)):                 # Trees, clipped to a point
    d.set(x, 1, z, "crimson_stem[axis=y]")
    d.box(x - 1, 2, z - 1, x + 1, 2, z + 1, "nether_wart_block")
    d.box(x, 3, z, x, 4, z, "nether_wart_block")
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        d.set(x + a, 3, z + b, "nether_wart_block")
    d.set(x, 5, z, "nether_brick_fence")

d.save()
